"""nc.routes.kickmod — die Routen unter /api/kickmod als Flask-Blueprint.

Welle 3 der Zerlegung (siehe docs/MODULARISIERUNG.md). Pfade stehen woertlich
in den Dekoratoren (kein url_prefix); was der Monolith weiterhin stellen muss,
kommt ueber nc.ctx statt ueber einen Import aus bot.py.

v4.1-W18: Neun Routen, null neue Kontext-Eintraege — nach zwei Aufloesungen
vorweg, in genau der Reihenfolge aus W117:

* Die Dateiarbeit (Bannwortliste, Lern-Warteschlange, LDNOOBW-Basisliste)
  liegt seit dieser Welle in nc/badwords.py. Sie waere sonst fuer sich allein
  fuenf Kontext-Eintraege gewesen.
* Der primaere Restream ist ein Register in nc/channels.py. Im Monolithen
  stand dafuer `globals()["_RESTREAM_ACTIVE"] = …`; in einem Blueprint waere
  globals() der Namensraum DIESER Datei — das SENTINEL-Panel meldete TikTok
  fuer immer als "nicht verbunden", waehrend der Listener laeuft.

Die sieben .env-Werte (KICK_CLIENT_ID, KICKMOD_AUTOSTART, …) werden hier bei
JEDEM Aufruf gelesen statt als Modul-Konstante eingefroren. Das ist nicht nur
billiger als ein Kontext-Eintrag, es ist auch die Regel aus CLAUDE.md:
`.env` wird teils erst nach den ersten Imports geladen, eine Modul-Konstante
haette dann den Default statt des eingetragenen Werts.

Aus dem Kontext kommt einzig run_async, das es ohnehin schon gab.
"""

import logging
import os

from flask import Blueprint, jsonify, request
from nc import ortszeit
from nc import koerper as _nc_koerper   # v5.20: Feldtypen -> 400 statt 500

from nc import badwords as _nc_badwords
from nc import fehlertext as _nc_fehlertext
from nc import channels as _nc_channels
from nc import discordstate as _nc_discordstate
from nc import i18n as _nc_i18n
from nc import modspeicher as _nc_modspeicher   # v5.36: Schalter ueberleben den Neustart
from nc.dbwrap import db_conn
from nc.textmore import _merge_banned_words
from nc.util import _loop_not_ready

from nc import ctx as _ctx

log = logging.getLogger("nc.kickmod")
bp = Blueprint("kickmod", __name__)


def _fehler_text(e, wo=""):
    """v4.1-W30: der Wortlaut geht ins Log, nach aussen die gesaeuberte
       Fassung — ohne Pfade, ohne Zugangsdaten, gekuerzt. Siehe
       nc/fehlertext.py, dort steht auch, warum nicht einfach "interner
       Fehler"."""
    return _nc_fehlertext.nach_aussen(e, wo)

_WAHR = ("1", "true", "yes", "on", "y")


def _c():
    """Laufzeitkontext. Aufruf statt Modul-Konstante — der Kontext wird erst
       beim Bot-Start gefuellt."""
    return _ctx.get()


def _t(s):
    """v4.1-W19: an der Quelle uebersetzen. Diese Texte erreichen das DOM
       meist verkettet ("Fehler: " + error) — ein Katalogeintrag fuer den
       blossen Text traefe dort nie."""
    return _nc_i18n.t(s)


def _mod():
    """Der laufende Kick-Moderator aus dem Register (v4.1-W9)."""
    return _nc_channels.KICK_MOD["obj"]


def _flag(name, default="1"):
    return (os.getenv(name, default) or "").strip().lower() in _WAHR


def _txt(name):
    return (os.getenv(name, "") or "").strip()


