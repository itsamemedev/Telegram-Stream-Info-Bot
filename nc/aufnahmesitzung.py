"""nc.aufnahmesitzung — was zusammengehoert, gehoert zusammen (v4.2-W44).

Ein dreistuendiger TikTok-Stream liegt bei uns als sechs bis zehn Dateien auf
der Platte. Das ist kein Fehler, sondern Absicht: die signierte Stream-URL
laeuft nach rund 30 Minuten ab, und B58 beendet ffmpeg lieber ein paar Sekunden
vorher sauber, als auf den 404 zu warten. Dazu kommt je eine Datei nach jedem
403, Stall oder Abriss.

Was fehlte, war die Klammer. Die Tabelle kannte nur

    recordings(id, username, filepath, created_at, …)

und nichts darin sagte, dass sieben dieser Zeilen EIN Stream von 20:00 bis
23:30 sind. Der Betreiber konnte den Stream deshalb nicht von Anfang bis Ende
sehen — nicht weil das Material fehlte, sondern weil es unsortiert herumlag.

Dieses Modul rechnet, und zwar nur: keine Datenbank, kein Prozess, keine Uhr
aus dem Modul. Zeiten kommen als Parameter herein. Damit laesst sich die
Sitzungslogik pruefen, ohne einen Stream aufzunehmen.
"""
from __future__ import annotations

import datetime as _dt
import itertools as _itertools
import json as _json
import os
import re

from nc import ffbuild as _ffbuild
from nc import tonspur as _tonspur
from nc.raumsperre import DATEI_ZUSATZ as _DATEI_ZUSATZ

# Ab dieser Pause zwischen Segment-Ende und naechstem Segment-Start gilt der
# Stream als beendet und es beginnt eine neue Sitzung. Grosszuegig gewaehlt:
# ein 403 mit Backoff kann Minuten kosten, und dann ist es immer noch derselbe
# Stream. Erst wenn jemand wirklich offline geht, soll die Klammer brechen.
SITZUNG_MAX_LUECKE_S = 900


def _dateisicher(text: str, vorgabe: str = "unbenannt") -> str:
    """Ein Stueck fremder Text, das gefahrlos in einen Dateinamen darf.

    Der Punkt bleibt erlaubt — TikTok-Namen wie "helge.72" sollen lesbar
    bleiben —, aber eine FOLGE von Punkten wird eingedampft. Grund: eine
    Kennung, die aus dem URL-Pfad der Join-Route kommt, kann ".." tragen.
    Ausbrechen kann ein solcher Name nach dem Ersetzen der Schraegstriche
    zwar nicht mehr, aber "sitzung_.._.._x.mp4" wird von jedem spaeteren
    normpath-Schritt wieder als Aufstieg gelesen — das gar nicht erst
    entstehen zu lassen ist billiger als jede spaetere Pruefung.
    """
    t = re.sub(r"[^A-Za-z0-9_.@-]", "_", text or "")
    t = re.sub(r"\.{2,}", "_", t).strip("._")
    return t or vorgabe


def _stempel(iso: str) -> str:
    """ISO-Zeit → kompakter Stempel fuer die Sitzungs-ID (20260911T2000)."""
    roh = re.sub(r"[^0-9T]", "", (iso or "").replace(" ", "T"))
    return (roh[:13] or "unbekannt")


def sitzung_id(username: str, start_iso: str) -> str:
    """Lesbare, stabile ID: @user_20260911T2000.

    Bewusst sprechend statt UUID — sie steht im Dashboard und in Dateinamen,
    und dort ist "@helge_72_20260911T2000" beim Suchen mehr wert als ein Hash.
    """
    u = _dateisicher((username or "").lstrip("@"), "unbekannt")
    return f"@{u}_{_stempel(start_iso)}"


