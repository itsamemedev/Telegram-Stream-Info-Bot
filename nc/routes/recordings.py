"""nc.routes.recordings — die Aufnahmen-Routen als Flask-Blueprint.

Welle 2 der Zerlegung (v4.0-W106, siehe docs/MODULARISIERUNG.md): 34 Routen und
fuenf Helfer, die ausschliesslich diese Routen benutzen, verbatim aus bot.py
geloest. Der Monolith registriert das Blueprint nur noch.

Warum Blueprints hier verhaltensneutral sind: die Pfade stehen woertlich in den
Dekoratoren (kein url_prefix), und im ganzen Projekt gibt es KEIN einziges
url_for() — das Dashboard spricht /api/... als Zeichenkette an. Damit ist die
einzige Aenderung der Endpunkt-NAME (api_recordings_list ->
recordings.api_recordings_list), und den liest niemand.

Was bewusst NICHT mitgewandert ist:
  * Die app-weiten Hooks (before_request/after_request/errorhandler) bleiben auf
    der App. Als Blueprint-Hook wuerden sie nur noch fuer dieses Blueprint
    gelten — eine stille Verhaltensaenderung, genau die Sorte, die niemand
    bemerkt.
  * trigger_manual_recording und stop_manual_recording bleiben im Bot: das
    erste haengt am Recorder-Kern (_spawn, build_recording_cmd), und beide
    teilen sich das Dict _MANUAL_RECORDINGS. Geteilten veraenderlichen Zustand
    ueber zwei Module zu verteilen waere ein Rueckschritt, kein Fortschritt.

Alles, was der Monolith weiterhin bereitstellen muss, kommt ueber nc.ctx —
nicht ueber einen Import aus bot.py. Die Architektur-Grenze haelt.
"""

import asyncio
import json
import os
import shutil
import signal as _signal_mod
import subprocess
import threading
import time as _time
from datetime import datetime, timezone
from typing import Optional

from flask import Blueprint, jsonify, request
from nc import ortszeit
from nc import koerper as _nc_koerper   # v5.20: Feldtypen -> 400 statt 500

from nc import ctx as _ctx
from nc import recdb
from nc import i18n as _nc_i18n
from nc import inspectcache as _nc_inspectcache
from nc import fehlertext as _nc_fehlertext
from nc import ffbuild as _nc_ffbuild
from nc import meldetakt as _takt            # v4.2-W91: laut werden, ohne zu fluten
from nc import naht as _naht
from nc import raumsperre as _raumsperre      # v5.43: der Vermerk im Dateinamen
from nc import aufnahmesitzung as _sitzung   # v4.2-W44: die Sitzungs-Rechnung, bot-frei
from nc.dbwrap import db_conn
from nc import retention as _nc_retention   # v5.21: EINE Loeschschleife fuer beide Retentionen
from nc import stats as _nc_stats             # v5.10-W207: Tageszaehlung, geteilt mit dem Leitstand
from nc import trackingdb as _nc_trackingdb   # v4.0-W117: Tags direkt statt ueber nc.ctx
from nc import videoteil as _nc_videoteil     # AUF-2: Teil-Reste exakt + laufender Versand
from nc.archive import compute_recording_fingerprint, _retention_match
from nc.archive import RegelUngueltig, RETENTION_TAGE_MAX
from nc.ffdiag import _rec_quality
from nc.notes import add_annotation, set_recording_note, toggle_bookmark
from nc.recdiag import disconnect_analysis as _rd_analysis, url_refresh_stats as _rd_refresh
from nc.scoring import compute_quality_score

bp = Blueprint("recordings", __name__)


def _fehler_text(e, wo=""):
    """v4.1-W30: der Wortlaut geht ins Log, nach aussen die gesaeuberte
       Fassung — ohne Pfade, ohne Zugangsdaten, gekuerzt. Siehe
       nc/fehlertext.py, dort steht auch, warum nicht einfach "interner
       Fehler"."""
    return _nc_fehlertext.nach_aussen(e, wo)

def _t(s, **kw):
    """v4.1-W20: an der Quelle uebersetzen. Diese Texte erreichen das DOM
       meist verkettet ("Fehler: " + error) — ein Katalogeintrag fuer den
       blossen Text traefe dort nie."""
    # v5.20: Platzhalter setzt nc.i18n.t NACH der Uebersetzung ein — ohne
    # **kw starb jeder Satz mit {feld}/{max} als TypeError (500).
    return _nc_i18n.t(s, **kw)



def _c():
    """Kurzform fuer den Laufzeitkontext. Bewusst ein Aufruf und keine
       Modul-Konstante: der Kontext wird erst beim Bot-Start gefuellt, ein
       Import-Zeit-Zugriff waere immer None."""
    return _ctx.get()


class _LazyLog:
    """Leitet log.info/warning/error an den Bot-Logger weiter, ohne ihn beim
       Import einzufrieren. Damit bleiben die verschobenen Rumpfe woertlich."""

    def __getattr__(self, name):
        return getattr(_c().log, name)


log = _LazyLog()


def _arg_int(*a, **kw):
    return _c().arg_int(*a, **kw)


def log_event(*a, **kw):
    return _c().log_event(*a, **kw)


def _blind(kanal: str, grund: str, abhilfe: str = "", datei: str = ""):
    """Einen leeren Rueckgabewert MELDEN, statt ihn zu verschweigen.

    v4.2-W91. Drei Helfer dieses Moduls hatten zusammen 14 Ausgaenge mit
    `return None` — vier davon ganz ohne Zeile, die uebrigen auf `log.debug`.
    Fuer den Betreiber ist ein Fehlerpfad auf `debug` dasselbe wie `pass`:
    die Wellenform bleibt leer, die Analyse fehlt, und im Log steht nichts.
    Genau dieses Bild hat er am 13.09. fuer den Resolver gemeldet.

    Auf `warning` heben allein genuegt nicht: `ffprobe_inspect` laeuft pro
    Aufnahme und die Wellenform pro Aufruf im Deck. Deshalb dieselbe Drossel
    wie dort (`nc.meldetakt`): erste Meldung sofort, ein WECHSEL des Grundes
    sofort — dass aus "ffprobe fehlt" ein "Zeitueberschreitung" geworden
    ist, ist die eigentliche Nachricht —, sonst hoechstens alle 15 Minuten
    mit der Zahl der verschluckten Faelle.

    Der Schluessel ist der Kanal, nicht die Datei: bei 200 Aufnahmen
    drosselt ein Schluessel je Datei gar nichts.
    """
    laut, unterdrueckt = _takt.melden(kanal, grund, _time.time())
    if not laut:
        return
    text = "%s: %s" % (kanal, grund)
    if datei:
        text += " (%s)" % os.path.basename(datei)
    if abhilfe:
        text += " — " + abhilfe
    text += _takt.zusatz(unterdrueckt)
    log.warning(text)


async def ffprobe_inspect(filepath: str) -> Optional[dict]:
    """ffprobe -show_format -show_streams JSON-Output. None bei Fehler."""
    if not filepath or not os.path.isfile(filepath):
        _blind("ffprobe", "die Datei liegt nicht (mehr) da",
               "Wurde sie verschoben oder geloescht? Der Datenbank-Eintrag "
               "zeigt dann ins Leere.", filepath or "(leer)")
        return None
    if not shutil.which("ffprobe"):
        _blind("ffprobe", "ffprobe ist nicht installiert",
               "sudo apt install ffmpeg — ohne ffprobe bleiben Analyse, "
               "Wellenform und Qualitaetswert dauerhaft leer.")
        return None
    cmd = [
        "ffprobe", "-v", "error",
        "-print_format", "json",
        "-show_format", "-show_streams",
        filepath,
    ]
    proc = None
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL)
        out, _ = await asyncio.wait_for(proc.communicate(), timeout=20)
        if proc.returncode != 0:
            _blind("ffprobe", "ffprobe brach mit Code %s ab" % proc.returncode,
                   "Meist ein kaputter Container — /api/recordings/<id>/"
                   "inspect an derselben Datei zeigt den Wortlaut.", filepath)
            return None
        return json.loads(out.decode("utf-8", errors="replace"))
    except asyncio.TimeoutError:
        if proc:
            try: proc.kill()
            except Exception: pass
            try: await asyncio.wait_for(proc.wait(), timeout=2)
            except Exception: pass
        _blind("ffprobe", "ffprobe antwortete 20 s lang nicht",
               "Bei sehr grossen Dateien oder langsamer Platte normal; "
               "haeuft es sich, ist die Platte der Engpass.", filepath)
        return None
    except Exception as e:
        _blind("ffprobe", "ffprobe liess sich nicht ausfuehren: %s" % e,
               "", filepath)
        return None


def store_inspect(recording_id: int, data: dict, file_hash: Optional[str] = None):
    try:
        with db_conn() as conn:
            conn.execute(
                "DELETE FROM recording_inspect_cache WHERE recording_id=?",
                (recording_id,))
            conn.execute(
                "INSERT INTO recording_inspect_cache "
                "(recording_id, inspect_json, file_hash, inspected_at) "
                "VALUES (?,?,?,?)",
                (recording_id,
                 _nc_inspectcache.serialize(data),   # v4.0-W54: json.dumps + 200KB-Deckel
                 file_hash,
                 datetime.now(timezone.utc).isoformat()))
            conn.commit()
    except Exception as e:
        log.warning(f"store_inspect: {e}")