@bp.route("/api/kickmod/status")
def api_kickmod_status():
    rows = []
    try:
        with db_conn() as conn:
            rows = conn.execute("SELECT ts, kind, actor, content, meta FROM kick_mod_log "
                                "ORDER BY id DESC LIMIT 50").fetchall()
    except Exception:
        pass
    mod = _mod()
    stats = getattr(mod, "stats", {}) or {}
    try:
        chatroom = int(os.getenv("KICK_CHATROOM_ID", "0") or 0)
    except (TypeError, ValueError):
        chatroom = 0
    dc = _nc_discordstate.CLIENT["obj"]
    return jsonify(ok=True, running=bool(getattr(mod, "running", False)),
                   api_configured=bool(_txt("KICK_CLIENT_ID") and _txt("KICK_CLIENT_SECRET")),
                   chat_configured=bool(chatroom),
                   autostart=_flag("KICKMOD_AUTOSTART"),
                   # F93: Multi-Channel-Sicht für das SENTINEL-Panel
                   channels={
                       "kick": {"enabled": bool(chatroom),
                                "connected": bool(stats.get("connected"))},
                       "discord": {"enabled": bool(_txt("DISCORD_BOT_TOKEN") and _flag("DISCORD_AI_MOD")),
                                   "connected": bool(dc and getattr(dc, "user", None))},
                       "tiktok": {"enabled": _flag("LIVE_REACT_CHAT"),
                                  "connected": bool(_nc_channels.restream_active().get("user"))},
                       "twitch": {"enabled": bool(_txt("TWITCH_CHANNEL")),
                                  "connected": _nc_channels.WCHAT_STATUS["twitch"]["connected"]},
                       "youtube": {"enabled": bool(_txt("YOUTUBE_CHANNEL")),
                                   "connected": _nc_channels.WCHAT_STATUS["youtube"]["connected"]}},
                   cfg=getattr(mod, "cfg", {}) or {}, stats=stats,
                   alltag=_nc_badwords.alltag((getattr(mod, "cfg", {}) or {}).get("banned_words")),
                   log=[{"ts": ortszeit.iso(r["ts"]), "kind": r["kind"], "actor": r["actor"],
                         "content": r["content"]} for r in rows])


@bp.route("/api/kickmod/config", methods=["POST"])
def api_kickmod_config():
    mod = _mod()
    if mod is None:
        return jsonify(ok=False, error=_t("Kick-Moderator läuft nicht")), 503
    d = request.get_json(silent=True) or {}
    neu = _nc_modspeicher.pruefen(d)      # vor der ersten Wirkung: FeldFalsch -> 400
    woerter = d.get("banned_words")
    if isinstance(woerter, str):
        woerter = [w.strip() for w in woerter.split(",") if w.strip()]
    mod.cfg.update(neu)
    gesichert = True
    if isinstance(woerter, list):
        mod.cfg["banned_words"] = [str(w)[:40] for w in woerter][:_nc_badwords.CAP]
        gesichert = _nc_badwords.save_banned(mod.cfg["banned_words"])
    try:
        _nc_modspeicher.sichern(neu)
    except Exception as e:
        # Die Schalter gelten schon — nur eben nicht laenger als bis zum
        # naechsten Neustart, und das muss der Betreiber wissen.
        log.warning("Moderations-Schalter nicht gespeichert: %s: %s", type(e).__name__, e)
        gesichert = False
    return jsonify(ok=True, cfg=mod.cfg, alltag=_nc_badwords.alltag(mod.cfg.get("banned_words")),
                   gespeichert=gesichert, hinweis="" if gesichert else _t(
                       "Gilt nur bis zum nächsten Neustart: Speichern ist gescheitert."))


@bp.route("/api/kickmod/import_badwords", methods=["POST"])
def api_kickmod_import_badwords():
    """Lädt eine freie deutsche Schimpfwort-Basisliste (LDNOOBW) EINMAL und merged sie
       in banned_words (dedupliziert, gekappt, lokal gecached). Bei Netzfehler Fallback.
       Die Liste ist im Dashboard-Feld danach reviewbar/kürzbar."""
    mod = _mod()
    if mod is None:
        return jsonify(ok=False, error=_t("Kick-Moderator läuft nicht")), 503
    words, source = _nc_badwords.fetch_ldnoobw_de()
    # v5.36: ein Treffer ist sofort eine Auszeit — „nackt im wind" ist keine wert.
    weg = set(_nc_badwords.alltag(words))
    words = [w for w in words if w.lower() not in weg]
    before = list(mod.cfg.get("banned_words") or [])
    merged = _merge_banned_words(before, words)
    added = len(merged) - len(before)
    mod.cfg["banned_words"] = merged
    _nc_badwords.save_banned(merged)
    return jsonify(ok=True, source=source, added=added, total=len(merged), banned_words=merged,
                   ausgelassen=len(weg), alltag=_nc_badwords.alltag(merged))


