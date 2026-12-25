"""nc.ytchatstrom — v5.16-W4: YouTube-Live-Chat als Strom statt als Abfrage.

Bis v5.15 fragte der Bot `liveChat/messages.list` alle 3 bis 5 Sekunden ab.
Jede Abfrage kostet 5 Kontingent-Einheiten, das Tageskontingent eines
Projekts liegt bei 10.000. Gerechnet: bei 4 s Takt sind das 4.500 Einheiten
je Stunde Livechat — nach gut zwei Stunden ist der Tag verbraucht, und ab dann
endet JEDER YouTube-Aufruf des Bots mit quotaExceeded, auch Titel-Update und
Moderation. Mit der 24/7-Sendung (v5.13) ist das kein Randfall mehr.

`liveChatMessages.streamList` haelt eine Verbindung offen und schiebt neue
Nachrichten, sobald sie da sind. Kosten: 5 Einheiten je Verbindung, nicht je
Nachricht — aber YouTube schliesst JEDE Verbindung nach rund 10 s mit einem
sauberen Ende, auch mitten im laufenden Chat (Issue Tracker 476293143, von
Google am 28.09.2026 bestaetigt; die Referenz nennt es nicht). Ungedrosselt
sind das sechs Verbindungen je Minute, rund 1.800 Einheiten je Stunde: ein
Drittel der alten Abfrage, und bei 24/7 trotzdem nach gut fuenf Stunden leer.
Deshalb `warte_s()`: der Abstand zwischen zwei bezahlten Aufrufen verteilt das
Restkontingent bis Mitternacht Pazifik, gedeckelt durch YT_CHAT_TAKT_MAX_S.
Verloren geht dabei nichts — die naechste Verbindung setzt mit dem pageToken
dort fort, wo die letzte aufgehoert hat. Der Pfad ist nachgesehen, nicht vermutet: das Discovery-Dokument
der Data API v3 (Revision 20261202) fuehrt `youtube.v3.liveChat.messages.stream`
als `GET youtube/v3/liveChat/messages/stream` mit denselben Parametern wie
`list`. Googles Anleitung zeigt den Weg vor allem ueber gRPC; die
REST-Transkodierung liefert einen Server-Strom, mit `alt=sse` als
Server-Sent Events. Der Zerleger hier nimmt beide Formen (SSE und das
gestreamte JSON-Array), weil das Format nicht in unserer Hand liegt.

Der Abfrageweg bleibt — als Rueckweg, laut, mit Grund. Ein Strom, der nie
zustande kommt, darf den Chat nicht kosten; ein Rueckfall, der still
geschieht, darf das Kontingent nicht kosten, ohne dass es jemand erfaehrt.

Bot-frei: die Sitzung, das Token und der Verarbeiter kommen vom Aufrufer.
"""

import asyncio
import codecs
import json
import logging
import os
import time
from datetime import datetime, timedelta, timezone

from nc.arbeiterdienst import zahl_aus_env
from nc.youtube_api import BASE, MESSAGES_URL, list_params, parse_error, parse_messages

log = logging.getLogger("nc.ytchatstrom")

STROM_URL = BASE + "/liveChat/messages/stream"
EINHEITEN_JE_AUFRUF = 5          # streamList und list kosten je 5 (Referenz, 12/2026)
PUFFER_MAX = 4 * 1024 * 1024     # ein halbes Objekt darueber ist kein Chat mehr


class StromFehler(RuntimeError):
    """Der Strom liefert etwas, das sich nicht zerlegen laesst."""


# ── Einstellungen (als Funktion gelesen, nie als Modul-Konstante) ──────────

def an() -> bool:
    """YT_CHAT_STROM (Vorgabe 1). 0 = Abfrage wie bis v5.15."""
    return (os.getenv("YT_CHAT_STROM", "1") or "1").strip().lower() not in (
        "0", "false", "nein", "no", "aus", "off")


def stille_s() -> float:
    """YT_CHAT_STROM_STILLE_S (Vorgabe 180): so lange darf der Strom nichts
    liefern, bevor neu verbunden wird. Ein ruhiger Chat schweigt minutenlang;
    eine zu kurze Frist kostet je Neuverbindung 5 Einheiten fuer nichts.
    Unsinn meldet zahl_aus_env EINMAL — gelesen wird das je Verbindung, eine
    Warnung je Aufruf waere die Log-Flut aus W97."""
    return zahl_aus_env("YT_CHAT_STROM_STILLE_S", 180, 30, 24 * 3600)


