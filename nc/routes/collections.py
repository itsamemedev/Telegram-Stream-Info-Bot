"""nc.routes.collections — die Routen unter /api/collections als Flask-Blueprint.

Welle 3 der Zerlegung (siehe docs/MODULARISIERUNG.md), erzeugt mit
tools/bp_extract.py. Pfade stehen woertlich in den Dekoratoren (kein
url_prefix); app-weite Hooks bleiben auf der App; was der Monolith weiterhin
stellen muss, kommt ueber nc.ctx statt ueber einen Import aus bot.py.
"""

from datetime import datetime, timezone
from flask import Blueprint, jsonify, request
from nc import ortszeit
from nc import koerper as _nc_koerper   # v5.20: Feldtypen -> 400 statt 500

from nc import fehlertext as _nc_fehlertext

from nc import i18n as _nc_i18n
from nc.dbwrap import db_conn

from nc import ctx as _ctx

bp = Blueprint("collections", __name__)


def _fehler_text(e, wo=""):
    """v4.1-W30: der Wortlaut geht ins Log, nach aussen die gesaeuberte
       Fassung — ohne Pfade, ohne Zugangsdaten, gekuerzt. Siehe
       nc/fehlertext.py, dort steht auch, warum nicht einfach "interner
       Fehler"."""
    return _nc_fehlertext.nach_aussen(e, wo)

def _t(s):
    """v4.1-W20: an der Quelle uebersetzen. Diese Texte erreichen das DOM
       meist verkettet ("Fehler: " + error) — ein Katalogeintrag fuer den
       blossen Text traefe dort nie."""
    return _nc_i18n.t(s)



def _c():
    """Laufzeitkontext. Aufruf statt Modul-Konstante — der Kontext wird erst
       beim Bot-Start gefuellt."""
    return _ctx.get()


class _LazyLog:
    def __getattr__(self, name):
        return getattr(_c().log, name)


log = _LazyLog()


@bp.route("/api/collections", methods=["GET", "POST"])
def api_collections():
    """GET: alle Collections + Mitglieder-Anzahl. POST: neue Collection anlegen."""
    if request.method == "POST":
        payload = request.get_json(silent=True) or {}
        name = _nc_koerper.text(payload, "name")[:64]
        color = _nc_koerper.text(payload, "color")[:16] or None
        if not name:
            return jsonify(ok=False, error=_t("name erforderlich.")), 400
        try:
            with db_conn() as conn:
                cur = conn.execute(
                    "INSERT INTO tracking_collections (name, color, created_at) "
                    "VALUES (?,?,?)",
                    (name, color, datetime.now(timezone.utc).isoformat()))
                conn.commit()
                new_id = cur.lastrowid
            return jsonify(ok=True, id=new_id, name=name, color=color)
        except Exception as e:
            return jsonify(ok=False, error=_fehler_text(e, "api_collections")), 500
    # GET
    try:
        with db_conn() as conn:
            rows = conn.execute(
                "SELECT c.id, c.name, c.color, c.created_at, "
                "(SELECT COUNT(*) FROM trackings t WHERE t.collection_id=c.id) AS members "
                "FROM tracking_collections c ORDER BY c.name").fetchall()
        return jsonify(ok=True, collections=[
            {"id": r["id"], "name": r["name"], "color": r["color"],
             "members": int(r["members"] or 0),
             "created_at": ortszeit.iso(r["created_at"])} for r in rows])
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_collections")), 500


@bp.route("/api/collections/<int:cid>", methods=["POST", "DELETE"])
def api_collection_modify(cid):
    """POST: umbenennen/Farbe ändern. DELETE: Collection löschen (Mitglieder
       werden nur entkoppelt, nicht gelöscht)."""
    # v5.20: vor dem try — ein Feld vom falschen Typ ist 400 (nc/koerper.py),
    # das `except Exception` darunter haette daraus ein 500 gemacht.
    payload = request.get_json(silent=True) or {}
    name = _nc_koerper.text(payload, "name")[:64]
    color = _nc_koerper.text(payload, "color")[:16]
    try:
        with db_conn() as conn:
            row = conn.execute("SELECT 1 FROM tracking_collections WHERE id=?",
                              (cid,)).fetchone()
            if not row:
                return jsonify(ok=False, error=_t("Collection nicht gefunden.")), 404
            if request.method == "DELETE":
                conn.execute("UPDATE trackings SET collection_id=NULL WHERE collection_id=?",
                             (cid,))
                conn.execute("DELETE FROM tracking_collections WHERE id=?", (cid,))
                conn.commit()
                return jsonify(ok=True, deleted=cid)
            sets, params = [], []
            if name:
                sets.append("name=?"); params.append(name)
            if color:
                sets.append("color=?"); params.append(color)
            if not sets:
                return jsonify(ok=False, error=_t("Nichts zu ändern.")), 400
            params.append(cid)
            conn.execute(f"UPDATE tracking_collections SET {', '.join(sets)} WHERE id=?",
                         tuple(params))
            conn.commit()
        return jsonify(ok=True, id=cid)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_collection_modify")), 500


@bp.route("/api/collections/<int:cid>/trackings")
def api_collection_trackings(cid):
    """Alle Trackings einer Collection."""
    try:
        with db_conn() as conn:
            c = conn.execute("SELECT name FROM tracking_collections WHERE id=?",
                            (cid,)).fetchone()
            if not c:
                return jsonify(ok=False, error=_t("Collection nicht gefunden.")), 404
            rows = conn.execute(
                "SELECT id, username, last_live, recording, paused FROM trackings "
                "WHERE collection_id=? ORDER BY username", (cid,)).fetchall()
        return jsonify(ok=True, collection=c["name"], trackings=[
            {"id": r["id"], "username": r["username"],
             "live": bool(r["last_live"]), "recording": bool(r["recording"]),
             "paused": bool(r["paused"])} for r in rows])
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_collection_trackings")), 500