def gehoert_dazu(vorheriges_ende, neuer_start, *, max_luecke_s=None) -> bool:
    """Setzt das neue Segment die laufende Sitzung fort?

    Beide Zeiten als Sekunden (float). None beim vorherigen Ende heisst: es
    gibt keine laufende Sitzung.
    """
    if vorheriges_ende is None or neuer_start is None:
        return False
    grenze = SITZUNG_MAX_LUECKE_S if max_luecke_s is None else max_luecke_s
    luecke = neuer_start - vorheriges_ende
    # Negative Luecke = Ueberlappung. Das ist keine neue Sitzung, sondern ein
    # nahtloser Schnitt (oder eine Uhr, die gesprungen ist) — dazugehoerig.
    return luecke <= grenze


def luecken(segmente):
    """Wo sind die Loecher, und wie gross?

    segmente: Liste von (start_s, ende_s), beliebige Reihenfolge.
    Rueckgabe: (liste_der_luecken_s, summe_s, brutto_s, netto_s)

    brutto = erste Startzeit bis letztes Ende (die Wanduhr des Streams)
    netto  = tatsaechlich aufgenommene Sekunden

    Ueberlappungen zaehlen NICHT als negative Luecke — sonst rechnet sich eine
    saubere Naht die echten Loecher schoen. Bis v5.38 zaehlten sie aber in netto
    doppelt, mit demselben Ergebnis: 5 s Ueberlappung und 5 s Loch ergaben 100 %.
    Seit v5.39 ueberlappt jeder geplante Schnitt.
    """
    paare = sorted((s, e) for s, e in segmente if s is not None and e is not None)
    if not paare:
        return [], 0.0, 0.0, 0.0
    lst, netto, bis = [], 0.0, paare[0][0]
    for s, e in paare:
        if s > bis:
            lst.append(s - bis)
        netto += max(0.0, e - max(s, bis))
        bis = max(bis, e)
    return lst, float(sum(lst)), float(bis - paare[0][0]), float(netto)


def concat_liste(pfade, enden=()) -> str:
    """Inhalt der concat-Demuxer-Liste fuer ffmpeg — mit ABSOLUTEN Pfaden.

    Der Demuxer erwartet Zeilen der Form  file 'pfad'  — und ein einfaches
    Anfuehrungszeichen IM Pfad beendet es sonst vorzeitig. ffmpeg will dafuer
    die Form '\\'' (schliessen, escaptes Zeichen, wieder oeffnen). Ohne das
    ist ein Dateiname mit Apostroph nicht nur kaputt, sondern hebelt die
    Argumentgrenze aus.

    v4.2-W97 — warum hier `abspath` steht und nicht beim Aufrufer:
    ein RELATIVER Eintrag in dieser Liste wird von ffmpeg nicht gegen das
    Arbeitsverzeichnis aufgeloest, sondern gegen das VERZEICHNIS DER
    LISTENDATEI. Die Listendatei liegt neben dem Ziel, also im
    Aufnahmeverzeichnis; in der Datenbank steht `recordings/xyz.mp4`, weil
    RECORDINGS_DIR ein relativer Name ist. Zusammen ergab das

        Impossible to open 'recordings/recordings/tiktok_live_….mp4'

    und damit scheiterte JEDES Zusammenfuegen einer Sitzung — gemessen am
    19.09., drei Sitzungen, drei Fehlschlaege, alle mit derselben Zeile.

    Der Fehler war nicht neu, nur ungeprueft: `concat_cmd` begruendet sein
    `-safe 0` seit W44 damit, dass "die Liste absolute Pfade traegt". Der
    Vertrag reichte dazu ausschliesslich Pfade ab `/rec/...` herein und war
    deshalb gruen, waehrend die Produktion relative schickte. Ein Kommentar,
    der die Absicht beschreibt, ist kein Beweis, dass der Code sie erfuellt.

    `abspath` und nicht `realpath`: Symlinks im Aufnahmeverzeichnis sind
    zulaessig (ausgelagerte Platte), und sie aufzuloesen wuerde den Pfad-
    Riegel aus `zieldatei` hinter dem Ruecken umschreiben.

    v5.39: `enden` nennt je Datei die Sekunde, ab der die folgende dasselbe zeigt
    (nc/naht.py). `outpoint` schneidet dort in Dekodierreihenfolge — also genau vor
    dem Schluesselbild, mit dem die folgende Datei beginnt.
    """
    zeilen = []
    for p, bis in _itertools.zip_longest(pfade, enden):
        sicher = os.path.abspath(str(p)).replace("'", "'\\''")
        zeilen.append(f"file '{sicher}'")
        if bis is not None:
            zeilen.append("outpoint %.6f" % bis)
    return "\n".join(zeilen) + ("\n" if zeilen else "")