def takt_max_s() -> float:
    """YT_CHAT_TAKT_MAX_S (Vorgabe 60, 0 = kein Takt): hoechstens so lange
    liegt zwischen zwei bezahlten Chat-Aufrufen. 60 s ist genau der Abstand, den
    eine 24/7-Sendung mit 75 % von 10.000 Einheiten braucht (86.400 s / 1.500
    Aufrufe = 58 s) — ein kleinerer Deckel verbraucht das Kontingent vor
    Mitternacht, und dann ist der Chat bis dahin taub."""
    return zahl_aus_env("YT_CHAT_TAKT_MAX_S", 60, 0, 900)


def tageskontingent() -> int:
    """YT_KONTINGENT_TAG (Vorgabe 10000, das Standardkontingent eines Projekts).
    Gelesen je Abruf (buchen, stand) — Unsinn deshalb nur EINMAL gemeldet."""
    return int(zahl_aus_env("YT_KONTINGENT_TAG", 10000, 1, 10 ** 9))


def strom_params(live_chat_id, page_token=""):
    p = {"liveChatId": live_chat_id, "part": "snippet,authorDetails", "alt": "sse"}
    if page_token:
        p["pageToken"] = page_token
    return p


# ── Zerleger ───────────────────────────────────────────────────────────────

class Zerleger:
    """Bytes aus dem Strom -> fertige Antwortobjekte.

    Zwei Formen, erkannt am ersten Zeichen, das kein Leerraum ist:
    SSE (`data: {...}` + Leerzeile, `:` leitet einen Kommentar ein) und das
    gestreamte JSON-Array (`[{...},\\n{...}` … `]`), in das auch eine einzelne
    Fehlerantwort `{...}` passt. Ein Stueck darf mitten in einem Objekt und
    mitten in einem UTF-8-Zeichen enden — der Strom schneidet, wo er will."""

    def __init__(self):
        self._dec = codecs.getincrementaldecoder("utf-8")()
        self._puf = ""
        self._art = ""                # "" (noch unbekannt) | "sse" | "json"
        self._daten = []              # SSE: data-Zeilen des laufenden Ereignisses
        self._json = json.JSONDecoder()

    @property
    def art(self):
        return self._art

    def futter(self, stueck: bytes) -> list:
        self._puf += self._dec.decode(stueck)
        if not self._art:
            kopf = self._puf.lstrip()
            if not kopf:
                return []
            self._art = "json" if kopf[0] in "[{" else "sse"
        aus = self._sse() if self._art == "sse" else self._array()
        if len(self._puf) > PUFFER_MAX:
            raise StromFehler("Strom: %d Zeichen ohne vollstaendiges Objekt" % len(self._puf))
        return aus

    def _sse(self):
        aus = []
        while "\n" in self._puf:
            zeile, self._puf = self._puf.split("\n", 1)
            zeile = zeile.rstrip("\r")
            if not zeile:
                if self._daten:
                    aus.append(self._objekt("\n".join(self._daten)))
                    self._daten = []
                continue
            if zeile.startswith(":"):
                continue                      # Kommentar/Lebenszeichen
            feld, _, wert = zeile.partition(":")
            if feld == "data":
                self._daten.append(wert[1:] if wert.startswith(" ") else wert)
        return aus

    def _array(self):
        aus = []
        while True:
            rest = self._puf.lstrip(" \t\r\n,[]")
            if not rest:
                self._puf = ""
                return aus
            try:
                obj, ende = self._json.raw_decode(rest)
            except json.JSONDecodeError:
                # Kein Fehler, der Normalfall eines Stroms: das naechste Objekt
                # ist erst halb angekommen. Muell, der nie vollstaendig wird,
                # faengt die Puffergrenze in futter() (StromFehler, laut).
                self._puf = rest
                return aus
            aus.append(self._pruefen(obj))
            self._puf = rest[ende:]

    def _objekt(self, text):
        try:
            return self._pruefen(json.loads(text))
        except json.JSONDecodeError as e:
            raise StromFehler("Strom: Ereignis ist kein JSON (%s)" % e) from e

    @staticmethod
    def _pruefen(obj):
        if not isinstance(obj, dict):
            raise StromFehler("Strom: Objekt erwartet, %s erhalten" % type(obj).__name__)
        return obj


