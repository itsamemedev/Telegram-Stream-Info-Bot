"""nc.archive — Archiv-Regeln, Retention, Duplikat-Scan.

Extrahiert aus bot.py. Reine Datei-/DB-Logik ohne Bot-Globals."""

import logging
import time as _time
from datetime import datetime, timezone, timedelta  # noqa: F401
import os
import re

from hashlib import md5 as _md5, sha256 as _sha256
from typing import Optional

from nc.dbwrap import db_conn
from nc.sqlutil import _archive_where_clause, _archive_sort_clause, _ARCHIVE_KIND_MAP
from nc import ortszeit
from nc import meldetakt as _meldetakt

log = logging.getLogger("TikTokBot")

# v4.2-W98: hier stand ein Import von nc.sicherpfad. Er ist entfallen, weil
# `uebernehmen` keinen Pfad mehr aus der Anfrage baut — es waehlt aus seiner
# eigenen Fundliste. Ein Riegel gegen Fremdeingabe, wo keine Fremdeingabe
# mehr ankommt, waere toter Code, der Sicherheit suggeriert.
#
# Wonach der Ordner-Scan sucht (v4.2-W98). Bewusst nur Video: der Knopf im
# Deck heisst "Ordner pruefen" und steht im Archiv, das der Betreiber mit
# Aufnahmen fuellt. Wer Audio oder Bilder einsammeln will, schickt die
# Endungen mit — die Vorgabe soll nicht ungefragt ein Verzeichnis voller
# Vorschaubilder ins Archiv holen.
VIDEO_ENDUNGEN = (".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v",
                  ".ts", ".flv", ".mpg", ".mpeg")

# v4.0-W110: vom Bot injiziert. Frueher lasen die vier unten verschobenen
# Funktionen ARCHIVE_DIR als Bot-Global; sie lagen deshalb im Laufzeitkontext
# statt hier, wo sie thematisch hingehoeren.
_ARCHIVE_DIR = ""


def configure(*, archive_dir=None):
    """Vom Bot einmal beim Start gerufen."""
    global _ARCHIVE_DIR
    if archive_dir is not None:
        _ARCHIVE_DIR = archive_dir



def run_archive_file_check():
    """F38: Geht ALLE Archive-DB-Einträge durch und prüft ob die Datei
       physisch existiert. Liefert {missing: [{id, filename, filepath}, ...],
       checked: N, missing_count: M, total_size_missing}.
       Read-only — entfernt nichts. Der User entscheidet was mit fehlenden
       Einträgen passieren soll.
    """
    missing = []
    checked = 0
    total_size_missing = 0
    try:
        with db_conn() as conn:
            rows = conn.execute(
                "SELECT id, filename, filepath, size_bytes, created_at "
                "FROM archive ORDER BY id DESC").fetchall()
        for r in rows:
            checked += 1
            fp = r["filepath"]
            if not fp or not os.path.exists(fp):
                missing.append({
                    "id":         r["id"],
                    "filename":   r["filename"],
                    "filepath":   fp or "",
                    "size_bytes": r["size_bytes"] or 0,
                    "created_at": ortszeit.iso(r["created_at"]),
                })
                total_size_missing += (r["size_bytes"] or 0)
    except Exception as e:
        # v5.44: bis hier eine Warnung und „Geprueft: 0 · fehlend: 0" im Deck —
        # eine unlesbare Datenbank sah aus wie ein heiles Archiv.
        raise BestandUnbekannt("Archivtabelle nicht lesbar (%s)" % type(e).__name__) from e
    return {
        "checked":            checked,
        "missing_count":      len(missing),
        "total_size_missing": total_size_missing,
        "missing":            missing,
    }


class BestandUnbekannt(RuntimeError):
    """Die Liste der bekannten Archiv-Eintraege war nicht zu lesen.

    Eigene Klasse, damit die Route sie von einem gewoehnlichen Fehler
    unterscheiden kann: hier ist nichts kaputt, wir wissen nur nicht genug,
    um zu entscheiden. Dieselbe Klasse wie
    nc.routes.recordings.BestandUnbekannt (v4.2-W91), aus demselben Grund —
    dort verwandelte ein leeres `known` ein "raeum die Reste weg" in ein
    "loesche alle Aufnahmen". Hier ist die Richtung umgekehrt und der Schaden
    kleiner, aber die Regel ist dieselbe: "ich weiss nicht, was in der
    Datenbank steht" heisst "ich kann nicht entscheiden, was fehlt".
    """