@bp.route("/api/kickmod/learned")
def api_kickmod_learned():
    """Gelernte Schimpfwort-Kandidaten (Review-Queue)."""
    items = _nc_badwords.load_learned()
    return jsonify(ok=True, count=len(items), learned=items)


@bp.route("/api/kickmod/learned/promote", methods=["POST"])
def api_kickmod_learned_promote():
    """Übernimmt gelernte Kandidaten in die aktive banned_words-Liste (Auswahl via
       'words', sonst alle) und entfernt sie aus der Queue."""
    mod = _mod()
    if mod is None:
        return jsonify(ok=False, error=_t("Kick-Moderator läuft nicht")), 503
    d = request.get_json(silent=True) or {}
    words = d.get("words")
    items = _nc_badwords.load_learned()
    pick = {str(w).lower() for w in words} if isinstance(words, list) and words else None
    promote = [it for it in items if (pick is None or str(it.get("word", "")).lower() in pick)]
    if promote:
        bw = list(mod.cfg.get("banned_words") or [])
        bw += [it["word"] for it in promote if it.get("word")]
        mod.cfg["banned_words"] = _merge_banned_words(bw, [])
        _nc_badwords.save_banned(mod.cfg["banned_words"])
        rest = [it for it in items if str(it.get("word", "")).lower() not in pick] if pick else []
        _nc_badwords.save_learned(rest)
    return jsonify(ok=True, promoted=len(promote), banned_words=mod.cfg.get("banned_words") or [],
                   total=len(mod.cfg.get("banned_words") or []),
                   remaining=len(_nc_badwords.load_learned()))


@bp.route("/api/kickmod/learned/clear", methods=["POST"])
def api_kickmod_learned_clear():
    _nc_badwords.save_learned([])
    return jsonify(ok=True)


@bp.route("/api/kickmod/start", methods=["POST"])
def api_kickmod_start():
    mod = _mod()
    if mod is None:
        return jsonify(ok=False, error=_t("Kick-Moderator läuft nicht")), 503
    try:
        res = _c().run_async(mod.start(), timeout=15)
        return jsonify(res), (200 if res.get("ok") else 502)
    except RuntimeError as e:
        # v5.26: wie stop() unten — ein RuntimeError aus start() selbst ist
        # kein hochfahrender Loop (bis dahin: „Event-Loop nicht bereit").
        if _loop_not_ready(e):
            return jsonify(ok=False, error=_t("Bot-Loop startet noch"), transient=True), 503
        return jsonify(ok=False, error=_fehler_text(e, "api_kickmod_start")), 500
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_kickmod_start")), 500


@bp.route("/api/kickmod/stop", methods=["POST"])
def api_kickmod_stop():
    mod = _mod()
    if mod is None:
        return jsonify(ok=False, error=_t("Kick-Moderator läuft nicht")), 503
    try:
        res = _c().run_async(mod.stop(), timeout=15)
        return jsonify(res)
    except RuntimeError as e:
        if _loop_not_ready(e):
            return jsonify(ok=False, error=_t("Bot-Loop startet noch"), transient=True), 503
        return jsonify(ok=False, error=_fehler_text(e, "api_kickmod_stop")), 500
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_kickmod_stop")), 500


@bp.route("/api/kickmod/say", methods=["POST"])
def api_kickmod_say():
    """Manuelle Nachricht über den Bot senden (Operator-Test)."""
    mod = _mod()
    if mod is None:
        return jsonify(ok=False, error=_t("Kick-Moderator läuft nicht")), 503
    d = request.get_json(silent=True) or {}
    msg = _nc_koerper.text(d, "message")
    if not msg:
        return jsonify(ok=False, error=_t("leere Nachricht")), 400
    try:
        ok, err = _c().run_async(mod.send_message(_nc_i18n.t(msg)), timeout=20)
        return jsonify(ok=ok, error=err), (200 if ok else 502)
    except RuntimeError as e:
        if _loop_not_ready(e):
            return jsonify(ok=False, error=_t("Bot-Loop startet noch"), transient=True), 503
        return jsonify(ok=False, error=_fehler_text(e, "api_kickmod_say")), 500
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_kickmod_say")), 500