# ── Eine Verbindung ────────────────────────────────────────────────────────

def _grund_kurz(data):
    """reason aus der Fehlerantwort, klein geschrieben (fuer die Wahl)."""
    err = data.get("error") if isinstance(data, dict) else None
    if not isinstance(err, dict):
        return "ohne-grund"
    return ((err.get("errors") or [{}])[0].get("reason") or "ohne-grund").lower()


async def lesen(sess, tok, lcid, page, verarbeiten, stille=None) -> dict:
    """EINE Strom-Verbindung bis zum Ende. -> Ergebnis (dict):

        grund     "ende" (Server schloss), "offline" (offlineAt), "stille"
                  (keine Daten binnen `stille` s), "abriss" (Verbindung
                  mitten im Strom weg), "kaputt" (Format nicht zerlegbar),
                  "http" (Status != 200)
        status    HTTP-Status
        fehler    lesbarer Grund bei "http", sonst ""
        reason    reason der Fehlerantwort, klein ("" ohne Fehler)
        page      der letzte nextPageToken — damit setzt die naechste
                  Verbindung fort, statt den Verlauf noch einmal zu liefern
        nachrichten, antworten, dauer

    Netzfehler VOR der Antwort (kein Aufbau, DNS) gehen an den Aufrufer: dort
    steht die Verbindungsmeldung mit Backoff (_verbindung_verloren). Ein
    Abriss MITTEN im Strom dagegen ist Alltag einer stundenlangen Verbindung
    und kommt als Ergebnis zurueck — mit dem letzten pageToken. Ginge er
    verloren, lieferte die naechste Verbindung den Verlauf noch einmal, und
    jede Nachricht darin wuerde ein zweites Mal beantwortet und moderiert."""
    import aiohttp
    erg = {"grund": "", "status": 0, "fehler": "", "reason": "", "page": page or "",
           "nachrichten": 0, "antworten": 0, "dauer": 0.0}
    t0 = time.monotonic()
    zeit = aiohttp.ClientTimeout(total=None, connect=20,
                                 sock_read=stille if stille else stille_s())
    try:
        async with sess.get(STROM_URL, params=strom_params(lcid, page),
                            headers={"Authorization": "Bearer %s" % tok,
                                     "Accept": "text/event-stream"},
                            timeout=zeit) as r:
            erg["status"] = r.status
            if r.status != 200:
                return _http_fehler(erg, await r.read())
            z = Zerleger()
            try:
                async for stueck in r.content.iter_any():
                    for antwort in z.futter(stueck):
                        if await _antwort(erg, antwort, verarbeiten):
                            erg["grund"] = "offline"
                            return erg
            except (aiohttp.ClientPayloadError, aiohttp.ServerDisconnectedError) as e:
                erg["grund"], erg["fehler"] = "abriss", "%s: %s" % (type(e).__name__, e)
                log.info("YouTube-Chat-Strom abgerissen nach %.0f s (%s) — neu verbinden, "
                         "die Seite bleibt", time.monotonic() - t0, erg["fehler"])
                return erg
            except StromFehler as e:
                # Gemeldet vom Aufrufer: Wahl.nach_verbindung macht daraus den
                # Rueckweg „Abfrage", und bot._yt_chat_lesen nennt den Grund laut
                # mitsamt Folge. Eine zweite Zeile hier sagte dasselbe ohne Folge.
                erg["grund"], erg["fehler"] = "kaputt", str(e)
                return erg
            erg["grund"] = "ende"
    except asyncio.TimeoutError:
        # Kein Fehler: ein ruhiger Chat. Der Aufrufer verbindet mit `page` neu.
        erg["grund"] = "stille"
        log.debug("YouTube-Chat-Strom: %.0f s still — neu verbinden", time.monotonic() - t0)
    finally:
        erg["dauer"] = time.monotonic() - t0
    return erg


