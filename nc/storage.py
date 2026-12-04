"""nc.storage — v4.1-W24: Speicherplatz melden und Aufnahmen aufraeumen.

Zwei Funktionen aus dem Monolithen, die je zwei Aufrufergruppen hatten: das
Dashboard-Widget (`/api/storage`) und der stuendliche Aufraeumlauf, sowie der
Gesundheitswert, der `disk.used_percent` liest. Beim Herausloesen der Routen
waere `cleanup()` sonst kopiert worden — sie **loescht Dateien**, und
Kopien loeschender Funktionen laufen irgendwann auseinander.

**Die Verzeichnisse kommen als Argument herein**, nicht aus os.getenv: der
Aufrufer kennt sie schon, und ein zweiter Lesepfad waere eine zweite Wahrheit
ueber die beiden wichtigsten Verzeichnisse des Bestands.

`cleanup()` loescht Dateien, **nicht** die Datenbankeintraege. Das ist
Absicht: der Betreiber soll weiter sehen, dass es die Aufnahme gab — sie ist
nur nicht mehr abrufbar. Wer hier ein DELETE ergaenzt, nimmt ihm die
Historie. (Die andere Richtung — Eintrag UND Datei weg — macht bewusst
nc/retention.py.)

════════════════════════════════════════════════════════════════════════
DER DIVISOR — v4.2-W89
════════════════════════════════════════════════════════════════════════
`forecast()` teilte die Bytes der letzten sieben Tage durch `len(rows)`, und
das ist die Zahl der Tage **mit** Aufnahmen: `GROUP BY SUBSTR(created_at,1,10)`
liefert nur solche. Wer an zwei von sieben Tagen aufnimmt, bekam damit den
Durchschnitt seiner AKTIVEN Tage als Tagesdurchschnitt verkauft — die
Wachstumsrate bis zu siebenfach zu hoch, `days_until_full` entsprechend zu
pessimistisch. Auf diese Zahl hin raeumt der Betreiber auf, also loescht er
Aufnahmen, die er haette behalten koennen.

Stumpf durch sieben zu teilen waere aber die andere Haelfte desselben Fehlers,
und die ist gefaehrlicher: ein Bestand, der erst seit zwei Tagen laeuft, hat
fuenf strukturell leere Tage im Fenster. Die mitzuzaehlen macht die Prognose zu
OPTIMISTISCH — und dann laeuft die Platte voll, waehrend das Deck Ruhe meldet.
Eine zu optimistische Prognose kostet Aufnahmen, eine zu pessimistische nur
Platz.

Entschieden wird deshalb an einer Ja/Nein-Frage: **gibt es Aufnahmen vor dem
Fenster?**

    ja    Alle sieben Tage sind echt beobachtet. Die leeren darunter sind
          echte Nulltage und gehoeren in den Durchschnitt. Divisor 7.

    nein  Dieser Bestand ist juenger als das Fenster. Die fehlenden Tage sind
          keine Ruhe, sondern Nichtwissen — geteilt wird durch die Tage mit
          Daten, also weiter auf der pessimistischen Seite.

Bewusst KEIN Zerlegen von `MIN(created_at)`: ein Zeitstempel aus der Datenbank
muesste geparst werden, das Parsen muesste auffangen, und der Auffang waere
genau der stille `except`, den tools/stillecheck.py zaehlt — an einer Stelle,
an der er eine falsche Zahl erzeugt statt eines Fehlers. Ein COUNT beantwortet
dieselbe Frage ohne diese Kette.
"""

import logging
import os
import shutil
import time
from datetime import datetime, timedelta, timezone

from nc.dbwrap import db_conn
from nc.stats import _dir_stats

log = logging.getLogger("TikTokBot")


