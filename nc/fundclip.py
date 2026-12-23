"""nc.fundclip — v5.32-W20: eine Fundstelle als Clip an Telegram.

Die Suche (nc/volltext.py) findet eine Sekunde, der Ausschnitt
(nc/ausschnitt.py) zeigt sie im Deck. Hier geht derselbe Ausschnitt raus:

* unter /suche in Telegram, ein Knopf je Stelle — der Clip kommt in den Chat,
  in dem gefragt wurde;
* im Deck, neben dem Video — an die Gruppen, die den Streamer verfolgen
  (dieselbe Regel wie fuer ganze Aufnahmen, nc.trackingdb.empfaenger).

**Ohne Neukodieren.** Der Clip ist eine Kopie: unter einer Sekunde ffmpeg statt
Minuten x264 neben einer laufenden Sendung. Telegram nimmt von einem Bot
hoechstens 50 MB; ist der Ausschnitt groesser, wird er kuerzer geschnitten,
nicht schlechter gerechnet. Die Bitrate dafuer nennt der erste Schnitt.

**Hoechstens zwei zugleich, ohne Warteschlange.** Der Upload teilt sich die
Leitung mit der Sendung, und eine Schlange waere etwas, das nach zehn Klicks
eine Viertelstunde lang Videos in eine Gruppe stellt, die niemand mehr will.
Der dritte Klick bekommt eine Antwort statt eines Platzes.

Bot-frei: der Versand kommt per configure() herein. Der Zustand steht im
Speicher — nach einem Neustart ist ein halber Upload weg, und das ist er auch.
"""

import asyncio
import html
import itertools
import logging
import math
import os
import re
import threading
import time

from nc import ausschnitt as _ausschnitt
from nc import fehlertext as _fehlertext
from nc import recdb as _recdb
from nc import tghtml as _tghtml
from nc import trackingdb as _trackingdb
from nc import uploadschlange as _schlange
from nc import volltext as _volltext
from nc.ausschnitt import GehtNicht
from nc.dbwrap import db_conn
from nc.telegramfehler import nur_telegram
from nc.videoteil import ZIEL_TEIL_MB

log = logging.getLogger("TikTokBot")


def _t(text):
    """Markiert Benutzertext fuer tools/i18n_extract.py; uebersetzt wird beim
    Gebrauch — die Sprache steht erst je Anfrage fest."""
    return text


DECK = "deck"                  # wohin: das Deck, sonst eine Chat-ID
LAEUFT, FERTIG, FEHLER = "laeuft", "fertig", "fehler"

GLEICHZEITIG = 2
RUHE_S = 600                   # so lange bekommt ein Chat denselben Clip nicht noch einmal
BEHALTEN = 20                  # fertige Auftraege, die das Deck noch fragen kann
MIN_S = 15                     # kuerzer ist kein Clip mehr
VERSUCHE = 3                   # so oft wird kuerzer geschnitten
REST_S = 3600                  # aelter ist kein Upload mehr, sondern ein Rest
ZITATE = 3                     # Zeilen in der Bildunterschrift ohne Marke

SCHON = _t("Dieser Clip ist schon unterwegs.")
DA = _t("Dieser Clip ist gerade erst angekommen.")
VOLL = _t("Es gehen gerade schon Clips raus. Gleich noch einmal versuchen.")
KEINE_GRUPPE = _t("Keine Telegram-Gruppe verfolgt diesen Streamer, der Clip ging nirgends hin.")
ZU_GROSS = _t("Der Ausschnitt ist auch kurz geschnitten zu groß für Telegram.")
ABGELEHNT = _t("Telegram hat den Clip nicht angenommen")
ABGEBROCHEN = _t("Abgebrochen, der Bot fährt herunter")

_KONF = {"senden": None, "starten": None, "recordings_dir": None}
_SPERRE = threading.Lock()     # Deck-Thread und Bot-Loop melden beide an
_AUFTRAEGE = {}                # (Aufnahme, Beginn, wohin) -> Auftrag
_BELEGT = {}                   # (Aufnahme, Beginn, Chat) -> bis wann; inf: gerade im Versand
_NR = itertools.count(1)