async def abfragen(sess, tok, lcid, page, verarbeiten) -> dict:
    """EIN Abruf ueber `list` (der Weg bis v5.15). Dieselbe Ergebnisform wie
    `lesen`, dazu `poll_s` — so lange will YouTube bis zum naechsten Abruf."""
    import aiohttp
    erg = {"grund": "", "status": 0, "fehler": "", "reason": "", "page": page or "",
           "nachrichten": 0, "antworten": 0, "dauer": 0.0, "poll_s": 5.0}
    t0 = time.monotonic()
    try:
        async with sess.get(MESSAGES_URL, params=list_params(lcid, page),
                            headers={"Authorization": "Bearer %s" % tok},
                            timeout=aiohttp.ClientTimeout(total=20)) as r:
            erg["status"] = r.status
            roh = await r.read()
        if erg["status"] != 200:
            return _http_fehler(erg, roh)
        antwort = json.loads(roh.decode("utf-8", "replace") or "{}")
        if not isinstance(antwort, dict):
            raise StromFehler("Abruf lieferte kein Objekt")
        ende = await _antwort(erg, antwort, verarbeiten)
        erg["grund"] = "offline" if ende else "ende"
        erg["poll_s"] = max(2.0, parse_messages(antwort)[2] / 1000.0)
    finally:
        erg["dauer"] = time.monotonic() - t0
    return erg


def _http_fehler(erg, roh):
    try:
        data = json.loads(roh.decode("utf-8", "replace") or "{}")
    except ValueError:
        data = {}
        log.info("YouTube-Chat-Strom: Fehlerantwort HTTP %s ist kein JSON", erg["status"])
    erg["grund"] = "http"
    erg["reason"] = _grund_kurz(data)
    erg["fehler"] = parse_error(data) or ("HTTP %s" % erg["status"])
    return erg


async def _antwort(erg, antwort, verarbeiten) -> bool:
    """Eine Antwort des Stroms verarbeiten. -> True, wenn der Chat endete."""
    msgs, nxt, _poll = parse_messages(antwort)
    erg["antworten"] += 1
    for m in msgs:
        await verarbeiten(m)
    erg["nachrichten"] += len(msgs)
    if nxt:
        erg["page"] = nxt
    return bool(antwort.get("offlineAt"))


# ── Strom oder Abfrage ─────────────────────────────────────────────────────

WEITER, NEU_OHNE_PAGE, ABFRAGE, CHAT_NEU, TOKEN, PAUSE = (
    "weiter", "neu_ohne_page", "abfrage", "chat_neu", "token", "pause")

_CHAT_WEG = ("livechatended", "livechatdisabled", "livechatnotfound")
_KONTINGENT = ("quotaexceeded", "dailylimitexceeded")


class Wahl:
    """Entscheidet nach jeder Verbindung, wie es weitergeht.

    Der Rueckfall auf die Abfrage ist ZEITLICH begrenzt (RUHE_S): ein
    Strom-Endpunkt, der heute 404 liefert, kann morgen gehen, und eine
    Abfrage, die fuer immer bleibt, verbraucht das Kontingent fuer immer."""

    # YouTube schliesst jede Verbindung nach rund 10 s (s. Modulkopf) — das ist
    # der Rhythmus, kein Befund. Die erste Fassung stand hier auf 20 s und hielt
    # ihn fuer einen Defekt: drei ruhige Verbindungen, und der Leser fiel eine
    # Stunde lang auf die Abfrage, die je Abruf genauso 5 Einheiten kostet, nur
    # alle 3-5 s. „Kurz" heisst deshalb: deutlich unter dem Rhythmus, also ein
    # Endpunkt, der gar nicht streamt.
    KURZ_S = 3.0         # eine Verbindung darunter ohne Nachricht ist „kurz"
    KURZ_MAX = 3         # so viele kurze in Folge -> Abfrage
    RUHE_S = 3600.0      # so lange bleibt die Abfrage, dann neuer Strom-Versuch

    def __init__(self):
        self.kurz = 0
        self.aus_bis = 0.0
        self.grund = ""
        # Seite und Chat ueberleben einen Neuaufbau der aeusseren Schleife:
        # ohne pageToken liefert YouTube den Verlauf noch einmal.
        self.page = ""
        self.lcid = ""

    def chat(self, lcid):
        """Ein neuer Chat beginnt ohne Seite; derselbe setzt fort."""
        if lcid != self.lcid:
            self.lcid, self.page = lcid, ""

    def weg(self, jetzt) -> str:
        if not an():
            return ABFRAGE
        return ABFRAGE if jetzt < self.aus_bis else "strom"

    def _abfrage(self, jetzt, grund):
        self.aus_bis = jetzt + self.RUHE_S
        self.grund = grund
        self.kurz = 0
        return ABFRAGE

    def nach_abfrage(self, erg, jetzt) -> str:
        """Nach einem `list`-Abruf. Ein Fehler, der beim Strom „Abfrage"
        hiesse, heisst hier „Chat neu holen" — wie bis v5.15."""
        if erg["grund"] == "offline":
            return CHAT_NEU
        if erg["grund"] != "http":
            return WEITER
        folge = self._nach_http(erg, jetzt, strom=False)
        return CHAT_NEU if folge == ABFRAGE else folge

    def nach_verbindung(self, erg, jetzt) -> str:
        if erg["grund"] == "offline":
            self.kurz = 0
            return CHAT_NEU
        if erg["grund"] == "kaputt":
            return self._abfrage(jetzt, "der Strom liefert ein Format, das sich nicht "
                                 "zerlegen laesst (%s)" % erg["fehler"])
        if erg["grund"] in ("ende", "stille", "abriss"):
            if erg["dauer"] < self.KURZ_S and not erg["nachrichten"]:
                self.kurz += 1
            else:
                self.kurz = 0
            if self.kurz >= self.KURZ_MAX:
                return self._abfrage(jetzt, "der Strom endet %d-mal in Folge nach "
                                     "unter %.0f s ohne eine Nachricht" % (
                                         self.KURZ_MAX, self.KURZ_S))
            return WEITER
        return self._nach_http(erg, jetzt)

    def _nach_http(self, erg, jetzt, strom=True):
        st, reason = erg["status"], erg["reason"]
        if reason in _CHAT_WEG:
            return CHAT_NEU
        if reason in _KONTINGENT or reason == "ratelimitexceeded":
            return PAUSE
        if st == 400 and reason == "pagetokeninvalid":
            return NEU_OHNE_PAGE
        if st == 401 or (st == 403 and reason in ("forbidden", "insufficientpermissions",
                                                   "autherror", "ohne-grund")):
            return TOKEN
        if st in (400, 404, 405, 501):
            if not strom:
                return ABFRAGE
            return self._abfrage(jetzt, "der Strom-Endpunkt antwortet HTTP %s (%s)" % (
                st, erg["fehler"]))
        return PAUSE