def _bekannte_pfade(conn):
    """Alle filepath-Werte der Archivtabelle, vergleichbar gemacht.

    Der Schluessel ist `os.path.abspath` auf BEIDEN Seiten — der DB-Wert hier
    und der Fundort beim Scan. Ohne das entscheidet die Schreibweise ueber
    das Ergebnis: steht in der Datenbank ein relativer Pfad (weil jemand
    ARCHIVE_DIR relativ gesetzt hat) und der Scan liefert einen absoluten,
    sieht JEDE bereits eingetragene Datei wie eine neue aus, und der Knopf
    bietet an, das ganze Archiv ein zweites Mal aufzunehmen.

    Das ist nicht ausgedacht: genau diese Klasse Fehler — dieselbe Datei
    unter zwei Schreibweisen — hat in v4.2-W97 jedes Zusammenfuegen einer
    Sitzung scheitern lassen (`recordings/recordings/…`).
    """
    return set(
        os.path.abspath(r["filepath"])
        for r in conn.execute("SELECT filepath FROM archive").fetchall()
        if r["filepath"])


def _scan_kandidaten(scan_root, endungen):
    """Alle in Frage kommenden Dateien unter `scan_root`, absolut. -> Liste.

    Eigener Schritt, weil hier die Auswahlregeln stehen und sonst nichts:
    versteckte Ordner und `tmp/` bleiben aussen vor, Punktdateien auch, und
    es zaehlen nur die Endungen. Dieselbe Regel wie beim Dubletten-Scan,
    damit beide Ordner-Knoepfe denselben Bestand sehen.
    """
    kandidaten = []
    for wurzel, verzeichnisse, dateien in os.walk(scan_root):
        verzeichnisse[:] = [d for d in verzeichnisse
                            if not d.startswith(".") and d != "tmp"]
        for name in dateien:
            if name.startswith(".") or not name.lower().endswith(endungen):
                continue
            kandidaten.append((name, os.path.abspath(os.path.join(wurzel, name))))
    return kandidaten


def _scan_eintrag(name, voll, basis):
    """Ein Fund als Datensatz — oder None, wenn die Datei nicht lesbar ist.

    Der None-Fall ist NICHT still: der harmlose Anlass ist "zwischen listdir
    und stat verschwunden", derselbe Zweig faengt aber ein Rechteproblem, und
    dann fehlt die Datei DAUERHAFT in der Liste, ohne dass jemand erfaehrt
    warum — der Betreiber sucht die Aufnahme, die er auf der Platte sieht,
    und der Knopf schweigt.

    Gedrosselt ueber nc.meldetakt und nicht eine Zeile je Datei: ein
    Verzeichnis mit falschen Rechten hat sie alle, und tausend gleiche Zeilen
    sind so unlesbar wie keine. Der Schluessel ist der Kanal, nicht die
    Datei — sonst drosselt jede Datei fuer sich und es drosselt nichts
    (derselbe Fehler wie in W97, eine Ebene tiefer).
    """
    try:
        st = os.stat(voll)
    except OSError as e:
        laut, unterdrueckt = _meldetakt.melden(
            "archiv-scan", e.__class__.__name__, _time.monotonic())
        if laut:
            log.warning("Ordner-Scan: %s ist nicht lesbar (%s) und fehlt "
                        "deshalb in der Liste — Rechte am Verzeichnis "
                        "pruefen.%s", voll, e, _meldetakt.zusatz(unterdrueckt))
        return None
    return {
        "name":     name,
        # Der relative Name ist der SCHLUESSEL, mit dem das Deck auswaehlt —
        # nicht der Pfad. Warum das der Unterschied zwischen sicher und
        # unsicher ist, steht bei `uebernehmen`.
        "rel":      os.path.relpath(voll, basis),
        "pfad":     voll,
        "mb":       round(st.st_size / 1048576.0, 2),
        "bytes":    st.st_size,
        "geaendert": datetime.fromtimestamp(
            st.st_mtime, timezone.utc).isoformat(timespec="seconds"),
        "art":      _kind_from_filename(name),
    }


