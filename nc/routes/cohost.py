"""nc.routes.cohost — die Routen unter /api/cohost als Flask-Blueprint.

Welle 3 der Zerlegung (siehe docs/MODULARISIERUNG.md), erzeugt mit
tools/bp_extract.py. Pfade stehen woertlich in den Dekoratoren (kein
url_prefix); app-weite Hooks bleiben auf der App; was der Monolith weiterhin
stellen muss, kommt ueber nc.ctx statt ueber einen Import aus bot.py.

v4.1-W15: Dieses Blueprint braucht den Kontext GAR NICHT. Entscheidung,
Zustand und Konfigurations-Leser des Co-Hosts liegen vollstaendig in
nc/cohost.py; der Monolith haelt nur noch Aliase fuer seine drei Lesestellen.

STATE ist geteilt, nicht kopiert: der Co-Host-Pfad im Bot schreibt die Bremse
fort (decide), diese Route liest sie (snapshot). Zwei Kopien, und das
Dashboard zeigte eine Bremse, die nie zieht.
"""

import time as _time_mod

from flask import Blueprint, jsonify, request

from nc import cohost as _nc_cohost
from nc import fehlertext as _nc_fehlertext
from nc import cfgstore as _nc_cfgstore
from nc import koerper as _nc_koerper   # v5.21: Felder streng, mit Obergrenze
from nc.cohost import STATE as _COHOST
from nc.cohost import config as _cohost_cfg

bp = Blueprint("cohost", __name__)


def _fehler_text(e, wo=""):
    """v4.1-W30: der Wortlaut geht ins Log, nach aussen die gesaeuberte
       Fassung — ohne Pfade, ohne Zugangsdaten, gekuerzt. Siehe
       nc/fehlertext.py, dort steht auch, warum nicht einfach "interner
       Fehler"."""
    return _nc_fehlertext.nach_aussen(e, wo)


@bp.route("/api/cohost")
def api_cohost():
    """v4.0-W24: Status des proaktiven Co-Hosts — an/aus, Bremse, letzte Impulse."""
    try:
        cfg = _cohost_cfg()
        snap = _nc_cohost.snapshot(_COHOST, _time_mod.monotonic())
        return jsonify(ok=True, enabled=cfg["enabled"], min_gap_s=cfg["min_gap_s"],
                       per_15min=cfg["per_15min"], kinds=cfg["kinds"], **snap)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_cohost")), 500


@bp.route("/api/cohost/config", methods=["POST"])
def api_cohost_config():
    """v4.0-W24: Co-Host live schalten/justieren (app_config, kein Neustart)."""
    d = request.get_json(silent=True) or {}
    # v5.21: die Felder VOR dem Schreiben lesen. Bis dahin las _cohost_anwenden
    # sie mit int()/float() ohne Obergrenze: 2**64 als per_15min landete in der
    # Datenbank, und ab da starb jede Antwort dieser Route und von /api/cohost
    # mit 500 (orjson: „Integer exceeds 64-bit range“) — bis jemand die Zeile
    # von Hand löschte. FeldFalsch hier ist 400 mit Feldname, und nichts ist
    # geschrieben; im lambda wäre es ein 503 nach dem Lesen der Sperre.
    neu = _cohost_lesen(d)
    # v5.8-W199: streng gelesen und in einem Schritt angewandt. get(…, None)
    # setzte bei gesperrter Datenbank jedes nicht genannte Feld (auch die
    # Abklingzeiten je Art) still auf die Vorgabe zurück (nc/cfgstore.aendern).
    try:
        _nc_cfgstore.aendern("azrael.cohost", lambda alt: _cohost_anwenden(dict(alt), neu),
                             fehlt={}, art=dict)
    except Exception as e:
        return jsonify(ok=False, error=_nc_fehlertext.nach_aussen(e, "api_cohost_config")), 503
    cfg = _cohost_cfg()
    return jsonify(ok=True, enabled=cfg["enabled"], min_gap_s=cfg["min_gap_s"],
                   per_15min=cfg["per_15min"], kinds=cfg["kinds"])


# Obergrenzen weit über den Reglern des Decks (20–180 s, 1–20 je 15 min). Sie
# sind kein Geschmack, sondern der Riegel gegen eine Zahl, die SQLite oder
# orjson nicht mehr halten — und gegen „1e300 Sekunden Abstand", also aus.
_GAP_MAX_S = 86400.0
_JE_15MIN_MAX = 1000
_ABKLING_MAX_S = 86400.0


def _cohost_lesen(d):
    """Die Felder aus dem Körper, geprüft. -> dict nur mit den genannten Feldern.

    Fehlt ein Feld (oder ist null/""), bleibt es weg und damit gespeichert, wie
    es war. Steht ein falscher Typ oder ein Wert über der Grenze darin, ist das
    FeldFalsch (400) — bis v5.21 wurde „abc" still übergangen und 2**64
    gespeichert."""
    neu = {}
    if "enabled" in d:
        neu["enabled"] = bool(d["enabled"])
    gap = _nc_koerper.zahl(d, "min_gap_s", oben=_GAP_MAX_S)
    if gap is not None:
        neu["min_gap_s"] = max(10.0, gap)
    cap = _nc_koerper.ganzzahl(d, "per_15min", oben=_JE_15MIN_MAX)
    if cap is not None:
        neu["per_15min"] = max(1, cap)
    kinds = d.get("kinds")
    if isinstance(kinds, dict):
        neu["kinds"] = {}
        for name, kc in kinds.items():
            if name in ("highlight", "quiet") and isinstance(kc, dict):
                cur = {}
                if "on" in kc:
                    cur["on"] = bool(kc["on"])
                cd = _nc_koerper.zahl(kc, "cooldown_s", oben=_ABKLING_MAX_S)
                if cd is not None:
                    cur["cooldown_s"] = max(30.0, cd)
                neu["kinds"][name] = cur
    return neu


def _cohost_anwenden(saved, neu):
    """Die geprüften Felder aus `_cohost_lesen` auf den gespeicherten Stand legen."""
    for k in ("enabled", "min_gap_s", "per_15min"):
        if k in neu:
            saved[k] = neu[k]
    if "kinds" in neu:
        kd = dict(saved.get("kinds") or {})
        for name, cur in neu["kinds"].items():
            kd[name] = {**dict(kd.get(name) or {}), **cur}
        saved["kinds"] = kd
    return saved