def pause_s(erg) -> float:
    """Wartezeit vor dem naechsten Versuch bei PAUSE."""
    if erg.get("reason") in _KONTINGENT:
        return bis_kontingent_frei()
    if erg.get("reason") == "ratelimitexceeded":
        return 30.0
    return 15.0


# Den Rest behalten Titel, Moderation und Senden (nc/titelplan.py). Unter der
# 80-%-Warnung von Kontingent, damit die ein Befund bleibt: liegt der Verbrauch
# trotz Takt darueber, hat etwas anderes gezaehlt als geplant (ein Neustart
# vergisst die Buchungen des Tages).
PLAN_ANTEIL = 0.75


def abstand_s(kontingent, jetzt=None) -> float:
    """Abstand zwischen den STARTS zweier bezahlter Chat-Aufrufe, damit das
    Restkontingent bis Mitternacht Pazifik reicht; hoechstens takt_max_s().

    Gleichmaessig verteilt, weil niemand weiss, wie lange heute noch gesendet
    wird: am Morgen einer 24/7-Sendung rund 58 s, am Abend mit Rest fast
    nichts. Ein hoeheres Kontingent (YT_KONTINGENT_TAG) verkuerzt ihn von
    selbst."""
    deckel = takt_max_s()           # 0 = kein Takt: min() unten liefert dann 0
    heute = kontingent.einheiten if kontingent.tag == pazifik_tag(jetzt) else 0
    aufrufe = (PLAN_ANTEIL * tageskontingent() - heute) // EINHEITEN_JE_AUFRUF
    if aufrufe < 1:
        return deckel
    return min(deckel, bis_kontingent_frei(jetzt) / aufrufe)


def warte_s(weg, erg, kontingent, jetzt=None) -> float:
    """Wartezeit nach einer Verbindung oder einem Abruf, der WEITER ergab:
    der Abstand abzueglich der Zeit, die der Aufruf schon gedauert hat. Der
    Strom wartet mindestens 1 s, die Abfrage mindestens so lange, wie YouTube
    es verlangt (pollingIntervalMillis)."""
    rest = abstand_s(kontingent, jetzt) - float(erg.get("dauer") or 0.0)
    if weg == "strom":
        return max(1.0, rest)
    return max(float(erg.get("poll_s") or 5.0), rest)