def finde_ohne_eintrag(scan_root, endungen=None, max_treffer=2000):
    """Dateien unter `scan_root`, zu denen KEINE Archivzeile existiert.

    Die Gegenrichtung zu `run_archive_file_check`: dort Eintraege ohne Datei,
    hier Dateien ohne Eintrag. Bis v4.2-W98 gab es diese Richtung gar nicht —
    eine Datei, die im Archivordner liegt und keine Zeile hat, war im Deck
    schlicht nicht vorhanden. Nach einem Neuaufbau der Datenbank betrifft das
    den kompletten Bestand.

    Read-only. Geliefert wird eine Liste, entschieden wird im Deck.

    `max_treffer` deckelt die Antwort: ein Archivordner mit 50.000 fremden
    Dateien wuerde das Deck sonst mit einer Liste erschlagen, die niemand
    durchsieht. `None` heisst "kein Deckel" — `uebernehmen` braucht die VOLLE
    Liste, sonst nimmt "alles aufnehmen" bei 2001 Dateien stillschweigend nur
    2000 und meldet Erfolg. Die volle Zahl steht immer in `gesamt`: ein
    gedeckeltes Ergebnis, das seine eigene Unvollstaendigkeit verschweigt,
    waere schlimmer als keines.
    """
    endungen = tuple(e.lower() for e in (endungen or VIDEO_ENDUNGEN))
    if not scan_root or not os.path.isdir(scan_root):
        return {"ok": False, "grund": "verzeichnis_fehlt", "scan_root": scan_root or "",
                "gefunden": [], "gesamt": 0, "geprueft": 0, "unlesbar": 0,
                "gedeckelt": False}
    try:
        with db_conn() as conn:
            bekannt = _bekannte_pfade(conn)
    except Exception as e:
        raise BestandUnbekannt(
            "die Liste der bekannten Archiv-Eintraege war nicht zu lesen (%s). "
            "Ohne sie gilt jede Datei als neu, und der Knopf boete an, das "
            "ganze Archiv ein zweites Mal aufzunehmen." % e) from e

    basis = os.path.abspath(scan_root)
    kandidaten = _scan_kandidaten(scan_root, endungen)
    gefunden, unlesbar, gesamt = [], 0, 0
    for name, voll in kandidaten:
        if voll in bekannt:
            continue
        if max_treffer is not None and len(gefunden) >= max_treffer:
            gesamt += 1
            continue
        eintrag = _scan_eintrag(name, voll, basis)
        if eintrag is None:
            unlesbar += 1
            continue
        gesamt += 1
        gefunden.append(eintrag)
    gefunden.sort(key=lambda e: e["geaendert"], reverse=True)
    # `unlesbar` steht auch in der Antwort und nicht nur im Log: das Deck
    # zeigt die Zahl neben dem Ergebnis. Eine Fundliste, die still kuerzer
    # ist als der Ordner, waere dieselbe halbe Wahrheit wie ein gedeckeltes
    # Ergebnis ohne `gedeckelt`.
    return {"ok": True, "grund": "", "scan_root": scan_root,
            "gefunden": gefunden, "gesamt": gesamt,
            "geprueft": len(kandidaten), "unlesbar": unlesbar,
            "gedeckelt": gesamt > len(gefunden)}


def uebernehmen(scan_root, auswahl=None, endungen=None):
    """Gefundene Dateien in die Archivtabelle aufnehmen. -> Bericht.

    `auswahl` ist eine Menge RELATIVER NAMEN aus einem vorherigen Scan, oder
    None fuer alle. Sie ist ein **Filter**, nie eine Pfadquelle.

    v4.2-W98 — warum das so gebaut ist und nicht "Pfade hereinreichen":
    die erste Fassung nahm die Pfade aus der Anfrage und riegelte sie mit
    `nc.sicherpfad.unter()` ab. Das war nachweislich dicht (der Vertrag faengt
    den `../`-Ausbruch), aber CodeQL meldete zwei High-Severity-Befunde
    "Uncontrolled data used in path expression" auf `os.path.isfile` und
    `os.path.getsize` — die Datenflussanalyse sieht `unter()` nicht als
    Barriere. Dasselbe war bei `api_recording_session_join` schon einmal der
    Fall, und CLAUDE.md hat daraus die Regel gemacht: die Abfrage blind zu
    entschaerfen hiesse, eine Pruefung abzuschalten, die sich hier nicht
    nachpruefen laesst — **den Pfad gar nicht erst aus Fremdeingabe zu bauen
    ist die kleinere und ehrlichere Aenderung.**

    Deshalb scannt diese Funktion SELBST und nimmt nur Pfade, die aus
    `os.walk` ueber den serverseitigen Ordner stammen. Aus der Anfrage kommt
    danach nur noch ein Zeichenketten-Vergleich.

    Das ist nicht bloss der Abfrage zuliebe richtig: zwischen Anzeige und
    Knopfdruck koennen Minuten liegen. Eine Liste von vorhin ist eine
    Behauptung ueber den Ordner, keine Beobachtung — dieselbe Lehre wie beim
    Aufraeumer in W91, dort mit der Datenbank statt mit dem Ordner.

    Jede Datei einzeln: eine, die scheitert, darf die anderen nicht
    mitnehmen. Der haeufigste Fehlschlag ist erwartet — auf
    `archive.filepath` liegt ein UNIQUE, ein zweiter Anlauf prallt dort ab.
    """
    wurzel = os.path.abspath(scan_root or "")
    bericht = {"aufgenommen": 0, "uebersprungen": 0, "fehler": 0,
               "ids": [], "meldungen": []}
    if not wurzel or not os.path.isdir(wurzel):
        bericht["meldungen"].append("Scan-Verzeichnis fehlt: %s" % (scan_root or "—"))
        bericht["fehler"] = len(auswahl or [])
        return bericht

    # Wirft BestandUnbekannt weiter, wenn die Datenbank nicht zu lesen war —
    # ohne Kenntnis des Bestands laesst sich keine Dublette ausschliessen.
    ergebnis = finde_ohne_eintrag(wurzel, endungen, max_treffer=None)
    offen = {e["rel"]: e["pfad"] for e in ergebnis["gefunden"]}

    if auswahl is None:
        dran = list(ergebnis["gefunden"])
    else:
        gewuenscht = {str(a) for a in auswahl}
        dran = [e for e in ergebnis["gefunden"] if e["rel"] in gewuenscht]
        # Was die Anfrage nannte und der Scan nicht kennt, gehoert benannt.
        # Stillschweigend zu uebergehen hiesse: der Betreiber waehlt fuenf
        # Dateien aus, drei werden aufgenommen, und nichts sagt warum.
        for fehlt in sorted(gewuenscht - set(offen)):
            bericht["fehler"] += 1
            bericht["meldungen"].append(
                "%s steht nicht in der Fundliste — schon eingetragen, "
                "verschwunden oder ausserhalb des Ordners"
                % os.path.basename(str(fehlt)))

    for e in dran:
        voll = e["pfad"]
        try:
            eid = add_archive_entry(
                filename=os.path.basename(voll), filepath=voll,
                title=None, notes="per Ordner-Scan aufgenommen (v4.2-W98)",
                size=e["bytes"], mime=None, source_url=None)
            bericht["aufgenommen"] += 1
            bericht["ids"].append(eid)
        except Exception as fehler:
            # Nicht still: der Betreiber hat diesen Lauf angestossen und
            # wartet auf ein Ergebnis. Der haeufigste Fall ist die UNIQUE-
            # Kollision, und auch die gehoert benannt statt verschluckt.
            bericht["fehler"] += 1
            bericht["meldungen"].append("%s: %s" % (e["name"], fehler))
            log.warning("Ordner-Scan: %s nicht aufgenommen: %s", voll, fehler)
    return bericht