def build_recording_manifest(recording_id: int) -> Optional[dict]:
    """Vollständiges JSON-Manifest für eine Aufnahme: alle Metadaten,
       Inspect-Cache, Annotations, Notes, Bookmark-State, Hash, Tags
       der ursprünglichen Tracking-Quelle."""
    rec = recdb.get_recording_by_id(recording_id)
    if not rec:
        # Kein Drossel-Fall: das ist eine Anfrage nach einer Aufnahme, die es
        # nicht gibt — einmal pro Aufruf, nicht pro Poll.
        log.warning("build_recording_manifest: Aufnahme %s gibt es nicht "
                    "(mehr)", recording_id)
        return None
    rec_dict = dict(rec) if hasattr(rec, 'keys') else None
    if rec_dict is None:
        try:
            rec_dict = {k: rec[k] for k in rec.keys()}
        except Exception as e:
            log.error("build_recording_manifest: die Zeile zu Aufnahme %s "
                      "liess sich nicht in ein Dict wandeln (%s) — das "
                      "Manifest bleibt leer", recording_id, e)
            return None
    out = {
        "recording_id": rec_dict["id"],
        "username": rec_dict.get("username"),
        "filepath": rec_dict.get("filepath"),
        "filename": os.path.basename(rec_dict.get("filepath") or ""),
        "file_size": rec_dict.get("file_size"),
        "duration_secs": rec_dict.get("duration_secs"),
        "quality_score": rec_dict.get("quality_score"),
        "fingerprint": rec_dict.get("fingerprint"),
        "tracking_id": rec_dict.get("tracking_id"),
        "created_at": rec_dict.get("created_at"),
        "deleted_at": rec_dict.get("deleted_at"),
        "note": recdb.get_recording_note(recording_id),
        "annotations": [],
        "bookmark": False,
        "inspect": recdb.get_or_compute_inspect_sync(recording_id),
        "tags": [],
        "exists_on_disk": rec_dict.get("filepath") and os.path.exists(rec_dict["filepath"]),
    }
    # Annotations
    ann_rows = recdb.get_annotations_for_recording(recording_id)
    out["annotations"] = [{"id": a["id"], "ts": a["timestamp_secs"],
                            "label": a["label"]} for a in ann_rows]
    # Bookmark
    try:
        with db_conn() as conn:
            bm = conn.execute(
                "SELECT 1 FROM bookmarks WHERE recording_id=?",
                (recording_id,)).fetchone()
            out["bookmark"] = bool(bm)
    except Exception: pass
    # Tags vom ursprünglichen Tracking (wenn vorhanden)
    if out["tracking_id"]:
        out["tags"] = _nc_trackingdb.get_tags_for_tracking(out["tracking_id"])
    return out


async def compute_waveform_peaks(filepath: str, num_samples: int = 200) -> Optional[list]:
    """Reduziert Audio auf num_samples Peaks für die Waveform-Visualisierung.
       Nutzt ffmpeg -af aresample → astats. Limit: max 200 Samples damit
       das JSON nicht zu groß wird."""
    num_samples = max(1, int(num_samples))   # v4.0-W34: Schutz gegen Division durch 0
    if not filepath or not os.path.isfile(filepath):
        _blind("wellenform", "die Datei liegt nicht (mehr) da", "",
               filepath or "(leer)")
        return None
    if not shutil.which("ffmpeg"):
        _blind("wellenform", "ffmpeg ist nicht installiert",
               "sudo apt install ffmpeg — ohne ffmpeg bleibt die Wellenform "
               "im Deck dauerhaft leer.")
        return None
    num_samples = max(20, min(int(num_samples), 500))

    # Hol Duration via ffprobe für die Sample-Window-Berechnung
    inspect = await ffprobe_inspect(filepath)
    if not inspect:
        # ffprobe_inspect hat den Grund schon gemeldet; hier nur die Folge,
        # damit im Log steht, WAS deshalb ausfaellt.
        _blind("wellenform", "ohne ffprobe-Daten keine Laufzeit", "", filepath)
        return None
    try:
        duration = float((inspect.get("format") or {}).get("duration") or 0)
    except (TypeError, ValueError) as e:
        _blind("wellenform", "die Laufzeit war nicht zu lesen: %s" % e, "",
               filepath)
        duration = 0
    if duration <= 0:
        _blind("wellenform", "die Datei meldet keine Laufzeit",
               "Meist ein abgerissener Container ohne moov-Atom — die "
               "Reparatur in /api/recordings/<id>/inspect zeigt es.",
               filepath)
        return None

    # Sample-Rate für die astats: damit wir num_samples Frames bekommen.
    # Wir benutzen astats=length=duration/num_samples
    bucket_secs = duration / num_samples
    # ffmpeg-cmd: extract RMS per bucket
    cmd = _nc_ffbuild.ff_cmd([
        "ffmpeg", "-v", "error", "-i", filepath,
        "-vn", "-af", f"asetnsamples=n={max(1, int(48000*bucket_secs))}:p=0,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-",
        "-f", "null", "-",
    ], threads=_c().ffmpeg_threads_bg, nice=_c().ffmpeg_nice_bg)   # V37-CPU: reine Analyse, Hintergrund
    proc = None
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL)
        out, _ = await asyncio.wait_for(proc.communicate(), timeout=60)
        text = out.decode("utf-8", errors="ignore")
        peaks = []
        for line in text.splitlines():
            if "RMS_level" in line:
                try:
                    val = float(line.split("=")[-1])
                    # dB → linear 0-1 (dB ≤ 0, normaler Wert: -60 to 0)
                    if val < -60: val = -60
                    linear = (val + 60) / 60.0
                    peaks.append(round(linear, 3))
                except Exception: pass
        if not peaks:
            _blind("wellenform", "ffmpeg lieferte keine RMS-Werte",
                   "Hat die Aufnahme ueberhaupt eine Tonspur? Ohne Audio "
                   "gibt es keine Wellenform.", filepath)
            return None
        # Cap auf num_samples
        if len(peaks) > num_samples:
            step = len(peaks) / num_samples
            sampled = []
            for i in range(num_samples):
                sampled.append(peaks[int(i * step)])
            peaks = sampled
        return peaks
    except asyncio.TimeoutError:
        if proc:
            try: proc.kill()
            except Exception: pass
            try: await asyncio.wait_for(proc.wait(), timeout=2)
            except Exception: pass
        _blind("wellenform", "ffmpeg antwortete 60 s lang nicht",
               "Die Analyse laeuft mit nice im Hintergrund; bei voller CPU "
               "dauert sie laenger als das Zeitfenster.", filepath)
        return None
    except Exception as e:
        _blind("wellenform", "ffmpeg liess sich nicht ausfuehren: %s" % e,
               "", filepath)
        return None


class BestandUnbekannt(RuntimeError):
    """Die Liste der bekannten Aufnahmen war nicht zu lesen.

    Eigene Klasse, damit die Routen sie von einem gewoehnlichen Fehler
    unterscheiden koennen: hier ist nichts kaputt, wir wissen nur nicht
    genug, um zu entscheiden — und das ist der Unterschied zwischen "melde
    einen Fehler" und "loesche nichts".
    """


# v4.2-W131: so lange gilt eine Datei ohne Datenbank-Zeile noch nicht als
# verwaist. Zwischen dem Ende von ffmpeg und dem Eintrag liegen Tonpruefung
# und Nachruesten (nc/tonspur.sichern) — in dieser Zeit steht die Datei weder
# in `recordings` noch als laufende Aufnahme in `trackings`.
FRISCH_S = 900


def _frisch(pfad):
    try:
        return (_time.time() - os.path.getmtime(pfad)) < FRISCH_S
    except OSError as e:
        # Nicht lesbar: im Zweifel NICHT loeschen — und sagen warum, sonst
        # steht eine Datei ewig in keiner Liste, ohne dass jemand es merkt.
        log.info("orphans: %s nicht lesbar (%s) — gilt als frisch, bleibt liegen",
                 os.path.basename(pfad), e)
        return True


