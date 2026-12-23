"""nc.routes.beobachtung — was der Bot ueber sich und die Streams berichtet.

Welle 3 der Zerlegung (siehe docs/MODULARISIERUNG.md). Pfade stehen woertlich
in den Dekoratoren (kein url_prefix); was der Monolith weiterhin stellen muss,
kommt ueber nc.ctx statt ueber einen Import aus bot.py.

v4.1-W23: Vier kleine Gruppen in EINEM Blueprint — /metrics,
/api/backoff-watch, /api/stream und /api/profile. Einzeln rechtfertigt keine
davon eine eigene Datei; zusammen haben sie eine klare Klammer: **sie
beobachten, sie steuern nichts.** Kein Aufruf hier startet, stoppt oder
loescht etwas.

**Null neue Kontext-Eintraege.** Der geteilte Zustand liegt in
nc/brainstate.py (Waechter-Zaehler), nc/channels.py (Zuschauer-Stichproben),
nc/restreamstate.py und nc/azraelstate.py. Was nur der laufende Bot kann —
den Redis-Cache lesen und schreiben, TikTok-Live-Infos holen, eine
Stream-URL aufloesen — kommt als Haken aus nc/restreamstate.py.
"""

import json
import os
import time
from datetime import datetime, timedelta, timezone
from typing import Optional


from flask import Blueprint, jsonify, request
from nc import koerper as _nc_koerper   # v5.20: Feldtypen -> 400 statt 500

from nc import azraelstate as _nc_azrael
from nc import beobachtungslage as _nc_beoblage  # v4.2-W144
from nc import beobachtungsdienst as _nc_beobdienst  # v4.2-W148
from nc import fehlertext as _nc_fehlertext
from nc import kennzahlen as _nc_kz  # v4.2-W122
from nc import schnappschuss as _nc_schnappschuss  # v4.2-W122b
from nc import brainstate as _nc_brainstate
from nc import channels as _nc_channels
from nc import i18n as _nc_i18n
from nc import restreamstate as _nc_rsstate
from nc import profildetail as _nc_profil  # v4.2-W138
from nc import tiktokheaders as _nc_tthdr
from nc import trackingdb as _nc_trackingdb
from nc.dbwrap import db_conn
from nc.envnum import env_int as _env_int
from nc.textutil import clean_username
from nc.trackingdb import get_all_active_trackings
from nc.util import _loop_not_ready

from nc import ctx as _ctx

bp = Blueprint("beobachtung", __name__)


def _fehler_text(e, wo=""):
    """v4.1-W30: der Wortlaut geht ins Log, nach aussen die gesaeuberte
       Fassung — ohne Pfade, ohne Zugangsdaten, gekuerzt. Siehe
       nc/fehlertext.py, dort steht auch, warum nicht einfach "interner
       Fehler"."""
    return _nc_fehlertext.nach_aussen(e, wo)


def _c():
    """Laufzeitkontext. Aufruf statt Modul-Konstante — der Kontext wird erst
       beim Bot-Start gefuellt."""
    return _ctx.get()


def _t(s):
    """v4.1-W23: an der Quelle uebersetzen. Diese Texte erreichen das DOM
       meist verkettet ("Fehler: " + error) — ein Katalogeintrag fuer den
       blossen Text traefe dort nie."""
    return _nc_i18n.t(s)



# v4.2-W142: hoechstens ein Schnappschuss je Nutzer und Abstand. Seit W138
# laedt das Popup das Profil wirklich, und JEDER Klick legte eine Zeile mit
# bis zu 50 KB Nutzlast an — ein Abend mit einem offenen Popup sind hunderte
# Zeilen, die nichts Neues sagen. Der Verlauf (nc.profildetail.verlauf)
# braucht Tages- und Wochenwerte, keine Minutenwerte.
SCHNAPPSCHUSS_ABSTAND_S = 3600


