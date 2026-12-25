"""nc.staffel — die naechste Aufnahme laeuft, bevor die alte endet. (bot-frei)

v5.39. Die Adresse eines TikTok-Streams gilt rund 30 Minuten, und eine Datei hat
eine Hoechstdauer. An jeder solchen Grenze beendete der Bot die Aufnahme und
startete danach die naechste. Gemessen am echten Prozess (Wanduhr im Bild)
fehlten dabei jedes Mal 4 bis 5 s beim Tracking, bis zu 60 s bei einem geplanten
Fenster, und eine Aufnahme aus dem Deck hoerte an der Grenze ganz auf.

Jetzt uebergibt die alte an die neue wie beim Staffellauf: die Nachfolgerin
startet, solange die alte noch aufnimmt, und erst wenn ihre Datei waechst, endet
die alte. Beide Dateien tragen dann ein paar Sekunden doppelt; beim
Zusammenfuegen schneidet nc/naht.py sie wieder heraus. Bringt die Nachfolgerin
nichts, bleibt alles, wie es ohne Uebergabe war.

Hier steht nur, WANN uebergeben wird und woran man erkennt, dass die neue
Aufnahme wirklich schreibt. Sperre, Prozess und Datenbank fuehrt der Bot.
"""

import asyncio
import os
import time

VORLAUF_S = 45          # so lange vor der Hoechstdauer beginnt die Uebergabe
RESERVE_S = 10          # so lange vor dem Ende der Adresse muss sie fertig sein
DATEN_FRIST_S = 30      # so lange darf es bis zu den ersten Daten dauern
VERSUCHE = 2
PAUSE_S = 10            # zwischen zwei Versuchen
REST_MIN_S = 30         # fuer weniger lohnt keine neue Datei
# Mehr als der Kopf einer MP4 (rund 1,5 KB, der steht sofort da) und weniger als
# das erste Fragment (2 s) selbst eines reinen Ton-Streams mit 64 kbit/s.
DATEN_MIN = 8192


def plan(jetzt, beginn, hoechstens_s, ablauf, marge_s, ende=None):
    """-> (start, frist, grund): ab wann die Nachfolgerin starten soll, bis wann
    sie uebernommen haben muss, und warum. Alles in Sekunden seit 1970.

    grund "ablauf": die Adresse laeuft ab, bevor die Datei voll ist.
    grund "laenge": die Datei ist voll, die Aufnahme soll aber weitergehen.
    grund "": diese Datei reicht bis zum Schluss, es gibt nichts zu uebergeben.

    `ende` ist das Ende der ganzen Aufnahme (Fenster, Knopf im Deck); None heisst
    „solange gesendet wird"."""
    voll = beginn + hoechstens_s
    schluss = voll if ende is None else min(voll, ende)
    if ablauf and ablauf < schluss:
        return max(jetzt + 5, ablauf - marge_s), ablauf - RESERVE_S, "ablauf"
    if ende is not None and ende - voll < REST_MIN_S:
        return 0.0, 0.0, ""
    return max(jetzt + 5, voll - min(VORLAUF_S, hoechstens_s / 2)), voll - 5, "laenge"


def hat_daten(datei) -> bool:
    return os.path.isfile(datei) and os.path.getsize(datei) >= DATEN_MIN


async def wartet_auf_daten(proc, datei, bis, takt_s=0.25) -> bool:
    """Schreibt die neue Aufnahme? False, wenn ihr Prozess endet oder `bis`
    (Sekunden seit 1970) vorbei ist. Ein laufender Prozess allein sagt nichts:
    ffmpeg wartet auch auf eine Quelle, die nie etwas schickt."""
    while not hat_daten(datei):
        if proc.returncode is not None or time.time() >= bis:
            return False
        await asyncio.sleep(takt_s)
    return proc.returncode is None


async def uebergeben(alt, start, frist, versuch) -> bool:
    """Wartet bis `start` und ruft dann `versuch(bis)`, hoechstens VERSUCHE-mal.

    `versuch` startet die Nachfolgerin und uebernimmt; er liefert True, wenn sie
    laeuft. Endet die alte Aufnahme inzwischen von selbst, faengt kein neuer
    Versuch mehr an: dann ist es kein Wechsel mehr, sondern ein Ende."""
    await asyncio.sleep(max(0.0, start - time.time()))
    for nr in range(VERSUCHE):
        if nr:
            await asyncio.sleep(PAUSE_S)
        rest = frist - time.time()
        if alt.returncode is not None or rest < 5:
            return False
        if await versuch(time.time() + min(DATEN_FRIST_S, rest)):
            return True
    return False
