"""nc.liveabfrage — v5.41-W29: was TikTok auf „sendet der gerade?" wirklich sagt (bot-frei).

Der Betreiber am 28.12.: „die online offline abfragen der tiktok User … maximal
ungenau". Gemessen an 202 bekannten Namen und 280 laufenden Lives:

* 107 der 202 Namen antworten `user_not_found` (Code 19881007). Der Bot suchte
  „not found" mit Leerzeichen, verstand das nicht und meldete „unbekannt" — fuer
  immer, mit HTML-Seite und yt-dlp hinterher bei jeder Pruefung. Der Code heisst:
  dieses Konto hatte nie einen Live-Raum, oder es gibt es nicht.
* Ab wenigen Abfragen je Sekunde antwortet TikTok mit HTTP 200 und LEEREM Koerper.
  Das ist eine Drossel. Der Bot las „kein JSON", fragte zwei weitere Wege und
  machte sie damit schlimmer.
* yt-dlp sagt „not currently live" auch, wenn seine eigene Abfrage scheitert. Das
  galt als sicheres Offline.
* `webcast/room/check_alive` beantwortet bis zu 50 Raeume in EINER Abfrage, auf
  einem anderen Server und im selben Augenblick wie der Einzelweg.
* `webcast/room/info` nennt den Zeitpunkt, zu dem ein Raum geschlossen wurde.

Hier steht nur die Deutung, der Takt und was zuletzt gesagt wurde. Das Netz bleibt
beim Aufrufer: er hat Sitzung, Proxy und Cookies.
"""

import asyncio
import json
import logging
import re
import time
from collections import namedtuple

from nc.raumsperre import URL as URL_RAUM

log = logging.getLogger("TikTokBot")

URL_LEBT = "https://webcast.tiktok.com/webcast/room/check_alive/"
URL_KONTO = "https://www.tiktok.com/share/user/"
URL_PROFIL = "https://www.tiktok.com/@"
RAEUME_JE_ABFRAGE = 50

KEIN_RAUM = (19881007, 10202)
PRIVAT = 10222                            # „user private": die Abfrage selbst abgelehnt
LIVE, AUS = 2, 4                          # liveRoom.status
FOLGT = (1, 2)                            # user.followStatus: wir folgen, gegenseitig

# art: live | offline | verdeckt | kein_raum | leer | kein_json | code | raumstatus | ohne_status
# privat: user.secret. sendet: nur bei „verdeckt" — das Konto sagt live, der Raum schweigt.
# fremd: wir folgen diesem Konto nicht. Was dann zu sehen ist, sieht jeder.
Antwort = namedtuple("Antwort", "art raum konto beginn code daten privat sendet fremd",
                     defaults=(False, False, False))


def _kennung(wert):
    """TikToks Kennungen kommen als Text, Zahl oder leer. „0" heisst: keine."""
    s = str(wert or "")
    return s if s.isascii() and s.isalnum() and s != "0" else ""


def _zeitpunkt(wert):
    """Sekunden seit 1970 — oder None, wenn dort keiner steht."""
    return wert if isinstance(wert, int) and not isinstance(wert, bool) and wert > 1e9 else None


def _objekt(x):
    return x if isinstance(x, dict) else {}


def lesen(text):
    """JSON-Text -> Objekt; alles andere ist hier dasselbe wie „keine Auskunft"."""
    try:
        return _objekt(json.loads(text or ""))
    except ValueError:
        return {}


def _aus_raum(raum, nutzer, code, daten):
    status = raum.get("status")
    art = {LIVE: "live", AUS: "offline", None: "ohne_status"}.get(status, "raumstatus")
    privat, sendet = nutzer.get("secret") is True, False
    if privat and status != LIVE and nutzer.get("followStatus") not in FOLGT:
        # v5.42-W30: ein privates Konto, dem wir nicht folgen. TikTok fuellt den Raum
        # mit Nullen und status 4, ob dort etwas laeuft oder nicht. Der Web-Player
        # nimmt in dieser Lage den Status am KONTO: 4 heisst beendet, alles andere
        # zeigt er als „This account is private. Follow the creator to watch".
        art, konto = "verdeckt", nutzer.get("status")
        sendet = type(konto) is int and (konto in (2, 3) or konto > 4)
    return Antwort(art, _kennung(nutzer.get("roomId") or raum.get("roomId") or raum.get("id_str")),
                   _kennung(nutzer.get("id")), _zeitpunkt(raum.get("startTime")), code, daten,
                   privat, sendet, nutzer.get("followStatus") == 0)


