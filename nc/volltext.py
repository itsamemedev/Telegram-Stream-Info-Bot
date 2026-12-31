"""nc.volltext — v5.31-W19: Volltextsuche ueber alle Aufnahmen und Transkripte.

Bis hierher gab es im Deck „Frag dein Archiv", eine Bedeutungs-Suche. Sie
braucht einen eigenen Embedding-Server und einen Indexer, der jede Aufnahme
noch einmal durch Whisper schickt — beides ist per Vorgabe aus. Gefunden hat
sie auf den meisten Installationen nichts.

Dabei entsteht der Text laengst, und er wurde weggeworfen:

* Der CHAT jeder Aufnahme liegt mit Sekunde und Name im Speicher
  (nc/aufnahmechat.py), wird ins Bild gebrannt und danach verworfen.
* Das GESPROCHENE wird fuer AZRAELs Live-Reaktionen ohnehin transkribiert.
  Aufgehoben wurden die letzten 40 Zeilen.

Beides landet jetzt am Ende der Aufnahme in EINER Tabelle, mit der Sekunde in
der Datei. Das kostet keine Rechenzeit, die nicht schon ausgegeben war.

**Warum kein Volltextindex.** Gemessen an 60 000 Abschnitten (85 MB, rund zwei
Monate bei zehn Aufnahmestunden am Tag):

    schlimmster Fall (Wort kommt nicht vor)   SQLite  73 ms   MariaDB 534 ms
    haeufiges Wort, 20 neueste Treffer        SQLite 0,0 ms   MariaDB 0,3 ms
    FTS5 trigram                              +249 MB, 15,5 s Aufbau
    FULLTEXT (InnoDB)                         +51 MB, und ein haeufiges Wort
                                              braucht 744 ms statt 0,3

Die ganze Suche, mit Notizen, Marken und Kapiteln: im schlimmsten Fall 0,1 s
unter SQLite und 0,9 s unter MariaDB.

Ein Index kostet bei jedem Schreiben und dauerhaft Platz, die Suche ohne ihn
nur in dem Moment, in dem jemand sucht. Und FULLTEXT findet „politik" nicht in
„Kommunalpolitik" — im Deutschen ist das die Haelfte der Fragen.

Gesucht wird von der neuesten Aufnahme rueckwaerts, in Haeppchen und mit einer
Zeitgrenze. Reicht sie nicht, sagt das Ergebnis, bis wohin gesucht wurde, und
`weiter` setzt dort fort. „Keine Treffer" heisst damit immer: alles
durchsucht.

Bot-frei und ohne Zustand; Datenbank ueber nc.dbwrap.
"""

import bisect
import html
import json
import re
import time
import unicodedata
import zlib
from collections import namedtuple
from datetime import datetime

from nc import aufnahmesitzung as _sitzung
from nc.dbwrap import db_conn
from nc.raumsperre import privat_datei


def _t(text):
    """Markiert Benutzertext fuer tools/i18n_extract.py; uebersetzt wird beim
    Gebrauch — die Sprache steht erst je Anfrage fest."""
    return text


TABELLE = "aufnahme_text"

GESAGT, CHAT = "ton", "chat"
NOTIZ, MARKE, KAPITEL = "notiz", "marke", "kapitel"
ARTEN = (GESAGT, CHAT)                 # was in TABELLE steht

# Ein Abschnitt endet nach einer Minute oder 2000 Zeichen. Mehrere Suchworte
# muessen im selben Abschnitt stehen — „innerhalb einer Minute" ist eine
# Aussage, mit der man etwas anfangen kann, „irgendwo in drei Stunden" nicht.
BLOCK_S = 60.0
BLOCK_ZEICHEN = 2000

MAX_FRAGE = 200
MAX_BEGRIFFE = 8
JE_AUFNAHME = 3                        # gezeigte Stellen je Aufnahme
JE_EINZELN = 200                       # … wenn nur eine Aufnahme gefragt ist
HAPPEN = 25                            # Aufnahmen je Abfrage
SEITE = 500                            # Aufnahmen je Nachschlag der Kandidaten
ZEILE_MAX = 260                        # Zeichen einer gezeigten Zeile