def save_profile_snapshot(username: str, payload: dict) -> Optional[int]:
    """Persistiert einen Profile-Snapshot. follower_count etc. werden in
       eigene Spalten extrahiert für schnelle Diff-Queries.
       v4.2-W142: ist der juengste keine SCHNAPPSCHUSS_ABSTAND_S alt, wird
       nichts geschrieben und SEINE id zurueckgegeben — er ist der gueltige
       Stand. None heisst hier seit jeher „Fehler" und bleibt dabei."""
    try:
        with db_conn() as conn:
            grenze = (datetime.now(timezone.utc)
                      - timedelta(seconds=SCHNAPPSCHUSS_ABSTAND_S)).isoformat()
            frisch = conn.execute(
                "SELECT id FROM profile_snapshots WHERE username=? AND captured_at>? "
                "ORDER BY captured_at DESC LIMIT 1",
                (username, grenze)).fetchone()
            if frisch:
                return frisch["id"]
            cur = conn.execute(
                "INSERT INTO profile_snapshots "
                "(username, payload, follower_count, heart_count, video_count, captured_at) "
                "VALUES (?,?,?,?,?,?)",
                (username,
                 json.dumps(payload, ensure_ascii=False)[:50000],
                 payload.get("follower_count"),
                 payload.get("heart_count"),
                 payload.get("video_count"),
                 datetime.now(timezone.utc).isoformat()))
            conn.commit()
            return cur.lastrowid
    except Exception as e:
        _c().log.warning(f"save_profile_snapshot @{username}: {e}")
        return None


def get_profile_snapshots(username: str, limit: int = 50) -> list:
    try:
        with db_conn() as conn:
            return conn.execute(
                "SELECT id, follower_count, heart_count, video_count, captured_at "
                "FROM profile_snapshots WHERE username=? "
                "ORDER BY captured_at DESC LIMIT ?",
                (username, limit)).fetchall()
    except Exception:
        return []


def _schnappschuesse_fuer_verlauf(username: str) -> list:
    """v4.2-W138: je Stufe (1 Tag, 7 Tage) den juengsten Schnappschuss, der
    mindestens so alt ist. Nicht „die letzten N": jeder Popup-Klick legt einen
    an, und nach einem Abend Klicken waeren die letzten 200 alle juenger als
    ein Tag — der Wochenwert verschwaende, obwohl die Daten da sind."""
    jetzt = datetime.now(timezone.utc)
    aus = []
    with db_conn() as conn:
        for tage in (1, 7):
            grenze = (jetzt - timedelta(days=tage)).isoformat()
            r = conn.execute(
                "SELECT follower_count, captured_at FROM profile_snapshots "
                "WHERE username=? AND captured_at<=? AND follower_count IS NOT NULL "
                "ORDER BY captured_at DESC LIMIT 1",
                (username, grenze)).fetchone()
            if r:
                aus.append({"follower_count": r["follower_count"],
                            "captured_at": r["captured_at"]})
    return aus


async def inspect_stream_url(username: str, session=None) -> dict:
    """Probiert resolve_tiktok_live_stream und prüft die HLS-URL via HTTP HEAD.
       Liefert: ttfb, headers, resolved-format etc."""
    # Erst hier importiert, nicht auf Modulebene: nc/* muss ohne den vollen
    # Laufzeitstack importierbar bleiben — der CI-Job "Verträge & Module"
    # installiert nur wenige Pakete und ist an genau diesem Import
    # gescheitert (W23). Lokal fiel es nicht auf, weil aiohttp hier liegt.
    import aiohttp

    username = clean_username(username)
    if not username:
        return {"ok": False, "error": _t("ungültiger username")}
    started = time.monotonic()
    own_session = False
    if session is None:
        session = aiohttp.ClientSession()
        own_session = True
    try:
        info = await _nc_rsstate.haken("resolve_live")(username, session, mode="auto")
        resolve_ms = int((time.monotonic() - started) * 1000)
        if not info:
            return {"ok": False, "error": _t("Aufloeser lieferte nichts"),
                    "resolve_ms": resolve_ms}
        url = info.get("hls_url") or info.get("flv_url")
        if not url:
            return {"ok": False, "error": _t("keine abspielbare URL im Ergebnis"),
                    "resolve_ms": resolve_ms,
                    "resolved": {"via": info.get("via")}}
        # HEAD request für TTFB
        head_started = time.monotonic()
        head_info = None
        try:
            async with session.get(url, headers=_nc_tthdr.HEADERS,
                                    timeout=aiohttp.ClientTimeout(total=10),
                                    allow_redirects=True) as resp:
                head_info = {
                    "status": resp.status,
                    "content_type": resp.headers.get("Content-Type"),
                    "content_length": resp.headers.get("Content-Length"),
                    "ttfb_ms": int((time.monotonic() - head_started) * 1000),
                }
                if resp.status == 200 and ".m3u8" in url.lower():
                    # m3u8-Playlist anschauen
                    text = await resp.text()
                    head_info["m3u8_lines"] = text.count("\n")
                    head_info["m3u8_segments"] = text.count(".ts")
        except Exception as e:
            head_info = {"error": _fehler_text(e, "inspect_stream_url")}
        return {
            "ok": True,
            "username": username,
            "resolve_ms": resolve_ms,
            "via": info.get("via"),
            "hls_url": info.get("hls_url"),
            "flv_url": info.get("flv_url"),
            "url_test": head_info,
        }
    finally:
        if own_session:
            try: await session.close()
            except Exception: pass