def deuten(text) -> Antwort:
    """Antwort von api-live/user/room -> Antwort."""
    if not (text or "").strip():
        return Antwort("leer", "", "", None, None, {})
    try:
        d = json.loads(text)
    except ValueError:
        return Antwort("kein_json", "", "", None, None, {})
    if not isinstance(d, dict):
        return Antwort("kein_json", "", "", None, None, {})
    code = d.get("statusCode")
    if code != 0:
        if code == PRIVAT:
            return Antwort("verdeckt", "", "", None, code, d, True)
        wort = str(d.get("message") or "").lower().replace("_", " ")
        kein = code in KEIN_RAUM or "not found" in wort or "user not" in wort
        return Antwort("kein_raum" if kein else "code", "", "", None, code, d)
    daten = _objekt(d.get("data"))
    return _aus_raum(_objekt(daten.get("liveRoom")), _objekt(daten.get("user")), code, d)


def aus_seite(quelle) -> Antwort:
    """Dasselbe aus der Live-Seite: SIGI_STATE traegt Raum und Status. Ohne
    LiveRoom darin sagt die Seite nichts."""
    m = re.search(r'<script id="SIGI_STATE"[^>]*>(.*?)</script>', quelle or "", re.S)
    seite = lesen(m.group(1)) if m else {}
    info = _objekt(_objekt(seite.get("LiveRoom")).get("liveRoomUserInfo"))
    return _aus_raum(_objekt(info.get("liveRoom")), _objekt(info.get("user")), None, {})


def lebende(antwort, gefragt) -> dict:
    """Antwort von check_alive -> {raum: True|False}, nur fuer gefragte Raeume und
    nur, was wirklich dasteht. Ein Raum, der fehlt, ist unbekannt und nicht aus."""
    aus, d = {}, _objekt(antwort)
    if d.get("status_code") == 0 and isinstance(d.get("data"), list):
        for r in d["data"]:
            raum = _kennung(_objekt(r).get("room_id_str") or _objekt(r).get("room_id"))
            if raum in gefragt and isinstance(r.get("alive"), bool):
                aus[raum] = r["alive"]
    return aus


def raumende(antwort):
    """Antwort von webcast/room/info -> Zeitpunkt, zu dem der Raum schloss, oder None."""
    daten = _objekt(_objekt(antwort).get("data"))
    return _zeitpunkt(daten.get("finish_time")) if daten.get("status") == AUS else None


def profil_lage(quelle):
    """Profilseite -> "weg" (diesen Namen gibt es nicht), "privat", "da" oder None:
    das war nicht die Profilseite, also keine Auskunft."""
    m = re.search(r'"webapp\.user-detail":\s*\{.{0,4000}?"statusCode":\s*([0-9]{1,8})', quelle or "", re.S)
    return {"10221": "weg", "10222": "privat", "0": "da"}.get(m.group(1)) if m else None


def neuer_name(ort):
    """Ziel der Umleitung von share/user/<kennung> -> heutiger Name des Kontos."""
    m = re.match(r"(?:https?://www\.tiktok\.com)?/@([A-Za-z0-9_.]{2,24})(?:[/?#]|$)", ort or "")
    return m.group(1) if m else None


# ── Der Takt ──────────────────────────────────────────────────────────────

class Takt:
    """Hoechstens eine Abfrage je `abstand_s`, ueber alle Worker zusammen.

    Vergeben wird der Zeitpunkt ohne await dazwischen, zwei Worker bekommen also
    nie denselben. Kommt eine leere Antwort, verdoppelt sich der Abstand bis
    `hoechstens_s`; jede gute Antwort nimmt ein Viertel der Strafe zurueck, damit
    der Takt nicht zwischen „voll" und „gesperrt" pendelt."""

    def __init__(self, abstand_s, hoechstens_s=8.0):
        self.abstand_s, self.hoechstens_s = abstand_s, hoechstens_s
        self.strafe_s = 0.0
        self.naechste = 0.0
        self.gut_n = self.leer_n = 0

    async def dran(self, uhr=time.monotonic, schlaf=asyncio.sleep):
        jetzt = uhr()
        start = max(jetzt, self.naechste)
        self.naechste = start + self.abstand_s + self.strafe_s
        if start > jetzt:
            await schlaf(start - jetzt)

    def je_s(self) -> float:
        """Abfragen je Sekunde, die gerade erlaubt sind."""
        return 1.0 / max(0.001, self.abstand_s + self.strafe_s)

    def lage(self) -> dict:
        return {"gut": self.gut_n, "leer": self.leer_n, "je_s": round(self.je_s(), 2)}

    def leer(self):
        self.leer_n += 1
        self.strafe_s = min(self.hoechstens_s, max(self.abstand_s, self.strafe_s * 2))

    def gut(self):
        self.gut_n += 1
        self.strafe_s = self.strafe_s * 0.75 if self.strafe_s > 0.05 else 0.0


