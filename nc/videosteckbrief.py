"""nc.videosteckbrief — Masse, Dauer und Vorschaubild eines Uploads (bot-frei).

v5.43-W31. Telegram sieht sich ein Video nur bis rund 10 MB selbst an. Groessere
speichert es als 320x320 mit Dauer 0 und ohne Vorschau, wenn der Absender nichts
dazu sagt (tdlib/telegram-bot-api #127: `duration`, `width`, `height` und das
Vorschaubild „must be specified"; von anderen Bots mit 14 bis 23 MB gemessen).
Unsere Teile haben um die 45 MB, sie standen also als leere Kachel mit 0:00 im
Chat und wurden beim Abspielen teils verzerrt.
"""

import json
import logging
import os
import time

from nc import aufnahmechat as _chat
from nc import kindprozess as _kind
from nc import meldetakt as _takt
from nc.ffbuild import ff_cmd

log = logging.getLogger("TikTokBot")

KANTE = 320                     # Telegram: hoechstens 320 x 320 …
BILD_MAX = 200 * 1024           # … und unter 200 KB, JPEG
ZEITLIMIT_S = 30


def _fehlt(pfad, was, grund):
    laut, weg = _takt.melden("videosteckbrief", was, time.monotonic())
    if laut:
        log.warning("Upload %s: %s nicht feststellbar (%s) — das Video geht ohne diese "
                    "Angabe hinaus, Telegram zeigt dann eine leere Kachel.%s",
                    os.path.basename(pfad), was, grund, _takt.zusatz(weg))


async def _masse(pfad):
    """-> (breite, hoehe, sekunden), 0 heisst unbekannt."""
    rc, out, _err = await _kind.ausfuehren(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height:format=duration", "-of", "json", pfad],
        ZEITLIMIT_S, art="ffprobe")
    if rc == 0:
        d = json.loads(out or b"{}")
        bild = (d.get("streams") or [{}])[0]
        return (int(bild.get("width") or 0), int(bild.get("height") or 0),
                float((d.get("format") or {}).get("duration") or 0.0))
    # ffprobe gibt auf, wenn irgendein Decoder nicht aufgeht (v5.12.1); die
    # Eingangsbeschreibung von `ffmpeg -i` nennt die Masse trotzdem.
    _rc, _out, err = await _kind.ausfuehren(_chat.kopf_cmd(pfad), ZEITLIMIT_S, art="ffprobe")
    return _chat.kopf_masse((err or b"").decode("utf-8", "replace"))[:3]


async def _vorschau(pfad, sekunden) -> bytes:
    """Ein Schluesselbild als JPEG, das letzte VOR der Stelle (`-noaccurate_seek`).

    Nur Schluesselbilder dekodieren, sonst rechnete ffmpeg eine ganze GOP. Und
    nicht das naechste danach: in einem kurzen letzten Teil gibt es keines mehr.
    `-copyts`, weil das Bild sonst vor null laege und ffmpeg es wegliesse."""
    rc, out, err = await _kind.ausfuehren(
        ff_cmd(["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error",
                "-skip_frame", "nokey", "-noaccurate_seek", "-copyts",
                "-ss", "%.2f" % min(5.0, sekunden / 4), "-i", pfad,
                "-map", "0:v:0", "-frames:v", "1", "-vf",
                "scale=%d:%d:force_original_aspect_ratio=decrease" % (KANTE, KANTE),
                "-q:v", "5", "-c:v", "mjpeg", "-f", "image2pipe", "pipe:1"],
               threads=1, nice=_chat.NICE), ZEITLIMIT_S, art="ffmpeg-vorschau")
    if rc != 0 or not out:
        raise ValueError((err or b"").decode("utf-8", "replace").strip()[-160:] or "kein Bild")
    if len(out) >= BILD_MAX:
        raise ValueError("%d KB sind zu viel" % (len(out) // 1024))
    return out


async def lesen(pfad) -> dict:
    """{"width", "height", "duration", "thumbnail"} — nur, was feststeht.

    Wirft nicht: ein Video ohne Vorschau ist besser als keines."""
    aus = {}
    try:
        breite, hoehe, sekunden = await _masse(pfad)
        if breite > 0 and hoehe > 0:
            aus.update(width=breite, height=hoehe)
        if sekunden > 0:
            aus["duration"] = max(1, round(sekunden))
        if not aus:
            _fehlt(pfad, "Masse und Dauer", "keine lesbare Videospur")
            return aus
    except Exception as e:
        _fehlt(pfad, "Masse und Dauer", "%s: %s" % (type(e).__name__, e))
        return aus
    try:
        if "width" in aus:
            aus["thumbnail"] = await _vorschau(pfad, sekunden)
    except Exception as e:
        _fehlt(pfad, "das Vorschaubild", "%s: %s" % (type(e).__name__, e))
    return aus