def _find_orphans():
    """Sucht verwaiste Dateien im _c().recordings_dir: Split-Part-Reste, .repaired,
       sowie Dateien ohne DB-Eintrag.

    Wirft BestandUnbekannt, wenn die Datenbank nicht zu lesen war. Bis
    v4.2-W91 stand hier `except Exception: known = set()`, und das war der
    teuerste stille Block des Bestands: mit leerem `known` ist
    `full not in known` fuer JEDE Datei wahr, jede .mp4 im
    Aufnahmeverzeichnis bekommt den Grund "kein-db-eintrag" — und
    /api/rec/orphans/clean loescht alles, was diese Funktion liefert.

    Ein gesperrtes SQLite (der Recorder schreibt parallel, das ist Alltag),
    eine volle Platte oder eine kurz nicht erreichbare MariaDB verwandelten
    damit "raeum die Reste weg" in "loesche alle Aufnahmen". Der gefaehrliche
    Ablauf brauchte nicht einmal Pech: das Deck laedt erst die Liste (DB in
    Ordnung, drei Reste) und schickt dann den Knopf mit confirm=true — faellt
    die Datenbank zwischen diesen beiden Aufrufen, hat der Betreiber das
    Loeschen von drei Dateien bestaetigt und alle verloren.

    Es gibt hier keine sichere Annahme. "Ich weiss nicht, was in der
    Datenbank steht" heisst "ich kann nicht entscheiden, was verwaist ist" —
    also abbrechen, nicht raten.
    """
    orphans = []
    if not os.path.isdir(_c().recordings_dir):
        return orphans
    try:
        with db_conn() as conn:
            known = set(os.path.abspath(r["filepath"]) for r in
                        conn.execute("SELECT filepath FROM recordings").fetchall()
                        if r["filepath"])
            # v4.2-W131: eine LAUFENDE Aufnahme hat noch keine Zeile in
            # `recordings` — die entsteht erst nach dem Ende. Bis hierher galt
            # sie deshalb als "kein-db-eintrag", und "Reste aufraeumen" loeschte
            # sie mitten im Schreiben: ffmpeg schrieb in eine geloeschte Datei
            # weiter, und am Ende war nichts da.
            known |= set(os.path.abspath(r["output_file"]) for r in conn.execute(
                "SELECT output_file FROM trackings WHERE recording=1").fetchall()
                if r["output_file"])
            # ARC-2: manuelle Aufnahmen (manual_<nutzer>_<ts>.mp4) standen bis
            # v5.11.3 nur in manual_recordings — laufend wie fertig galten sie
            # nach FRISCH_S als „kein-db-eintrag" und wurden geloescht. Seither
            # bekommen fertige auch eine recordings-Zeile; dieser Riegel deckt
            # den Altbestand, die laufenden und den Fall, dass der Eintrag dort
            # scheiterte.
            known |= set(os.path.abspath(r["output_file"]) for r in conn.execute(
                "SELECT output_file FROM manual_recordings").fetchall()
                if r["output_file"])
    except Exception as e:
        raise BestandUnbekannt(
            "die Liste der bekannten Aufnahmen war nicht zu lesen (%s). "
            "Ohne sie gilt jede Datei als verwaist — es wird nichts "
            "geloescht." % e) from e
    for name in os.listdir(_c().recordings_dir):
        full = os.path.join(_c().recordings_dir, name)
        if not os.path.isfile(full):
            continue
        reason = None
        if _nc_videoteil.ist_rest(name):
            # AUF-2: bis hier `"_part" in name or "_re_" in name` — ohne
            # known, ohne Alter. Der Nutzer „dj_partyking" machte damit jede
            # seiner Aufnahmen (auch die laufende) zum Rest. Jetzt nur die
            # exakte Erzeugerform, und auch die nicht, solange ein Versand sie
            # noch braucht: der loescht jeden Teil erst NACH dessen Upload.
            # Ein geschuetzter Rest faellt bewusst NICHT in den Zweig darunter
            # — er endet auf .mp4 und stuende sonst als „kein-db-eintrag" da.
            if (os.path.abspath(full) not in known
                    and not _nc_videoteil.in_arbeit(full)
                    and not _frisch(full)):
                reason = "split-rest"
        elif (os.path.abspath(full) not in known
              and name.endswith((".mp4", ".flv", ".ts", ".part"))
              and not _sitzung.ist_zieldatei(name)   # AUF-3, s. dort
              and not _frisch(full)):
            reason = "kein-db-eintrag"
        if reason:
            try:
                orphans.append({"name": name, "path": full,
                                "mb": round(os.path.getsize(full) / 1048576.0, 2),
                                "reason": reason})
            except OSError:
                pass
    return orphans


@bp.route("/api/recordings/<int:tracking_id>/stop", methods=["POST"])
def api_recording_stop(tracking_id):
    """POST. Sendet SIGTERM an die laufende ffmpeg/yt-dlp-Aufnahme dieses
       Trackings. File wird grazil finalisiert (moov-atom geschrieben).
       Returns {ok, pid, username} oder 404 wenn nichts läuft."""
    with db_conn() as conn:
        row = conn.execute(
            "SELECT username, pid, output_file FROM trackings "
            "WHERE id=? AND recording=1", (tracking_id,)).fetchone()
    if not row:
        return jsonify(ok=False,
                       error=_t("kein aktives Recording für dieses Tracking")), 404
    pid = row["pid"]
    if not pid:
        # Edge: recording=1 aber kein pid (Race oder Inkonsistenz).
        # Der Reaper räumt das beim nächsten Lauf weg.
        return jsonify(ok=False, error=_t("recording flag gesetzt aber kein PID — "
                                          "Reaper räumt beim nächsten Tick auf")), 409
    # F59-Bug-Fix B36: PID-Reuse-Schutz. Wenn der ffmpeg-Prozess vor Stunden
    # gecrasht ist und der Kernel die PID inzwischen recycled hat, würden
    # wir hier eine fremde Anwendung töten. _proc_is_recorder liest
    # /proc/{pid}/comm und verifiziert dass es noch ffmpeg/yt-dlp ist.
    if not _c().proc_is_recorder(pid):
        return jsonify(ok=False, error=f"PID {pid} ist nicht (mehr) unser "
                       "Recorder-Prozess — wahrscheinlich schon beendet. "
                       "Reaper räumt beim nächsten Tick (5s) auf"), 409
    try:
        # F59: SIGTERM = grazil. ffmpeg flusht buffers + schreibt moov-atom.
        os.kill(pid, _signal_mod.SIGTERM)
        log.info(f"F59: SIGTERM an PID {pid} (@{row['username']}) — "
                 f"Aufnahme wird grazil gestoppt.")
    except ProcessLookupError:
        # Process schon weg — der natürliche Exit kommt jeden Moment.
        # Nichts mehr zu tun.
        return jsonify(ok=True, username=row["username"], pid=pid,
                       note="process bereits beendet, cleanup läuft"), 200
    except PermissionError as e:
        return jsonify(ok=False, error=f"keine Permission den Prozess zu stoppen: {_fehler_text(e, 'api_recording_stop')}"), 500
    except Exception as e:
        return jsonify(ok=False, error=f"kill fehlgeschlagen: {_fehler_text(e, 'api_recording_stop')}"), 500
    return jsonify(ok=True, username=row["username"], pid=pid,
                   message=_t("SIGTERM gesendet — file wird grazil finalisiert"))


@bp.route("/api/recordings/list")
def api_recordings_list():
    # v4.0-W95: limit per Query übersteuerbar (Default 50, geklemmt 1..1000, über
    # den gehärteten _arg_int → nie 500). Die Aufnahmen-Timeline holt damit mehr
    # als 50 Sessions, statt ältere still abzuschneiden.
    rows = recdb.get_all_recordings(limit=_arg_int("limit", 50, 1, 1000))
    out = []
    for r in rows:
        # F38-Bugfix: TOCTOU — die Datei kann zwischen os.path.exists() und
        # os.path.getsize() verschwinden (Cleanup-Skript, manuelles rm,
        # Disk-Unmount). getsize() würde dann FileNotFoundError werfen und
        # die ganze Route mit 500 abbrechen. Einmal try/except — wenn Größe
        # nicht ermittelbar, 0 ausgeben.
        # BUG-FIX: file_size aus DB bevorzugen (X-Series-Spalte), nur als
        # Fallback von Disk lesen. Vorher gab die Route NUR size_mb zurück,
        # aber das neue Dashboard liest r.file_size + r.duration_secs →
        # Größen- und Dauer-Spalte blieben leer ("—").
        db_size = None
        try:
            db_size = r["file_size"]
        except Exception:
            db_size = None
        size_bytes = db_size
        if not size_bytes:
            try:
                size_bytes = os.path.getsize(r["filepath"])
            except (OSError, TypeError):
                size_bytes = 0
        dur = None
        try:
            dur = r["duration_secs"]
        except Exception:
            dur = None
        out.append({
            "id": r["id"], "username": r["username"],
            "filename": os.path.basename(r["filepath"]) if r["filepath"] else "",
            "created_at": ortszeit.iso(r["created_at"]),
            "size_mb": round((size_bytes or 0) / 1024 / 1024, 2),
            "file_size": size_bytes or 0,
            "duration_secs": dur,
        })
    return jsonify(out)


@bp.route("/api/recordings/daily")
def api_recordings_daily():
    """v4.0-W72: Aufnahmen je Tag über ein Fenster (Default 14 Tage), direkt aus
       der DB aggregiert. Das W69-3D-Balkendiagramm baute sein 14-Tage-Histogramm
       vorher client-seitig aus /api/recordings/list — das aber nur die letzten 50
       Zeilen liefert, sodass ältere Tage auf einem 24/7-System still auf 0 fielen
       (und das UTC-Datum gegen die DB-Zeit off-by-one bucketen konnte). Hier wird
       je Kalendertag serverseitig gezählt: exakt und backend-agnostisch (dieselbe
       parametrisierte Datumsfenster-Technik wie _public_stats)."""
    days = _arg_int("days", 14, 1, 90)
    # v5.10-W207: die Zaehlung steht in nc.stats.aufnahmen_je_tag (nur nicht
    # geloeschte Aufnahmen, ein Datumsfenster je Tag) — der Leitstand der
    # Übersicht liest dieselbe Funktion.
    try:
        out = _nc_stats.aufnahmen_je_tag(days)
        total = sum(d["count"] for d in out)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_recordings_daily"), days=[]), 500
    return jsonify(ok=True, days=out, total=total,
                   peak=max((d["count"] for d in out), default=0))


@bp.route("/api/recordings/<int:rid>/inspect")
def api_recording_inspect(rid):
    rec = recdb.get_recording_by_id(rid)
    if not rec:
        return jsonify(ok=False, error=_t("Aufnahme nicht gefunden")), 404
    # Cache first
    cached = recdb.get_or_compute_inspect_sync(rid)
    force = request.args.get("force") == "1"
    if cached and not force:
        return jsonify(ok=True, cached=True, inspect=cached)
    fp = rec["filepath"]
    if not fp or not os.path.exists(fp):
        return jsonify(ok=False, error=_t("Datei liegt nicht auf der Platte"),
                       inspect=cached), 404
    try:
        data = _c().run_async(ffprobe_inspect(fp), timeout=30)
    except Exception as e:
        return jsonify(ok=False, error=f"ffprobe failed: {_fehler_text(e, 'api_recording_inspect')}",
                       inspect=cached), 503
    if not data:
        return jsonify(ok=False, error=_t("ffprobe lieferte nichts"),
                       inspect=cached), 502
    fhash = compute_recording_fingerprint(fp)
    store_inspect(rid, data, fhash)
    return jsonify(ok=True, cached=False, inspect=data)


