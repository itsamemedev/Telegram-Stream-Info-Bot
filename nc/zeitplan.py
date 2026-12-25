"""nc.zeitplan — welche taegliche Aufgabe ist jetzt faellig? (bot-frei, rein)

v5.28. Die Schleife im Bot verglich die Uhrzeit der Aufgabe auf GLEICHHEIT mit
der laufenden Minute. Das haelt nur, solange in jeder Minute wirklich ein Blick
faellt. Er faellt nicht: ein Neustart (nach jedem Update) kostet samt der
Anlaufpause eine Minute und mehr, und der Event-Loop stand auf dieser Box schon
176 s. Lag die Minute in so einer Luecke, fiel die Ankuendigung fuer den ganzen
Tag aus — ohne Fehler, denn „keine Aufgabe faellig" ist der Normalfall.

Jetzt gilt ein Nachlauf: eine verpasste Aufgabe wird bis zu NACHLAUF_MIN
Minuten spaeter nachgeholt, genau einmal. Danach nicht mehr — „Stream startet
um 18 Uhr" um 23 Uhr zu verschicken waere schlimmer als gar nichts.
"""

import re
from datetime import datetime, timedelta

from nc import ortszeit

NACHLAUF_MIN = 15
_HHMM = re.compile(r"([01]\d|2[0-3]):([0-5]\d)")


def termin(tag, stunde, minute=0):
    """`stunde`:`minute` Ortszeit an diesem Tag als echter Zeitpunkt.

    v5.38: mit nackten Uhrzeiten zu rechnen geht an zwei Naechten im Jahr
    schief. 02:30 gibt es bei der Umstellung im Maerz nicht (gilt dann 03:30)
    und im Oktober zweimal (gilt das erste Mal)."""
    return datetime(tag.year, tag.month, tag.day, stunde, minute).astimezone()


def _jetzt(jetzt):
    """Ohne Angabe: jetzt. Ohne Zone: Ortszeit des Servers."""
    return (jetzt or datetime.now()).astimezone()


def faellig(zeilen, jetzt, nachlauf_min=NACHLAUF_MIN):
    """[(zeile, tag)] — die faelligen Aufgaben und der Tag, fuer den sie gelten.

    `jetzt` ist die Ortszeit des Servers (so steht sie im Deck). Geprueft
    wird der Termin von heute UND von gestern: eine Aufgabe um 23:59 ist um
    00:02 noch von gestern. Der Tag gehoert ins last_run_date, nicht das
    heutige Datum — sonst fiele die Aufgabe heute Abend aus.

    Wer um 18:05 eine Aufgabe fuer 18:00 anlegt, meint morgen: ein Termin vor
    dem Anlegen zaehlt nicht. Ist created_at unlesbar oder leer, gilt die
    Aufgabe als alt genug."""
    jetzt, aus = _jetzt(jetzt), []
    for z in zeilen:
        m = _HHMM.fullmatch(str(z["at_hhmm"] or "").strip())
        if not m:
            continue
        for tage in (0, 1):
            tag = jetzt.date() - timedelta(days=tage)
            wann = termin(tag, int(m[1]), int(m[2]))
            if not timedelta(0) <= jetzt - wann < timedelta(minutes=nachlauf_min):
                continue
            if str(z["last_run_date"] or "") >= tag.isoformat():
                continue
            neu = ortszeit.ort(z["created_at"])
            if neu and neu > wann + timedelta(minutes=1):
                continue
            aus.append((z, tag.isoformat()))
    return aus


# ── Einmal am Tag, einmal in der Woche (v5.38) ──────────────────────────────
#
# Tagesbericht und Sicherung rechneten „bis morgen um vier" als Differenz
# zweier nackter Uhrzeiten und schliefen so lange. Am 25.10. hatte der Tag 25
# Stunden: sie wachten um drei auf, liefen, sahen „vier Uhr kommt noch" und
# liefen noch einmal. Und wer den Bot um vier neu startete, hatte an dem Tag
# keine Sicherung — das Gleiche galt fuer den Wochenrueckblick, wenn Discord
# am Sonntagabend nicht da war. Deshalb steht jetzt in der Datenbank, welcher
# Lauf schon war, und gerechnet wird mit echten Zeitpunkten.

def letzter_termin(stunde, jetzt=None, wochentag=None):
    """Der juengste Termin, der nicht in der Zukunft liegt. `wochentag`
    0 = Montag; ohne ihn gilt jeder Tag."""
    jetzt = _jetzt(jetzt)
    for zurueck in range(8):
        tag = jetzt.date() - timedelta(days=zurueck)
        if wochentag is not None and tag.weekday() != wochentag:
            continue
        wann = termin(tag, stunde)
        if wann <= jetzt:
            return wann
    raise ValueError("wochentag %r gibt es nicht" % (wochentag,))


def wochenlauf(stunde, wochentag, gemerkt, muster="%Y-W%W", nachlauf_h=24, jetzt=None) -> str:
    """Schluessel der Woche, fuer die der Lauf noch aussteht („" = keiner).

    Der Schluessel haengt am Termin, nicht am heutigen Tag: am Montag
    nachgeholt gehoert der Rueckblick noch zur alten Woche. Ohne Merker
    (frische Installation) zaehlt nur der Tag selbst."""
    jetzt = _jetzt(jetzt)
    wann = letzter_termin(stunde, jetzt, wochentag)
    schluessel = wann.strftime(muster)
    los = (gemerkt != schluessel and jetzt - wann < timedelta(hours=nachlauf_h)
           and (bool(gemerkt) or jetzt.date() == wann.date()))
    return schluessel if los else ""


def tageslauf(stunde, merker, nachlauf_h, versuche=2, jetzt=None):
    """(tag, warte_s): fuer welchen Tag jetzt zu laufen ist („" = gar nicht),
    und in wie vielen Sekunden wieder nachzusehen ist.

    `merker` ist {"tag", "n", "fertig"} aus der Datenbank. Ein Lauf, der
    nicht fertig wurde (Fehler, Neustart mittendrin), wird wiederholt, aber
    hoechstens `versuche`-mal am Tag: eine Sicherung, die den Prozess
    umbringt, liefe sonst nach jedem Neustart wieder an. Ohne Merker (erster
    Start mit dieser Fassung) wird nichts von heute frueh nachgeholt.

    Nachgesehen wird spaetestens alle 15 Minuten. Der Schlaf misst die
    Laufzeit, der Termin haengt an der Wanduhr — geht die eine nach, waere ein
    Schlaf bis morgen um vier um genau diesen Betrag daneben."""
    jetzt = _jetzt(jetzt)
    m = merker if isinstance(merker, dict) else {}
    wann = letzter_termin(stunde, jetzt)
    tag = wann.date().isoformat()
    war = str(m.get("tag") or "")
    offen = war != tag or (not m.get("fertig") and int(m.get("n") or 0) < versuche)
    frist = timedelta(hours=nachlauf_h) if war else timedelta(minutes=NACHLAUF_MIN)
    los = offen and jetzt - wann < frist
    naechster = termin(wann.date() + timedelta(days=1), stunde)
    return (tag if los else ""), min(900.0, max(1.0, (naechster - jetzt).total_seconds()))


def naechster_versuch(merker, tag) -> dict:
    """Der Merker, mit dem ein Lauf beginnt."""
    m = merker if isinstance(merker, dict) and merker.get("tag") == tag else {}
    return {"tag": tag, "n": int(m.get("n") or 0) + 1, "fertig": False}