def _viewer_stats(since_ts=None):
    pts = [(t, c) for (t, c) in _nc_channels.VIEWER_SAMPLES if not since_ts or t >= since_ts]
    if not pts:
        return {"now": None, "peak": None, "avg": None, "points": []}
    vals = [c for _, c in pts]
    return {"now": vals[-1], "peak": max(vals),
            "avg": round(sum(vals) / len(vals)),
            "points": [{"t": int(t), "v": c} for t, c in pts[-120:]]}


def _tiktok_profil(username: str) -> dict:
    """B60/W138: das LIVE-Profil von TikTok fuers Popup, mit Kennzahlen und
    Verlauf. Eigener Schritt, damit api_profile unter der 100er-Stufe bleibt.
    Graceful: schlaegt der Abruf fehl, kommt {"error": …} zurueck."""
    tiktok_profile = None
    try:
        async def _fetch_tk():
            cache_key = f"profile:{username}"
            data = await _nc_rsstate.haken("redis_get")(cache_key)
            # v4.2-W138: hier stand scraper_session().fetch_profile — die
            # aiohttp-Session hat diese Methode nicht. Seit B60 endete
            # JEDER Popup-Aufruf im AttributeError unten.
            session = _c().scraper_session()
            if data is None and session is not None:
                # Erst hier: nc.scraper zieht aiohttp, und nc/* muss ohne den
                # vollen Laufzeitstack importierbar bleiben (inspect_stream_url).
                from nc.scraper import TikTokScraper
                data = await TikTokScraper.mit_session(session).fetch_profile(username)
                if data and data.get("ok"):
                    await _nc_rsstate.haken("redis_set")(cache_key, data, ttl=_env_int("PROFILE_CACHE_TTL", 60))
            return data
        tk = _c().run_async(_fetch_tk(), timeout=20)
        if tk and tk.get("ok"):
            tiktok_profile = _nc_profil.felder(tk)
            tiktok_profile["kennzahlen"] = _nc_profil.kennzahlen(tk)
            tiktok_profile["kontotyp"] = _nc_profil.kontotyp(tk)
            tiktok_profile["erstellt"] = _nc_profil.datum(tk.get("create_time"))
            # Verlauf VOR dem neuen Schnappschuss lesen — sonst vergleicht
            # er die Zahl mit sich selbst.
            try:
                tiktok_profile["verlauf"] = _nc_profil.verlauf(
                    _schnappschuesse_fuer_verlauf(username), tk)
            except Exception as e:
                tiktok_profile["verlauf"] = None
                _c().log.warning("Profil-Verlauf @%s: %s", username, e)
            try: save_profile_snapshot(username, tk)
            except Exception: pass
        elif tk:
            tiktok_profile = {"error": tk.get("error") or "fetch failed"}
        else:
            tiktok_profile = {"error": _t("Scraper nicht bereit")}
    except Exception as e:
        tiktok_profile = {"error": _fehler_text(e, "profil")}
    return tiktok_profile


