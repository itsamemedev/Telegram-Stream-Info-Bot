"""nc.ortszeit — eine Uhr fuer alles, was ein Mensch liest oder eingibt. (bot-frei)

v5.38. Gespeichert wird ueberall UTC mit Versatz („2026-12-25T04:39:33+00:00"),
und das bleibt so. Gezeigt, eingegeben und in Tage geteilt wird in Ortszeit. Bis
hier tat das jede Stelle fuer sich, und auf einem Server in Berliner Zeit ging
das an fuenf Stellen verschieden schief:

* Rund 35 Antworten schnitten den Stempel auf 19 Zeichen und damit den Versatz
  ab. Das Deck zeigte UTC als Ortszeit, und aus „vor 5 min" wurde „vor 1 h".
* Der Alarm „Hohe Fehlerrate" las die Ortszeit im Log als UTC und zaehlte
  zwei Stunden (im Sommer drei) als „die letzte Stunde".
* Auswertungen nach Stunde und Wochentag rechneten in UTC und schrieben „Uhr"
  dahinter.
* „Heute" begann um ein Uhr nachts, im Sommer um zwei.
* Tagesbericht und Sicherung liefen bei der Umstellung im Herbst doppelt
  (nc/zeitplan.py).

Welche Zone gilt: ZEITZONE (Deck oder .env), sonst die des Servers. Sie gilt
fuer den ganzen Prozess, auch fuers Log und fuer ffmpeg.
"""

import logging
import os
import re
import time
from datetime import date, datetime, timedelta, timezone

log = logging.getLogger("TikTokBot")

_LOGZEIT = re.compile(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}:\d{2})")
_TAGE = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")


# ── Welche Zone ─────────────────────────────────────────────────────────────

def einrichten() -> str:
    """ZEITZONE auf den Prozess anwenden, direkt nach dem Laden der .env.
    Rueckgabe: der Name der Zone, die danach gilt.

    Ein falscher Name laesst die Zone des Servers stehen und sagt es: die
    C-Bibliothek naehme ihn an und rechnete ohne ein Wort in UTC."""
    wunsch = (os.getenv("ZEITZONE", "") or "").strip()
    if wunsch and hasattr(time, "tzset"):
        vorher = os.environ.get("TZ")
        try:
            from zoneinfo import ZoneInfo
            soll = datetime.now(ZoneInfo(wunsch)).utcoffset()
            os.environ["TZ"] = wunsch
            time.tzset()
            if datetime.now().astimezone().utcoffset() != soll:
                raise ValueError("die Systembibliothek kennt sie nicht (Paket tzdata)")
        except Exception as e:  # noqa: BLE001 — falscher Name, fehlende Zonendaten
            if vorher is None:
                os.environ.pop("TZ", None)
            else:
                os.environ["TZ"] = vorher
            time.tzset()
            log.error("ZEITZONE=%s gilt nicht (%s: %s) — es bleibt bei %s. Gueltig sind Namen "
                      "wie Europe/Berlin, Europe/Vienna oder UTC.", wunsch, type(e).__name__, e, name())
    return name()


def name() -> str:
    """„Europe/Berlin" — oder das Kuerzel, wenn das System keinen Namen nennt."""
    aus = (os.environ.get("TZ") or "").lstrip(":")
    if not aus:
        pfad = os.path.realpath("/etc/localtime")
        aus = pfad.split("zoneinfo/", 1)[1] if "zoneinfo/" in pfad else ""
    return aus or time.strftime("%Z") or "UTC"


