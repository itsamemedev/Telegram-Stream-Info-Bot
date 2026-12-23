"""nc.ausschnitt — v5.31-W19: eineinhalb Minuten einer Aufnahme zum Ansehen.

Die Suche findet eine Stelle, und dann will man sie sehen. `<video
src="/download/7#t=5400">` waere der naheliegende Weg und ist der falsche:
eine frische Aufnahme ist fragmentiert (nc/reccmd.py, sie uebersteht damit
einen Absturz), und einer fragmentierten Datei fehlt das Verzeichnis, in dem
der Browser nachsieht. Gemessen mit einem gedrosselten Server: aus einer
umgeschriebenen Datei laedt Chromium 0,8 MB und springt nach 0,3 s, aus der
fragmentierten laedt es ALLES bis zur Stelle. Bei 2 GB durch einen SSH-Tunnel
sind das Minuten.

Deshalb schneidet ffmpeg den Ausschnitt heraus, als Kopie ohne Neukodieren:
0,4 s fuer eine Minute aus einer 2,8-GB-Datei, bei Sekunde 30 wie bei Sekunde
1100. Uebertragen wird nur, was angesehen wird.

Die Ausschnitte liegen im Aufnahmeordner unter `.ausschnitte`, hoechstens
BEHALTEN Stueck; der Browser holt sie in mehreren Anfragen, deshalb reicht
kein Durchreichen von stdout. Namen entstehen nur aus zwei Ganzzahlen.
"""

import os
import threading

from nc.ffbuild import ff_cmd

ORDNER = ".ausschnitte"
DAUER_S = 90
VORLAUF_S = 5            # so weit vor der Fundstelle beginnt der Ausschnitt
BEHALTEN = 6
ZEITLIMIT_S = 30

# Einer nach dem anderen: wer schnell durch die Treffer klickt, startet sonst
# zehn ffmpeg nebeneinander auf einer Box, die gerade sendet.
SPERRE = threading.Lock()


def beginn(um) -> int:
    """Ab welcher Sekunde der Datei der Ausschnitt zur Fundstelle `um` laeuft."""
    return max(0, int(um) - VORLAUF_S)


def ordner(recordings_dir) -> str:
    return os.path.join(os.path.abspath(recordings_dir), ORDNER)


def ziel(recordings_dir, recording_id, ab) -> str:
    return os.path.join(ordner(recordings_dir), "%d_%d.mp4" % (int(recording_id), int(ab)))


def cmd(quelle, ab, nach) -> list:
    """`-ss` vor `-i`: ffmpeg springt, statt bis dorthin zu lesen. Als Kopie
    beginnt das Bild am Keyframe davor."""
    return ff_cmd(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostats", "-y",
                   "-ss", str(int(ab)), "-i", quelle, "-t", str(DAUER_S),
                   "-map", "0:v:0?", "-map", "0:a:0?", "-c", "copy",
                   "-movflags", "+faststart", nach], threads=1, nice=5)


def aufraeumen(verz, behalten=BEHALTEN) -> int:
    """Nur die juengsten behalten. -> Zahl der entfernten Dateien."""
    dateien = [os.path.join(verz, n) for n in os.listdir(verz)]
    dateien.sort(key=os.path.getmtime, reverse=True)
    for p in dateien[behalten:]:
        os.remove(p)
    return len(dateien[behalten:])


def vergessen(recordings_dir, recording_id) -> int:
    """Mit der Aufnahme gehen auch ihre Ausschnitte (nc/retention.loeschen)."""
    verz = ordner(recordings_dir)
    da = os.listdir(verz) if os.path.isdir(verz) else []
    weg = [n for n in da if n.startswith("%d_" % int(recording_id))]
    for n in weg:
        os.remove(os.path.join(verz, n))
    return len(weg)