def evaluate_archive_rule(condition: dict, recording_row) -> bool:
    """Sehr einfache rule-engine. Conditions:
       {min_size_mb: 50}   → file_size >= 50 MB
       {username_contains: "music"}
       {min_duration_secs: 600}
       {username_in: ["alice", "bob"]}
       Operator AND-verknüpft alle keys."""
    try:
        size_mb = (recording_row.get("file_size") or 0) / 1024 / 1024
        if "min_size_mb" in condition:
            if size_mb < float(condition["min_size_mb"]): return False
        if "max_size_mb" in condition:
            if size_mb > float(condition["max_size_mb"]): return False
        if "min_duration_secs" in condition:
            d = recording_row.get("duration_secs") or 0
            if d < int(condition["min_duration_secs"]): return False
        if "username_contains" in condition:
            u = (recording_row.get("username") or "").lower()
            if str(condition["username_contains"]).lower() not in u: return False
        if "username_in" in condition:
            wanted = [str(x).lower() for x in (condition["username_in"] or [])]
            if (recording_row.get("username") or "").lower() not in wanted:
                return False
        return True
    except Exception as e:
        log.debug(f"evaluate_archive_rule: {e}")
        return False


def get_archive_entries_paged(*, page=1, per_page=25, sort='date', direction='desc',
                              kind='all', query=None, date_from=None, date_to=None):
    """F38: Liefert (entries, total_filtered, total_all).
       - entries: nur die aktuelle Seite
       - total_filtered: Anzahl nach Filter (für Pagination-Header)
       - total_all: Anzahl insgesamt (für Header-Stat)
    """
    page = max(1, int(page))
    per_page = max(1, min(int(per_page), 200))   # hard cap damit niemand 10k zieht
    offset = (page - 1) * per_page

    where_sql, params = _archive_where_clause(kind=kind, query=query, date_from=date_from, date_to=date_to)
    order_sql = _archive_sort_clause(sort, direction)

    try:
        with db_conn() as conn:
            total_all = conn.execute("SELECT COUNT(*) FROM archive").fetchone()[0]
            total_filtered_row = conn.execute(
                f"SELECT COUNT(*) FROM archive {where_sql}", params).fetchone()
            total_filtered = total_filtered_row[0] if total_filtered_row else 0
            rows = conn.execute(
                f"SELECT id, filename, filepath, title, notes, size_bytes, "
                f"mime_type, source_url, created_at FROM archive "
                f"{where_sql} {order_sql} LIMIT ? OFFSET ?",
                params + [per_page, offset]).fetchall()
            return rows, total_filtered, total_all
    except Exception as e:
        log.warning(f"get_archive_entries_paged failed: {e}")
        return [], 0, 0