# ── Was zuletzt gesagt wurde ──────────────────────────────────────────────

_STAND = {}              # name (klein) -> dict; geschrieben im Event-Loop, gelesen von Flask


def _name(n):
    return (n or "").lstrip("@").lower()


def stand(name) -> dict:
    """Kopie dessen, was zu diesem Namen bekannt ist ({} = nichts)."""
    return dict(_STAND.get(_name(name)) or {})


def _eintrag(name):
    return _STAND.setdefault(_name(name), {})


def merken(name, a: Antwort):
    """Eine Antwort uebernehmen. Leere und kaputte Antworten sagen nichts ueber den
    Nutzer und lassen alles stehen, sie zaehlen nur."""
    e = _eintrag(name)
    if a.art in ("live", "offline"):
        if a.raum and a.raum != e.get("raum"):
            for alt in ("lebt", "lebt_am", "ende"):
                e.pop(alt, None)
        e.update(art=a.art, raum=a.raum or e.get("raum"), konto=a.konto or e.get("konto"),
                 beginn=a.beginn or (e.get("beginn") if a.raum == e.get("raum") else None))
        raum = _objekt(_objekt(a.daten.get("data")).get("liveRoom"))
        zuschauer = _objekt(raum.get("liveRoomStats")).get("userCount")
        e.update(titel=raum.get("title") if isinstance(raum.get("title"), str) else "",
                 zuschauer=zuschauer if isinstance(zuschauer, int) else None)
        _details(e, _objekt(a.daten.get("data")), raum)
        e.pop("kontolage", None)
    elif a.art in ("kein_raum", "verdeckt"):
        e.update(art=a.art, konto=a.konto or e.get("konto"))
    if a.art in ("live", "offline", "verdeckt"):
        e["privat"] = a.privat
    e["stumm"] = 0 if a.art in ("live", "offline", "kein_raum", "verdeckt") else e.get("stumm", 0) + 1
    e["leer"] = a.art == "leer"


def _details(e, daten, raum):
    """v5.45: was dieselbe Antwort ausserdem sagt — fuer die Meldungen. Fehlt etwas,
    bleibt das Letzte stehen: die Antwort der Live-Seite traegt nichts davon. Besucher
    und Titelbild gehoeren zum Raum und gehen mit ihm."""
    if e.get("details_zu") != e.get("raum"):
        for alt in ("besucher", "bild"):
            e.pop(alt, None)
        e["details_zu"] = e.get("raum")
    nutzer = _objekt(daten.get("user"))
    for feld, wert in (("besucher", _objekt(raum.get("liveRoomStats")).get("enterCount")),
                       ("follower", _objekt(daten.get("stats")).get("followerCount"))):
        if type(wert) is int and wert > 0:
            e[feld] = wert
    for feld, wert in (("nick", nutzer.get("nickname")),
                       ("bild", raum.get("squareCoverImg") or raum.get("coverUrl"))):
        if isinstance(wert, str) and wert.strip():
            e[feld] = wert.strip()


def sendet_merken(name, sendet, raum="", daten=None):
    """Was der Raum-Server zu einem Konto sagt, dessen eigene Antwort nichts hergab
    (nc.raumsperre.konto_deuten). Ohne Berechtigung steht dort kein Raum — Beginn,
    Titel und Zuschauer des vorigen fallen dann weg statt stehen zu bleiben."""
    e = _eintrag(name)
    if not sendet:
        e["art"] = "offline"
        return
    d = _objekt(daten)
    for alt in ("lebt", "lebt_am", "ende"):
        e.pop(alt, None)
    e.update(art="live", raum=raum or None, beginn=_zeitpunkt(d.get("create_time")),
             titel=d.get("title") if isinstance(d.get("title"), str) else "",
             zuschauer=d.get("user_count") if isinstance(d.get("user_count"), int) else None)