def concat_cmd(listendatei: str, ziel: str, *, threads=None, nice=None):
    """ffmpeg-Befehl, der die Segmente OHNE Neukodierung aneinanderhaengt.

    -c copy ist der ganze Punkt: alle Segmente stammen aus derselben Quelle
    mit demselben Recorder-Kommando, haben also identische Codec-Parameter.
    Damit kostet das Zusammenfuegen praktisch keine CPU — wichtig auf einer
    Box, die schon beim Restream-Transcode nicht hinterherkommt.

    -safe 0, weil die Liste absolute Pfade traegt.

    Der Thread-Deckel wird HIER gesetzt und nicht beim Aufrufer: die Regel
    "jeder rechnende ffmpeg-Pfad laeuft durch ff_cmd" wird in
    test_restream.test_ffmpeg_thread_budget an der Funktion geprueft, die das
    Kommando baut. Ein Deckel eine Ebene hoeher waere korrekt und trotzdem
    unsichtbar — und die naechste Aufrufstelle haette dann gar keinen.
    """
    return _ffbuild.ff_cmd(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-f", "concat", "-safe", "0", "-i", listendatei,
         "-c", "copy", "-movflags", "+faststart", ziel],
        threads=threads, nice=nice)


# ── v4.2-W125: gleiches Tonformat vor dem Zusammenfuegen ─────────────────
#
# concat_cmd begruendet sein `-c copy` damit, dass "alle Segmente aus
# derselben Quelle mit demselben Recorder-Kommando" stammen und damit
# identische Codec-Parameter haben. Fuer das BILD stimmt das meist; fuer den
# TON stimmt es seit W106 systematisch nicht mehr: ein Segment, dessen Quelle
# keinen Ton lieferte, bekommt Stille als AAC 44,1 kHz stereo nachgeruestet
# (nc/tonspur), die anderen tragen den Ton, den TikTok gerade sendet — und
# nach einem Reconnect kann auch der wechseln.
#
# Der concat-Demuxer nimmt das Tonformat des ERSTEN Segments fuer die ganze
# Datei. Gemessen mit ffmpeg 6.1: 48 kHz mono + 44,1 kHz stereo ergibt eine
# Datei, die durchgehend "48 kHz mono" behauptet; die zweite Haelfte spielt
# um 48/44,1 zu schnell (880 Hz kommen als 958 Hz heraus), der Ton ist 0,6 s
# je 8 s kuerzer als das Bild, und ffmpeg meldet DABEI KEINEN EINZIGEN FEHLER.
# Neu kodieren im selben Lauf hilft nicht — der Demuxer liefert die falschen
# Parameter schon an den Decoder. Also vorher angleichen, je Segment, und nur
# den Ton: das Bild bleibt `-c:v copy`.

# Ein Segment ohne Tonspur. Ein eigener Wert statt None: "kein Ton" ist eine
# Antwort, kein Misserfolg — und so steht er auch lesbar in der Logzeile.
OHNE_TON = ("ohne Ton", "", 0, 0)