def stats(recordings_dir: str, archive_dir: str = "",
          retain_days: int = 0) -> dict:
    """Dashboard-Widget-Daten. Liefert Recordings + Archive + freier Platz."""
    rec_stats = _dir_stats(recordings_dir)
    arch_stats = _dir_stats(archive_dir) if archive_dir else {"exists": False}
    # Freier Platz auf der Disk wo recordings_dir liegt
    try:
        st = shutil.disk_usage(recordings_dir if os.path.isdir(recordings_dir) else ".")
        # B1-Fix: used_percent ergänzen. api_health_score und api_ai_diagnose
        # haben das Feld erwartet, fanden es aber nie — Disk-Component im
        # Health-Score blieb deshalb permanent bei 70/100 mit Note "?".
        used_pct = round(st.used / st.total * 100, 1) if st.total else None
        disk = {"total_bytes": st.total, "used_bytes": st.used,
                "free_bytes": st.free, "used_percent": used_pct}
    except Exception as e:
        log.warning(f"disk_usage failed: {e}")
        disk = {"total_bytes": None, "used_bytes": None,
                "free_bytes": None, "used_percent": None}
    # DB-Count der Recording-Einträge (Datei evt. gelöscht aber DB-Eintrag
    # bleibt — cleanup() raeumt die Platte auf, nicht die Historie).
    #
    # v4.2-W89: `deleted_at IS NULL` ergaenzt. Der Papierkorb lief hier mit,
    # und `forecast()` zwei Funktionen weiter zaehlte ihn ausdruecklich nicht
    # — zwei Zahlen im selben Widget, die dasselbe zu zaehlen behaupten und
    # auseinanderlaufen. Das Deck schreibt daneben "N files"; eine Aufnahme im
    # Papierkorb ist keine. Damit der Papierkorb dabei nicht unsichtbar wird,
    # kommt er als eigene Zahl mit, statt aus der Summe zu verschwinden.
    try:
        with db_conn() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS c FROM recordings "
                "WHERE deleted_at IS NULL").fetchone()
            db_count = row["c"] if row else 0
            row = conn.execute(
                "SELECT COUNT(*) AS c FROM recordings "
                "WHERE deleted_at IS NOT NULL").fetchone()
            trash_count = row["c"] if row else 0
    except Exception as e:
        log.warning(f"recordings count failed: {e}")
        db_count = None
        trash_count = None
    return {
        "recordings_dir": rec_stats,
        "archive_dir":    arch_stats,
        "disk":           disk,
        "db_recording_count": db_count,
        "db_trash_count":     trash_count,
        "retention_days": retain_days,
    }

def _markierte_pfade() -> set:
    """Absolute Pfade aller markierten (starred) Aufnahmen. Wirft bei
    Datenbankfehler — der Aufrufer bricht dann ab, statt zu raten."""
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT filepath FROM recordings WHERE COALESCE(starred, 0) = 1"
        ).fetchall()
    return {os.path.abspath(r["filepath"]) for r in rows if r["filepath"]}


# AUF-1: was cleanup() ueberhaupt loeschen darf. Eine ERLAUBNISliste, keine
# Verbotsliste: im Aufnahmeordner liegen auch Zustandsdateien, die der Bot
# dort ablegt — twitch_oauth.json, youtube_oauth.json (Refresh-Token),
# tg_topics.json, tg_migriert.json, pending_uploads.json. Bis hier loeschte
# der taegliche Lauf JEDE regulaere Datei aelter als RECORDINGS_RETAIN_DAYS:
# eine YouTube-Kopplung, die zwei Wochen lang nicht neu geschrieben wurde,
# war danach weg und der Restream still getrennt, und Telegram legte jedes
# Forum-Thema neu an. Eine Verbotsliste haette beim naechsten neuen
# Zustandsfile wieder geloescht; eine Erlaubnisliste kann nur zu wenig
# loeschen. Dieselbe Menge wie `_VIDEO_EXTS` in bot.py (Disk-Guard).
AUFNAHME_ENDUNGEN = frozenset({".mp4", ".flv", ".ts", ".mkv", ".webm", ".m4v",
                               ".mov", ".avi", ".m2ts", ".part"})