def grund(name, text):
    """Warum es zuletzt keine sichere Antwort gab — fuer Deck und Telegram."""
    _eintrag(name)["grund"] = text


def raeume(namen) -> dict:
    """{raum: [namen]} fuer alle, deren Raum bekannt ist."""
    aus = {}
    for n in namen:
        raum = (_STAND.get(_name(n)) or {}).get("raum")
        if raum:
            aus.setdefault(raum, []).append(n)
    return aus


def lebt_merken(name, raum, lebt, jetzt) -> bool:
    """Ergebnis von check_alive eintragen. -> True, wenn der Raum GERADE zuging."""
    e = _STAND.get(_name(name))
    if not e or e.get("raum") != raum:
        return False                     # inzwischen ein anderer Raum
    zuvor = e.get("lebt")
    e.update(lebt=lebt, lebt_am=jetzt)
    return zuvor is not False and not lebt


def lebt(name, jetzt, frisch_s) -> bool:
    """Hat check_alive diesen Raum in den letzten `frisch_s` Sekunden lebend gesehen?"""
    e = _STAND.get(_name(name)) or {}
    return e.get("lebt") is True and jetzt - e["lebt_am"] <= frisch_s


def ende_merken(name, raum, zeitpunkt):
    e = _STAND.get(_name(name))
    if e and e.get("raum") == raum and zeitpunkt:
        e["ende"] = zeitpunkt


def beendet(name) -> bool:
    """Ist der letzte bekannte Raum nachweislich zu? Zwei Wege muessen es sagen,
    fuer denselben Raum: check_alive und dazu der Einzelweg oder room/info."""
    e = _STAND.get(_name(name)) or {}
    return e.get("lebt") is False and (e.get("art") == "offline" or bool(e.get("ende")))


def kontolage_merken(name, lage, jetzt):
    e = _eintrag(name)
    e["konto_am"] = jetzt
    if lage:
        e["kontolage"] = lage


def zu_pruefen(namen, jetzt, ruhe_s, hoechstens) -> list:
    """Namen ohne Live-Raum, deren Konto lange nicht nachgesehen wurde."""
    aus = []
    for n in namen:
        e = _STAND.get(_name(n)) or {}
        if e.get("art") == "kein_raum" and jetzt - e.get("konto_am", float("-inf")) >= ruhe_s \
                and n not in aus:
            aus.append(n)
    return aus[:hoechstens]


def vergessen(namen):
    """Alles ausser diesen Namen verwerfen."""
    halten = {_name(n) for n in namen}
    for k in [k for k in list(_STAND) if k not in halten]:
        _STAND.pop(k, None)


def _t(text):
    """Markiert Benutzertext fuer tools/i18n_extract.py."""
    return text


KONTOLAGE = {"weg": _t("Diesen Namen gibt es bei TikTok nicht."),
             "privat": _t("Dieses Konto ist privat."),
             "nie_live": _t("TikTok kennt zu diesem Konto keinen Livestream, weder jetzt noch früher.")}


def zeilen(name, t, zeit, dauer, jetzt=None) -> list:
    """Was ausser „live"/„offline" bekannt ist, als Zeilen fuer /live (noch nicht
    maskiert). `zeit` und `dauer` machen aus Sekunden Text."""
    e, a = stand(name), auskunft(name)
    aus = []
    if a["beginn"]:
        jetzt = time.time() if jetzt is None else jetzt
        aus.append("%s: %s (%s)" % (t("Live seit"), zeit(a["beginn"]), dauer(jetzt - a["beginn"])))
        if e.get("zuschauer") is not None:
            aus.append("%s: %d" % (t("Zuschauer"), e["zuschauer"]))
        if e.get("titel"):
            aus.append("%s: %s" % (t("Titel"), e["titel"][:120]))
    elif a["ende"]:
        aus.append("%s: %s" % (t("Letzter Stream bis"), zeit(a["ende"])))
    elif a["kontolage"] and a["kontolage"] != "privat":
        aus.append(t(KONTOLAGE[a["kontolage"]]))
    if e.get("privat") or a["kontolage"] == "privat":
        aus.append(t(KONTOLAGE["privat"]))
    return aus


