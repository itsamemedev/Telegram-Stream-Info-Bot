"""nc.aufnahmefenster — geplante Aufnahmefenster: „Fr 20:00, 60 min". (bot-frei)

v5.38. Das Deck nahm solche Fenster seit v37 an, bestaetigte sie und zeigte sie
in einer Liste. Ausgewertet hat sie nie jemand: es gab keine Stelle im Bot, die
sie las. Jetzt fragt `bot._aufnahmefenster_loop` hier jede Minute, was offen ist.

Gemeint ist, wen der Bot sonst NICHT aufnimmt. Wer verfolgt wird, laeuft ohnehin
ueber den Aufnahme-Worker; ein zweiter Prozess an derselben Quelle waere eine
doppelte Datei.
"""

from datetime import timedelta

from nc import cfgstore, koerper, ortszeit, zeitplan
from nc.dbwrap import db_conn

SCHLUESSEL = "scheduled_recordings"
DAUER_MAX_MIN = 12 * 60
REST_MIN_S = 30             # darunter lohnt kein Prozessstart mehr


def eintrag(daten, nutzer, kennung) -> dict:
    """Aus dem Anfragekoerper; ein falsches Feld wirft koerper.FeldFalsch (400).
    Bis v5.37 wurde aus Stunde 25 still 1 Uhr und aus Wochentag 7 Montag."""
    return {"id": kennung, "username": nutzer,
            "weekday": koerper.ganzzahl(daten, "weekday", 0, 0, 6),
            "hour": koerper.ganzzahl(daten, "hour", 20, 0, 23),
            "duration_min": koerper.ganzzahl(daten, "duration_min", 60, 1, DAUER_MAX_MIN)}


def _werte(z):
    """(wochentag, stunde, dauer) aus der Datenbank — alte Zeilen sind ungeprueft."""
    return (int(z["weekday"]) % 7, int(z["hour"]) % 24,
            timedelta(minutes=max(1, min(int(z["duration_min"]), DAUER_MAX_MIN))))


def lage(z, jetzt=None) -> dict:
    """{"rest_s", "naechstes"}: wie lange das Fenster noch offen ist (0 = zu)
    und wann das naechste beginnt. Der Beginn gilt in Ortszeit, die Dauer als
    verstrichene Zeit — ein Fenster ueber Mitternacht gehoert zum Vortag."""
    tag, stunde, dauer = _werte(z)
    jetzt = ortszeit.ort(jetzt) if jetzt else ortszeit.jetzt()
    beginn = zeitplan.letzter_termin(stunde, jetzt, tag)
    rest = (beginn + dauer - jetzt).total_seconds()
    return {"rest_s": max(0, int(rest)),
            "naechstes": zeitplan.termin(beginn.date() + timedelta(days=7), stunde)}


def offen(zeilen, jetzt=None) -> dict:
    """{nutzer: rest_s} der gerade offenen Fenster; bei zwei Fenstern das laengere.

    „Eule" und „eule" sind derselbe Kanal. Als zwei Eintraege starteten sie in
    einer Runde zwei Aufnahmen, denn versorgt() sieht die erste noch nicht."""
    schreibweise, aus = {}, {}
    for z in zeilen:
        rest = lage(z, jetzt)["rest_s"]
        if rest >= REST_MIN_S:
            wer = schreibweise.setdefault(z["username"].lower(), z["username"])
            aus[wer] = max(rest, aus.get(wer, 0))
    return aus


def umbenennen(alt, neu):
    """v5.41-W29: das Konto heisst jetzt `neu`; seine Fenster ziehen mit."""
    def _mit(zeilen):
        return [dict(z, username=neu) if isinstance(z, dict)
                and str(z.get("username") or "").lower() == alt.lower() else z for z in zeilen]
    if alt.lower() in {str(z.get("username") or "").lower() for z in cfgstore.lesen(SCHLUESSEL, []) or []
                       if isinstance(z, dict)}:
        cfgstore.aendern(SCHLUESSEL, _mit, fehlt=[], art=list)


def versorgt(nutzer) -> bool:
    """Nimmt den schon jemand auf? Ein nicht pausiertes Tracking tut es von
    selbst, sonst zaehlt, was gerade laeuft."""
    with db_conn() as conn:
        a = conn.execute("SELECT COUNT(*) AS n FROM trackings WHERE LOWER(username)=LOWER(?) "
                         "AND (recording=1 OR paused=0)", (nutzer,)).fetchone()["n"]
        b = conn.execute("SELECT COUNT(*) AS n FROM manual_recordings WHERE LOWER(username)=LOWER(?) "
                         "AND status IN ('starting','running')", (nutzer,)).fetchone()["n"]
    return bool(a or b)


def dran(jetzt=None) -> dict:
    """offen(), ohne die schon versorgten. Ein Datenbankfehler fliegt durch."""
    faellig = offen(cfgstore.lesen(SCHLUESSEL, []) or [], jetzt)
    return {u: rest for u, rest in faellig.items() if not versorgt(u)}


def uebersicht(zeilen) -> list:
    """Fuers Deck: jeder Eintrag mit naechstem Beginn und ob er etwas bewirkt."""
    aus = []
    for z in zeilen:
        l = lage(z)
        aus.append({**z, "offen": l["rest_s"] > 0, "naechstes": ortszeit.iso(l["naechstes"]),
                    "versorgt": versorgt(z["username"])})
    return aus