# Unsichtbares: Nullbreiten, weiches Trennzeichen, Darstellungswahl (macht aus
# demselben Herz zwei verschiedene Zeichenfolgen). Der Verbinder U+200D bleibt,
# er haelt zusammengesetzte Emojis zusammen.
_WEG = frozenset((0x00AD, 0x200B, 0x200C, 0x200E, 0x200F, 0x2060, 0xFEFF, 0xFE0E, 0xFE0F))


# Was eine Tastatur anders schreibt als Whisper oder ein Handy.
_GLEICH = {"ı": "i", "’": "'", "‘": "'", "`": "'", "´": "'", "–": "-", "—": "-"}


# ── Vergleichsform ─────────────────────────────────────────────────────────

def _grundform(z):
    """Ein Zeichen ohne Akzent — ausser ä, ö, ü: „schön" ist nicht „schon"."""
    if z in "äöü":
        return z
    if z in _GLEICH:
        return _GLEICH[z]
    roh = "".join(k for k in unicodedata.normalize("NFD", z)
                  if unicodedata.category(k) != "Mn")
    return unicodedata.normalize("NFC", roh)


class _Falte(dict):
    """Uebersetzungstabelle fuer str.translate, die sich beim Lesen fuellt."""

    def __missing__(self, o):
        z = chr(o)
        art = unicodedata.category(z)
        if o in _WEG or art == "Cs":
            aus = ""
        elif z.isspace() or art[0] == "Z" or art == "Cc":
            aus = " "
        else:
            # NFKC: Schmuckschrift (𝓗𝓪𝓵𝓵𝓸, ｊａｎａ) ist im TikTok-Chat Alltag.
            aus = "".join(_grundform(k)
                          for k in unicodedata.normalize("NFKC", z).casefold())
        self[o] = aus
        return aus


_FALTE = _Falte()


def falten(s) -> str:
    """Text in der Form, in der verglichen wird. Beide Datenbanken vergleichen
    bytegenau (nc.schema.KOLLATION); gleich ist, was hier gleich herauskommt."""
    return " ".join(unicodedata.normalize("NFC", str(s or "")).translate(_FALTE).split())


def _falten_mit_karte(s):
    """-> (gefaltet, karte): karte[i] ist die Stelle im Original, aus der das
    i-te gefaltete Zeichen stammt — fuer die Hervorhebung."""
    aus, karte = [], []
    for i, z in enumerate(s):
        for k in _FALTE[ord(z)]:
            aus.append(k)
            karte.append(i)
    return "".join(aus), karte


def _sauber(s) -> str:
    """Einzelne Surrogate lassen sich nicht als UTF-8 schreiben — der INSERT
    der ganzen Aufnahme fiele an einem Zeichen."""
    return str(s or "").encode("utf-8", "replace").decode("utf-8")


# ── Tabelle ────────────────────────────────────────────────────────────────

def ensure_schema(conn, backend="sqlite"):
    """Tabelle anlegen (idempotent, beide Dialekte).

    Der Primaerschluessel beginnt mit der Aufnahme: unter InnoDB liegen ihre
    Abschnitte damit auch auf der Platte beieinander, und es braucht keinen
    zweiten Index. `such` ist die gefaltete Fassung von `zeilen` — doppelt
    gespeichert, aber eine Aufnahmestunde sind rund 0,3 MB Text neben gut
    einem Gigabyte Video."""
    from nc import schema as _schema
    p = _schema.parameter(backend)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS " + TABELLE + " ("
        " recording_id INTEGER NOT NULL,"
        " art VARCHAR(8) NOT NULL,"
        " nr INTEGER NOT NULL,"
        " t_von INTEGER NOT NULL,"
        " t_bis INTEGER NOT NULL,"
        " zeilen " + p["txt_big"] + " NOT NULL,"
        " such " + p["txt_big"] + " NOT NULL,"
        " PRIMARY KEY (recording_id, art, nr))" + p["tbl_opts"])


# ── Schreiben ──────────────────────────────────────────────────────────────