def lage() -> dict:
    """Fuer /healthz und das Deck: welche Uhr hier gilt."""
    j = jetzt()
    return {"zone": name(), "uhr": j.strftime("%H:%M"),
            "versatz_min": int(j.utcoffset().total_seconds() // 60)}


# ── Lesen und zeigen ────────────────────────────────────────────────────────

def parse_iso(s):
    """Robustes ISO-8601-Parsing (mit 'Z'/Offset/Mikrosekunden). None bei Fehler."""
    if not s or not isinstance(s, str):
        return None
    t = s.strip().replace("Z", "+00:00")
    for versuch in (t, t[:19]):          # hinten Muell: Datum und Sekunden genuegen
        try:
            return datetime.fromisoformat(versuch)
        except ValueError:
            continue
    return None


def ort(wert):
    """Zeitstempel (ISO-Text, Unixzeit, datetime) als Ortszeit mit Versatz.

    Ohne Versatz gilt UTC, denn so speichert die Datenbank. None heisst „kein
    lesbarer Zeitpunkt" — jede Anzeige hier unten macht daraus Text."""
    d = None
    if isinstance(wert, datetime):
        d = wert
    elif isinstance(wert, (int, float)) and not isinstance(wert, bool):
        d = datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=wert)
    else:
        d = parse_iso(wert)
    if d is not None and d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    try:
        d = d.astimezone() if d is not None else None
    except (OverflowError, ValueError, OSError):
        d = None                    # „0001-01-01" schreiben manche Dienste fuer „nie"
    return d


def iso(wert) -> str:
    """Fuer eine Antwort an den Browser: „2026-12-25T05:39:33+01:00".

    Der Versatz bleibt dran — ohne ihn haelt `new Date()` UTC fuer Ortszeit.
    Was sich nicht lesen laesst, geht unveraendert durch: es soll auffallen."""
    d = ort(wert)
    return d.isoformat(timespec="seconds") if d is not None else str(wert or "")


def text(wert, form="%d.%m.%Y %H:%M") -> str:
    """Fuer Telegram, Discord und die KI: „25.12.2026 05:39"."""
    d = ort(wert)
    return d.strftime(form) if d is not None else str(wert or "")


def jetzt() -> datetime:
    """Jetzt, in Ortszeit und mit Versatz."""
    return datetime.now().astimezone()


def uhr() -> str:
    """„05:39:33 CET" — die Zone steht dabei, wer woanders sitzt, liest mit."""
    return jetzt().strftime("%H:%M:%S %Z")


def satz() -> str:
    """Damit die KI weiss, welcher Tag ist. Ohne diese Zeile erfand sie auf
    „Wie spaet ist es?" eine Uhrzeit und hielt das Jahr ihres Trainings fuer
    das laufende."""
    j = jetzt()
    return "Jetzt ist %s, %s Uhr (%s)." % (_TAGE[j.weekday()], j.strftime("%d.%m.%Y, %H:%M"), name())


def logzeit(zeile):
    """Zeitpunkt am Anfang einer Logzeile — geschrieben wird sie in Ortszeit.
    None: die Zeile faengt mit keinem Stempel an (Traceback)."""
    m = _LOGZEIT.match(zeile or "")
    d = None
    if m:
        try:
            d = datetime.fromisoformat("%sT%s" % m.groups()).astimezone()
        except ValueError:          # „2026-13-45 99:00:00" steht in einer fremden Zeile
            d = None
    return d


# ── Tage ────────────────────────────────────────────────────────────────────

def tag(wert=None) -> str:
    """„2026-12-25": der Kalendertag, zu dem ein Zeitpunkt gehoert; ohne Wert
    heute. Unlesbares gehoert zu keinem Tag."""
    d = jetzt() if wert is None else ort(wert)
    return d.date().isoformat() if d is not None else ""


def beginn(t) -> datetime:
    """Mitternacht Ortszeit am Tag `t` (date oder „2026-12-25"). Ein falsches
    Datum wirft ValueError — ein Filter, der es schluckte, zeigte alles."""
    d = t if isinstance(t, date) else date.fromisoformat(str(t).strip()[:10])
    return datetime(d.year, d.month, d.day).astimezone()


def grenze(t) -> str:
    """Derselbe Zeitpunkt, wie ihn die Datenbank vergleicht (UTC-ISO)."""
    return beginn(t).astimezone(timezone.utc).isoformat()


def danach(t) -> str:
    """grenze() des Folgetags: die offene Obergrenze eines Tags. Nicht „plus 24
    Stunden" — zweimal im Jahr hat ein Tag 23 oder 25."""
    return grenze(beginn(t).date() + timedelta(days=1))


def tage(n, bis_zu=None):
    """[(tag, von, bis)] der letzten n Kalendertage, aeltester zuerst."""
    heute = (jetzt() if bis_zu is None else ort(bis_zu)).date()
    aus = [heute - timedelta(days=i) for i in range(n - 1, -1, -1)]
    return [(d.isoformat(), grenze(d), danach(d)) for d in aus]


def stunde_aus_utc(h) -> int:
    """Ortsstunde zu einer UTC-Stunde, mit dem heutigen Versatz. Das Brain
    lernt und rechnet in UTC; gezeigt und gesprochen wird Ortszeit."""
    return datetime.now(timezone.utc).replace(hour=int(h) % 24, minute=0).astimezone().hour
