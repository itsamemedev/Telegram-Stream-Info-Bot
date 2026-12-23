"""nc.routes.suche — v5.31-W19: finden, nachlesen, ansehen.

    GET /api/suche                         Volltext ueber alle Aufnahmen
    GET /api/recordings/<id>/text          was rund um eine Sekunde gesagt wurde
    GET /api/recordings/<id>/ausschnitt    eineinhalb Minuten Video um dieselbe Sekunde
    POST/GET /api/recordings/<id>/clip     denselben Ausschnitt an Telegram schicken

Die Suche selbst steht in nc/volltext.py, der Schnitt in nc/ausschnitt.py, der
Versand in nc/fundclip.py.
Hier steht nur, was HTTP daraus macht — und die eine Regel, auf die es
ankommt: eine Datenbank, die nicht antwortet, ist 503 und nicht „keine
Treffer".
"""

import os

from flask import Blueprint, jsonify, request, send_file

from nc import ausschnitt as _ausschnitt
from nc import ctx as _ctx
from nc import fehlertext as _nc_fehlertext
from nc import fundclip as _fundclip
from nc import i18n as _nc_i18n
from nc import koerper as _nc_koerper
from nc import recdb
from nc import volltext as _volltext
from nc.dbwrap import db_conn
from nc.util import _loop_not_ready

bp = Blueprint("suche", __name__)

_SEK_MAX = 10_000_000


def _t(s):
    return _nc_i18n.t(s)


def _c():
    return _ctx.get()


@bp.route("/api/suche")
def api_suche():
    """`q` die Frage, `art` ton|chat (leer = beides), `vor` setzt eine Suche
    fort (das `weiter` der vorigen Antwort), `nur` fragt eine Aufnahme und
    nennt dann alle Stellen."""
    k = _c().arg_int("k", 10, 1, 30)
    vor = _c().arg_int("vor", 0, 0)
    nur = _c().arg_int("nur", 0, 0)
    frage = _volltext.zerlegen(request.args.get("q"), request.args.get("art") or "")
    if frage.fehler:
        return jsonify(ok=False, error=_t(frage.fehler), treffer=[]), 400
    try:
        erg = _volltext.suchen(frage, vor=vor or None, k=k, nur=nur or None)
    except Exception as e:
        return jsonify(ok=False, error=_nc_fehlertext.nach_aussen(e, "api_suche"),
                       treffer=[]), 503
    return jsonify(ok=True, **erg)


def _aufnahme(rid):
    """Die Zeile einer nicht geloeschten Aufnahme oder None."""
    rec = recdb.get_recording_by_id(rid)
    return rec if rec and not rec["deleted_at"] else None


@bp.route("/api/recordings/<int:rid>/text")
def api_recording_text(rid):
    um = _c().arg_int("um", 0, 0, _SEK_MAX)
    try:
        rec = _aufnahme(rid)
        if not rec:
            return jsonify(ok=False, error=_t("Aufnahme nicht gefunden")), 404
        with db_conn() as conn:
            zeilen = _volltext.nachlesen(conn, rid, um)
            gruppen = len(_fundclip.gruppen(conn, rec["username"]))
    except Exception as e:
        return jsonify(ok=False, error=_nc_fehlertext.nach_aussen(e, "api_recording_text")), 503
    # `ab` und `dauer` beschreiben den Ausschnitt zu derselben Stelle: das Deck
    # springt damit in der Zeitleiste, ohne den Vorlauf selbst zu kennen.
    # `gruppen` ist die Zahl der Telegram-Gruppen, an die ein Clip ginge.
    return jsonify(ok=True, um=um, ab=_ausschnitt.beginn(um), dauer=_ausschnitt.DAUER_S,
                   zeilen=zeilen, gruppen=gruppen, streamer=rec["username"])


@bp.route("/api/recordings/<int:rid>/ausschnitt")
def api_recording_ausschnitt(rid):
    """Ein kurzes Stueck Video um Sekunde `um`, als Kopie aus der Aufnahme."""
    ab = _ausschnitt.beginn(_c().arg_int("um", 0, 0, _SEK_MAX))
    wurzel = _c().recordings_dir
    ziel = _ausschnitt.ziel(wurzel, rid, ab)
    try:
        quelle = _ausschnitt.quelle_von(recdb.get_recording_by_id(rid), wurzel)
        with _ausschnitt.SPERRE:
            if not os.path.isfile(ziel):
                _c().run_async(_ausschnitt.schneiden(quelle, ab, ziel),
                               timeout=_ausschnitt.ZEITLIMIT_S + 5)
            else:
                os.utime(ziel)          # gerade gebraucht: nicht als Naechste raeumen
            _ausschnitt.aufraeumen(os.path.dirname(ziel))
            return send_file(ziel, mimetype="video/mp4", conditional=True, max_age=0)
    except _ausschnitt.GehtNicht as e:
        _c().log.info("Ausschnitt aus #%d ab %ds: %s", rid, ab, e.grund)
        return jsonify(ok=False, error=_t(e.grund)), e.status
    except Exception as e:
        return jsonify(ok=False,
                       error=_nc_fehlertext.nach_aussen(e, "api_recording_ausschnitt")), 503


@bp.route("/api/recordings/<int:rid>/clip", methods=["POST"])
def api_recording_clip(rid):
    """Denselben Ausschnitt an die Telegram-Gruppen schicken, die den Streamer
    verfolgen. Der Upload dauert laenger, als eine Antwort warten darf: die
    Lage danach gibt es per GET."""
    d = request.get_json(silent=True) or {}
    um = _nc_koerper.ganzzahl(d, "um", 0, 0, _SEK_MAX)
    marke = _nc_koerper.text(d, "marke")
    auftrag, grund = _fundclip.anmelden(rid, um, _fundclip.DECK)
    if grund:
        return jsonify(ok=False, error=_t(grund)), 409
    try:
        _fundclip.starten(auftrag, marke)
    except Exception as e:
        _fundclip.verwerfen(auftrag)
        if _loop_not_ready(e):
            return jsonify(ok=False, error=_t("Bot-Loop startet noch"), transient=True), 503
        return jsonify(ok=False, error=_nc_fehlertext.nach_aussen(e, "api_recording_clip")), 503
    return jsonify(ok=True, **_fundclip.lage(rid, um, _fundclip.DECK, _t))


@bp.route("/api/recordings/<int:rid>/clip")
def api_recording_clip_lage(rid):
    um = _c().arg_int("um", 0, 0, _SEK_MAX)
    return jsonify(ok=True, **_fundclip.lage(rid, um, _fundclip.DECK, _t))