def dauer_text(sekunden) -> str:
    """30 s / 12 min / 5 h 3 min — fuer Log und Deck."""
    s = int(max(0, sekunden))
    if s < 120:
        return "%d s" % s
    if s < 3600:
        return "%d min" % (s // 60)
    return "%d h %d min" % (s // 3600, s % 3600 // 60)


# ── Kontingent ─────────────────────────────────────────────────────────────

_TZ = {}


def _pazifik():
    """Zeitzone des Kontingent-Tags (Mitternacht US-Pazifik), einmal geholt."""
    if "tz" not in _TZ:
        try:
            from zoneinfo import ZoneInfo
            _TZ["tz"] = ZoneInfo("America/Los_Angeles")
        except Exception as e:  # noqa: BLE001 — ohne tz-Daten gilt UTC-8
            log.info("Kontingent-Tag: keine Zeitzonendaten (%s) — gerechnet mit UTC-8, "
                     "im Sommer eine Stunde daneben.", e)
            _TZ["tz"] = timezone(timedelta(hours=-8))
    return _TZ["tz"]


def pazifik_tag(jetzt=None) -> str:
    t = datetime.fromtimestamp(time.time() if jetzt is None else jetzt, _pazifik())
    return t.strftime("%Y-%m-%d")


def bis_kontingent_frei(jetzt=None) -> float:
    """Sekunden bis Mitternacht US-Pazifik (mindestens 60)."""
    tz = _pazifik()
    t = datetime.fromtimestamp(time.time() if jetzt is None else jetzt, tz)
    morgen = (t + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    # v5.38: ueber die Unixzeit. Zwei Zeiten DERSELBEN Zone zieht Python nach
    # der Uhr an der Wand ab — am Tag der Umstellung eine Stunde daneben.
    return max(60.0, morgen.timestamp() - t.timestamp())


class Kontingent:
    """Was der Chat heute an Einheiten gekostet hat — getrennt nach Weg.

    Seit v5.36 buchen auch Senden (20), Loeschen (20) und Auszeiten (200)
    hier: eine einzige Auszeit kostet so viel wie vierzig Leseverbindungen, und
    `warte_s()` verteilte ein Restkontingent, das es nicht mehr gab. Titel und
    Zuschauerzahlen kosten weiter zusaetzlich — die Zahl bleibt eine
    Untergrenze, und so heisst sie auch in der Anzeige."""

    WARN_ANTEIL = 0.8
    KOSTEN = {"auszeit": 200, "senden": 20, "loeschen": 20}

    def __init__(self):
        self.tag = ""
        self.einheiten = 0
        self.aufrufe = {"strom": 0, "abfrage": 0}
        self.gewarnt = ""

    def buchen(self, weg, jetzt=None) -> bool:
        """-> True genau einmal je Tag, wenn die Warnschwelle ueberschritten ist."""
        tag = pazifik_tag(jetzt)
        if tag != self.tag:
            self.tag, self.einheiten = tag, 0
            self.aufrufe = {"strom": 0, "abfrage": 0}
        self.einheiten += self.KOSTEN.get(weg, EINHEITEN_JE_AUFRUF)
        self.aufrufe[weg] = self.aufrufe.get(weg, 0) + 1
        if weg in self.KOSTEN:
            return False               # die Warnung gehoert dem Leser, der sie auch schreibt
        if self.gewarnt != tag and self.einheiten >= self.WARN_ANTEIL * tageskontingent():
            self.gewarnt = tag
            return True
        return False

    LOESCHEN_BIS = 0.6

    def luft(self) -> bool:
        """Reicht es noch, um einzelne Zeilen zu loeschen? Lesen und Auszeiten
        gehen vor: ohne Kontingent ist der Chat fuer den Rest des Tages blind,
        und eine Werbeflut von hundert Zeilen kostete 2000 Einheiten."""
        return self.einheiten < self.LOESCHEN_BIS * tageskontingent()

    def stand(self) -> dict:
        grenze = tageskontingent()
        return {"tag": self.tag, "einheiten": self.einheiten, "grenze": grenze,
                "anteil": round(self.einheiten / float(grenze), 3),
                "strom": self.aufrufe.get("strom", 0),
                "abfrage": self.aufrufe.get("abfrage", 0),
                "schreiben": sum(self.aufrufe.get(w, 0) * k for w, k in self.KOSTEN.items())}


KONTINGENT = Kontingent()
