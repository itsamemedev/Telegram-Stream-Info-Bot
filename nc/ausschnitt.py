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
kein Durchreichen von stdout. Namen entstehen nur aus Ganzzahlen.

v5.32-W20: derselbe Ausschnitt geht auch als Clip an Telegram (nc/fundclip.py).
"""

import logging
import math
import os
import re
import threading

from nc import kindprozess as _kind
from nc import sicherpfad as _sicherpfad
from nc.ffbuild import ff_cmd

log = logging.getLogger("TikTokBot")


def _t(text):
    """Markiert Benutzertext fuer tools/i18n_extract.py; uebersetzt wird beim
    Gebrauch — die Sprache steht erst je Anfrage fest."""
    return text


ORDNER = ".ausschnitte"
DAUER_S = 90
VORLAUF_S = 5            # so weit vor der Fundstelle beginnt der Ausschnitt
BEHALTEN = 6
ZEITLIMIT_S = 30
VERSAND = ".clip."       # im Namen einer Datei, die nc/fundclip.py verschickt
KLEIN = 1024             # so wenig Bytes sind ein leerer Container, kein Bild

NICHT_DA = _t("Aufnahme nicht gefunden")
DRAUSSEN = _t("Datei liegt ausserhalb des Aufnahmeordners")
KEINE_DATEI = _t("Datei liegt nicht auf der Platte")
KEIN_BILD = _t("An dieser Stelle liefert die Datei kein Bild")
ZU_ENDE = _t("Die Aufnahme ist an dieser Stelle schon zu Ende")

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


class GehtNicht(Exception):
    """Ein Grund, den der Mensch vor dem Knopf lesen soll. `status` gilt fuer
    HTTP, `mehr` ist, was eine Gegenseite dazu sagte (unuebersetzt)."""

    def __init__(self, grund, status=502, mehr=""):
        super().__init__(grund)
        self.grund, self.status, self.mehr = grund, status, mehr


def quelle_von(rec, wurzel) -> str:
    """Die Datei der Aufnahme oder GehtNicht. Der Pfad kommt aus der Datenbank;
    dieselbe Grenze wie bei /download."""
    if not rec or rec["deleted_at"] or not rec["filepath"]:
        raise GehtNicht(NICHT_DA, 404)
    if not _sicherpfad.unter(wurzel, rec["filepath"]):
        raise GehtNicht(DRAUSSEN, 403)
    if not os.path.isfile(rec["filepath"]):
        raise GehtNicht(KEINE_DATEI, 404)
    return rec["filepath"]


def cmd(quelle, ab, nach, dauer=DAUER_S) -> list:
    """`-ss` vor `-i`: ffmpeg springt, statt bis dorthin zu lesen. Als Kopie
    beginnt das Bild am Keyframe davor. Stufe `info`, weil dort die Laenge der
    Quelle steht (_laenge)."""
    return ff_cmd(["ffmpeg", "-hide_banner", "-loglevel", "info", "-nostats", "-y",
                   "-ss", str(int(ab)), "-i", quelle, "-t", str(int(dauer)),
                   "-map", "0:v:0?", "-map", "0:a:0?", "-c", "copy",
                   "-movflags", "+faststart", nach], threads=1, nice=5)


def _laenge(meldungen) -> float:
    """Sekunden der Quelle aus dem, was ffmpeg beim Oeffnen sagt; unbekannt
    ist unendlich. Die Datenbank kennt nur die Wanduhr, und die laeuft auch,
    waehrend ein Stream steht."""
    m = re.search(rb"Duration: (\d+):(\d+):([\d.]+)", meldungen or b"")
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else math.inf


async def schneiden(quelle, ab, nach, dauer=DAUER_S):
    """Schreibt `nach` ganz oder gar nicht; GehtNicht, wenn kein Bild kam."""
    os.makedirs(os.path.dirname(nach), exist_ok=True)
    halb = nach + ".halb.mp4"           # fertig heisst ganz: erst dann der Name
    try:
        rc, _aus, err = await _kind.ausfuehren(cmd(quelle, ab, halb, dauer), ZEITLIMIT_S,
                                               art="ffmpeg-ausschnitt")
        if ab >= _laenge(err):
            # Hinter dem Ende springt ffmpeg auf den letzten Keyframe und
            # liefert zwei Sekunden Schluss, als waeren sie die Fundstelle.
            raise GehtNicht(ZU_ENDE, 404)
        if rc != 0 or not os.path.isfile(halb) or os.path.getsize(halb) <= KLEIN:
            log.warning("Ausschnitt aus %s ab %ds: rc=%s %s", os.path.basename(quelle), ab, rc,
                        (err or b"")[-300:].decode("utf-8", "replace"))
            raise GehtNicht(KEIN_BILD)
        os.replace(halb, nach)
    finally:
        if os.path.exists(halb):
            os.remove(halb)


def aufraeumen(verz, behalten=BEHALTEN) -> int:
    """Nur die juengsten behalten. -> Zahl der entfernten Dateien. Ein Clip im
    Versand (VERSAND im Namen) zaehlt nicht: er wird gerade hochgeladen."""
    dateien = [os.path.join(verz, n) for n in os.listdir(verz) if VERSAND not in n]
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