@bp.route("/api/recordings/<int:rid>/quality")
def api_recording_quality(rid):
    rec = recdb.get_recording_by_id(rid)
    if not rec:
        return jsonify(ok=False, error=_t("Aufnahme nicht gefunden")), 404
    inspect = recdb.get_or_compute_inspect_sync(rid)
    fp = rec["filepath"]
    if not inspect and fp and os.path.exists(fp):
        try:
            inspect = _c().run_async(ffprobe_inspect(fp), timeout=30)
            if inspect:
                store_inspect(rid, inspect, compute_recording_fingerprint(fp))
        except Exception:
            inspect = None
    file_size = rec["file_size"] or (os.path.getsize(fp) if fp and os.path.exists(fp) else 0)
    duration = rec["duration_secs"] or 0
    result = compute_quality_score(inspect or {}, file_size, duration)
    # Persist
    try:
        with db_conn() as conn:
            conn.execute("UPDATE recordings SET quality_score=? WHERE id=?",
                         (result["score"], rid))
            conn.commit()
    except Exception: pass
    return jsonify(ok=True, **result)


@bp.route("/api/recordings/<int:rid>/notes", methods=["GET", "POST", "DELETE"])
def api_recording_notes(rid):
    if request.method == "GET":
        return jsonify(ok=True, note=recdb.get_recording_note(rid) or "")
    if request.method == "DELETE":
        ok = set_recording_note(rid, "")
        return jsonify(ok=ok)
    data = request.get_json(silent=True) or {}
    # v5.20: eine Liste als Notiz war `[] or ""` — und eine leere Notiz
    # LOESCHT die bestehende. Kein Text, keine Aenderung: 400.
    note = _nc_koerper.text(data, "note")
    ok = set_recording_note(rid, note)
    if not ok:
        return jsonify(ok=False, error=_t("Aufnahme nicht gefunden")), 404
    return jsonify(ok=True, note=note.strip()[:5000])


@bp.route("/api/recordings/<int:rid>/bookmark", methods=["POST"])
def api_recording_bookmark(rid):
    return jsonify(ok=True, **toggle_bookmark(rid))


@bp.route("/api/recordings/<int:rid>/annotations", methods=["GET", "POST"])
def api_recording_annotations(rid):
    if request.method == "GET":
        rows = recdb.get_annotations_for_recording(rid)
        return jsonify(ok=True, annotations=[{
            "id": a["id"], "ts": a["timestamp_secs"],
            "label": a["label"], "created_at": a["created_at"],
        } for a in rows])
    data = request.get_json(silent=True) or {}
    ts = int(_nc_koerper.zahl(data, "timestamp_secs", 0, oben=1e9))
    label = _nc_koerper.text(data, "label")
    aid = add_annotation(rid, ts, label)
    if aid is None:
        return jsonify(ok=False, error=_t("Anmerkung ungültig oder Aufnahme nicht gefunden")), 400
    return jsonify(ok=True, id=aid)


@bp.route("/api/recordings/<int:rid>/manifest")
def api_recording_manifest(rid):
    m = build_recording_manifest(rid)
    if not m:
        return jsonify(ok=False, error=_t("Aufnahme nicht gefunden")), 404
    return jsonify(ok=True, manifest=m)


@bp.route("/api/recordings/<int:rid>/waveform")
def api_recording_waveform(rid):
    rec = recdb.get_recording_by_id(rid)
    if not rec:
        return jsonify(ok=False, error=_t("Aufnahme nicht gefunden")), 404
    fp = rec["filepath"]
    if not fp or not os.path.exists(fp):
        return jsonify(ok=False, error=_t("Datei liegt nicht auf der Platte")), 404
    samples = _arg_int("samples", 160, 20, 400)
    try:
        peaks = _c().run_async(compute_waveform_peaks(fp, samples), timeout=70)
    except Exception as e:
        return jsonify(ok=False, error=f"waveform failed: {_fehler_text(e, 'api_recording_waveform')}"), 503
    if peaks is None:
        return jsonify(ok=False, error=_t("Wellenform nicht berechenbar")), 502
    return jsonify(ok=True, peaks=peaks, count=len(peaks))


@bp.route("/api/recordings/<int:rid>/fingerprint", methods=["POST"])
def api_recording_fingerprint(rid):
    h = recdb.update_recording_fingerprint(rid)
    if not h:
        return jsonify(ok=False, error=_t("nicht berechenbar (Datei fehlt?)")), 404
    dupes = recdb.find_recordings_by_fingerprint(h)
    return jsonify(ok=True, fingerprint=h, duplicates=[{
        "id": d["id"], "username": d["username"],
        "filename": os.path.basename(d["filepath"] or ""),
        "size_mb": round((d["file_size"] or 0)/1024/1024, 1),
    } for d in dupes if d["id"] != rid])


@bp.route("/api/recordings/manual/start", methods=["POST"])
def api_manual_start():
    data = request.get_json(silent=True) or {}
    username = _nc_koerper.text(data, "username")
    duration = _nc_koerper.ganzzahl(data, "duration_secs", 300)
    if not username:
        return jsonify(ok=False, error=_t("username erforderlich")), 400
    try:
        result = _c().run_async(
            _c().trigger_manual_recording(username, duration, session=_c().scraper_session()),
            timeout=60)
    except Exception as e:
        return jsonify(ok=False, error=f"start failed: {_fehler_text(e, 'api_manual_start')}"), 503
    code = 200 if result.get("ok") else 400
    return jsonify(result), code


@bp.route("/api/recordings/manual/list")
def api_manual_list():
    only_active = request.args.get("active") == "1"
    rows = recdb.get_manual_recordings(50, only_active)
    return jsonify(ok=True, recordings=[{
        "id": r["id"], "username": r["username"],
        "max_duration_secs": r["max_duration_secs"],
        "started_at": r["started_at"], "ended_at": r["ended_at"],
        "status": r["status"],
        "filename": os.path.basename(r["output_file"] or ""),
        "size_mb": round((r["file_size"] or 0)/1024/1024, 1) if r["file_size"] else None,
    } for r in rows])


@bp.route("/api/recordings/manual/<int:mid>/stop", methods=["POST"])
def api_manual_stop(mid):
    return jsonify(_c().stop_manual_recording(mid))


@bp.route("/api/recordings/<int:rid>/trash", methods=["POST"])
def api_recording_trash(rid):
    return jsonify(ok=recdb.soft_delete_recording(rid))


@bp.route("/api/recordings/<int:rid>/restore", methods=["POST"])
def api_recording_restore(rid):
    return jsonify(ok=recdb.restore_recording(rid))


@bp.route("/api/recordings/trash")
def api_trash_list():
    rows = recdb.get_trash_recordings(100)
    return jsonify(ok=True, trash=[{
        "id": r["id"], "username": r["username"],
        "filename": os.path.basename(r["filepath"] or ""),
        "size_mb": round((r["file_size"] or 0)/1024/1024, 1),
        "created_at": r["created_at"], "deleted_at": r["deleted_at"],
    } for r in rows])


@bp.route("/api/recordings/overview")
def api_recordings_overview():
    try:
        with db_conn() as conn:
            total = conn.execute(
                "SELECT COUNT(*) AS c FROM recordings WHERE deleted_at IS NULL"
            ).fetchone()["c"]
            trashed = conn.execute(
                "SELECT COUNT(*) AS c FROM recordings WHERE deleted_at IS NOT NULL"
            ).fetchone()["c"]
            total_bytes = conn.execute(
                "SELECT SUM(COALESCE(file_size,0)) AS s FROM recordings "
                "WHERE deleted_at IS NULL"
            ).fetchone()["s"] or 0
            # ARC-9: nur Zeilen zu Aufnahmen, die es (ausserhalb des
            # Papierkorbs) noch gibt. Ohne JOIN zaehlten Lesezeichen, Notizen
            # und Anmerkungen geloeschter Aufnahmen weiter mit — „12 mit
            # Lesezeichen" bei 3 sichtbaren.
            bookmarked = conn.execute(
                "SELECT COUNT(*) AS c FROM bookmarks b JOIN recordings r "
                "ON r.id = b.recording_id WHERE r.deleted_at IS NULL").fetchone()["c"]
            with_notes = conn.execute(
                "SELECT COUNT(*) AS c FROM recording_notes n JOIN recordings r "
                "ON r.id = n.recording_id WHERE r.deleted_at IS NULL").fetchone()["c"]
            annotated = conn.execute(
                "SELECT COUNT(DISTINCT a.recording_id) AS c FROM recording_annotations a "
                "JOIN recordings r ON r.id = a.recording_id WHERE r.deleted_at IS NULL"
            ).fetchone()["c"]
            avg_quality = conn.execute(
                "SELECT AVG(quality_score) AS a FROM recordings "
                "WHERE quality_score IS NOT NULL AND deleted_at IS NULL"
            ).fetchone()["a"]
        return jsonify(ok=True,
                       total=total, trashed=trashed,
                       total_gb=round(total_bytes/1024**3, 2),
                       bookmarked=bookmarked, with_notes=with_notes,
                       annotated=annotated,
                       avg_quality=round(avg_quality, 1) if avg_quality else None)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_recordings_overview")), 500


@bp.route("/api/recordings/dedup-scan", methods=["POST"])
def api_dedup_scan():
    """Berechnet Fingerprints für alle recordings ohne fingerprint und
       gruppiert Duplikate. Limit: 200 files pro Scan (sonst zu langsam)."""
    try:
        with db_conn() as conn:
            rows = conn.execute(
                "SELECT id, filepath FROM recordings "
                "WHERE deleted_at IS NULL AND fingerprint IS NULL "
                "ORDER BY id DESC LIMIT 200").fetchall()
        computed = 0
        for r in rows:
            if r["filepath"] and os.path.exists(r["filepath"]):
                if recdb.update_recording_fingerprint(r["id"]):
                    computed += 1
        # Jetzt Duplikat-Gruppen finden
        with db_conn() as conn:
            dup_rows = conn.execute(
                "SELECT fingerprint, COUNT(*) AS c FROM recordings "
                "WHERE fingerprint IS NOT NULL AND deleted_at IS NULL "
                "GROUP BY fingerprint HAVING COUNT(*) > 1").fetchall()
        groups = []
        for d in dup_rows:
            members = recdb.find_recordings_by_fingerprint(d["fingerprint"])
            groups.append({
                "fingerprint": d["fingerprint"][:16] + "…",
                "count": d["c"],
                "members": [{"id": m["id"], "username": m["username"],
                             "filename": os.path.basename(m["filepath"] or ""),
                             "size_mb": round((m["file_size"] or 0)/1024/1024, 1)}
                            for m in members],
            })
        return jsonify(ok=True, computed=computed, duplicate_groups=groups,
                       group_count=len(groups))
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_dedup_scan")), 500