def tonformat(ffprobe_json):
    """(codec, profil, sample_rate, channels) der ersten Tonspur, OHNE_TON ohne Ton.

    Das Profil gehoert in den Schluessel (Codex-Befund, PR #164): der
    concat-Demuxer uebernimmt die Codec-Konfiguration (extradata) des ersten
    Segments. HE-AAC traegt dort die halbe Kernrate plus SBR — folgt ein
    LC-Segment mit gleicher Rate und Kanalzahl, wird es mit der falschen
    Konfiguration dekodiert. Gemessen ist nur LC + Main (sauber, ffmpeg 6.1;
    HE-AAC laesst sich ohne libfdk nicht erzeugen) — ein Fehlalarm kostet
    einen unnoetigen Ton-Neukodierlauf, ein uebersehener eine kaputte Sitzung.

    Wirft ValueError bei unlesbarem JSON und wenn die Antwort weder Bild noch
    Ton nennt — eine solche Datei ist kaputt oder leer, und zu raten waere hier
    genau der stille Pfad, den diese Funktion verhindern soll.
    """
    daten = _json.loads(ffprobe_json) if isinstance(ffprobe_json, (str, bytes)) \
        else ffprobe_json
    streams = [s for s in (daten or {}).get("streams") or [] if isinstance(s, dict)]
    if not streams:
        raise ValueError("ffprobe nennt keine Streams — Segment leer oder kaputt")
    for st in streams:
        if st.get("codec_type") == "audio":
            return (str(st.get("codec_name") or "?"),
                    str(st.get("profile") or ""),
                    int(st.get("sample_rate") or 0),
                    int(st.get("channels") or 0))
    return OHNE_TON


def braucht_angleich(formate) -> bool:
    """Muessen die Segmente vor dem Zusammenfuegen angeglichen werden?

    `formate`: tonformat()-Ergebnisse, eines je Segment. Nein heisst: alle
    tragen Ton im selben Format, `-c copy` ist korrekt.

    Bei Ja werden ALLE angeglichen, nicht nur die Abweichler: das gemeinsame
    Ziel ist das feste Format aus nc/tonspur (AAC 44,1 kHz stereo), und
    welches der vorhandenen Formate "das richtige" waere, laesst sich nicht
    entscheiden.
    """
    return bool(formate) and (OHNE_TON in formate or len(set(formate)) != 1)


# v5.43-W31: dieselbe Falle beim BILD. Der concat-Demuxer nimmt auch die
# Zeitbasis des ersten Segments fuer alle. Eine Aufnahme, in die der Bot den Chat
# eingebrannt hat, traegt 1/15360, eine frische 1/90000. Stand die eingebrannte
# vorn, lief das Bild der uebrigen Stuecke sechsmal zu langsam: 352 s statt 60 s,
# rc 0, keine Zeile. Kopieren mit fester Zeitbasis behebt das ohne Neukodieren.
BILDTAKT = 90000


def zeitbasis(ffprobe_json) -> str:
    """Die Zeitbasis der Videospur ("1/90000"), "" ohne Bild."""
    daten = _json.loads(ffprobe_json) if isinstance(ffprobe_json, (str, bytes)) \
        else ffprobe_json
    for st in (daten or {}).get("streams") or []:
        if isinstance(st, dict) and st.get("codec_type") == "video":
            return str(st.get("time_base") or "")
    return ""


def takt_cmd(eingabe: str, ausgabe: str, *, threads=None, nice=None):
    """Ein Segment unveraendert auf die gemeinsame Zeitbasis kopieren."""
    return _ffbuild.ff_cmd(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", eingabe,
         "-map", "0:v:0?", "-map", "0:a:0?", "-c", "copy",
         "-video_track_timescale", str(BILDTAKT), ausgabe], threads=threads, nice=nice)


def probe_cmd(pfad):
    return ["ffprobe", "-v", "error",
            "-show_entries",
            "stream=codec_type,codec_name,profile,sample_rate,channels,time_base",
            "-of", "json", pfad]


def angleich_cmd(eingabe: str, ausgabe: str, hat_ton: bool, *, threads=None, nice=None):
    """Ton eines Segments ins gemeinsame Format bringen, Bild unangetastet.

    Ohne Ton (die Nachruestung aus W106 scheiterte damals) kommt dieselbe
    Stille-Quelle wie in nc/tonspur dazu; `-shortest`, weil sie endlos ist.
    """
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", eingabe]
    if hat_ton:
        cmd += ["-map", "0:v:0?", "-map", "0:a:0"]
    else:
        cmd += [*_tonspur.stille_eingabe(), "-map", "0:v:0", "-map", "1:a:0", "-shortest"]
    cmd += ["-c:v", "copy", *_tonspur.AAC_ARGS, "-video_track_timescale", str(BILDTAKT),
            "-movflags", "+faststart", ausgabe]
    return _ffbuild.ff_cmd(cmd, threads=threads, nice=nice)