# v5.20: die Regel-Retention ist der Zwilling von nc/routes/wartung.py
# (/api/retention/*). Dort lehnt der Riegel days<1 und Nicht-Zahlen seit
# Jahren ab; hier wurde jeder unlesbare Wert still zu 0 — und 0 heisst bei
# older_than_days „ohne Altersgrenze". Ein geleertes Feld im Deck, ein „abc"
# oder ein fehlendes `rules` ergab damit eine Regel, die JEDE nicht markierte
# Aufnahme trifft, und /api/rec/retention/apply loeschte sie. Dieselbe Klasse
# wie W91: „ich kann den Wert nicht lesen" darf nie „alles" heissen.
RETENTION_TAGE_MAX = 3650


class RegelUngueltig(ValueError):
    """Die Retention-Regel taugt nicht. `art` benennt den Grund (objekt,
    ganzzahl, negativ, zu_gross, zahl, text, ohne_filter), `feld` das Feld.
    Den Satz fuer das Deck baut die Route — nur dort sieht ihn der
    Uebersetzungs-Extraktor (`_t("...")` als Literal)."""

    def __init__(self, art, feld=None):
        self.art, self.feld = art, feld
        super().__init__("%s%s" % (art, " (%s)" % feld if feld else ""))


def _ganze_zahl(roh, name):
    """None/"" -> 0; int oder Ziffern-Text -> int; alles andere -> RegelUngueltig.
    bool ist in Python ein int — `true` als Tageszahl waere 1 Tag."""
    if roh is None or (isinstance(roh, str) and not roh.strip()):
        return 0
    if isinstance(roh, bool):
        raise RegelUngueltig("ganzzahl", name)
    if isinstance(roh, int):
        wert = roh
    elif isinstance(roh, str) and re.fullmatch(r"-?[0-9]+", roh.strip()):
        # Nicht str.isdigit(): "²".isdigit() ist wahr, int("²") wirft.
        wert = int(roh.strip())
    else:
        raise RegelUngueltig("ganzzahl", name)
    if wert < 0:
        raise RegelUngueltig("negativ", name)
    return wert


def retention_regel(roh):
    """Liest eine Retention-Regel streng. -> dict mit older, min_mb, keep_rated,
    keep_starred, keep_label; wirft RegelUngueltig mit dem Grund.

    Eine Regel ohne Alter UND ohne Groesse trifft jede Aufnahme, die kein
    Behalten-Haken schuetzt — sie wird abgelehnt, nicht ausgefuehrt. Wer
    wirklich alles loeschen will, hat dafuer die Auswahl im Archiv."""
    if not isinstance(roh, dict):
        raise RegelUngueltig("objekt")
    older = _ganze_zahl(roh.get("older_than_days"), "older_than_days")
    if older > RETENTION_TAGE_MAX:
        # Frueher still auf 3650 gekappt — bei „aelter als" heisst Kappen nach
        # unten: MEHR loeschen als verlangt.
        raise RegelUngueltig("zu_gross", "older_than_days")
    mb_roh = roh.get("min_mb")
    if mb_roh is None or (isinstance(mb_roh, str) and not mb_roh.strip()):
        min_mb = 0.0
    elif isinstance(mb_roh, bool):
        raise RegelUngueltig("zahl", "min_mb")
    else:
        try:
            min_mb = float(mb_roh)
        except (TypeError, ValueError):
            raise RegelUngueltig("zahl", "min_mb") from None
        if min_mb != min_mb or min_mb in (float("inf"), float("-inf")):
            raise RegelUngueltig("zahl", "min_mb")
        if min_mb < 0:
            raise RegelUngueltig("negativ", "min_mb")
    label = roh.get("keep_label")
    if label is not None and not isinstance(label, str):
        raise RegelUngueltig("text", "keep_label")
    if older == 0 and min_mb <= 0:
        raise RegelUngueltig("ohne_filter")
    return {"older": older, "min_mb": min_mb,
            # Behalten-Haken: im Zweifel behalten. bool("false") ist wahr — das
            # heisst hier „behalten", also die sichere Richtung.
            "keep_rated": bool(roh.get("keep_rated")),
            "keep_starred": bool(roh.get("keep_starred", True)),
            "keep_label": (label or "").strip()}


def _retention_match(rules):
    """Wählt Aufnahmen die eine Retention-Regel treffen WÜRDEN (Vorschau).
       rules: {older_than_days, min_mb, keep_rated, keep_starred, keep_label}
       Wirft RegelUngueltig (siehe retention_regel) — JEDER Aufrufer bekommt
       damit den strengen Leser, auch einer, der ihn vergessen hat."""
    r = retention_regel(rules)
    older, min_mb = r["older"], r["min_mb"]
    keep_rated, keep_starred, keep_label = r["keep_rated"], r["keep_starred"], r["keep_label"]
    cond = ["1=1"]
    params = []
    if older > 0:
        cut = (datetime.now(timezone.utc) - timedelta(days=older)).isoformat()
        cond.append("created_at < ?")
        params.append(cut)
    if min_mb > 0:
        cond.append("file_size >= ?")
        params.append(int(min_mb * 1048576))
    if keep_starred:
        cond.append("COALESCE(starred,0)=0")
    if keep_rated:
        cond.append("rating IS NULL")
    if keep_label:
        cond.append("COALESCE(label,'') <> ?")
        params.append(keep_label)
    sql = ("SELECT id, username, filepath, created_at, file_size, rating, starred, label "
           "FROM recordings WHERE " + " AND ".join(cond) + " ORDER BY created_at ASC LIMIT 1000")
    with db_conn() as conn:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]