@bp.route("/api/recordings/<int:rid>/star", methods=["POST"])
def api_recording_star(rid):
    """Markiert/entmarkiert eine Aufnahme als Favorit (toggle oder explizit)."""
    payload = request.get_json(silent=True) or {}
    try:
        with db_conn() as conn:
            row = conn.execute("SELECT starred FROM recordings WHERE id=?", (rid,)).fetchone()
            if not row:
                return jsonify(ok=False, error=_t("Aufnahme nicht gefunden.")), 404
            if "starred" in payload:
                new_val = 1 if payload.get("starred") else 0
            else:
                new_val = 0 if (row["starred"] or 0) else 1
            conn.execute("UPDATE recordings SET starred=? WHERE id=?", (new_val, rid))
            conn.commit()
        return jsonify(ok=True, id=rid, starred=bool(new_val))
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_recording_star")), 500


@bp.route("/api/recordings/starred")
def api_recordings_starred():
    """Liste aller markierten (starred) Aufnahmen."""
    try:
        with db_conn() as conn:
            rows = conn.execute(
                "SELECT id, username, filepath, file_size, duration_secs, rating, "
                "label, created_at FROM recordings "
                "WHERE starred=1 AND deleted_at IS NULL "
                "ORDER BY created_at DESC LIMIT 200").fetchall()
        out = [{"id": r["id"], "username": r["username"],
                "filename": os.path.basename(r["filepath"] or ""),
                "size_mb": round((r["file_size"] or 0) / 1024 / 1024, 1),
                "duration_secs": r["duration_secs"], "rating": r["rating"],
                "label": r["label"], "created_at": ortszeit.iso(r["created_at"])}
               for r in rows]
        return jsonify(ok=True, recordings=out, count=len(out))
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_recordings_starred")), 500


@bp.route("/api/recordings/<int:rid>/rating", methods=["POST"])
def api_recording_rating(rid):
    """Setzt eine 1-5-Bewertung (0/None = löschen)."""
    payload = request.get_json(silent=True) or {}
    raw = payload.get("rating", None)
    if raw in (None, 0, "0", ""):
        rating = None
    else:
        try:
            rating = int(raw)
        except (TypeError, ValueError):
            return jsonify(ok=False, error=_t("rating muss 1-5 sein.")), 400
        if not (1 <= rating <= 5):
            return jsonify(ok=False, error=_t("rating muss 1-5 sein.")), 400
    try:
        with db_conn() as conn:
            r = conn.execute("SELECT 1 FROM recordings WHERE id=?", (rid,)).fetchone()
            if not r:
                return jsonify(ok=False, error=_t("Aufnahme nicht gefunden.")), 404
            conn.execute("UPDATE recordings SET rating=? WHERE id=?", (rating, rid))
            conn.commit()
        return jsonify(ok=True, id=rid, rating=rating)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_recording_rating")), 500


@bp.route("/api/recordings/<int:rid>/label", methods=["POST"])
def api_recording_label(rid):
    """Setzt/löscht ein freies Label (z.B. 'Highlight', 'Drama', 'Musik')."""
    payload = request.get_json(silent=True) or {}
    label = _nc_koerper.text(payload, "label")[:64] or None
    try:
        with db_conn() as conn:
            r = conn.execute("SELECT 1 FROM recordings WHERE id=?", (rid,)).fetchone()
            if not r:
                return jsonify(ok=False, error=_t("Aufnahme nicht gefunden.")), 404
            conn.execute("UPDATE recordings SET label=? WHERE id=?", (label, rid))
            conn.commit()
        return jsonify(ok=True, id=rid, label=label)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_recording_label")), 500


@bp.route("/api/recordings/by-label/<label>")
def api_recordings_by_label(label):
    """Aufnahmen mit einem bestimmten Label."""
    try:
        with db_conn() as conn:
            rows = conn.execute(
                "SELECT id, username, filepath, file_size, created_at FROM recordings "
                "WHERE label=? AND deleted_at IS NULL ORDER BY created_at DESC LIMIT 200",
                (label,)).fetchall()
        out = [{"id": r["id"], "username": r["username"],
                "filename": os.path.basename(r["filepath"] or ""),
                "size_mb": round((r["file_size"] or 0) / 1024 / 1024, 1),
                "created_at": ortszeit.iso(r["created_at"])} for r in rows]
        return jsonify(ok=True, label=label, recordings=out, count=len(out))
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_recordings_by_label")), 500


@bp.route("/api/recordings/labels")
def api_recordings_labels():
    """Alle vergebenen Labels + Anzahl."""
    try:
        with db_conn() as conn:
            rows = conn.execute(
                "SELECT label, COUNT(*) AS n FROM recordings "
                "WHERE label IS NOT NULL AND label <> '' AND deleted_at IS NULL "
                "GROUP BY label ORDER BY n DESC, label").fetchall()
        return jsonify(ok=True, labels=[{"label": r["label"], "count": int(r["n"])}
                                        for r in rows])
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_recordings_labels")), 500


@bp.route("/api/recordings/disconnects")
def api_recording_disconnects():
    """V37-DISC: Warum enden Aufnahmen? Aggregiert recording_attempts.

    ?days=7 &user=<name>. Zeigt Outcome-Verteilung, die echten ffmpeg-stderr-
    Ursachen (403/404/Timeout/...), Dauer-Verteilung und die Problem-User.
    """
    try:
        days = _arg_int("days", 7, 1, 90)
    except ValueError:
        days = 7
    user = (request.args.get("user") or "").strip().lstrip("@").lower() or None
    try:
        rep = _rd_analysis(days=days, username=user)
        rep["url_refresh"] = _rd_refresh(days=days)
        rep["ok"] = True
        return jsonify(rep)
    except Exception as e:
        log.warning("api_recording_disconnects: %s", e)
        return jsonify(ok=False, error=_fehler_text(e, "api_recording_disconnects")), 500


@bp.route("/api/rec/quality/<int:rec_id>")
def api_rec_quality(rec_id):
    """Qualitäts-Score einer Aufnahme."""
    try:
        with db_conn() as conn:
            row = conn.execute("SELECT * FROM recordings WHERE id=?", (rec_id,)).fetchone()
        if not row:
            return jsonify(ok=False, error=_t("Aufnahme nicht gefunden")), 404
        return jsonify(ok=True, id=rec_id, username=row["username"], **_rec_quality(dict(row)))
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_rec_quality")), 500


@bp.route("/api/rec/classify/<int:rec_id>")
def api_rec_classify(rec_id):
    """Klassifiziert eine Aufnahme: quick / standard / marathon (+Qualität)."""
    try:
        with db_conn() as conn:
            row = conn.execute("SELECT * FROM recordings WHERE id=?", (rec_id,)).fetchone()
        if not row:
            return jsonify(ok=False, error=_t("Aufnahme nicht gefunden")), 404
        d = dict(row)
        dur = d.get("duration_secs") or 0
        cat = ("quick" if dur < 300 else "standard" if dur < 3600 else "marathon")
        return jsonify(ok=True, id=rec_id, username=d["username"], category=cat,
                       duration_secs=dur, quality=_rec_quality(d))
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_rec_classify")), 500


@bp.route("/api/rec/timeline/<username>")
def api_rec_timeline(username):
    """Chronologische Aufnahme-Timeline eines Streamers (für Gantt/Liste)."""
    username = username.lstrip("@")
    try:
        with db_conn() as conn:
            rows = conn.execute(
                "SELECT id, created_at, file_size, duration_secs, rating, label "
                "FROM recordings WHERE username=? ORDER BY created_at DESC LIMIT 100",
                (username,)).fetchall()
        items = [{"id": r["id"], "at": r["created_at"],
                  "mb": round((r["file_size"] or 0) / 1048576.0, 1),
                  "duration_secs": r["duration_secs"] or 0,
                  "rating": r["rating"], "label": r["label"]} for r in rows]
        return jsonify(ok=True, username=username, count=len(items), timeline=items)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_rec_timeline")), 500


def _regel_fehler(e):
    """v5.20: der Satz zu einer abgelehnten Retention-Regel (400). Die Texte
    stehen hier als Literal, damit der Extraktor sie in den Katalog bringt."""
    texte = {
        "objekt": _t("Die Retention-Regel muss ein JSON-Objekt sein."),
        "ganzzahl": _t("{feld} muss eine ganze Zahl sein.", feld=e.feld),
        "negativ": _t("{feld} darf nicht negativ sein.", feld=e.feld),
        "zu_gross": _t("{feld} darf höchstens {max} sein.", feld=e.feld,
                       max=RETENTION_TAGE_MAX),
        "zahl": _t("{feld} muss eine endliche Zahl sein.", feld=e.feld),
        "text": _t("{feld} muss Text sein.", feld=e.feld),
        "ohne_filter": _t("Die Regel hat weder ein Alter (Tage) noch eine Mindestgröße (MB) "
                          "und träfe damit jede Aufnahme — mindestens eins von beiden setzen."),
    }
    # Laut, nicht still: eine abgelehnte Loeschregel ist genau die Zeile, die
    # man nach „warum hat die Retention nichts geloescht?“ im Log sucht.
    log.info("Retention-Regel abgelehnt: %s%s", e.art, " (%s)" % e.feld if e.feld else "")
    return jsonify(ok=False, error=texte.get(e.art, texte["objekt"]), art=e.art), 400