@bp.route("/api/profile/<username>")
def api_profile(username):
    """Operator-Hover-Popup: alle Tracking-Stats + Recording-History pro Username.
       Aggregiert über ALLE Chats (ein User kann in mehreren Gruppen getrackt sein).
       Returns 404 wenn der Username gar nicht in der DB ist."""
    username = clean_username(username)
    if not username:
        return jsonify(ok=False, error=_t("ungültiger username")), 400
    with db_conn() as conn:
        # Tracking-Rows (kann mehrere Chats geben)
        trackings = conn.execute(
            "SELECT id, group_id, created_at, last_live, recording, "
            "  COALESCE(paused, 0) AS paused, "
            "  COALESCE(notes, '') AS notes "
            "FROM trackings WHERE username=?",
            (username,)).fetchall()
        if not trackings:
            return jsonify(ok=False, error=_t("Nutzer wird nicht getrackt")), 404
        # Recording-Attempts aggregieren
        attempts = conn.execute(
            "SELECT COUNT(*) AS total, "
            "  SUM(CASE WHEN outcome IN ('ok', 'stall_killed_partial') THEN 1 ELSE 0 END) AS success, "
            "  SUM(CASE WHEN file_size IS NOT NULL THEN file_size ELSE 0 END) AS total_bytes, "
            "  MAX(started_at) AS last_attempt "
            "FROM recording_attempts WHERE username=?",
            (username,)).fetchone()
        # Outcome-Breakdown (top 5)
        outcomes = conn.execute(
            "SELECT outcome, COUNT(*) AS c FROM recording_attempts "
            "WHERE username=? AND outcome IS NOT NULL "
            "GROUP BY outcome ORDER BY c DESC, outcome LIMIT 5",
            (username,)).fetchall()
        # Letzte 5 erfolgreichen Aufnahmen mit Größe + Datum.
        # WICHTIG: recordings-Tabelle hat KEINE file_size-Spalte (siehe
        # init_db). file_size steht in recording_attempts. Wir filtern auf
        # erfolgreiche Attempts mit Daten (file_size IS NOT NULL und > 0).
        recent_recs = conn.execute(
            "SELECT started_at, file_path, file_size FROM recording_attempts "
            "WHERE username=? AND outcome IN ('ok', 'stall_killed_partial') "
            "  AND file_size IS NOT NULL AND file_size > 0 "
            "ORDER BY started_at DESC LIMIT 5",
            (username,)).fetchall()
    # B60: Optional das LIVE TikTok-Profil dazuladen (Avatar, Follower, Bio,
    # verified) wenn ?tiktok=1. Wird vom Dashboard-Profil-Popup genutzt.
    tiktok_profile = _tiktok_profil(username) if request.args.get("tiktok") == "1" else None

    return jsonify({
        "ok": True,
        "username": username,
        "profile_url": f"https://www.tiktok.com/@{username}",
        "tiktok": tiktok_profile,
        "trackings": [{
            "id": t["id"], "group_id": t["group_id"],
            "created_at": t["created_at"][:19] if t["created_at"] else "",
            "last_live": bool(t["last_live"]),
            "recording": bool(t["recording"]),
            "paused": bool(t["paused"]),
            "notes": t["notes"] or "",
        } for t in trackings],
        "stats": {
            "rec_count": attempts["total"] or 0,
            "success_count": attempts["success"] or 0,
            "success_rate": round(100.0 * (attempts["success"] or 0) / max(1, attempts["total"] or 0), 1),
            "total_bytes": attempts["total_bytes"] or 0,
            "last_attempt": (attempts["last_attempt"] or "")[:19],
        },
        "outcomes": [{"outcome": o["outcome"], "count": o["c"]} for o in outcomes],
        "recent_recordings": [{
            "created_at": (r["started_at"] or "")[:19],
            "filename": os.path.basename(r["file_path"]) if r["file_path"] else "",
            "size_mb": round((r["file_size"] or 0) / 1024 / 1024, 1),
        } for r in recent_recs],
    })