def _scan_for_duplicates(scan_root, full_hash_max_bytes=100 * 1024 * 1024):
    """Returns (dup_groups, stats) für scan_root."""
    if not os.path.isdir(scan_root):
        return [], {"error": f"directory not found: {scan_root}"}

    files_by_size = {}
    scan_count = 0
    for root, dirs, files in os.walk(scan_root):
        # Skip hidden + tmp dirs
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "tmp"]
        for fname in files:
            if fname.startswith("."):
                continue
            fpath = os.path.join(root, fname)
            try:
                sz = os.path.getsize(fpath)
                if sz == 0:
                    continue
                files_by_size.setdefault(sz, []).append(fpath)
                scan_count += 1
            except OSError:
                continue

    dup_groups = []
    hash_calls = 0
    for size, paths in files_by_size.items():
        if len(paths) < 2:
            continue
        # Same size = potential dups → hash
        hashes = {}
        for p in paths:
            try:
                h = _md5(usedforsecurity=False)  # Datei-Dedup, KEIN Security-Hash → FIPS-sicher + dokumentiert Intent
                with open(p, "rb") as f:
                    if size <= full_hash_max_bytes:
                        # full hash
                        for chunk in iter(lambda: f.read(65536), b""):
                            h.update(chunk)
                        key = h.hexdigest()
                    else:
                        # header-hash für große Dateien (first MB)
                        h.update(f.read(1024 * 1024))
                        key = h.hexdigest() + "_hdr"
                hashes.setdefault(key, []).append(p)
                hash_calls += 1
            except OSError:
                continue
        for key, paths_with_same_hash in hashes.items():
            if len(paths_with_same_hash) >= 2:
                dup_groups.append({
                    "size_bytes": size,
                    "size_mb": round(size / 1024 / 1024, 2),
                    "hash": key,
                    "partial_hash": key.endswith("_hdr"),
                    "count": len(paths_with_same_hash),
                    "wasted_bytes": size * (len(paths_with_same_hash) - 1),
                    "files": [{
                        "path": p,
                        "name": os.path.basename(p),
                        "dir": os.path.dirname(p),
                        "mtime": int(os.path.getmtime(p)),
                    } for p in sorted(paths_with_same_hash)],
                })

    # Sort by wasted space (biggest savings first)
    dup_groups.sort(key=lambda g: g["wasted_bytes"], reverse=True)
    return dup_groups, {
        "scanned_files": scan_count,
        "hash_computed_for": hash_calls,
        "duplicate_groups": len(dup_groups),
        "total_wasted_bytes": sum(g["wasted_bytes"] for g in dup_groups),
    }


def _gleicher_inhalt(a, b, block=1 << 20):
    """Byte fuer Byte gleich? Bricht beim ersten Unterschied ab.

    Bewusst kein Hash: der Scan oben hasht Dateien ueber 100 MB nur im
    ERSTEN Megabyte ("_hdr"). Zwei Aufnahmen gleicher Groesse mit gleichem
    Anfang waren damit "Dubletten" — und genau bei grossen Aufnahmen kostet
    ein Irrtum am meisten. Der Vergleich ist strenger als jeder Hash
    (keine Kollision) und billiger, wo er Nein sagt (frueher Abbruch).
    """
    with open(a, "rb") as fa, open(b, "rb") as fb:
        while True:
            x, y = fa.read(block), fb.read(block)
            if x != y or not x:
                return x == y


def andere_kopien(scan_root, ziel):
    """Andere Dateien unter scan_root mit genau diesem Inhalt (Generator).

    Ein Generator, damit der Aufrufer beim ERSTEN Treffer aufhoert —
    `next(andere_kopien(...), None)` liest keine weitere Datei mehr.

    "Andere" heisst: nicht `ziel` selbst, und kein Symlink — ein Symlink
    auf `ziel` zeigt nach dem Loeschen ins Leere, einer nach draussen auf
    etwas, das hier niemand verwaltet. Was bleibt, muss eine echte Datei im
    Ordner sein. Ein harter Link zaehlt: die Bytes bleiben unter seinem
    Namen erhalten. Versteckte und tmp-Ordner wie beim Scan ausgenommen.
    `ziel` kommt aufgeloest (realpath) herein.
    """
    groesse = os.path.getsize(ziel)
    for root, dirs, files in os.walk(scan_root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "tmp"]
        for fname in files:
            if fname.startswith("."):
                continue
            p = os.path.join(root, fname)
            try:
                if (os.path.islink(p) or os.path.getsize(p) != groesse
                        or os.path.realpath(p) == ziel):
                    continue
                gleich = _gleicher_inhalt(p, ziel)
            except OSError as e:
                # Nicht still: eine Kopie, die hier nicht lesbar ist, zaehlt
                # nicht als vorhanden — dann wird eben NICHT geloescht.
                log.warning("Dubletten-Pruefung: %s nicht lesbar (%s)", p, e)
                continue
            if gleich:
                yield p