@bp.route("/api/rec/retention/preview", methods=["POST"])
def api_rec_retention_preview():
    """Vorschau: welche Aufnahmen eine Retention-Regel löschen würde."""
    rules = request.get_json(silent=True)
    try:
        matched = _retention_match(rules)
        total_mb = round(sum((m.get("file_size") or 0) for m in matched) / 1048576.0, 1)
        return jsonify(ok=True, rules=rules, would_delete=len(matched),
                       reclaim_mb=total_mb, sample=matched[:50])
    except RegelUngueltig as e:
        return _regel_fehler(e)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_rec_retention_preview")), 500


def _retention_loeschen(matched):
    """Loescht die bestaetigten Treffer — Datei, dann Zeile, je Datei
    committet. -> (geloescht, freie_bytes, gescheitert, wortlaut).

    v5.20 aus `api_rec_retention_apply` herausgeloest: die Bestaetigung der
    Anzahl hob die Route ueber die 100er-Stufe der Monolith-Sperre.

    v5.21: die Schleife selbst steht in `nc.retention.loeschen` — dieselbe,
    mit der die Dauer-Retention loescht. AUF-6 hatte nur diese Kopie
    repariert; die andere loeschte weiter alle Dateien und dann EINE
    Sammelzeile `DELETE … IN (…)`. Hier bleibt, was nur die Route braucht:
    die Gruende als Text fuer das Deck (gesaeubert, str(OSError) traegt den
    vollen Pfad) und der Wortlaut fuers Log."""
    with db_conn() as conn:
        erg = _nc_retention.loeschen(conn, matched, _c().recordings_dir)
    gescheitert, wortlaut = [], []
    for f in erg["fehler"]:
        if f["art"] == _nc_retention.AUSSERHALB:
            grund = _t("liegt ausserhalb des Aufnahmeordners")
            wortlaut.append("%s (ausserhalb des Aufnahmeordners)" % f["name"])
        else:
            grund = _fehler_text(f["e"], "retention_apply")
            wortlaut.append("%s (%s)" % (f["name"], f["e"]))
        gescheitert.append({"id": f["id"], "name": f["name"], "grund": grund})
        if f["art"] == _nc_retention.DATENBANK:
            log.error("retention_apply: Datenbank nach %d Aufnahmen nicht mehr "
                      "schreibbar (%s) — abgebrochen. %s ist von der Platte, "
                      "die Zeile steht noch; erneut anwenden raeumt sie weg.",
                      erg["geloescht"], f["e"], f["name"] or "#%s" % f["id"])
    return erg["geloescht"], erg["frei"], gescheitert, wortlaut


@bp.route("/api/rec/retention/apply", methods=["POST"])
def api_rec_retention_apply():
    """Wendet eine Retention-Regel an. Erfordert confirm=true UND die Anzahl
       aus der Vorschau (`erwartet`). Löscht Dateien von der Platte + DB-Einträge.

       v5.20: `erwartet` ist die Bestaetigung selbst. Der Betreiber sieht in
       der Vorschau „12 Aufnahmen" und klickt; apply rechnet die Regel neu.
       Trifft sie inzwischen mehr (anderes Fenster, Regel per Hand geschickt,
       Aufnahmen dazugekommen), wird NICHT geloescht — dieselbe Lage wie W91,
       wo „drei Reste bestaetigt" zu „alles weg" wurde. Weniger ist in
       Ordnung: es wird nur geloescht, was bestaetigt war und noch trifft."""
    data = request.get_json(silent=True) or {}
    if not data.get("confirm"):
        return jsonify(ok=False, error=_t("confirm=true erforderlich (Sicherheitsabfrage)")), 400
    erwartet = data.get("erwartet")
    if isinstance(erwartet, bool) or not isinstance(erwartet, int) or erwartet < 0:
        return jsonify(ok=False, error=_t("Erst die Vorschau laden: Ohne die bestätigte Anzahl "
                                          "(erwartet) wird nichts gelöscht.")), 400
    rules = data.get("rules")
    try:
        matched = _retention_match(rules)
        if len(matched) > erwartet:
            log.warning("retention_apply: die Regel trifft jetzt %d Aufnahmen, bestaetigt "
                        "waren %d — nichts geloescht.", len(matched), erwartet)
            return jsonify(ok=False, would_delete=len(matched), erwartet=erwartet,
                           error=_t("Die Regel trifft jetzt {jetzt} statt der bestätigten "
                                    "{erwartet} Aufnahmen — nichts gelöscht. Vorschau neu "
                                    "laden und erneut bestätigen.",
                                    jetzt=len(matched), erwartet=erwartet)), 409
        deleted, freed, gescheitert, wortlaut = _retention_loeschen(matched)
        try:
            log_event("retention_apply", "warn",
                      f"Retention löschte {deleted} Aufnahmen ({round(freed/1048576.0)} MB)")
        except Exception as e:
            # Eine Loeschaktion ohne Spur im Ereignis-Log ist genau die, die
            # hinterher niemand erklaeren kann. Das Loeschen selbst ist
            # passiert und wird gemeldet; dass die Spur fehlt, gehoert
            # ebenfalls gemeldet.
            log.error("retention_apply: %d Aufnahmen geloescht, aber das "
                      "Ereignis liess sich nicht protokollieren: %s",
                      deleted, e)
        if gescheitert:
            log.warning("api_rec_retention_apply: %d Dateien blieben liegen "
                        "und behalten ihren DB-Eintrag: %s", len(gescheitert),
                        ", ".join(wortlaut[:5]))
        return jsonify(ok=True, deleted=deleted,
                       freed_mb=round(freed / 1048576.0, 1),
                       failed=len(gescheitert), failed_details=gescheitert[:20])
    except RegelUngueltig as e:
        return _regel_fehler(e)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_rec_retention_apply")), 500


@bp.route("/api/rec/compress-candidates")
def api_rec_compress_candidates():
    """Findet große Aufnahmen mit hoher Bitrate, die sich gut komprimieren
       ließen (geschätzte Ersparnis bei Re-Encode auf ~2 Mbps)."""
    try:
        with db_conn() as conn:
            rows = conn.execute(
                "SELECT id, username, file_size, duration_secs FROM recordings "
                "WHERE file_size > ? AND duration_secs > 0 ORDER BY file_size DESC, id LIMIT 50",
                (200 * 1048576,)).fetchall()
        out = []
        for r in rows:
            size_mb = (r["file_size"] or 0) / 1048576.0
            dur = r["duration_secs"] or 1
            mbps = (size_mb * 8) / dur
            if mbps <= 2.2:
                continue
            est_mb = (2.0 * dur) / 8.0 + 0.128 * dur / 8.0
            out.append({"id": r["id"], "username": r["username"],
                        "current_mb": round(size_mb, 1), "current_mbps": round(mbps, 2),
                        "est_mb_after": round(est_mb, 1),
                        "est_savings_mb": round(size_mb - est_mb, 1)})
        total_save = round(sum(o["est_savings_mb"] for o in out), 1)
        return jsonify(ok=True, count=len(out), est_total_savings_mb=total_save, candidates=out)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_rec_compress_candidates")), 500


@bp.route("/api/rec/orphans")
def api_rec_orphans():
    """Listet verwaiste/temporäre Dateien (Split-Reste etc.)."""
    try:
        o = _find_orphans()
        return jsonify(ok=True, count=len(o),
                       total_mb=round(sum(x["mb"] for x in o), 1), orphans=o)
    except BestandUnbekannt as e:
        # 503, nicht 500: es ist nichts kaputt, die Datenbank war nur gerade
        # nicht zu lesen. Das Deck soll eine leere Liste zeigen und sagen
        # warum — nicht stillschweigend "keine verwaisten Dateien".
        log.warning("api_rec_orphans: %s", e)
        return jsonify(ok=False, unentscheidbar=True, orphans=[], count=0,
                       error=_t("Die Datenbank war nicht zu lesen — welche "
                                "Dateien verwaist sind, laesst sich gerade "
                                "nicht sagen.")), 503
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_rec_orphans")), 500


@bp.route("/api/rec/orphans/clean", methods=["POST"])
def api_rec_orphans_clean():
    """Löscht verwaiste Dateien. confirm=true und `namen` (die Liste, die
    /api/rec/orphans gezeigt hat) erforderlich.

    v5.21: geloescht wird nur, was in `namen` steht. Bis dahin suchte der
    Knopf neu und nahm alles, was er JETZT fand — der Betreiber hatte drei
    Reste gesehen und bestaetigt. Die Namen wirken als Filter per
    Zeichenketten-Vergleich gegen die Liste, die der Server selbst gebaut hat;
    aus der Anfrage entsteht kein Pfad (dieselbe Regel wie `uebernehmen` im
    Archiv, W98 — CodeQL)."""
    data = request.get_json(silent=True) or {}
    if not data.get("confirm"):
        return jsonify(ok=False, error=_t("confirm=true erforderlich")), 400
    if data.get("namen") is None:
        return jsonify(ok=False, error=_t(
            "Erst die Liste: gelöscht wird nur, was sie gezeigt hat — "
            "die Bestätigung (namen) fehlt.")), 400
    namen = set(_nc_koerper.textliste(data, "namen"))
    try:
        o = _find_orphans()
    except BestandUnbekannt as e:
        # Der Kern der Welle: lieber gar nichts loeschen als das Falsche.
        log.error("api_rec_orphans_clean: %s", e)
        return jsonify(ok=False, unentscheidbar=True, deleted=0, freed_mb=0.0,
                       error=_t("Die Datenbank war nicht zu lesen — es wurde "
                                "nichts geloescht. Bitte spaeter erneut "
                                "versuchen.")), 503
    offen = sum(1 for x in o if x["name"] not in namen)
    o = [x for x in o if x["name"] in namen]
    try:
        freed, deleted = 0, 0
        gescheitert, wortlaut = [], []
        for x in o:
            try:
                groesse = os.path.getsize(x["path"])
                os.remove(x["path"])
            except OSError as e:
                # Bis W91 stand hier `pass`, und `freed` wurde VOR dem
                # Loeschen hochgezaehlt: das Deck meldete dann Platz, der
                # noch belegt war. Wer nicht loeschen konnte, hat auch
                # nichts frei gemacht.
                #
                # Nach aussen die gesaeuberte Fassung: str(OSError) traegt
                # den vollen Dateipfad ("[Errno 13] Permission denied:
                # '/srv/aufnahmen/...'"), und genau den soll eine
                # API-Antwort nicht verteilen. Der Wortlaut geht ins Log.
                gescheitert.append({"name": x["name"],
                                    "grund": _fehler_text(e, "orphans_clean")})
                wortlaut.append("%s (%s)" % (x["name"], e))
                continue
            freed += groesse
            deleted += 1
        if gescheitert:
            log.warning("api_rec_orphans_clean: %d von %d Dateien blieben "
                        "liegen: %s", len(gescheitert), len(o),
                        ", ".join(wortlaut[:5]))
        return jsonify(ok=True, deleted=deleted,
                       freed_mb=round(freed / 1048576.0, 1),
                       failed=len(gescheitert), failed_details=gescheitert[:20],
                       nicht_bestaetigt=offen)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_rec_orphans_clean")), 500