def bloecke(eintraege, art):
    """[(t, wer, text)] -> [(nr, t_von, t_bis, zeilen_json, such)]."""
    aus, block, zeichen = [], [], 0

    def _ab():
        if block:
            such = [falten("%s: %s" % (w, x) if w else x) for _t, w, x in block]
            # Gesprochenes ist EIN Fluss — ein Satz laeuft ueber die Grenze
            # zweier Tonstuecke. Chatzeilen gehoeren verschiedenen Leuten.
            aus.append((len(aus), int(block[0][0]), int(block[-1][0]),
                        json.dumps(block, ensure_ascii=False, separators=(",", ":")),
                        (" " if art == GESAGT else "\n").join(such)))

    for t, wer, text in sorted(eintraege, key=lambda e: float(e[0])):
        text = " ".join(_sauber(text).split())
        if not text:
            continue
        t = max(0.0, round(float(t), 1))
        if block and (t - block[0][0] >= BLOCK_S or zeichen >= BLOCK_ZEICHEN):
            _ab()
            block, zeichen = [], 0
        block.append([t, " ".join(_sauber(wer).split()), text])
        zeichen += len(text)
    _ab()
    return aus


def ablegen(conn, recording_id, *, chat=None, ton=None) -> int:
    """Text einer Aufnahme speichern; ersetzt, was von dieser Art schon da war.
    None = diese Art nicht anfassen. -> Zahl der Abschnitte."""
    n = 0
    for art, eintraege in ((CHAT, chat), (GESAGT, ton)):
        if eintraege is None:
            continue
        reihe = [(int(recording_id), art) + b for b in bloecke(eintraege, art)]
        conn.execute("DELETE FROM " + TABELLE + " WHERE recording_id=? AND art=?",
                     (int(recording_id), art))
        if reihe:
            conn.executemany(
                "INSERT INTO " + TABELLE + " (recording_id, art, nr, t_von, t_bis, "
                "zeilen, such) VALUES (?,?,?,?,?,?,?)", reihe)
        n += len(reihe)
    return n


def entfernen(conn, recording_id) -> None:
    """Geloescht ist geloescht: mit der Aufnahme geht auch, was darin gesagt
    und geschrieben wurde. Der Aufrufer committet. Die beiden intel-Tabellen
    ueberlebten ihre Aufnahme bis v5.31 — das ganze Transkript blieb liegen."""
    for tabelle in (TABELLE, "intel_transcript_seg", "intel_transcript_meta"):
        conn.execute("DELETE FROM " + tabelle + " WHERE recording_id=?", (int(recording_id),))


def nachtragen(conn, vor=None, grenze=200) -> tuple:
    """Fertige Transkripte des Archiv-Indexers, die vor v5.31 entstanden sind,
    in die Suche holen, juengste zuerst. -> (Zahl der Aufnahmen, weiter);
    `weiter` als `vor` uebergeben setzt fort, None heisst fertig.

    Haeppchenweise, weil jedes seine eigene Transaktion ist. Und ueber die
    Nummer statt „was noch fehlt": ein Transkript aus lauter Leerzeichen
    ergibt keinen Abschnitt, fehlte also in jeder Runde wieder."""
    wo, args = "", [int(grenze)]
    if vor is not None:
        wo, args = "AND m.recording_id < ? ", [int(vor)] + args
    ids = [r["recording_id"] for r in conn.execute(
        "SELECT m.recording_id FROM intel_transcript_meta m "
        "WHERE m.status='done' AND m.seg_count > 0 AND NOT EXISTS "
        "(SELECT 1 FROM " + TABELLE + " t WHERE t.recording_id=m.recording_id "
        " AND t.art='ton') " + wo + "ORDER BY m.recording_id DESC LIMIT ?", args).fetchall()]
    for rid in ids:
        segmente = conn.execute(
            "SELECT t_start, text FROM intel_transcript_seg WHERE recording_id=? "
            "ORDER BY seg_index", (rid,)).fetchall()
        ablegen(conn, rid, ton=[(s["t_start"], "", s["text"]) for s in segmente])
    return len(ids), (ids[-1] if len(ids) >= grenze else None)


# ── Frage ──────────────────────────────────────────────────────────────────

# `namen` sind die @Namen; ob einer davon ein Streamer ist, weiss erst die
# Datenbank. `fehler` ist leer oder sagt dem Nutzer, was nicht stimmt.
Frage = namedtuple("Frage", "text begriffe namen art fehler")


def _taugt(begriff):
    # Ein einzelner Buchstabe trifft alles; ein einzelnes Emoji ist eine Frage.
    return len(begriff) >= 2 or not begriff.isalnum()


