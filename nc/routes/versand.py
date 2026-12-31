"""nc.routes.versand — v5.43-W31: eine Aufnahme von Hand auf den Weg schicken.

    POST   /api/recordings/<id>/senden              eine Aufnahme (noch einmal) an alle Ziele
    POST   /api/versand/jetzt                       alles Wartende sofort versuchen
    GET    /api/sitzungsdateien                     die zusammengefuegten Dateien
    GET    /api/sitzungsdateien/<name>              … herunterladen
    DELETE /api/sitzungsdateien/<name>              … loeschen
    POST   /api/sitzungsdateien/<name>/senden       … an alle Ziele

Der Bot schrieb nach einem endgueltigen Fehlschlag „von Hand nachholen", und es
gab keinen Weg dafuer. Und eine zusammengefuegte Sitzung lag auf der Platte, ohne
dass das Deck sie anbieten, verschicken oder loeschen konnte: sie hat mit Absicht
keine Zeile in der Datenbank (nc.aufnahmesitzung.ist_zieldatei).

Der Name aus der Adresse baut nie einen Pfad. Er waehlt nur aus dem, was der
Server im Aufnahmeverzeichnis gefunden hat (W98).
"""

import os
from datetime import datetime, timezone

from flask import Blueprint, jsonify, send_file

from nc import aufnahmesitzung as _sitzung
from nc import ctx as _ctx
from nc import fehlertext as _nc_fehlertext
from nc import i18n as _nc_i18n
from nc import raumsperre as _raumsperre
from nc import recdb
from nc.dbwrap import db_conn

bp = Blueprint("versand", __name__)

_BOT = {}


def configure(**kw):
    """Aus bot.py: `senden(rec)` -> {"ziele"} oder {"grund"}, `jetzt()` -> Zahl,
    `vorgemerkt(pfad)` -> haengt noch ein Upload daran?"""
    _BOT.update(kw)


def _t(s):
    return _nc_i18n.t(s)


def _antwort(rec):
    """Einreihen und sagen, was daraus wurde."""
    erg = _BOT["senden"](rec)
    if erg.get("grund"):
        return jsonify(ok=False, error=erg["grund"]), 409
    return jsonify(ok=True, ziele=erg["ziele"])


@bp.route("/api/recordings/<int:rid>/senden", methods=["POST"])
def api_recording_senden(rid):
    try:
        rec = recdb.get_recording_by_id(rid)
        if not rec or rec["deleted_at"]:
            return jsonify(ok=False, error=_t("Aufnahme nicht gefunden")), 404
        if not rec["filepath"] or not os.path.isfile(rec["filepath"]):
            return jsonify(ok=False, error=_t("Die Datei liegt nicht mehr auf dem Server")), 410
        return _antwort(rec)
    except Exception as e:
        return jsonify(ok=False, error=_nc_fehlertext.nach_aussen(e, "api_recording_senden")), 503


@bp.route("/api/versand/jetzt", methods=["POST"])
def api_versand_jetzt():
    try:
        return jsonify(ok=True, wartend=_BOT["jetzt"]())
    except Exception as e:
        return jsonify(ok=False, error=_nc_fehlertext.nach_aussen(e, "api_versand_jetzt")), 503


def _dateien() -> dict:
    """{Name: Pfad} der zusammengefuegten Dateien, die jetzt da sind."""
    ordner = _ctx.get().recordings_dir
    return {n: os.path.join(ordner, n) for n in os.listdir(ordner) if _sitzung.ist_zieldatei(n)}


def _angaben(conn, name) -> dict:
    """Wer und wann. Aus der Datenbank, solange es die Segmente gibt: dort steht
    auch, wenn das Konto inzwischen anders heisst. Sonst aus dem Dateinamen."""
    aus = _sitzung.aus_zieldatei(name)
    z = conn.execute(
        "SELECT MAX(username) AS name, MIN(started_at) AS beginn, MAX(ended_at) AS ende "
        "FROM recordings WHERE session_id=?", (aus["sid"],)).fetchone()
    return {"username": (z and z["name"]) or aus["name"],
            "started_at": (z and z["beginn"]) or aus["beginn"], "ended_at": z and z["ende"]}


@bp.route("/api/sitzungsdateien")
def api_sitzungsdateien():
    try:
        aus = []
        with db_conn() as conn:
            for name, pfad in _dateien().items():
                st = os.stat(pfad)
                a = _angaben(conn, name)
                aus.append({"datei": name, "username": a["username"], "beginn": a["started_at"],
                            "mb": round(st.st_size / 1048576.0, 1),
                            "seit": datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(),
                            "privat": _raumsperre.privat_datei(name),
                            "wartet": _BOT["vorgemerkt"](pfad)})
        aus.sort(key=lambda d: d["seit"], reverse=True)
        return jsonify(ok=True, dateien=aus, mb=round(sum(d["mb"] for d in aus), 1))
    except Exception as e:
        return jsonify(ok=False, error=_nc_fehlertext.nach_aussen(e, "api_sitzungsdateien")), 503


def _nicht_da():
    return jsonify(ok=False, error=_t("Diese Datei gibt es nicht (mehr)")), 404


@bp.route("/api/sitzungsdateien/<name>")
def api_sitzungsdatei(name):
    pfad = _dateien().get(name)
    if not pfad:
        return _nicht_da()
    return send_file(os.path.abspath(pfad), mimetype="video/mp4", as_attachment=True,
                     download_name=os.path.basename(pfad), conditional=True)


@bp.route("/api/sitzungsdateien/<name>", methods=["DELETE"])
def api_sitzungsdatei_weg(name):
    try:
        pfad = _dateien().get(name)
        if not pfad:
            return _nicht_da()
        if _BOT["vorgemerkt"](pfad):
            return jsonify(ok=False, error=_t("Die Datei wird noch verschickt")), 409
        os.remove(pfad)
        _ctx.get().log.info("Zusammengefuegte Datei geloescht: %s", os.path.basename(pfad))
        return jsonify(ok=True)
    except Exception as e:
        return jsonify(ok=False, error=_nc_fehlertext.nach_aussen(e, "api_sitzungsdatei_weg")), 503


@bp.route("/api/sitzungsdateien/<name>/senden", methods=["POST"])
def api_sitzungsdatei_senden(name):
    try:
        pfad = _dateien().get(name)
        if not pfad:
            return _nicht_da()
        with db_conn() as conn:
            rec = _angaben(conn, os.path.basename(pfad))
        return _antwort(dict(rec, filepath=pfad))
    except Exception as e:
        return jsonify(ok=False, error=_nc_fehlertext.nach_aussen(e, "api_sitzungsdatei_senden")), 503