# =========================================================================
# v4.2-W44 — Aufnahme-Sitzungen: die Klammer um die Segmente EINES Streams
#
# Ein dreistuendiger Stream liegt bei uns als sechs bis zehn Dateien auf der
# Platte: die signierte TikTok-URL laeuft nach rund 30 Minuten ab (B58 schneidet
# vorher sauber), dazu je eine Datei nach 403, Stall oder Abriss. Das Material
# war also vollstaendig da — nur sagte nichts, dass diese sieben Zeilen EIN
# Stream von 20:00 bis 23:30 sind. Genau deshalb konnte der Betreiber den
# Stream nicht von Anfang bis Ende sehen.
#
# Drei Routen, mehr braucht es nicht: was gibt es (Liste), wie vollstaendig ist
# es (Bericht mit den echten Naht-Luecken), und mach mir eine Datei daraus.
# =========================================================================

_JOIN_LAGE = {}      # session_id -> {"status", "ziel", "seit", "fehler", "mb"}
_JOIN_LOCK = threading.Lock()


def _sitzung_zeilen(conn, sid):
    """Die Segmente einer Sitzung, in Aufnahme-Reihenfolge.

    `deleted_at IS NULL`: eine in den Papierkorb gelegte Datei gehoert nicht in
    das Zusammengefuegte — sie liegt zwar noch auf der Platte, ist aber genau
    deshalb geloescht worden.
    """
    return conn.execute(
        "SELECT id, username, session_id, filepath, file_size, duration_secs, "
        "       started_at, ended_at, created_at FROM recordings "
        "WHERE session_id=? AND deleted_at IS NULL ORDER BY id ASC",
        (sid,)).fetchall()


def _join_ziel(rows):
    """Wohin die Sitzung zusammengefuegt wird. Der Pfad kommt aus der DATENBANK,
    nie aus der Kennung in der Adresse (s. api_recording_session_join).

    v5.43: aus der gespeicherten Kennung, nicht aus der ersten Zeile neu
    gerechnet. Loeschte die Aufbewahrung das erste Segment, hiess die Datei
    sonst ploetzlich anders, und die fertige galt als nicht vorhanden."""
    return _sitzung.zieldatei(_c().recordings_dir, rows[0]["session_id"],
                              privat=any(_raumsperre.privat_datei(r["filepath"]) for r in rows))


def _join_stand(sid, rows):
    """"laeuft", "fehler", "fertig" oder None. Ob es fertig ist, sagt die Datei:
    der Merker im Speicher vergass es mit jedem Neustart (v5.43)."""
    lage = _JOIN_LAGE.get(sid, {}).get("status")
    if lage in ("laeuft", "fehler"):
        return lage
    return "fertig" if os.path.exists(_join_ziel(rows)) else None


def _sitzung_bericht(rows):
    """Brutto, Netto, Luecken und Abdeckung einer Sitzung.

    Die Rechnung steht in nc/aufnahmesitzung.py und nicht hier: sie ist rein,
    und rein heisst pruefbar ohne Datenbank und ohne Stream.
    """
    seg = []
    for r in rows:
        s = _sitzung.sekunden(r["started_at"])
        e = _sitzung.sekunden(r["ended_at"] or r["created_at"])
        if s is None and e is not None and r["duration_secs"]:
            s = e - float(r["duration_secs"])
        if s is not None and e is not None:
            seg.append((s, e))
    lst, summe, brutto, netto = _sitzung.luecken(seg)
    return {
        "segments":     len(rows),
        "gaps":         len(lst),
        "gap_total_s":  round(summe, 1),
        "gap_max_s":    round(max(lst), 1) if lst else 0.0,
        "brutto_s":     round(brutto, 1),
        "netto_s":      round(netto, 1),
        "coverage_pct": _sitzung.abdeckung(seg),
    }


@bp.route("/api/recordings/sessions")
def api_recording_sessions():
    """Welche Streams liegen als Sitzung vor, und wie vollstaendig?"""
    limit = _arg_int("limit", 25, 1, 200)
    user = (request.args.get("user") or "").lstrip("@").strip()
    try:
        with db_conn() as conn:
            sql = ("SELECT session_id FROM recordings "
                   "WHERE session_id IS NOT NULL AND deleted_at IS NULL ")
            args = []
            if user:
                sql += "AND LOWER(username)=LOWER(?) "
                args.append(user)
            sql += "GROUP BY session_id ORDER BY MAX(id) DESC LIMIT ?"
            args.append(limit)
            sids = [r["session_id"] for r in conn.execute(sql, tuple(args)).fetchall()]
            out = []
            for sid in sids:
                rows = _sitzung_zeilen(conn, sid)
                if not rows:
                    continue
                b = _sitzung_bericht(rows)
                b.update({
                    "session_id": sid,
                    "username":   rows[0]["username"],
                    "start":      rows[0]["started_at"] or rows[0]["created_at"],
                    "end":        rows[-1]["ended_at"] or rows[-1]["created_at"],
                    "size_mb":    round(sum((r["file_size"] or 0) for r in rows) / 1048576.0, 1),
                    "joined":     _join_stand(sid, rows),
                })
                out.append(b)
        return jsonify(ok=True, count=len(out), sessions=out)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_recording_sessions")), 500


@bp.route("/api/recordings/session/<sid>")
def api_recording_session(sid):
    """Eine Sitzung mit ihren Segmenten und den Naehten dazwischen."""
    try:
        with db_conn() as conn:
            rows = _sitzung_zeilen(conn, sid)
            if not rows:
                return jsonify(ok=False, error=_t("Sitzung nicht gefunden")), 404
            bericht = _sitzung_bericht(rows)
            segs = []
            vor_ende = None
            for r in rows:
                s = _sitzung.sekunden(r["started_at"])
                e = _sitzung.sekunden(r["ended_at"] or r["created_at"])
                luecke = None
                if vor_ende is not None and s is not None:
                    luecke = round(max(0.0, s - vor_ende), 1)
                vor_ende = e if e is not None else vor_ende
                segs.append({
                    "id": r["id"],
                    "filename": os.path.basename(r["filepath"] or ""),
                    "exists": bool(r["filepath"] and os.path.exists(r["filepath"])),
                    "size_mb": round((r["file_size"] or 0) / 1048576.0, 1),
                    "duration_secs": r["duration_secs"],
                    "started_at": r["started_at"], "ended_at": r["ended_at"],
                    "gap_before_s": luecke,
                })
        return jsonify(ok=True, session_id=sid, report=bericht, segments=segs,
                       join=_JOIN_LAGE.get(sid))
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_recording_session")), 500