def zerlegen(text, art="") -> Frage:
    """Die Eingabe lesen: „…" haelt Woerter zusammen, @name steht extra."""
    text = " ".join(str(text or "")[:MAX_FRAGE].split())
    begriffe, namen = [], []
    for satz, wort in re.findall(r'"([^"]*)"|(\S+)', re.sub("[„“”«»]", '"', text)):
        if wort.startswith("@") and len(wort) > 1:
            namen.append(wort[1:].strip('",;').lower())
            continue
        b = falten(satz or wort.strip('"'))
        if b and b not in begriffe:
            begriffe.append(b)
    begriffe, namen = begriffe[:MAX_BEGRIFFE], [n for n in namen if n][:MAX_BEGRIFFE]
    fehler = ""
    if art not in ("",) + ARTEN:
        fehler = _t("Unbekannte Art — erlaubt: ton, chat")
    elif not begriffe and not namen:
        fehler = _t("Suchwort fehlt")
    elif not any(_taugt(b) for b in begriffe + namen):
        fehler = _t("Suchwort zu kurz — mindestens zwei Zeichen")
    return Frage(text, begriffe, namen, art, fehler)


def muster(begriff) -> str:
    """LIKE-Muster fuer „enthaelt". `!` ist das Fluchtzeichen, weil der
    Rueckstrich in MariaDB zusaetzlich im Literal zaehlt."""
    return "%" + begriff.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"


def _marken(n):
    return ",".join(["?"] * n)


# ── Suchen ─────────────────────────────────────────────────────────────────

def _ist_streamer(conn, name) -> bool:
    return conn.execute("SELECT 1 AS n FROM recordings WHERE LOWER(username)=? LIMIT 1",
                        (name,)).fetchone() is not None


def _kandidaten(conn, nutzer, vor, grenze, nur=None):
    """Die naechsten Aufnahmen unterhalb von `vor`, neueste zuerst."""
    wo, args = ["deleted_at IS NULL"], []
    if nur is not None:
        wo.append("id=?")
        args.append(int(nur))
    if vor is not None:
        wo.append("id < ?")
        args.append(int(vor))
    if nutzer:
        wo.append("LOWER(username) IN (" + _marken(len(nutzer)) + ")")
        args += list(nutzer)
    return conn.execute(
        "SELECT id, username, filepath, created_at, started_at, duration_secs "
        "FROM recordings WHERE " + " AND ".join(wo) + " ORDER BY id DESC LIMIT ?",
        args + [int(grenze)]).fetchall()


def _abschnitte(conn, ids, begriffe, art):
    """{recording_id: [(t_von, art, nr)]} — nur die Schluessel. Den Text holt
    `_stelle` erst fuer das, was gezeigt wird: ein haeufiges Wort trifft in 25
    Aufnahmen tausende Abschnitte, gezeigt werden fuenf je Aufnahme."""
    wo = ["recording_id IN (" + _marken(len(ids)) + ")"]
    args = list(ids)
    if art:
        wo.append("art=?")
        args.append(art)
    for b in begriffe:
        wo.append("such LIKE ? ESCAPE '!'")
        args.append(muster(b))
    aus = {}
    for r in conn.execute(
            "SELECT recording_id, art, nr, t_von FROM " + TABELLE + " WHERE "
            + " AND ".join(wo) + " ORDER BY recording_id, t_von, art, nr", args).fetchall():
        aus.setdefault(r["recording_id"], []).append((r["t_von"], r["art"], r["nr"]))
    return aus


def _beigaben(conn, teil, begriffe):
    """Notizen, Marken und Kapitel der Aufnahmen in `teil` — kleine Tabellen,
    deshalb in Python verglichen (LOWER() kann in SQLite keine Umlaute)."""
    ids = [r["id"] for r in teil]
    aus = {}

    def _pruefen(rid, art, t, text):
        g = falten(text)
        if g and all(b in g for b in begriffe):
            aus.setdefault(rid, []).append(
                {"art": art, "t": None if t is None else int(t), "wer": "",
                 "teile": hervorheben(str(text), begriffe),
                 "marke": "" if t is None else zeilenmarke(art, t, "", text)})

    marken = _marken(len(ids))
    for r in conn.execute("SELECT recording_id, note FROM recording_notes "
                          "WHERE recording_id IN (" + marken + ") ORDER BY recording_id",
                          ids).fetchall():
        _pruefen(r["recording_id"], NOTIZ, None, r["note"])
    for r in conn.execute("SELECT recording_id, timestamp_secs, label "
                          "FROM recording_annotations WHERE recording_id IN (" + marken + ") "
                          "ORDER BY recording_id, timestamp_secs, id", ids).fetchall():
        _pruefen(r["recording_id"], MARKE, r["timestamp_secs"], r["label"])
    zu = {r["filepath"]: r["id"] for r in teil if r["filepath"]}
    if zu:
        for r in conn.execute("SELECT recfile, offset_secs, title, reason FROM stream_chapters "
                              "WHERE recfile IN (" + _marken(len(zu)) + ") ORDER BY id",
                              list(zu)).fetchall():
            _pruefen(zu[r["recfile"]], KAPITEL, r["offset_secs"] or 0,
                     r["title"] or r["reason"] or "")
    return aus