@bp.route("/api/backoff-watch")
def api_backoff_watch():
    """Liste aller Trackings im aktiven B45-Backoff mit Restzeit + Streak."""
    now = time.monotonic()
    watching = []
    # Build username lookup für Trackings die backed off sind
    if _nc_brainstate.DEAD_BACKOFF_UNTIL:
        tids = list(_nc_brainstate.DEAD_BACKOFF_UNTIL.keys())
        with db_conn() as conn:
            # Portabel: einzelne SELECTs (n ist klein, max 10-20)
            for tid in tids:
                until = _nc_brainstate.DEAD_BACKOFF_UNTIL.get(tid, 0)
                remaining = int(max(0, until - now))
                if remaining <= 0:
                    continue
                streak = _nc_brainstate.DEAD_STREAK.get(tid, 0)
                row = conn.execute(
                    "SELECT username, group_id, COALESCE(notes, '') AS notes "
                    "FROM trackings WHERE id=?", (tid,)).fetchone()
                if row:
                    watching.append({
                        "tracking_id": tid,
                        "username": row["username"],
                        "group_id": row["group_id"],
                        "notes": row["notes"] or "",
                        "streak": streak,
                        "remaining_secs": remaining,
                    })
    # Sort by remaining-time ascending (whose backoff ends soonest first)
    watching.sort(key=lambda x: x["remaining_secs"])
    # Plus Anzahl Trackings im "early-disconnect"-Retry-Mode
    early_retries = []
    if _nc_brainstate.EARLY_DISCONNECT:
        tids = list(_nc_brainstate.EARLY_DISCONNECT.keys())
        with db_conn() as conn:
            for tid in tids:
                count = _nc_brainstate.EARLY_DISCONNECT.get(tid, 0)
                if count <= 0:
                    continue
                row = conn.execute(
                    "SELECT username FROM trackings WHERE id=?", (tid,)).fetchone()
                if row:
                    early_retries.append({
                        "tracking_id": tid,
                        "username": row["username"],
                        "retry_count": count,
                    })
    return jsonify({
        "stream_dead_backoff": watching,
        "early_disconnect_retry": early_retries,
        "threshold": _env_int("STREAM_DEAD_STREAK_THRESHOLD", 3),
    })


@bp.route("/api/stream/timeline")
def api_stream_timeline():
    """Kapitel-Marker (Auto-Director) der laufenden/letzten Session für die Timeline."""
    # Groß-/Kleinschreibung: trackings speichern den Handle wie getippt
    # (clean_username macht kein lower()). Ein hart kleingeschriebener Name
    # traf hier weder die Kapitel noch die laufende Session — die Timeline
    # blieb leer und meldete "nicht live", während gesendet wurde.
    user = _nc_trackingdb.resolve_tracked_user(
        (request.args.get("user") or _nc_channels.restream_active().get("user") or "").lstrip("@").strip())
    if not user:
        return jsonify(ok=True, user=None, chapters=[], duration_secs=0, live=False)
    since = (datetime.now(timezone.utc) - timedelta(hours=12)).isoformat()
    try:
        with db_conn() as conn:
            rows = conn.execute("SELECT offset_secs, reason, title, created_at FROM stream_chapters "
                                "WHERE LOWER(username)=LOWER(?) AND created_at >= ? "
                                "ORDER BY offset_secs ASC LIMIT 40",
                                (user, since)).fetchall()
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_stream_timeline")), 500
    chapters = [{"offset": int(r["offset_secs"] or 0), "reason": r["reason"] or "",
                 "title": r["title"] or "", "at": (r["created_at"] or "")[11:19]} for r in rows]
    _sk = _nc_trackingdb.ci_key(_nc_rsstate.SESSION_START, user)
    start = _nc_rsstate.SESSION_START.get(_sk) if _sk else None
    dur = int(time.time() - start) if start else (max([c["offset"] for c in chapters], default=0) + 60)
    return jsonify(ok=True, user=user, live=bool(start), chapters=chapters,
                   duration_secs=max(dur, 1),
                   viewers=_viewer_stats(start))     # V37: Kick-Zuschauer-Kontext