def _join_lauf(sid, pfade, ziel, threads, nice):
    """Der eigentliche concat-Lauf, im eigenen Thread.

    Warum ein Thread und keine blockierende Antwort: ein Drei-Stunden-Stream
    sind schnell sechs Gigabyte, und selbst mit -c copy ist das eine Minute
    Plattenarbeit. Eine HTTP-Anfrage, die so lange haengt, blockiert einen
    Flask-Worker und laeuft am Reverse-Proxy in einen Timeout — der Betreiber
    saehe einen Fehler, waehrend ffmpeg fleissig weiterarbeitet.
    """
    listendatei = ziel + ".txt"
    angleich_dir = ziel + ".angleich"
    # ARC-4: erst in die Teildatei, der echte Name erst nach Erfolg — eine
    # halbe Datei unter `ziel` war vor dem Aufraeumer geschuetzt und
    # blockierte jeden weiteren Join mit 409 (s. _sitzung.teildatei).
    teil = _sitzung.teildatei(ziel)
    try:
        # An den Originalen: das Angleichen kodiert den Ton neu, und nach dem
        # Einbrennen des Chats ist der Ton das Einzige, was noch vergleichbar ist.
        enden = [_naht_ende(sid, a, b) for a, b in zip(pfade, pfade[1:])]
        pfade = _tonformat_angleichen(sid, pfade, angleich_dir, threads, nice)
        with open(listendatei, "w", encoding="utf-8") as fh:
            fh.write(_sitzung.concat_liste(pfade, enden))
        cmd = _sitzung.concat_cmd(listendatei, teil, threads=threads, nice=nice)
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
        if r.returncode != 0 or not os.path.exists(teil):
            raise RuntimeError((r.stderr or "").strip()[-400:] or f"rc={r.returncode}")
        os.replace(teil, ziel)
        mb = round(os.path.getsize(ziel) / 1048576.0, 1)
        with _JOIN_LOCK:
            _JOIN_LAGE[sid] = {"status": "fertig", "ziel": ziel, "mb": mb,
                               "seit": datetime.now(timezone.utc).isoformat(),
                               "fehler": None}
        log.info("Sitzung %s zusammengefuegt: %d Segmente → %s (%.1f MB)",
                 sid, len(pfade), os.path.basename(ziel), mb)
        log_event("recording.session.joined", "info",
                  f"Sitzung {sid} zusammengefügt ({len(pfade)} Segmente, {mb} MB)",
                  {"session_id": sid, "segments": len(pfade), "size_mb": mb})
    except Exception as e:
        # Bewusst auf error, nicht auf warning: der Betreiber hat diesen Lauf
        # angestossen und wartet auf ein Ergebnis. Eine Zeile auf warning saehe
        # er in einem ERROR-Log nie — genau das Fehlerbild aus CLAUDE.md.
        log.error("Sitzung %s zusammenfuegen fehlgeschlagen: %s", sid, e)
        with _JOIN_LOCK:
            _JOIN_LAGE[sid] = {"status": "fehler", "ziel": ziel, "mb": 0,
                               "seit": datetime.now(timezone.utc).isoformat(),
                               "fehler": _fehler_text(e, "join")}
    finally:
        # Aufraeumpfad: schlaegt das Loeschen fehl, ist das bedeutungslos.
        try: os.remove(listendatei)
        except OSError: pass
        shutil.rmtree(angleich_dir, ignore_errors=True)
        if os.path.exists(teil):
            try:
                os.remove(teil)
            except OSError as e:
                # NICHT still: eine liegengebliebene Teildatei belegt bis zu
                # Gigabytes; _join_reste_weg nimmt sie vor dem naechsten Join.
                log.error("Sitzung %s: Teildatei %s nicht entfernbar: %s",
                          sid, teil, e)


def _naht_ende(sid, alt, neu):
    """v5.39: ab wann `neu` dasselbe zeigt wie das Ende von `alt` (nc/naht.py).

    Laesst es sich nicht feststellen, bleiben die Sekunden doppelt: daran darf
    das Zusammenfuegen nicht scheitern."""
    try:
        return _naht.ende(alt, neu)
    except Exception as e:
        log.warning("Sitzung %s: Naht nach %s nicht feststellbar (%s) — ueberlappende Sekunden "
                    "bleiben doppelt.", sid, os.path.basename(alt), e)
        return None


def _join_reste_weg(verzeichnis):
    """ARC-4: Reste abgebrochener Joins entfernen (vor jedem neuen Join).

    Unter _JOIN_LOCK, und zwar ueber Auflisten UND Loeschen: die Route setzt
    „laeuft" unter derselben Sperre, bevor sie den Thread startet. Ohne die
    Klammer koennte ein paralleler Join seine frische Listendatei verlieren."""
    with _JOIN_LOCK:
        laufend = [l.get("ziel") for l in _JOIN_LAGE.values()
                   if l.get("status") == "laeuft"]
        for pfad in _sitzung.join_reste(verzeichnis, laufend):
            try:
                if os.path.isdir(pfad):
                    shutil.rmtree(pfad)
                else:
                    os.remove(pfad)
                log.info("Join-Rest entfernt: %s", os.path.basename(pfad))
            except OSError as e:
                log.warning("Join-Rest %s nicht entfernbar: %s", pfad, e)


def _tonformat_angleichen(sid, pfade, angleich_dir, threads, nice):
    """v4.2-W125: Segmente mit abweichendem Tonformat vor dem concat angleichen.

    -> die Pfade, die zusammengefuegt werden (die Originale, wenn alles gleich
    ist, sonst die angeglichenen Kopien in `angleich_dir`).

    Ohne das spielte eine Sitzung ab der Naht mit falscher Geschwindigkeit
    und Tonhoehe, sobald zwei Segmente verschiedene Tonformate trugen — still,
    rc 0, keine Zeile (Begruendung in nc/aufnahmesitzung). Laesst sich ein
    Segment nicht pruefen, bricht der Lauf ab: eine Sitzung, deren Ton
    vielleicht kaputt ist, ist kein Ergebnis.
    """
    formate, takte = [], []
    for p in pfade:
        r = subprocess.run(_sitzung.probe_cmd(p), capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            raise RuntimeError("ffprobe %s: %s" % (os.path.basename(p),
                               (r.stderr or "").strip()[-200:] or "rc=%s" % r.returncode))
        try:
            formate.append(_sitzung.tonformat(r.stdout))
            takte.append(_sitzung.zeitbasis(r.stdout))
        except ValueError as e:
            raise RuntimeError("%s: %s" % (os.path.basename(p), e)) from e
    ton = _sitzung.braucht_angleich(formate)
    if not ton and len(set(takte)) < 2:
        return pfade
    if not ton:
        log.info("Sitzung %s: Zeitbasis unterschiedlich (%s) — die Segmente werden vor dem "
                 "Zusammenfuegen umgepackt, Bild und Ton bleiben unangetastet.",
                 sid, ", ".join(sorted(set(takte))))
        return _segmente_wandeln(pfade, angleich_dir, "Zeitbasis angleichen",
                                 lambda i, aus: _sitzung.takt_cmd(pfade[i], aus, threads=threads,
                                                                  nice=nice))
    unterschiedlich = sorted({"ohne Ton" if f == _sitzung.OHNE_TON else "%s %s %d Hz %dch" % f
                              for f in formate})
    log.info("Sitzung %s: Tonformate unterschiedlich (%s) — %d Segmente werden vor dem "
             "Zusammenfuegen auf AAC 44,1 kHz stereo gebracht, das Bild bleibt unangetastet.",
             sid, ", ".join(unterschiedlich), len(pfade))
    return _segmente_wandeln(pfade, angleich_dir, "Tonformat angleichen",
                             lambda i, aus: _sitzung.angleich_cmd(
                                 pfade[i], aus, formate[i] != _sitzung.OHNE_TON,
                                 threads=threads, nice=nice))


def _segmente_wandeln(pfade, angleich_dir, was, befehl):
    """Jedes Segment mit `befehl(i, ziel)` nach `angleich_dir`. -> die neuen Pfade"""
    os.makedirs(angleich_dir, exist_ok=True)
    neu = []
    for i, pfad in enumerate(pfade):
        aus = os.path.join(angleich_dir, "%03d.mp4" % i)
        r = subprocess.run(befehl(i, aus), capture_output=True, text=True, timeout=3600)
        if r.returncode != 0 or not os.path.isfile(aus) or os.path.getsize(aus) == 0:
            raise RuntimeError("%s %s: %s" % (
                was, os.path.basename(pfad),
                (r.stderr or "").strip()[-300:] or "rc=%s" % r.returncode))
        neu.append(aus)
    return neu


@bp.route("/api/recordings/session/<sid>/join", methods=["POST"])
def api_recording_session_join(sid):
    """Segmente einer Sitzung zu EINER Datei zusammenfuegen (ohne Neukodierung)."""
    with _JOIN_LOCK:
        lage = _JOIN_LAGE.get(sid)
        if lage and lage.get("status") == "laeuft":
            return jsonify(ok=True, status="laeuft", join=lage), 202
    try:
        with db_conn() as conn:
            rows = _sitzung_zeilen(conn, sid)
        if not rows:
            return jsonify(ok=False, error=_t("Sitzung nicht gefunden")), 404
        pfade = [r["filepath"] for r in rows
                 if r["filepath"] and os.path.exists(r["filepath"])]
        if len(pfade) < 2:
            return jsonify(ok=False, error=_t(
                "Weniger als zwei vorhandene Segmente — nichts zusammenzufügen")), 400
        c = _c()
        # Der Zielpfad wird aus dem gebaut, was die DATENBANK haelt — nicht aus
        # der Kennung, die der Aufrufer geschickt hat. Die URL-Kennung ist ab
        # hier nur noch Nachschlage-Schluessel (gebundener SQL-Parameter oben)
        # und Dict-Schluessel; sie beruehrt den Dateipfad nicht mehr.
        #
        # Warum das nicht paranoid ist: nc.sicherpfad.sicher_join saeubert
        # zwar nachweislich, aber die CodeQL-Datenflussanalyse sieht das nicht
        # (die Barriere in .github/codeql deckt nur py/stack-trace-exposure ab)
        # — der Lauf meldete hier zu Recht einen py/path-injection-Befund.
        # Die Barriere blind zu erweitern hiesse, eine Abfrage zu entschaerfen,
        # die sich hier nicht nachpruefen laesst. Den Pfad gar nicht erst aus
        # Fremdeingabe zu bauen ist die kleinere und ehrlichere Aenderung.
        ziel = _join_ziel(rows)
        _join_reste_weg(c.recordings_dir)
        if os.path.exists(ziel) and not (request.get_json(silent=True) or {}).get("force"):
            return jsonify(ok=False, error=_t("Datei existiert bereits — force=true zum Überschreiben"),
                           ziel=os.path.basename(ziel)), 409
        with _JOIN_LOCK:
            _JOIN_LAGE[sid] = {"status": "laeuft", "ziel": ziel, "mb": 0,
                               "seit": datetime.now(timezone.utc).isoformat(),
                               "fehler": None}
        threading.Thread(target=_join_lauf, name=f"join-{sid}"[:15],
                         args=(sid, pfade, ziel, c.ffmpeg_threads_bg, c.ffmpeg_nice_bg),
                         daemon=True).start()
        return jsonify(ok=True, status="laeuft", segments=len(pfade),
                       ziel=os.path.basename(ziel)), 202
    except ValueError as e:
        # nc.sicherpfad wirft, statt still auf einen Ersatzpfad zu fallen.
        return jsonify(ok=False, error=_fehler_text(e, "session_join")), 400
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_recording_session_join")), 500