def configure(senden, starten, recordings_dir):
    """`senden`: async (chat, pfad, streamer, unterschrift, thema, ergebnis),
    `starten`: eine Coroutine aus dem Flask-Thread auf den Bot-Loop legen."""
    _KONF.update(senden=senden, starten=starten, recordings_dir=recordings_dir)


# ── Auftraege ──────────────────────────────────────────────────────────────

def _schluessel(rid, um, wohin):
    return int(rid), _ausschnitt.beginn(um), wohin


def anmelden(rid, um, wohin, uhr=time.monotonic):
    """-> (Auftrag, "") oder (None, Grund). Vor dem Start, im Thread des
    Aufrufers: ein Doppelklick ist schneller als der Bot-Loop."""
    schluessel, jetzt = _schluessel(rid, um, wohin), uhr()
    with _SPERRE:
        da = _AUFTRAEGE.get(schluessel)
        if da and da["stand"] == LAEUFT:
            return None, SCHON
        bis = _BELEGT.get(schluessel, 0.0)
        if bis > jetzt:
            return None, SCHON if bis == math.inf else DA
        if sum(a["stand"] == LAEUFT for a in _AUFTRAEGE.values()) >= GLEICHZEITIG:
            return None, VOLL
        auftrag = {"nr": next(_NR), "rid": int(rid), "um": int(um), "stand": LAEUFT,
                   "zeit": jetzt, "ziele": 0, "gesendet": 0, "dauer": _ausschnitt.DAUER_S,
                   "grund": "", "mehr": ""}
        _AUFTRAEGE[schluessel] = auftrag
        alt = sorted((k for k, a in _AUFTRAEGE.items() if a["stand"] != LAEUFT),
                     key=lambda k: _AUFTRAEGE[k]["zeit"])
        for k in alt[:max(0, len(alt) - BEHALTEN)]:
            del _AUFTRAEGE[k]
    return auftrag, ""


def verwerfen(auftrag):
    """Der Start kam nicht zustande: der Platz ist wieder frei."""
    with _SPERRE:
        for k in [k for k, a in _AUFTRAEGE.items() if a is auftrag]:
            del _AUFTRAEGE[k]


def starten(auftrag, marke=""):
    """Aus dem Flask-Thread. Wirft, wenn der Bot-Loop noch nicht laeuft."""
    _KONF["starten"](ausfuehren(auftrag, marke=marke), name="fundclip-%d" % auftrag["nr"])


def lage(rid, um, wohin, uebersetzen=str) -> dict:
    """Was aus dem Auftrag wurde. `stand` "" heisst: es gab keinen."""
    with _SPERRE:
        a = dict(_AUFTRAEGE.get(_schluessel(rid, um, wohin)) or {"stand": ""})
    if not a["stand"]:
        return a
    return {"stand": a["stand"], "ziele": a["ziele"], "gesendet": a["gesendet"],
            "dauer": a["dauer"], "gekuerzt": a["dauer"] < _ausschnitt.DAUER_S,
            "grund": meldung(a, uebersetzen)}


def meldung(auftrag, uebersetzen=str) -> str:
    """Der Grund in der Sprache des Lesers; leer, wenn alles ging."""
    grund = [uebersetzen(auftrag["grund"])] if auftrag["grund"] else []
    return ": ".join(grund + ([auftrag["mehr"]] if auftrag["mehr"] else []))


# ── Schneiden und schicken ─────────────────────────────────────────────────

def gruppen(conn, username) -> list:
    """Die Telegram-Gruppen, die den Streamer verfolgen und nicht pausieren."""
    return nur_telegram(z["group_id"] for z in _trackingdb.empfaenger(conn, username)
                        if not z["paused"])[0]


def _nachsehen(auftrag, chat, marke):
    """Alles, was die Datenbank und die Platte dazu wissen."""
    rec = _recdb.get_recording_by_id(auftrag["rid"])
    quelle = _ausschnitt.quelle_von(rec, _KONF["recordings_dir"])
    with db_conn() as conn:
        ziele = [chat] if chat is not None else gruppen(conn, rec["username"])
        zeilen = _volltext.zitat(conn, auftrag["rid"], auftrag["um"], marke, ZITATE)
    if not ziele:
        raise GehtNicht(KEINE_GRUPPE)
    return quelle, rec["username"], ziele, unterschrift(rec, auftrag["um"], zeilen)