@bp.route("/api/stream/transcript")
def api_stream_transcript():
    """Live-Transkript: was AZRAEL gerade vom Stream hört (letzte Zeilen)."""
    user = (request.args.get("user") or _nc_channels.restream_active().get("user") or "").lstrip("@").lower()
    if not user:
        return jsonify(ok=True, user=None, lines=[])
    buf = list(_nc_azrael.TRANSCRIPT.get(user) or [])[-30:]
    lines = [{"text": x.get("text", ""), "at": (str(x.get("ts", ""))[11:19] if x.get("ts") else "")}
             for x in buf if x.get("text")]
    return jsonify(ok=True, user=user, lines=lines)


def _db_zaehler():
    """Die Zaehler aus der Datenbank fuer /metrics — gebaut hoechstens einmal
       je Gueltigkeit von _DB_ZAEHLER. `db_ok` ist damit bis zu 60 s alt; die
       Lebendauskunft mit frischer Datenbankprobe ist /healthz, nicht das."""
    since_24 = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
    db_ok = 1
    rec_24 = rec_total = ai_24 = 0
    try:
        with db_conn() as conn:
            conn.execute("SELECT 1").fetchone()
            rec_24 = conn.execute("SELECT COUNT(*) AS c FROM recordings WHERE created_at>=?", (since_24,)).fetchone()["c"]
            rec_total = conn.execute("SELECT COUNT(*) AS c FROM recordings").fetchone()["c"]
            try:
                ai_24 = conn.execute("SELECT COUNT(*) AS c FROM ai_interactions WHERE created_at>=?", (since_24,)).fetchone()["c"]
            except Exception:
                ai_24 = 0
    except Exception:
        db_ok = 0
    try:
        tracked = len(get_all_active_trackings(include_paused=True))
    except Exception:
        tracked = 0
    return {"db_ok": db_ok, "rec_24": rec_24, "rec_total": rec_total,
            "ai_24": ai_24, "tracked": tracked}


# v4.2-W122b: modul-global, damit alle Scrapes denselben Wert teilen.
_DB_ZAEHLER = _nc_schnappschuss.Schnappschuss(gueltig_s=60.0, warte_s=5.0)