def cleanup(recordings_dir: str, days: int = 0,
            dry_run: bool = False, bestaetigt=None) -> dict:
    """Löscht Recordings-Files (nur AUFNAHME_ENDUNGEN, s. dort) älter als
       `days` Tage von Disk. DB-Einträge
       werden NICHT gelöscht (User kann immer noch sehen dass es Aufnahmen
       gab — sie sind nur nicht mehr abrufbar).

       Bei dry_run=True wird NICHT geloescht: die Zahlen stehen dann in
       `would_delete`/`would_free_bytes`, und `deleted`/`freed_bytes` bleiben
       0. Wer nur `deleted` liest, kann den Probelauf damit nicht mehr fuer
       einen Loeschlauf halten.

       Aufrufer: hourly background task (wenn retain_days > 0)
       oder manueller Dashboard-Button.

       v5.21: der Probelauf nennt die Dateien (`namen`), und der Knopf schickt
       sie als `bestaetigt` zurueck — geloescht wird nur, was darin steht.
       Bis dahin rechnete der Loeschlauf neu und nahm alles, was JETZT aelter
       als `days` war: wer die Vorschau ueber Nacht offen liess, bestaetigte
       „7 Aufnahmen" und verlor die, die seither ueber die Grenze gerutscht
       waren. Was so liegen bleibt, zaehlt `nicht_bestaetigt`. Die stuendliche
       Schleife ruft ohne — sie folgt RECORDINGS_RETAIN_DAYS, nicht einer
       Vorschau."""
    if days <= 0:
        return {"deleted": 0, "freed_bytes": 0, "skipped": 0, "errors": 0,
                "would_delete": 0, "would_free_bytes": 0,
                "reason": "RECORDINGS_RETAIN_DAYS=0 (cleanup disabled)"}
    if not os.path.isdir(recordings_dir):
        return {"deleted": 0, "freed_bytes": 0, "skipped": 0, "errors": 0,
                "would_delete": 0, "would_free_bytes": 0,
                "reason": f"{recordings_dir} does not exist"}
    cutoff = time.time() - (days * 86400)
    # v4.2-W149: markierte Aufnahmen bleiben (siehe nc/retention.py). Ohne die
    # Liste laesst sich nicht entscheiden, was markiert ist — dann wird nicht
    # geraten, sondern abgebrochen (dieselbe Regel wie BestandUnbekannt, W91):
    # Raten hiesse hier, im Zweifel genau die Aufnahme zu loeschen, die
    # jemand ausdruecklich behalten wollte.
    try:
        geschuetzt = _markierte_pfade()
    except Exception as e:
        log.warning("cleanup_old_recordings: markierte Aufnahmen nicht lesbar "
                    "— Aufraeumen ausgesetzt: %s", e)
        return {"deleted": 0, "freed_bytes": 0, "skipped": 0, "errors": 1,
                "would_delete": 0, "would_free_bytes": 0,
                "error": "Datenbank nicht lesbar — markierte Aufnahmen unbekannt"}
    # v4.2-W89: der Probelauf zaehlt in EIGENE Felder. Vorher lief er in
    # `deleted`/`freed_bytes` mit, und ein Aufrufer, der nur `deleted` liest,
    # konnte nicht unterscheiden, ob gerade 40 Aufnahmen geloescht wurden oder
    # nur gezaehlt — `dry_run: True` stand daneben, aber ein Feld, das man
    # zusaetzlich lesen MUSS, um das Hauptfeld richtig zu deuten, wird
    # irgendwann nicht gelesen. Das Deck war fuer die richtige Form uebrigens
    # schon gebaut: `ops6Cleanup` liest `d.would_delete` als Rueckfall, nur
    # lieferte das Modul es nie.
    deleted = 0; freed = 0; skipped = 0; errors = 0
    wuerde = 0; wuerde_frei = 0
    namen = []; offen = 0
    try:
        for entry in os.scandir(recordings_dir):
            if not entry.is_file(follow_symlinks=False):
                continue
            if os.path.splitext(entry.path)[1].lower() not in AUFNAHME_ENDUNGEN:
                continue        # AUF-1: Zustandsdateien sind keine Aufnahmen
            try:
                st = entry.stat(follow_symlinks=False)
            except OSError:
                errors += 1; continue
            if st.st_mtime >= cutoff or os.path.abspath(entry.path) in geschuetzt:
                skipped += 1; continue
            if dry_run:
                wuerde += 1; wuerde_frei += st.st_size
                namen.append(entry.name)
                continue
            if bestaetigt is not None and entry.name not in bestaetigt:
                offen += 1; continue        # seit der Vorschau dazugekommen
            try:
                os.remove(entry.path)
                deleted += 1; freed += st.st_size
            except OSError as e:
                log.warning(f"cleanup_old_recordings: {entry.path}: {e}")
                errors += 1
    except OSError as e:
        log.warning(f"cleanup_old_recordings scandir: {e}")
        return {"deleted": deleted, "freed_bytes": freed, "skipped": skipped,
                "would_delete": wuerde, "would_free_bytes": wuerde_frei,
                "errors": errors + 1, "error": str(e)}
    return {"deleted": deleted, "freed_bytes": freed, "skipped": skipped,
            "would_delete": wuerde, "would_free_bytes": wuerde_frei,
            "namen": namen, "nicht_bestaetigt": offen,
            "errors": errors, "dry_run": dry_run, "retain_days": days}