def dublette_loeschen(scan_root, ziel):
    """Eine Dublette loeschen — Datei und Archivzeile gemeinsam. -> dict

    SEC-1. Bis hierher loeschte die Route nur die Datei, und ob sie es durfte,
    entschied allein der Scan-Stand im Browser:

      * die Zeile in `archive` blieb stehen — ein Eintrag ohne Datei, der
        Download antwortet 410. Die Umkehrung von W91 ("wer die Datei nicht
        loeschen kann, darf auch ihre Spur nicht loeschen"): wer die Datei
        loescht, muss auch ihre Spur loeschen.
      * war der Scan veraltet — die andere Kopie inzwischen geloescht,
        verschoben, von der Aufbewahrung geraeumt —, fiel die LETZTE Kopie.
        Zwei Klicks auf zwei Dateien derselben Gruppe genuegten.

    Jetzt entscheidet der Server, jedes Mal neu: geloescht wird nur, wenn
    `andere_kopien()` eine andere Datei mit demselben Inhalt findet.

    Reihenfolge: Zeilen loeschen (noch nicht festgeschrieben), Datei
    loeschen, dann festschreiben. Scheitert die Datei, rollt db_conn die
    Zeilen zurueck — beides bleibt. Ist die Archivtabelle nicht lesbar, wird
    NICHTS geloescht (BestandUnbekannt, W91/W98): ohne sie ist nicht zu
    entscheiden, welche Zeile zur Datei gehoert.

    -> {"ok": True, "bleibt", "zeilen", "groesse"} oder
       {"ok": False, "grund": "keine_zweite_kopie" | "datei" | "zeile"}
    """
    ziel = os.path.realpath(ziel)
    bleibt = next(andere_kopien(scan_root, ziel), None)
    if not bleibt:
        return {"ok": False, "grund": "keine_zweite_kopie"}
    groesse = os.path.getsize(ziel)
    datei_weg = False
    ids = []
    try:
        with db_conn() as conn:
            # Beide Seiten normalisiert (W98): in der Tabelle darf ein
            # relativer Pfad stehen, `ziel` ist absolut und aufgeloest.
            ids = [r["id"] for r in conn.execute(
                       "SELECT id, filepath FROM archive").fetchall()
                   if r["filepath"] and os.path.realpath(r["filepath"]) == ziel]
            for eid in ids:
                conn.execute("DELETE FROM archive WHERE id=?", (eid,))
            try:
                os.remove(ziel)
            except OSError as e:
                log.warning("Dublette %s nicht loeschbar (%s) — die Zeile(n) "
                            "bleiben ebenfalls", ziel, e)
                conn.rollback()
                return {"ok": False, "grund": "datei", "fehler": type(e).__name__}
            datei_weg = True
            conn.commit()
    except Exception as e:
        if not datei_weg:
            raise BestandUnbekannt("Archivtabelle nicht les- oder schreibbar — es "
                                   "wurde nichts geloescht (%s)" % type(e).__name__) from e
        # Der eine Fall, der sich nicht zurueckdrehen laesst: die Datei ist
        # schon weg, das Festschreiben der Zeilen scheiterte. Laut, mit IDs —
        # /api/archive/check findet sie dann als "Eintrag ohne Datei".
        log.error("Dublette %s geloescht, aber die Archivzeile(n) %s nicht "
                  "(%s) — /api/archive/check raeumt sie auf", ziel, ids, e)
        return {"ok": False, "grund": "zeile", "zeilen": ids}
    log.info("Dublette geloescht: %s (%d B, %d Archivzeile(n)); es bleibt %s",
             ziel, groesse, len(ids), bleibt)
    return {"ok": True, "bleibt": bleibt, "zeilen": len(ids), "groesse": groesse}


def compute_recording_fingerprint(filepath: str,
                                   sample_bytes: int = 1024 * 1024) -> Optional[str]:
    """SHA256 von den ersten N Bytes. Bei kompletten Duplikaten reicht das
       (Stream-Anfang ist identisch). Vollständiger Hash wäre teuer für
       GB-große Files."""
    try:
        h = _sha256()
        with open(filepath, "rb") as f:
            chunk = f.read(sample_bytes)
            if not chunk: return None
            h.update(chunk)
        return h.hexdigest()
    except Exception as e:
        log.debug(f"compute_recording_fingerprint({filepath}): {e}")
        return None