def hervorheben(text, begriffe):
    """-> [[stueck, getroffen], …]. Zusammengesetzt ergibt es die Zeile,
    gekuerzt auf ZEILE_MAX rund um den ersten Treffer."""
    g, karte = _falten_mit_karte(text)
    an = [False] * len(text)
    for b in begriffe:
        i = g.find(b)
        while i >= 0:
            for k in range(karte[i], karte[i + len(b) - 1] + 1):
                an[k] = True
            i = g.find(b, i + len(b))
    von, bis = 0, len(text)
    if bis > ZEILE_MAX:
        erster = an.index(True) if True in an else 0
        von = max(0, min(erster - ZEILE_MAX // 3, bis - ZEILE_MAX))
        bis = von + ZEILE_MAX
    aus = []
    for k in range(von, bis):
        if aus and aus[-1][1] == an[k]:
            aus[-1][0] += text[k]
        else:
            aus.append([text[k], an[k]])
    if von:
        aus.insert(0, ["…", False])
    if bis < len(text):
        aus.append(["…", False])
    return aus


def _beste_zeile(zeilen, art, begriffe):
    """Die Zeile, auf die der Treffer zeigt: die erste mit den meisten
    Suchworten. Laeuft eine Wortfolge ueber zwei Tonstuecke, die, in der sie
    beginnt."""
    gefaltet = [falten("%s: %s" % (w, x) if w else x) for _t, w, x in zeilen]
    zahl = [sum(b in g for b in begriffe) for g in gefaltet]
    if max(zahl) == 0 and art == GESAGT:
        anfang, pos = [], 0
        for g in gefaltet:
            anfang.append(pos)
            pos += len(g) + 1
        stelle = " ".join(gefaltet).find(begriffe[0])
        return max(0, bisect.bisect_right(anfang, max(0, stelle)) - 1)
    return zahl.index(max(zahl))


def zeilenmarke(art, t, wer, text) -> str:
    """Erkennt eine Zeile wieder: in einer Sekunde stehen im Chat oft fuenf."""
    roh = "\0".join((art, str(int(t)), str(wer or ""), str(text or "")))
    return "%08x" % zlib.crc32(roh.encode("utf-8", "replace"))


def _stelle(conn, rid, art, nr, begriffe):
    r = conn.execute("SELECT zeilen FROM " + TABELLE + " WHERE recording_id=? AND art=? "
                     "AND nr=?", (rid, art, nr)).fetchone()
    zeilen = json.loads(r["zeilen"])
    t, wer, text = zeilen[_beste_zeile(zeilen, art, begriffe)]
    return {"art": art, "t": int(t), "wer": wer, "teile": hervorheben(text, begriffe),
            "marke": zeilenmarke(art, t, wer, text)}


def _aufnahme(conn, r, stellen, beigaben, begriffe, je):
    """Ein Treffer: die Aufnahme mit ihren ersten Stellen, nach Zeit. Notizen,
    Marken und Kapitel hat jemand mit Absicht gesetzt, sie zaehlen zuerst."""
    gezeigt = beigaben[:je]
    gezeigt += [_stelle(conn, r["id"], art, nr, begriffe)
                for _t, art, nr in stellen[:je - len(gezeigt)]]
    gezeigt.sort(key=lambda s: -1 if s["t"] is None else s["t"])
    return {"id": r["id"], "username": r["username"],
            "beginn": r["started_at"] or r["created_at"],
            "dauer": r["duration_secs"], "gesamt": len(stellen) + len(beigaben),
            "stellen": gezeigt}


def _erledigt(conn, nutzer, vor, nur) -> bool:
    return not _kandidaten(conn, nutzer, vor, 1, nur)


def _namen_zuordnen(conn, frage):
    """-> (begriffe, nutzer). `@name` ist der Streamer, wenn es Aufnahmen von
    ihm gibt — neben einem Suchwort. Allein gefragt ist der Name selbst das
    Gesuchte: „@nora" heisst „wo kommt sie vor?"."""
    nutzer = [n for n in frage.namen if _ist_streamer(conn, n)] if frage.begriffe else []
    begriffe = list(frage.begriffe)
    for n in frage.namen:
        if n not in nutzer and falten(n) not in begriffe:
            begriffe.append(falten(n))
    return begriffe, nutzer


def suchen(frage, *, vor=None, k=10, nur=None, zeit_s=2.0, uhr=time.monotonic,
           ohne_private=False) -> dict:
    """Aufnahmen, in denen `frage` (aus `zerlegen`) vorkommt — neueste zuerst.

    Alle Woerter muessen im selben Abschnitt stehen (rund eine Minute),
    „in Anfuehrungszeichen" woertlich hintereinander.

    -> {"begriffe", "nutzer", "treffer": [...], "weiter": id|None, "bis": iso}
    `weiter` ist gesetzt, solange aeltere Aufnahmen noch nicht durchsucht sind
    (genug Treffer oder Zeit um); als `vor` uebergeben geht es dort weiter.
    `nur` fragt eine einzige Aufnahme, dann mit allen Stellen. `ohne_private`
    laesst Aufnahmen privater Lives aus (fuer Discord, v5.42).
    Ein Datenbankfehler fliegt: „keine Treffer" waere dann eine Behauptung."""
    ende = uhr() + float(zeit_s)
    je = JE_AUFNAHME if nur is None else JE_EINZELN
    treffer, geprueft, zeit_um = [], None, False
    with db_conn() as conn:
        begriffe, nutzer = _namen_zuordnen(conn, frage)
        stand, voll = vor, False
        while not (voll or zeit_um):
            seite = _kandidaten(conn, nutzer, stand, SEITE, nur)
            if not seite:
                break
            for i in range(0, len(seite), HAPPEN):
                teil = seite[i:i + HAPPEN]
                stellen = _abschnitte(conn, [r["id"] for r in teil], begriffe, frage.art)
                beigaben = {} if frage.art else _beigaben(conn, teil, begriffe)
                for r in teil:
                    stand, geprueft = r["id"], r
                    if ohne_private and privat_datei(r["filepath"]):
                        continue
                    if r["id"] in stellen or r["id"] in beigaben:
                        treffer.append(_aufnahme(conn, r, stellen.get(r["id"], []),
                                                 beigaben.get(r["id"], []), begriffe, je))
                        voll = len(treffer) >= k
                        if voll:
                            break
                zeit_um = uhr() >= ende
                if voll or zeit_um:
                    break
        offen = (voll or zeit_um) and not _erledigt(conn, nutzer, stand, nur)
    return {"begriffe": begriffe, "nutzer": nutzer, "treffer": treffer,
            "weiter": stand if offen else None,
            "bis": (geprueft["started_at"] or geprueft["created_at"]) if offen else None}


# ── Nachlesen ──────────────────────────────────────────────────────────────

def nachlesen(conn, recording_id, um, spanne=90, grenze=400) -> list:
    """Was rund um Sekunde `um` gesagt und geschrieben wurde, nach Zeit."""
    um, spanne = int(um), int(spanne)
    zeilen = []
    for r in conn.execute(
            "SELECT art, zeilen FROM " + TABELLE + " WHERE recording_id=? AND t_bis >= ? "
            "AND t_von <= ? ORDER BY t_von, art, nr",
            (int(recording_id), um - spanne, um + spanne)).fetchall():
        zeilen += [{"art": r["art"], "t": t, "wer": wer, "text": text}
                   for t, wer, text in json.loads(r["zeilen"]) if abs(t - um) <= spanne]
    zeilen.sort(key=lambda z: z["t"])
    if len(zeilen) > grenze:           # die naechsten am Treffer, nicht die ersten
        zeilen = sorted(sorted(zeilen, key=lambda z: abs(z["t"] - um))[:grenze],
                        key=lambda z: z["t"])
    return zeilen


def zitat(conn, recording_id, um, marke="", hoechstens=3) -> list:
    """Was in Sekunde `um` steht, fuer die Unterschrift eines Clips. Mit der
    `marke` einer Fundstelle genau diese Zeile; ohne (oder wenn der Text
    seither neu entstand) die ersten dieser Sekunde."""
    um = int(um)
    zeilen = [{"art": MARKE, "t": r["timestamp_secs"], "wer": "", "text": r["label"]}
              for r in conn.execute(
                  "SELECT timestamp_secs, label FROM recording_annotations WHERE recording_id=? "
                  "AND timestamp_secs >= ? AND timestamp_secs < ? ORDER BY id",
                  (int(recording_id), um, um + 1)).fetchall()]
    zeilen += [z for z in nachlesen(conn, recording_id, um, spanne=1) if int(z["t"]) == um]
    genau = [z for z in zeilen
             if marke and zeilenmarke(z["art"], z["t"], z["wer"], z["text"]) == marke]
    return genau[:1] or zeilen[:hoechstens]


def lage(conn) -> dict:
    """Wie viele Aufnahmen ueberhaupt Text haben — die Antwort auf „warum
    findet er nichts?"."""
    r = conn.execute(
        "SELECT COUNT(*) AS n, COALESCE(SUM(CASE WHEN EXISTS (SELECT 1 FROM " + TABELLE
        + " t WHERE t.recording_id=r.id) THEN 1 ELSE 0 END), 0) AS mit "
        "FROM recordings r WHERE r.deleted_at IS NULL").fetchone()
    return {"aufnahmen": int(r["n"] or 0), "mit_text": int(r["mit"] or 0)}


# ── Telegram und Discord ───────────────────────────────────────────────────

ZEICHEN = {GESAGT: "🎙", CHAT: "💬", NOTIZ: "📝", MARKE: "📌", KAPITEL: "🎬"}


def uhrzeit(sek) -> str:
    """Sekunde der Datei als 0:00 oder 0:00:00."""
    sek = int(sek or 0)
    h, m, s = sek // 3600, sek // 60 % 60, sek % 60
    return "%d:%02d:%02d" % (h, m, s) if h else "%d:%02d" % (m, s)


def datum(iso) -> str:
    """Wanduhr-Zeit des Servers zu einem ISO-Stempel der Datenbank (UTC)."""
    s = _sitzung.sekunden(iso)
    return "?" if s is None else datetime.fromtimestamp(s).strftime("%d.%m.%Y %H:%M")


def telegram_html(erg, frage, uebersetzen=str, grenze=3600) -> str:
    """Die Antwort auf /suche, siehe telegram_antwort()."""
    return telegram_antwort(erg, frage, uebersetzen, grenze)[0]


def telegram_antwort(erg, frage, uebersetzen=str, grenze=3600) -> tuple:
    """-> (HTML, gezeigte Treffer). Maskiert wird je Stueck VOR dem
    Zusammensetzen, gekuerzt nur um ganze Aufnahmen — ein halber Tag kostete
    die ganze Nachricht (nc/tghtml.py)."""
    def e(x):
        return html.escape(str(x), quote=False)

    t = uebersetzen
    teile = ["🔎 <b>%s</b>" % e(frage.text[:80])]
    laenge = len(teile[0])
    gezeigt = 0
    for a in erg["treffer"]:
        block = ["<b>@%s</b> · %s · #%d · %d×" % (e(a["username"]), e(datum(a["beginn"])),
                                                 a["id"], a["gesamt"])]
        for s in a["stellen"]:
            zeile = "".join("<b>%s</b>" % e(x) if an else e(x) for x, an in s["teile"])
            block.append("%s %s%s%s" % (
                ZEICHEN[s["art"]], "" if s["t"] is None else "<code>%s</code> " % uhrzeit(s["t"]),
                "%s: " % e(s["wer"]) if s["wer"] else "", zeile))
        text = "\n".join(block)
        if laenge + len(text) > grenze:
            break
        teile.append(text)
        laenge += len(text) + 2
        gezeigt += 1
    if not gezeigt:
        teile.append(e(t("Keine Treffer.")))
    if erg["weiter"] is not None:
        teile.append("<i>%s %s</i>" % (e(t("Durchsucht bis")), e(datum(erg["bis"]))))
    elif gezeigt < len(erg["treffer"]):
        teile.append("<i>+%d</i>" % (len(erg["treffer"]) - gezeigt))
    return "\n\n".join(teile), erg["treffer"][:gezeigt]