def zieldatei(verzeichnis: str, sid: str, privat: bool = False) -> str:
    """Name der zusammengefuegten Datei, garantiert unterhalb `verzeichnis`.

    v5.43: `privat` haengt den Vermerk aus nc/raumsperre an. Der Riegel davor
    liest den Dateinamen, und ohne ihn galt eine zusammengefuegte Sitzung aus
    privaten Aufnahmen als oeffentlich.

    Praefix 'sitzung_', damit sie sich von den Segmenten unterscheidet und
    beim naechsten Lauf nicht selbst wieder eingesammelt wird.

    Der Pfad-Riegel kommt aus nc.sicherpfad und wird hier NICHT nachgebaut:
    die Sitzungs-ID traegt einen Nutzernamen aus fremder Quelle, und fuer
    genau diesen Fall gibt es im Projekt eine zustaendige Stelle. Ein zweiter
    Riegel danebenzustellen war schon einmal der Grund, warum CodeQL 241
    Befunde meldete, die keiner mehr pruefen konnte.
    """
    from nc.sicherpfad import sicher_join
    flach = _dateisicher(sid, "unbenannt") + (_DATEI_ZUSATZ if privat else "")
    return sicher_join(verzeichnis, f"sitzung_{flach}.mp4",
                       "sitzung_unbenannt.mp4")


# Genau die Form, die zieldatei() baut: Praefix, nur Zeichen aus _dateisicher.
_ZIEL = re.compile(r"^sitzung_[A-Za-z0-9_.@-]+\.mp4$")


# Das @ der Kennung fehlt im Dateinamen: nc.sicherpfad nimmt es heraus.
_ANGABEN = re.compile(r"^sitzung_@?(?P<name>.+)_(?P<zeit>[0-9]{8}T[0-9]{4})(?:"
                      + _DATEI_ZUSATZ + r")?\.mp4$")


def aus_zieldatei(name: str) -> dict:
    """Was der Name einer Sitzungsdatei verraet: {"sid", "name", "beginn"}.

    Fuer Dateien, deren Segmente laengst geloescht sind — die Datenbank kennt sie
    dann nicht mehr. `beginn` ist UTC (sitzung_id nimmt den gespeicherten
    Stempel), None wenn der Name keinen traegt."""
    m = _ANGABEN.match(name or "")
    if not m:
        return {"sid": None, "name": "", "beginn": None}
    z = m["zeit"]
    return {"sid": "@%s_%s" % (m["name"], z), "name": m["name"],
            "beginn": "%s-%s-%sT%s:%s:00+00:00" % (z[:4], z[4:6], z[6:8], z[9:11], z[11:13])}


def teildatei(ziel: str) -> str:
    """ARC-4: wohin ffmpeg den Join schreibt, bis er fertig ist.

    Bis v5.11.3 schrieb concat direkt nach `ziel`. Scheiterte der Lauf
    (Platte voll, ffmpeg-Abbruch, Neustart), lag eine halbe Sitzungsdatei
    da — von ist_zieldatei() (AUF-3) dauerhaft vor dem Waisen-Aufraeumer
    geschuetzt, und jeder weitere Join endete auf 409 „existiert bereits".
    Der Punkt vorn haelt die Form AUSSERHALB von _ZIEL (das Muster erlaubt
    Punkte im Namen, ein `sitzung_x.teil.mp4` waere geschuetzt), die Endung
    .mp4 laesst ffmpeg das Format weiter selbst erkennen."""
    kopf, name = os.path.split(ziel)
    return os.path.join(kopf, "." + name + ".teil.mp4")