def auskunft(name) -> dict:
    """Fuer Deck und Telegram: nur, was TikTok wirklich gesagt hat.
    kontolage: "weg" | "privat" | "nie_live" | None"""
    e = stand(name)
    live = e.get("art") == "live" and not e.get("ende")      # Raum zu, Einzelweg noch nicht gefragt
    lage = None
    if e.get("art") == "kein_raum":
        lage = {"weg": "weg", "privat": "privat", "da": "nie_live"}.get(e.get("kontolage"))
    elif e.get("privat"):
        lage = "privat"
    return {"beginn": e.get("beginn") if live else None,
            "ende": e.get("ende"),
            "kontolage": lage, "grund": e.get("grund") if e.get("stumm") else None}


def gedrosselt(name) -> bool:
    """Kam zuletzt eine leere Antwort? Dann nicht noch zwei weitere Wege zu demselben
    Server gehen. Ab der dritten in Folge gilt das nicht mehr: dann liegt es
    vielleicht nicht am Tempo, und die anderen Wege sollen es versuchen."""
    e = _STAND.get(_name(name)) or {}
    return bool(e.get("leer")) and e.get("stumm", 0) < 3


def nachschlag_zwecklos(name) -> bool:
    """Koennen Live-Seite und yt-dlp ueberhaupt etwas beitragen? Nicht, solange TikTok
    drosselt, und nicht bei einem privaten Konto: sie sehen dieselbe leere Huelle."""
    return gedrosselt(name) or (_STAND.get(_name(name)) or {}).get("art") == "verdeckt"


# ── Mehrere Raeume, ein Raum, ein Konto ───────────────────────────────────
# `hole(url, params)` liefert den Antworttext und wirft, wenn es keine Antwort gab.

async def raumende_holen(name, raum, hole):
    """Den Schlusszeitpunkt nachtragen. Er ist eine Zugabe: fehlt er, bleibt das
    Ende trotzdem belegt."""
    text = await hole(URL_RAUM, {"aid": "1988", "room_id": raum})
    ende_merken(name, raum, raumende(lesen(text)))


async def sammeln(namen, hole, uhr=time.monotonic) -> list:
    """Alle bekannten Raeume dieser Namen abfragen. -> Namen, deren Raum gerade zuging."""
    zu_raum = raeume(namen)
    alle, zu = list(zu_raum), []
    for i in range(0, len(alle), RAEUME_JE_ABFRAGE):
        teil = alle[i:i + RAEUME_JE_ABFRAGE]
        text = await hole(URL_LEBT, {"aid": "1988", "room_ids": ",".join(teil)})
        for raum, an in lebende(lesen(text), teil).items():
            for n in zu_raum[raum]:
                if lebt_merken(n, raum, an, uhr()):
                    zu.append((n, raum))
    for n, raum in zu:
        try:
            await raumende_holen(n, raum, hole)
        except Exception as e:
            log.info("@%s: Schlusszeit des Raums nicht lesbar (%s)", n, type(e).__name__)
    return [n for n, _raum in zu]


async def raum_fragen(name, hole, uhr=time.monotonic) -> str:
    """Wenn der Einzelweg nichts sagt: lebt der zuletzt bekannte Raum noch?
    -> "live", "offline" oder "unknown". „offline" nur, wenn dieser Raum hier schon
    live gesehen wurde; ein alter, laengst geschlossener sagt nichts ueber jetzt."""
    e = stand(name)
    raum = e.get("raum")
    if not raum:
        return "unknown"
    an = lebende(lesen(await hole(URL_LEBT, {"aid": "1988", "room_ids": raum})), [raum]).get(raum)
    if an is None:
        return "unknown"
    lebt_merken(name, raum, an, uhr())
    if an:
        return "live"
    return "offline" if e.get("art") == "live" else "unknown"


async def konto_nachsehen(name, konto, hole, umleitung):
    """Ein Name ohne Live-Raum: gibt es das Konto? -> (lage, neuer Name oder None).
    `umleitung(url)` liefert das Ziel der Umleitung, ohne ihr zu folgen."""
    lage = profil_lage(await hole(URL_PROFIL + name, None))
    neu = neuer_name(await umleitung(URL_KONTO + konto)) if lage == "weg" and konto else None
    return lage, (neu if neu and neu.lower() != _name(name) else None)