# ---- Notfall-Raeumen bei voller Platte (Disk-Guard) ---------------------------
#
# v4.2-W176: `_disk_autoclean` im Bot loeschte ab 88 % Belegung die AELTESTEN
# Videos im Aufnahmeordner — ohne nachzusehen, ob eine davon markiert (starred)
# oder ueberhaupt gesichert war. Der Docstring versprach „nur backed_up", der
# Code kannte die Spalte nicht. Und die Liste der laufenden Aufnahmen stand in
# `except Exception: pass`: bei gesperrter Datenbank — unter Plattenlast, also
# genau dann, wenn der Waechter anspringt, Alltag — war die Schutzmenge leer.
#
# Jetzt: geloescht wird nur, was die Datenbank als gesichert und NICHT markiert
# fuehrt, und nichts, was gerade aufgenommen wird. Ist die Datenbank nicht
# lesbar, wird nicht geraten (BestandUnbekannt, dieselbe Regel wie W91 und
# W149): „ich weiss nicht, was gesichert ist" heisst „ich darf nichts loeschen".


class BestandUnbekannt(RuntimeError):
    """Die Datenbank war nicht lesbar — welche Aufnahme gesichert, markiert
    oder gerade offen ist, laesst sich nicht entscheiden."""


def _notfall_bestand():
    """-> (aktiv, loeschbar): absolute Pfade der offenen Aufnahmen und der
    gesicherten, nicht markierten. Wirft bei Datenbankfehler."""
    with db_conn() as conn:
        aktiv = {os.path.abspath(r["output_file"]) for r in conn.execute(
            "SELECT output_file FROM trackings WHERE recording=1").fetchall()
            if r["output_file"]}
        rows = conn.execute(
            "SELECT filepath FROM recordings "
            "WHERE COALESCE(backed_up, 0) = 1 AND COALESCE(starred, 0) = 0"
        ).fetchall()
    return aktiv, {os.path.abspath(r["filepath"]) for r in rows if r["filepath"]}


def notfall_raeumen(recordings_dir: str, video_exts, pct_fn, ziel_pct: float,
                    entfernen=os.remove) -> dict:
    """Loescht die aeltesten GESICHERTEN, nicht markierten Aufnahmen, bis
    `pct_fn()[0]` auf `ziel_pct` gefallen ist.

    Rueckgabe: deleted, freed_bytes, geschont (Videos, die nicht geloescht
    werden durften — ungesichert, markiert oder ohne Datenbankeintrag),
    fehler. Wirft `BestandUnbekannt`, wenn die Datenbank nicht lesbar ist.
    `entfernen` ist nur fuer den Vertrag austauschbar."""
    try:
        aktiv, loeschbar = _notfall_bestand()
    except Exception as e:
        raise BestandUnbekannt(str(e)) from e
    kandidaten, geschont, fehler = [], 0, 0
    for root, _dirs, files in os.walk(recordings_dir):
        for f in files:
            if os.path.splitext(f)[1].lower() not in video_exts:
                continue
            fp = os.path.join(root, f)
            ap = os.path.abspath(fp)
            if ap in aktiv:
                continue
            if ap not in loeschbar:
                geschont += 1
                continue
            try:
                kandidaten.append((os.path.getmtime(fp), os.path.getsize(fp), fp))
            except OSError as e:
                log.warning("Disk-Guard: %s nicht lesbar: %s", fp, e)
                fehler += 1
    kandidaten.sort()   # aelteste zuerst
    deleted, freed = 0, 0
    for _mt, sz, fp in kandidaten:
        if pct_fn()[0] <= ziel_pct:
            break
        try:
            entfernen(fp)
        except OSError as e:
            log.warning("Disk-Guard: %s nicht loeschbar: %s", fp, e)
            fehler += 1
            continue
        deleted += 1
        freed += sz
        log.info("DISK-GUARD: gelöscht %s (%.0f MB)", os.path.basename(fp), sz / 1048576)
    return {"deleted": deleted, "freed_bytes": freed, "geschont": geschont,
            "fehler": fehler}