@bp.route("/metrics")
def api_prometheus_metrics():
    """v37 Observability: Prometheus-kompatibler Endpoint. An Grafana/Prometheus/
       Uptime-Kuma hängbar. Rein lesend, ohne Auth (nur Betriebs-Kennzahlen)."""
    import shutil as _sh
    _start = _c().get_bot_start_time()
    up = int((datetime.now(timezone.utc) - _start).total_seconds()) if _start else 0
    # v4.2-W122b (Review #161): die Datenbank-Zaehler aus einem geteilten
    # Schnappschuss (nc/schnappschuss.py, W119) — hoechstens EINE Zaehlung je
    # Minute, egal wie oft gescrapet wird. Vorher zaehlte jeder Abruf die
    # Aufnahmen und Trackings neu.
    _z, _ = _DB_ZAEHLER.holen(_db_zaehler)
    db_ok, rec_24, rec_total, ai_24, tracked = (
        _z["db_ok"], _z["rec_24"], _z["rec_total"], _z["ai_24"], _z["tracked"])
    live = len(_nc_rsstate.SESSION_START or {})
    restream = 1 if _nc_channels.restream_active().get("user") else 0
    # v4.2-W122: `"RECORDINGS_DIR" in globals()` war hier IMMER falsch —
    # globals() ist der Namensraum DIESES Blueprints, nicht der von bot.py
    # (dieselbe Falle wie W4/W109). Gemessen wurde damit stets "/", und
    # liegen die Aufnahmen auf einer eigenen Platte, meldete die Kennzahl
    # Platz, den es dort nicht gibt. Der Pfad kommt jetzt aus dem Kontext.
    # v4.2-W127: auch die Gesamtgroesse — die Alarme im Bot rechnen in
    # Prozent (ALERT_DISK_PCT, DISK_AUTOCLEAN_PCT), und mit freien Bytes allein
    # liesse sich dieselbe Schwelle in Prometheus nicht nachbilden.
    try:
        _du = _sh.disk_usage(_c().recordings_dir or "recordings")
        disk_free, disk_total = _du.free, _du.total
    except Exception:
        disk_free = disk_total = 0
    ai_budget = len(_nc_azrael.CALL_TS)

    def metric(name, val, help_txt, typ="gauge"):
        return f"# HELP {name} {help_txt}\n# TYPE {name} {typ}\n{name} {val}\n"

    body = "".join([
        metric("nightcrawler_up", 1, "Bot-Prozess läuft"),
        metric("nightcrawler_uptime_seconds", up, "Uptime in Sekunden", "counter"),
        metric("nightcrawler_db_ok", db_ok, "Datenbank erreichbar (1/0)"),
        metric("nightcrawler_recordings_24h", rec_24, "Aufnahmen letzte 24h"),
        metric("nightcrawler_recordings_total", rec_total, "Aufnahmen gesamt", "counter"),
        metric("nightcrawler_ai_calls_24h", ai_24, "KI-Aufrufe letzte 24h"),
        metric("nightcrawler_ai_budget_used", ai_budget, "KI-Calls in der aktuellen Minute"),
        metric("nightcrawler_live_streams", live, "Aktuell live & in Aufnahme"),
        metric("nightcrawler_restream_active", restream, "Kick-Restream aktiv (1/0)"),
        metric("nightcrawler_tracked_streamers", tracked, "Getrackte Streamer gesamt"),
        metric("nightcrawler_disk_free_bytes", disk_free, "Freier Speicher am Aufnahme-Pfad"),
        metric("nightcrawler_disk_total_bytes", disk_total, "Groesse der Platte am Aufnahme-Pfad"),
    ])
    # v4.2-W122: die Leistungssignale aus A–E (Loop-Lag, Gegendruck, Cache,
    # Kindprozesse, Speicher, Log-Schleuse, RSS) — aus dem Schnappschuss,
    # den der Bot alle 10 s ablegt. Keine Datenbank, keine Sperre.
    _alter, _daten = _nc_kz.stand()
    body += _nc_kz.prometheus(_daten, alter_s=_alter)
    return (body, 200, {"Content-Type": "text/plain; version=0.0.4; charset=utf-8"})


@bp.route("/api/beobachtung/lage")
def api_beobachtung_lage():
    """v4.2-W144: liest Prometheus den Bot, ist Grafana da? Misst auf Abruf —
       der Knopf im Deck, nie /healthz. Ohne Passwort in der Antwort."""
    return jsonify(ok=True, **_nc_beoblage.lage(_t=_t))


@bp.route("/api/beobachtung/dienste")
def api_beobachtung_dienste():
    """v4.2-W148: was die Waechter ueber Prometheus und Grafana wissen —
       ausfuehrlich (Abrufziele, Regeln, feuernde Alarme, Datenquelle,
       Dashboard) und welche Steuerbefehle es gibt. Misst auf Abruf."""
    da = _nc_beobdienst.installiert()
    return jsonify(
        ok=True, installiert=da,
        prometheus=_nc_beobdienst.fuer_deck("prometheus", _nc_beobdienst.prometheus_jetzt(), _t)
        if da["prometheus"] else None,
        grafana=_nc_beobdienst.fuer_deck("grafana", _nc_beobdienst.grafana_jetzt(), _t)
        if da["grafana"] else None,
        steuerung=["%s/%s" % k for k in _nc_beobdienst.STEUERUNG])


