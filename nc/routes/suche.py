"""nc.routes.suche — v5.31-W19: finden, nachlesen, ansehen.

    GET /api/suche                         Volltext ueber alle Aufnahmen
    GET /api/recordings/<id>/text          was rund um eine Sekunde gesagt wurde
    GET /api/recordings/<id>/ausschnitt    eineinhalb Minuten Video um dieselbe Sekunde

Die Suche selbst steht in nc/volltext.py, der Schnitt in nc/ausschnitt.py.
Hier steht nur, was HTTP daraus macht — und die eine Regel, auf die es
ankommt: eine Datenbank, die nicht antwortet, ist 503 und nicht „keine
Treffer".
"""

import os

from flask import Blueprint, jsonify, request, send_file

from nc import ausschnitt as _ausschnitt
from nc import ctx as _ctx
from nc import fehlertext as _nc_fehlertext
from nc import i18n as _nc_i18n
from nc import kindprozess as _nc_kind
from nc import recdb
from nc import sicherpfad as _nc_sicherpfad
from nc import volltext as _volltext
from nc.dbwrap import db_conn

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
        if not _aufnahme(rid):
            return jsonify(ok=False, error=_t("Aufnahme nicht gefunden")), 404
        with db_conn() as conn:
            zeilen = _volltext.nachlesen(conn, rid, um)
    except Exception as e:
        return jsonify(ok=False, error=_nc_fehlertext.nach_aussen(e, "api_recording_text")), 503
    # `ab` und `dauer` beschreiben den Ausschnitt zu derselben Stelle: das Deck
    # springt damit in der Zeitleiste, ohne den Vorlauf selbst zu kennen.
    return jsonify(ok=True, um=um, ab=_ausschnitt.beginn(um), dauer=_ausschnitt.DAUER_S,
                   zeilen=zeilen)


@bp.route("/api/recordings/<int:rid>/ausschnitt")
def api_recording_ausschnitt(rid):
    """Ein kurzes Stueck Video um Sekunde `um`, als Kopie aus der Aufnahme."""
    ab = _ausschnitt.beginn(_c().arg_int("um", 0, 0, _SEK_MAX))
    wurzel = _c().recordings_dir
    try:
        rec = _aufnahme(rid)
    except Exception as e:
        return jsonify(ok=False,
                       error=_nc_fehlertext.nach_aussen(e, "api_recording_ausschnitt")), 503
    if not rec or not rec["filepath"]:
        return jsonify(ok=False, error=_t("Aufnahme nicht gefunden")), 404
    quelle = rec["filepath"]
    # Der Pfad kommt aus der Datenbank; dieselbe Grenze wie bei /download.
    if not _nc_sicherpfad.unter(wurzel, quelle):
        return jsonify(ok=False, error=_t("Datei liegt ausserhalb des Aufnahmeordners")), 403
    if not os.path.isfile(quelle):
        return jsonify(ok=False, error=_t("Datei liegt nicht auf der Platte")), 404
    ziel = _ausschnitt.ziel(wurzel, rid, ab)
    try:
        with _ausschnitt.SPERRE:
            if not os.path.isfile(ziel):
                grund = _schneiden(quelle, ab, ziel)
                if grund:
                    return jsonify(ok=False, error=grund), 502
            else:
                os.utime(ziel)          # gerade gebraucht: nicht als Naechste raeumen
            _ausschnitt.aufraeumen(os.path.dirname(ziel))
            return send_file(ziel, mimetype="video/mp4", conditional=True, max_age=0)
    except Exception as e:
        return jsonify(ok=False,
                       error=_nc_fehlertext.nach_aussen(e, "api_recording_ausschnitt")), 503


def _schneiden(quelle, ab, ziel):
    """-> "" oder der Grund, warum es kein Bild gibt."""
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    halb = ziel + ".halb.mp4"           # fertig heisst ganz: erst dann der Name
    try:
        rc, _aus, err = _c().run_async(
            _nc_kind.ausfuehren(_ausschnitt.cmd(quelle, ab, halb), _ausschnitt.ZEITLIMIT_S,
                                art="ffmpeg-ausschnitt"),
            timeout=_ausschnitt.ZEITLIMIT_S + 5)
        if rc == 0 and os.path.isfile(halb) and os.path.getsize(halb) > 1024:
            os.replace(halb, ziel)
            return ""
        _c().log.warning("Ausschnitt aus %s ab %ds: rc=%s %s", os.path.basename(quelle), ab, rc,
                         (err or b"")[-300:].decode("utf-8", "replace"))
        return _t("An dieser Stelle liefert die Datei kein Bild")
    finally:
        if os.path.exists(halb):
            os.remove(halb)