# ── v4.0-W110: Archiv-Datenzugriff, aus bot.py geloest ──────────────────
# Warum hierher und nicht in den Laufzeitkontext: das sind Archiv-Funktionen,
# und nc.archive IST das Archiv-Modul. Im Kontext haetten sie vier Slots
# belegt, ohne dass irgendein zweites Blueprint sie braucht.

def _kind_from_filename(filename: str) -> str:
    """Liefert 'video' | 'audio' | 'image' | 'other' anhand der Extension."""
    if not filename or '.' not in filename:
        return 'other'
    ext = filename.rsplit('.', 1)[-1].lower()
    for kind, exts in _ARCHIVE_KIND_MAP.items():
        if ext in exts:
            return kind
    return 'other'


def add_archive_entry(filename, filepath, title, notes, size, mime, source_url):
    with db_conn() as conn:
        cur = conn.execute(
            "INSERT INTO archive (filename, filepath, title, notes, size_bytes, "
            "mime_type, source_url, created_at) VALUES (?,?,?,?,?,?,?,?)",
            (filename, filepath, title, notes, size, mime, source_url,
             datetime.now(timezone.utc).isoformat()))
        conn.commit()
        return cur.lastrowid


def hat_quelle(source_url) -> bool:
    """Traegt das Archiv schon einen Eintrag mit dieser Herkunft? (ARC-3)

    Die Archivregeln fragen hier `recording/<id>`: die Zeile ueberlebt ein
    Umbenennen im Deck, der Dateiname nicht. Wirft BestandUnbekannt, wenn die
    Tabelle nicht zu lesen ist — ein `False` als Vorgabe hiesse "kopier sie
    (nochmal)", bei gesperrtem SQLite unter laufendem Recorder also eine
    zweite Kopie jeder passenden Aufnahme.
    """
    try:
        with db_conn() as conn:
            return conn.execute(
                "SELECT 1 FROM archive WHERE source_url=? LIMIT 1",
                (source_url,)).fetchone() is not None
    except Exception as e:
        raise BestandUnbekannt(
            "die Archiv-Eintraege waren nicht zu lesen (%s: %s) — ohne sie "
            "ist nicht zu entscheiden, was schon archiviert ist."
            % (type(e).__name__, e)) from e


def get_archive_entry(eid):
    try:
        with db_conn() as conn:
            return conn.execute(
                "SELECT * FROM archive WHERE id=?", (eid,)).fetchone()
    except Exception:
        return None


def unter_wurzel(pfad, wurzeln) -> str:
    """ARC-7: die Archivwurzel (realpath), unter der `pfad` liegt — sonst "".

    Zeichenketten-Vergleich auf realpath statt commonpath: der wirft bei
    gemischten Laufwerken (Windows) ValueError, und ein Riegel, der dann
    still „nein" sagt, waere ein stiller except mehr."""
    echt = os.path.realpath(pfad)
    return next((w for w in (os.path.realpath(x) for x in wurzeln if x)
                 if echt == w or echt.startswith(w.rstrip(os.sep) + os.sep)), "")


def delete_archive_entry(eid, wurzeln=None):
    """Löscht File + DB-Eintrag. Pfad-Safety per realpath gegen `wurzeln`.

    ARC-7: `wurzeln` ist die Ordnermenge, aus der der Ordner-Scan uebernimmt
    (nc.routes.archive._archiv_wurzeln). Bis v5.11.3 galt hier nur
    ARCHIVE_DIR — ein aus MANUAL_ARCHIVE_DIR uebernommener Eintrag war nie
    loeschbar („path safety check failed")."""
    row = get_archive_entry(eid)
    if not row:
        return False, "not found"
    filepath = row["filepath"]
    if filepath and os.path.exists(filepath):
        try:
            if unter_wurzel(filepath, wurzeln if wurzeln is not None
                            else [_ARCHIVE_DIR]):
                os.remove(filepath)
            else:
                log.warning(f"archive delete: path-traversal-Blockade für {filepath}")
                return False, "path safety check failed"
        except Exception as e:
            # v4.2-W149: hier stand "DB row trotzdem entfernen damit kein
            # orphan" — genau der W91-Befund andersherum: die Datei bleibt
            # liegen, belegt Platz, und ohne Zeile kennt sie kein Werkzeug
            # mehr. Wer die Datei nicht loeschen kann, darf auch ihre Spur
            # nicht loeschen.
            log.warning(f"archive delete file failed: {e}")
            # Nach aussen ohne Pfad (str(OSError) traegt ihn), im Log voll.
            return False, f"Datei nicht loeschbar ({type(e).__name__})"
    try:
        with db_conn() as conn:
            conn.execute("DELETE FROM archive WHERE id=?", (eid,))
            conn.commit()
    except Exception as e:
        return False, f"db: {e}"
    return True, ""