@bp.route("/api/beobachtung/steuern", methods=["POST"])
def api_beobachtung_steuern():
    """v4.2-W148: einen der festen Befehle ausfuehren. Aus der Anfrage
       kommen nur zwei Schluessel, die in STEUERUNG nachgeschlagen werden —
       kein Teil des Befehls stammt aus der Eingabe."""
    body = request.get_json(silent=True) or {}
    dienst, aktion = str(body.get("dienst") or ""), str(body.get("aktion") or "")
    if (dienst, aktion) not in _nc_beobdienst.STEUERUNG:
        return jsonify(ok=False, error=_t("Unbekannte Steuerung")), 400
    if not _nc_beobdienst.installiert().get(dienst):
        return jsonify(ok=False, error=_t("Dienst ist nicht eingerichtet")), 409
    r = _nc_beobdienst.steuern(dienst, aktion)
    return jsonify(ok=bool(r.get("ok")), befehl=r.get("befehl"),
                   error=None if r.get("ok") else (_nc_beobdienst.grund_text(r, _t)
                                                    or _t("Steuerung fehlgeschlagen"))), \
        (200 if r.get("ok") else 502)


@bp.route("/api/profile/snapshots/<username>")
def api_profile_snapshots(username):
    username = clean_username(username)
    if not username:
        return jsonify(ok=False, error=_t("ungültiger username")), 400
    rows = get_profile_snapshots(username, 100)
    return jsonify(ok=True, username=username, snapshots=[{
        "id": r["id"], "follower_count": r["follower_count"],
        "heart_count": r["heart_count"], "video_count": r["video_count"],
        "captured_at": r["captured_at"],
    } for r in rows])


@bp.route("/api/stream/inspect/<username>")
def api_stream_inspect(username):
    try:
        result = _c().run_async(
            inspect_stream_url(username, session=_c().scraper_session()),
            timeout=45)
    except Exception as e:
        return _lauf_fehler(e, "api_stream_inspect", _t("Stream-Prüfung"))
    code = 200 if result.get("ok") else 502
    return jsonify(result), code


def _lauf_fehler(e, wo, was):
    """v5.26: Antwort auf eine Ausnahme aus run_async, nach Art getrennt.

    Bis dahin wurde JEDE Ausnahme zu 503 („inspect failed" / „lookup
    failed"). Das traf zweimal daneben: beim Start fehlte das
    transient-Kennzeichen, und das Deck blendete „Server-Fehler 503" ein
    (B86); und ein Fehler im Code hiess „voruebergehend nicht verfuegbar" —
    eine Einladung zum erneuten Versuch, der genauso endet."""
    if _loop_not_ready(e):
        return jsonify(ok=False, error=_t("Bot-Loop startet noch"), transient=True), 503
    if isinstance(e, TimeoutError):                 # vor OSError: es erbt davon
        return jsonify(ok=False, error=_t("%s: keine Antwort innerhalb der Frist") % was), 504
    if isinstance(e, OSError) or type(e).__module__.split(".")[0] == "aiohttp":
        return jsonify(ok=False, error="%s: %s" % (was, _fehler_text(e, wo))), 502
    return jsonify(ok=False, error="%s: %s" % (was, _fehler_text(e, wo))), 500


@bp.route("/api/profile/lookup-bulk", methods=["POST"])
def api_profile_lookup_bulk():
    data = request.get_json(silent=True) or {}
    usernames = _nc_koerper.textliste(data, "usernames")
    if not usernames:
        return jsonify(ok=False, error=_t("usernames[] erforderlich")), 400
    usernames = [clean_username(u) for u in usernames[:20]]
    usernames = [u for u in usernames if u]
    async def _lookup_all():
        import aiohttp          # siehe inspect_stream_url: nicht auf Modulebene

        results = {}
        session = _c().scraper_session()
        own = False
        if session is None:
            session = aiohttp.ClientSession(); own = True
        try:
            for u in usernames:
                try:
                    info = await _nc_rsstate.haken("live_info")(u, session=session)
                    detail = info.get("info") or {}
                    results[u] = {
                        "is_live": info.get("is_live"),
                        "title": detail.get("title"),
                        "viewers": detail.get("viewer_count") or detail.get("viewers"),
                    }
                except Exception as e:
                    results[u] = {"error": _fehler_text(e, "bulk-live")}
        finally:
            if own:
                try: await session.close()
                except Exception: pass
        return results
    try:
        results = _c().run_async(_lookup_all(), timeout=60)
    except Exception as e:
        return _lauf_fehler(e, "api_profile_lookup_bulk", _t("Profilabfrage"))
    return jsonify(ok=True, results=results)
