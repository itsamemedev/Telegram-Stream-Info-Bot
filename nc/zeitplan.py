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

from nc.textmore import _parse_iso

NACHLAUF_MIN = 15
_HHMM = re.compile(r"([01]\d|2[0-3]):([0-5]\d)")


def _angelegt(roh):
    """created_at (UTC-ISO) als naive Ortszeit; None, wenn unlesbar oder leer —
    dann gilt die Aufgabe als alt genug."""
    t = _parse_iso(str(roh or ""))
    return t.astimezone().replace(tzinfo=None) if t and t.tzinfo else t


def faellig(zeilen, jetzt, nachlauf_min=NACHLAUF_MIN):
    """[(zeile, tag)] — die faelligen Aufgaben und der Tag, fuer den sie gelten.

    `jetzt` ist die naive Ortszeit des Servers (so steht sie im Deck). Geprueft
    wird der Termin von heute UND von gestern: eine Aufgabe um 23:59 ist um
    00:02 noch von gestern. Der Tag gehoert ins last_run_date, nicht das
    heutige Datum — sonst fiele die Aufgabe heute Abend aus.

    Wer um 18:05 eine Aufgabe fuer 18:00 anlegt, meint morgen: ein Termin vor
    dem Anlegen zaehlt nicht."""
    aus = []
    for z in zeilen:
        m = _HHMM.fullmatch(str(z["at_hhmm"] or "").strip())
        if not m:
            continue
        for tage in (0, 1):
            tag = jetzt.date() - timedelta(days=tage)
            termin = datetime(tag.year, tag.month, tag.day, int(m[1]), int(m[2]))
            if not timedelta(0) <= jetzt - termin < timedelta(minutes=nachlauf_min):
                continue
            if str(z["last_run_date"] or "") >= tag.isoformat():
                continue
            neu = _angelegt(z["created_at"])
            if neu and neu > termin + timedelta(minutes=1):
                continue
            aus.append((z, tag.isoformat()))
    return aus