def join_reste(verzeichnis: str, laufende_ziele) -> list:
    """ARC-4: Reste abgebrochener Joins in `verzeichnis` (Pfade). Bot-frei.

    `_join_lauf` raeumt Listendatei, Angleich-Ordner und Teildatei im
    `finally` weg — ein Neustart mitten im Lauf erreicht das nie. Dann lagen
    `sitzung_*.mp4.angleich/` und `sitzung_*.mp4.txt` fuer immer da: der
    Waisen-Aufraeumer sieht nur Videodateien, keine Ordner. Ausgenommen ist,
    was zu einem LAUFENDEN Join gehoert."""
    schutz = set()
    for z in laufende_ziele:
        if z:
            schutz |= {os.path.basename(z) + ".angleich", os.path.basename(z) + ".txt",
                       os.path.basename(teildatei(z))}
    namen = os.listdir(verzeichnis) if os.path.isdir(verzeichnis) else []
    reste = []
    for n in namen:
        if n in schutz:
            continue
        if ((n.endswith(".mp4.angleich") or n.endswith(".mp4.txt"))
                and ist_zieldatei(n.rsplit(".", 1)[0])) \
                or (n.startswith(".") and n.endswith(".mp4.teil.mp4")
                    and ist_zieldatei(n[1:-len(".teil.mp4")])):
            reste.append(os.path.join(verzeichnis, n))
    return reste


def ist_zieldatei(name) -> bool:
    """AUF-3: Ist `name` eine von zieldatei() gebaute Sitzungsdatei?

    Die zusammengefuegte Datei bekommt bewusst KEINE Zeile in `recordings`:
    `_sitzung_bestimmen` (bot.py) haengt ein neues Segment an die Sitzung der
    JUENGSTEN Zeile desselben Nutzers — eine Join-Zeile ohne session_id risse
    eine laufende Sitzung mitten durch, eine mit session_id kaeme beim
    naechsten Zusammenfuegen als eigenes Segment noch einmal hinein. Ohne
    Zeile galt sie aber nach FRISCH_S als „kein-db-eintrag", und „Reste
    aufraeumen" loeschte den gerade gebauten Join. Die Waisen-Suche fragt
    deshalb hier, statt das Praefix nachzubauen."""
    return bool(_ZIEL.match(os.path.basename(name or "")))


def sekunden(iso):
    """ISO-Zeitstempel → Sekunden seit Epoche, oder None.

    Datumswerte liegen in beiden Backends als ISO-Strings in TEXT/VARCHAR,
    nie als natives DATETIME (siehe Skill nc-datenbank). Die Sitzungsrechnung
    braucht aber Zahlen, und zwar VERGLEICHBARE: ein Stempel ohne Zeitzone
    wuerde in Python als lokale Zeit gelesen und stuende dann je nach
    Sommerzeit ein bis zwei Stunden neben einem, der ein "+00:00" traegt.
    Wir schreiben ausschliesslich UTC, also wird ein nackter Stempel hier
    auch als UTC gelesen statt als Ortszeit.
    """
    if iso is None:
        return None
    if isinstance(iso, (int, float)):
        return float(iso)
    t = str(iso).strip()
    if not t:
        return None
    if t.endswith("Z"):
        t = t[:-1] + "+00:00"
    try:
        d = _dt.datetime.fromisoformat(t)
    except ValueError:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=_dt.timezone.utc)
    return d.timestamp()


def abdeckung(segmente):
    """Wie viel Prozent des Streams liegen wirklich auf der Platte?

    Rueckgabe 0.0-100.0. Ohne Brutto-Zeit (ein einziges Segment der Laenge 0)
    gilt die Aufnahme als vollstaendig — sonst meldete eine Sitzung mit einer
    Datei 0 % und der Betreiber suchte nach einem Loch, das es nicht gibt.
    """
    _l, _s, brutto, netto = luecken(segmente)
    if brutto <= 0:
        return 100.0
    return round(min(100.0, netto / brutto * 100.0), 1)