def _reste_weg(verz, jetzt=None):
    """Clips, die ein Neustart mitten im Upload liegen liess."""
    jetzt = time.time() if jetzt is None else jetzt
    for n in os.listdir(verz) if os.path.isdir(verz) else ():
        p = os.path.join(verz, n)
        if _ausschnitt.VERSAND in n and os.path.isfile(p) and jetzt - os.path.getmtime(p) > REST_S:
            os.remove(p)


async def _passend_schneiden(auftrag, quelle, ziel):
    """Schneiden, messen, notfalls kuerzer: nach dem ersten Schnitt steht die
    Bitrate fest, geraten wird sie nicht."""
    ab, dauer = _ausschnitt.beginn(auftrag["um"]), _ausschnitt.DAUER_S
    for _ in range(VERSUCHE):
        await _ausschnitt.schneiden(quelle, ab, ziel, dauer)
        auftrag["dauer"] = dauer
        mb = os.path.getsize(ziel) / 1048576
        if mb <= ZIEL_TEIL_MB:
            return
        dauer = int(dauer * ZIEL_TEIL_MB / mb * 0.92)
        if dauer < MIN_S:
            break
    raise GehtNicht(ZU_GROSS)


def _belegen(auftrag, ziele) -> list:
    """Die Chats, die diesen Clip nicht schon haben — ab jetzt gehoeren sie dem
    Auftrag. Je CHAT, nicht je Auftrag: Knopf und Deck meinen oft dieselbe
    Gruppe, und lehnt von zweien eine ab, soll der zweite Versuch nur zu ihr."""
    jetzt = time.monotonic()
    with _SPERRE:
        for k in [k for k, bis in _BELEGT.items() if bis <= jetzt]:
            del _BELEGT[k]
        frei = {_schluessel(auftrag["rid"], auftrag["um"], z): z for z in ziele}
        frei = {k: z for k, z in frei.items() if k not in _BELEGT}
        _BELEGT.update(dict.fromkeys(frei, math.inf))
    if not frei:
        raise GehtNicht(DA)
    return list(frei.values())


def _freigeben(auftrag, ziele):
    """Wer den Clip nicht bekam, darf ihn sofort noch einmal bekommen."""
    with _SPERRE:
        for k in [_schluessel(auftrag["rid"], auftrag["um"], z) for z in ziele]:
            if _BELEGT.get(k) == math.inf:
                del _BELEGT[k]


async def _verschicken(auftrag, ziele, ziel, username, text, thema):
    """An alle Ziele, eines nach dem anderen — die Leitung gehoert der Sendung."""
    auftrag["ziele"] = len(ziele)
    grund = ""
    for chat in ziele:
        ergebnis = {}
        await _KONF["senden"](chat, ziel, username, text, thema, ergebnis)
        if _schlange.angekommen(ergebnis):
            auftrag["gesendet"] += 1
            with _SPERRE:
                _BELEGT[_schluessel(auftrag["rid"], auftrag["um"], chat)] = time.monotonic() + RUHE_S
        else:
            grund = str(ergebnis.get("grund") or "").removeprefix("Telegram: ")
            log.error("Clip aus #%d ab %ds: Chat %s bekam ihn nicht: %s", auftrag["rid"],
                      auftrag["um"], chat, grund or "ohne Grund")
    if auftrag["gesendet"] < len(ziele):
        raise GehtNicht(ABGELEHNT, mehr=_fehlertext.saeubern(grund))