# ---- Wann ist die Platte voll? ----------------------------------------------

# Breite des Beobachtungsfensters in Tagen. Steht als Konstante da, weil die
# Zahl an drei Stellen gebraucht wird (Abfrage, Divisor, Meldetext) und drei
# handgeschriebene Siebener irgendwann auseinanderlaufen.
FENSTER_TAGE = 7


def _basis_tage(aeltere_vorhanden: bool, tage_mit_daten: int) -> int:
    """Durch wie viele Tage ist zu teilen? -> int >= 1

    Siehe den Abschnitt DER DIVISOR im Modul-Docstring. Kurz: gibt es
    Aufnahmen VOR dem Fenster, sind alle sieben Tage echt beobachtet und die
    leeren darunter sind echte Nulltage. Gibt es keine, ist dieser Bestand
    juenger als das Fenster, und dann waeren die fehlenden Tage keine Ruhe,
    sondern Nichtwissen — dort bleibt es bei den Tagen mit Daten, also bei
    der pessimistischen Seite.
    """
    if aeltere_vorhanden:
        return FENSTER_TAGE
    return max(1, tage_mit_daten)


def forecast(recordings_dir: str) -> dict:
    """Linear regression über recordings der letzten 7d → wann ist die Disk voll?
       Returns: {days_until_full, daily_growth_mb, recordings_per_day, ...}"""
    try:
        with db_conn() as conn:
            # Last 7d, daily aggregates
            cutoff = (datetime.now(timezone.utc)
                      - timedelta(days=FENSTER_TAGE)).isoformat()
            rows = conn.execute(
                "SELECT SUBSTR(created_at, 1, 10) AS day, "
                "  COUNT(*) AS n, SUM(COALESCE(file_size, 0)) AS bytes "
                "FROM recordings "
                "WHERE created_at >= ? AND deleted_at IS NULL "
                "GROUP BY SUBSTR(created_at, 1, 10) "
                "ORDER BY day ASC",
                (cutoff,)).fetchall()
            # Reicht dieser Bestand ueber das Fenster hinaus? Eine
            # Ja/Nein-Frage statt eines Zeitstempels, den erst wieder jemand
            # zerlegen muss — und sie laeuft ueber idx_recordings_created.
            aelter = conn.execute(
                "SELECT COUNT(*) AS c FROM recordings "
                "WHERE created_at < ? AND deleted_at IS NULL",
                (cutoff,)).fetchone()
            aeltere_vorhanden = bool(aelter and aelter["c"])
    except Exception as e:
        log.warning(f"compute_storage_forecast: {e}")
        return {"days_until_full": None, "daily_growth_mb": 0, "error": str(e)}

    if not rows:
        return {"days_until_full": None, "daily_growth_mb": 0,
                "recordings_per_day": 0, "samples": 0,
                "free_gb": None, "note": "no recordings in last 7d"}

    daily_bytes = [(r["bytes"] or 0) for r in rows]
    daily_count = [r["n"] for r in rows]
    basis = _basis_tage(aeltere_vorhanden, len(rows))
    avg_bytes = sum(daily_bytes) / basis
    avg_count = sum(daily_count) / basis

    free_gb = None
    try:
        st = shutil.disk_usage(recordings_dir if os.path.isdir(recordings_dir) else ".")
        free_bytes = st.free
        free_gb = round(free_bytes / 1024**3, 2)
        if avg_bytes > 0:
            days = free_bytes / avg_bytes
            return {
                "days_until_full": round(days, 1),
                "daily_growth_mb": round(avg_bytes / 1024 / 1024, 1),
                "recordings_per_day": round(avg_count, 1),
                "samples": len(rows),
                "basis_tage": basis,
                "free_gb": free_gb,
                "trend": [{"day": r["day"], "mb": round((r["bytes"] or 0)/1024/1024, 1),
                           "count": r["n"]} for r in rows],
            }
    except Exception as e:
        log.warning(f"forecast disk_usage failed: {e}")
    return {"days_until_full": None, "daily_growth_mb": round(avg_bytes/1024/1024, 1),
            "recordings_per_day": round(avg_count, 1), "samples": len(rows),
            "basis_tage": basis, "free_gb": free_gb}