async def ausfuehren(auftrag, chat=None, thema=None, marke=""):
    """Der ganze Weg eines angemeldeten Auftrags. Wirft nur beim Abbruch; was
    herauskam, steht im Auftrag. `chat` None heisst: alle Gruppen des
    Streamers, `thema` None: das Thema des Streamers, 0: keines."""
    verz = _ausschnitt.ordner(_KONF["recordings_dir"])
    ziel = os.path.join(verz, "%d_%d%s%d.mp4" % (
        auftrag["rid"], _ausschnitt.beginn(auftrag["um"]), _ausschnitt.VERSAND, auftrag["nr"]))
    stand, grund, mehr = FEHLER, ABGEBROCHEN, ""     # gilt, bis Genaueres feststeht
    belegt = []
    try:
        quelle, username, ziele, text = await asyncio.to_thread(_nachsehen, auftrag, chat, marke)
        belegt = _belegen(auftrag, ziele)
        await asyncio.to_thread(_reste_weg, verz)
        await _passend_schneiden(auftrag, quelle, ziel)
        await _verschicken(auftrag, belegt, ziel, username, text, thema)
        stand, grund = FERTIG, ""
        log.info("Clip aus #%d ab %ds (@%s): an %d Chat(s) geschickt.", auftrag["rid"],
                 auftrag["um"], username, auftrag["gesendet"])
    except GehtNicht as e:
        grund, mehr = e.grund, e.mehr
        log.warning("Clip aus #%d ab %ds ging nicht raus: %s", auftrag["rid"], auftrag["um"], grund)
    except Exception as e:
        grund = _fehlertext.nach_aussen(e, "fundclip")
    finally:
        _freigeben(auftrag, belegt)
        if os.path.exists(ziel):
            os.remove(ziel)
        with _SPERRE:
            auftrag.update(zeit=time.monotonic(), stand=stand, grund=grund, mehr=mehr)


# ── Texte ──────────────────────────────────────────────────────────────────

def _kurz(text, laenge):
    text = " ".join(str(text or "").split())
    return text if len(text) <= laenge else text[:laenge - 1] + "…"


def unterschrift(rec, um, zeilen) -> str:
    """Bildunterschrift in HTML. Fremder Text wird je Stueck gekuerzt und dann
    maskiert; nimmt Telegram das Ganze trotzdem nicht an (nc/tghtml.py), geht
    der Clip ohne Zitat raus statt gar nicht."""
    def e(x):
        return html.escape(str(x), quote=False)

    kopf = "🎬 <b>@%s</b> · %s · <code>%s</code>" % (
        e(rec["username"]), e(_volltext.datum(rec["started_at"] or rec["created_at"])),
        _volltext.uhrzeit(um))
    mit = [kopf] + ["%s %s%s" % (_volltext.ZEICHEN[z["art"]],
                                 "<b>%s</b>: " % e(_kurz(z["wer"], 40)) if z["wer"] else "",
                                 e(_kurz(z["text"], 220))) for z in zeilen]
    text = "\n".join(mit)
    return kopf if _tghtml.pruefen(text, grenze=_tghtml.CAPTION_MAX) else text


# ── Knoepfe unter /suche ───────────────────────────────────────────────────

VORSATZ = "c:"
_KNOPF = re.compile(re.escape(VORSATZ) + "([0-9]{1,10}):([0-9]{1,7}):([0-9a-f]{0,8})")


def knoepfe(treffer) -> list:
    """-> [(Beschriftung, callback_data), …] fuer die gezeigten Treffer. Eine
    Stelle, die schon im Clip der vorigen liegt, bekommt keinen eigenen: es
    waere fast dasselbe Video. Eine Notiz ohne Sekunde hat keinen Clip."""
    aus = []
    for a in treffer:
        bis = -1
        for s in a["stellen"]:
            if s["t"] is None or s["t"] < bis:
                continue
            bis = _ausschnitt.beginn(s["t"]) + _ausschnitt.DAUER_S
            aus.append(("🎬 #%d · %s" % (a["id"], _volltext.uhrzeit(s["t"])),
                        "%s%d:%d:%s" % (VORSATZ, a["id"], s["t"], s.get("marke") or "")))
    return aus


def aus_knopf(daten):
    """callback_data -> (Aufnahme, Sekunde, Marke) oder None."""
    m = _KNOPF.fullmatch(str(daten or ""))
    return (int(m[1]), int(m[2]), m[3]) if m else None
