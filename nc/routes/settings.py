"""nc.routes.settings — die Routen unter /api/config,/api/schedule,/api/db,/api/cookies als Flask-Blueprint.

Welle 3 der Zerlegung (siehe docs/MODULARISIERUNG.md), erzeugt mit
tools/bp_extract.py. Pfade stehen woertlich in den Dekoratoren (kein
url_prefix); app-weite Hooks bleiben auf der App; was der Monolith weiterhin
stellen muss, kommt ueber nc.ctx statt ueber einen Import aus bot.py.
"""

from datetime import datetime, timezone
import json
import os
import re
from flask import Blueprint, Response, jsonify, request
from nc import ortszeit
from nc import koerper as _nc_koerper   # v5.20: Feldtypen -> 400 statt 500

from nc import fehlertext as _nc_fehlertext

from nc import i18n as _nc_i18n
from nc.dbwrap import db_conn
from typing import Optional
import time as _time_mod
from nc import cfgstore as _nc_cfgstore
from nc.cfgstore import set_ as _cfg_set
from nc import aufnahmefenster as _nc_aufnahmefenster
from nc.textutil import clean_username, is_valid_tiktok_username
from nc import cookiebezug as _nc_cookiebezug
from nc import cookieholen as _nc_cookieholen
from nc.dbexport import db_export_sql as _dbx_export, db_import_sql as _dbx_import, export_summary as _dbx_summary
from nc import dbrestore as _nc_dbrest   # v4.2-W96: Sicherung im Deck einsetzen
from nc import sicherpfad as _nc_sicherpfad
from nc import tiktokkonto as _ttkonto   # v5.42-W30: gilt die Anmeldung bei TikTok?
from nc import einstellungen as _nc_einst   # SEC-3: dieselbe Geheimnis-Erkennung wie das Deck

from nc import ctx as _ctx

bp = Blueprint("settings", __name__)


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


def cookies_days_old() -> Optional[float]:
    """Wie viele Tage ist die cookies.txt alt? None wenn nicht da."""
    if not os.path.exists(_c().cfg["COOKIE_FILE"]): return None
    try:
        return (_time_mod.time() - os.path.getmtime(_c().cfg["COOKIE_FILE"])) / 86400
    except Exception:
        return None


@bp.route("/api/cookies/health")
def api_cookies_health():
    """Liefert detaillierten Cookie-Status: welche kritischen fehlen, was
       läuft bald ab, wie alt ist die cookies.txt."""
    konto = _ttkonto.auskunft()            # v5.42: gilt die Anmeldung auch bei TikTok?
    return jsonify({**_c().get_cookie_health(),
                    "anmeldung": {**konto, "text": _t(konto["text"])}})


@bp.route("/api/cookies/update", methods=["POST"])
def api_cookies_update():
    """B63: Cookies aktualisieren ohne SSH/Datei-Editing.

       Body: {"cookies": "<text>"} — Netscape (cookies.txt), JSON-Array
       (Cookie-Editor / EditThisCookie) oder seit v5.4-W195 ein Header-String
       (`sessionid=…; ttwid=…`, Cookie-Editor „Header String", DevTools). Das
       Deck schickt hierher auch den Inhalt einer hochgeladenen Datei — der
       Browser liest sie, der Server bekommt nur Text.

       Ablauf und Riegel stehen in nc.cookieholen.uebernehmen(), denselben,
       den das Telegram-Dokument nimmt: konvertieren, Doppelte bereinigen,
       Login-Cookie verlangen, .tmp mit 0600 schreiben und LADEN, Backup,
       atomar tauschen — unter DATEI_SPERRE. Die alte Datei bleibt bei jedem
       Fehlschlag unangetastet.
    """
    payload = request.get_json(silent=True) or {}
    datei = _c().cfg["COOKIE_FILE"]
    # v5.20: das JSON-Array, das Cookie-Editor exportiert, darf auch als echtes
    # Array kommen statt als Text — der Leser nimmt dieselbe Form als Text.
    roh = payload.get("cookies")
    roh = json.dumps(roh) if isinstance(roh, (list, dict)) else _nc_koerper.text(payload, "cookies")
    erg = _nc_cookieholen.uebernehmen(roh, datei)
    if not erg["ok"]:
        art = erg["art"]
        if art == "leer":
            fehler = _t("Keine Cookie-Daten übergeben.")
        elif art == "zu_gross":
            fehler = _t("Eingabe zu groß (>2 MB).")
        elif art == "json":
            fehler = "JSON nicht lesbar: " + erg["detail"]
        elif art == "format":
            fehler = "Cookies nicht verarbeitbar: " + erg["detail"]
        elif art == "keine":
            fehler = _t("Keine gültigen Cookies erkannt. Erwartet wird das Netscape-Format "
                        "(cookies.txt), ein JSON-Array oder ein Header-String "
                        "(name=wert; name2=wert2).")
        elif art == "kein_login":
            fehler = _t("Kein Auth-Cookie (sessionid_ss/sessionid) gefunden. Bist du im "
                        "Browser bei TikTok eingeloggt? Update abgebrochen — die alten "
                        "Cookies bleiben erhalten.")
        else:
            fehler = "Schreiben fehlgeschlagen: " + erg["detail"]
        return jsonify(ok=False, error=fehler, found=erg.get("gefunden") or []), \
            (500 if art == "schreiben" else 400)

    # Cache invalidieren → _load_cookies_dict() lädt beim nächsten Zugriff neu
    _c().cfg["_COOKIES_CACHE"].pop("v", None)
    health = _c().get_cookie_health()
    log.info("Cookies via Dashboard aktualisiert: %d Cookies geschrieben, status=%s, "
             "critical_present=%s, backup=%s", erg["anzahl"], health.get("status"),
             health.get("critical_present"), "ja" if erg["backup"] else "nein")
    return jsonify(ok=True, parsed=erg["anzahl"], backed_up=erg["backup"],
                   deduped=erg["doppelt"], auth_cookie=erg["auth_cookie"], health=health)


@bp.route("/api/cookies/fetch", methods=["POST"])
def api_cookies_fetch():
    """v4.2-W10: Cookies selbst beziehen, ohne Browser-Extension und ohne SSH.

       Body: {"source": "gast"|"browser", "browser": "chrome"}

       'gast'    — ein HTTPS-Aufruf auf tiktok.com holt die rotierenden
                   Anti-Bot-Tokens (ttwid, msToken, tt_chain_token, …). Kein
                   Login noetig, und Auth-Cookies werden dabei NICHT angefasst.
       'browser' — liest das TikTok-Profil eines lokal installierten Browsers.
                   Nur so kommt ein echter sessionid herein. Auf dem Server
                   (kein Browser) scheitert das mit klarer Meldung.

       Warum das nicht einfach /api/cookies/update mitmacht: update erwartet
       einen Text vom Menschen und verlangt ein Auth-Cookie. Der Gast-Bezug
       hat keins und darf trotzdem schreiben — zwei verschiedene Vertraege in
       einer Route waeren die naechste stille Fehlbedienung."""
    payload = request.get_json(silent=True) or {}
    quelle = (_nc_koerper.text(payload, "source") or "gast").lower()
    browser = _nc_koerper.text(payload, "browser").lower() or None
    if quelle not in ("gast", "guest", "browser"):
        return jsonify(ok=False, error=_t("Unbekannte Quelle.")), 400
    if quelle == "guest":
        quelle = "gast"

    # v4.2-W107: durch den Buchhalter, nicht an ihm vorbei. Vorher rief
    # die Route nc/cookieholen direkt — nach einem erfolgreichen Klick stand
    # im Deck weiter „Auto-Bezug: noch nie gelaufen". holen() leert auch den
    # Cookie-Cache des Recorders.
    bericht = _nc_cookiebezug.holen(quelle, browser, anlass="deck")
    if bericht.get("ok"):
        bericht["health"] = _c().get_cookie_health()
        log.info("Cookies via Deck bezogen (%s): %d neu, %d erneuert",
                 quelle, len(bericht.get("added") or []),
                 len(bericht.get("replaced") or []))
        return jsonify(bericht)
    # Hier wird NICHT nachgesaeubert: der Wortlaut ist schon durch
    # nc.fehlertext.nach_aussen gegangen, dort wo die Ausnahme wirklich
    # anfaellt (nc/cookieholen.aktualisiere). Eine zweite Saeuberung an der
    # Senke waere die zweite Wahrheit ueber dieselbe Meldung.
    # v5.1-W187: „kein Desktop" ist eine Lage dieser Maschine, kein
    # Ausfall eines Gegenuebers — 409 statt 502, damit _log_5xx sie nicht
    # als Serverfehler ins Fehlerlog schreibt (11.11.: KeyError
    # 'DBUS_SESSION_BUS_ADDRESS' als HTTP 502).
    if bericht.get("grund") == "kein_desktop":
        return jsonify(bericht), 409
    return jsonify(bericht), 502


def _ja(v) -> bool:
    """JSON-true, "true", "1", "ja" — ein "false" als Zeichenkette ist in
    Python wahr, und dann schriebe eine Vorschau."""
    return v is True or str(v).strip().lower() in ("1", "true", "ja", "yes")


@bp.route("/api/cookies/bereinigen", methods=["POST"])
def api_cookies_bereinigen():
    """v5.6-W197: Cookie-Datei bereinigen — der Knopf, auf den das Deck seit
    dem Tiefenbughunt mit „cookies.txt bereinigen" verwies, ohne dass es ihn
    gab.

       Body: {"vorschau": true}            rechnet nur, schreibt nichts
             {"stand": "<aus der Vorschau>"}  fuehrt genau diesen Plan aus

       Was entfernt wird, entscheidet nc.cookieholen.bereinigen(): abgelaufene
       Eintraege (Ablauf 0 ist Sitzung, nicht alt) und je kritischem Cookie
       die Domain-Varianten, die der Bot NICHT sendet. Die Anmeldung
       (sessionid/sessionid_ss) geht dabei nie verloren — sonst Abbruch.

       Warum ein `stand` Pflicht ist: das Deck zeigt die Vorschau, der
       Betreiber bestaetigt sie. Laeuft dazwischen der Auto-Bezug, ist es ein
       anderer Plan — W91 hat gezeigt, was passiert, wenn der zweite Aufruf
       einfach neu rechnet (bestaetigt waren drei Dateien, geloescht wurden
       alle). Ohne Vorschau gibt es deshalb keine Ausfuehrung."""
    payload = request.get_json(silent=True) or {}
    vorschau = _ja(payload.get("vorschau"))
    stand = payload.get("stand")
    if not vorschau and not (isinstance(stand, str) and stand.strip()):
        return jsonify(ok=False, art="ohne_vorschau", error=_t(
            "Erst die Vorschau abrufen — ausgeführt wird nur, was sie gezeigt hat.")), 400
    erg = _nc_cookieholen.bereinigen(_c().cfg["COOKIE_FILE"], vorschau=vorschau,
                                     erwartet=None if vorschau else stand.strip())
    if not erg["ok"]:
        art = erg["art"]
        namen = erg.get("namen") or []
        if art == "fehlt":
            fehler, code = _t("Keine Cookie-Datei vorhanden — nichts zu bereinigen."), 404
        elif art == "unlesbar":
            fehler, code = _t("Cookie-Datei nicht lesbar") + " — " + erg["detail"], 409
        elif art == "login_weg":
            fehler, code = _t(
                "Abgebrochen: die Bereinigung würde den Anmelde-Cookie entfernen, "
                "weil er abgelaufen ist. Die Datei bleibt unverändert — eingeloggt "
                "neu exportieren.") + " (" + ", ".join(namen) + ")", 409
        elif art == "veraltet":
            fehler, code = _t(
                "Die Cookie-Datei hat sich seit der Vorschau geändert (Auto-Bezug "
                "oder yt-dlp). Nichts geschrieben — bitte erneut prüfen."), 409
        else:
            fehler, code = _t("Schreiben fehlgeschlagen") + ": " + erg["detail"], 500
        if code >= 500:
            # Ausdruecklich error: eine Cookie-Datei, die sich nicht schreiben
            # laesst, ist genau das, wonach im Fehlerlog gesucht wird.
            log.error("Cookie-Bereinigung fehlgeschlagen (%s): %s", art, erg["detail"])
        else:
            log.info("Cookie-Bereinigung %s: %s%s", "Vorschau" if vorschau else "abgewiesen",
                     art, (" (" + ", ".join(namen) + ")") if namen else "")
        return jsonify(ok=False, art=art, error=fehler, namen=namen), code
    if not vorschau and erg["noetig"]:
        # Cache leeren, sonst sendet der Recorder bis zu 5 s den alten Stand.
        _c().cfg["_COOKIES_CACHE"].pop("v", None)
        log.info("Cookies ueber das Deck bereinigt: %d -> %d (abgelaufen: %s; doppelt: %s; "
                 "Wert gewechselt: %s), Backup %s", erg["vorher"], erg["nachher"],
                 ", ".join(x["name"] for x in erg["abgelaufen"]) or "-",
                 ", ".join(x["name"] for x in erg["doppelt"]) or "-",
                 ", ".join(erg["wert_wechselt"]) or "-", erg["backup"] or "keins")
        erg["health"] = _c().get_cookie_health()
    return jsonify(erg)


@bp.route("/api/cookies/age")
def api_cookies_age():
    days = cookies_days_old()
    return jsonify(ok=True, days_old=round(days, 1) if days is not None else None,
                   exists=days is not None,
                   warn=(days is not None and days > 7))


@bp.route("/api/db/summary")
def api_db_summary():
    """Tabellen + Zeilenzahlen fuer das Wartungs-Panel."""
    try:
        s = _dbx_summary()
        return jsonify(ok=True, backend=_c().cfg["DB_BACKEND"], tables=s,
                       total=sum(v for v in s.values() if v > 0),
                       other=("mariadb" if _c().cfg["DB_BACKEND"] == "sqlite" else "sqlite"))
    except Exception as e:
        log.warning("api_db_summary: %s", e)
        return jsonify(ok=False, error=_fehler_text(e, "api_db_summary")), 500


@bp.route("/api/db/export")
def api_db_export():
    """Streamt den SQL-Export als Download.

    ?dialect=mariadb|sqlite — fuer welches ZIEL escaped wird. Default ist das
    jeweils ANDERE Backend, weil genau das der Umzugs-Fall ist.
    """
    dialect = (request.args.get("dialect") or
               ("mariadb" if _c().cfg["DB_BACKEND"] == "sqlite" else "sqlite")).strip().lower()
    if dialect not in ("sqlite", "mariadb"):
        return jsonify(ok=False, error=_t("dialect muss sqlite oder mariadb sein")), 400
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    fname = f"nightcrawler-{_c().cfg['DB_BACKEND']}-to-{dialect}-{ts}.sql"

    def _gen():
        try:
            yield from _dbx_export(dialect=dialect)
        except Exception as e:                     # im Stream ist kein 500 mehr moeglich
            log.error("DB-Export abgebrochen: %s", e)
            yield f"\n-- ABBRUCH: {e}\n-- Diese Datei ist UNVOLLSTAENDIG, nicht einspielen!\n"

    log.info("DB-Export gestartet: %s -> %s", _c().cfg["DB_BACKEND"], dialect)
    return Response(_gen(), mimetype="application/sql",
                    headers={"Content-Disposition": f'attachment; filename="{fname}"',
                             "X-Accel-Buffering": "no"})


@bp.route("/api/db/import", methods=["POST"])
def api_db_import():
    """Spielt einen Export ein. Erwartet die .sql-Datei als multipart 'file'
       oder den Text im Body. ?dry_run=1 prueft nur."""
    dry = request.args.get("dry_run") == "1"
    f = request.files.get("file")
    if f is not None:
        raw = f.read()
    else:
        raw = request.get_data() or b""
    if not raw:
        return jsonify(ok=False, error=_t("keine Datei/kein Inhalt")), 400
    if len(raw) > _c().cfg["DB_IMPORT_MAX_MB"] * 1024 * 1024:
        return jsonify(ok=False, error=f"Datei > {_c().cfg['DB_IMPORT_MAX_MB']} MB — "
                                       "DB_IMPORT_MAX_MB anheben oder per CLI einspielen"), 413
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return jsonify(ok=False, error=_t("Datei ist kein UTF-8 — kein gueltiger Export")), 400
    try:
        rep = _dbx_import(text, expect_dialect=_c().cfg["DB_BACKEND"], dry_run=dry)
        # rep enthaelt "ok" bereits — jsonify(ok=…, **rep) waere ein doppeltes
        # Keyword-Argument und wirft TypeError.
        return jsonify(**rep), (200 if rep.get("ok") else 400)
    except Exception as e:
        log.error("DB-Import fehlgeschlagen: %s", e)
        return jsonify(ok=False, error=_fehler_text(e, "api_db_import")), 500


def _sicherungsverzeichnis():
    """Wo liegen die Systemarchive? Als Funktion gelesen, nie als
       Modul-Konstante — .env wird teils erst nach den ersten Imports
       geladen (CLAUDE.md, W67)."""
    basis = (os.getenv("LOCAL_BACKUP_DIR", "") or "").strip()
    return os.path.join(basis, "system") if basis else ""


@bp.route("/api/db/restore/list")
def api_db_restore_list():
    """v4.2-W96: welche Systemarchive stehen zur Wiederherstellung bereit?"""
    try:
        verz = _sicherungsverzeichnis()
        if not verz:
            return jsonify(ok=False, error=_t(
                "LOCAL_BACKUP_DIR ist nicht gesetzt — es gibt kein lokales "
                "Sicherungsverzeichnis."), archive=[]), 400
        return jsonify(ok=True, verzeichnis=verz,
                       archive=_nc_dbrest.archive(verz))
    except Exception as e:
        # Ausdruecklich auf error: ein misslungener Eingriff an der
        # Datenbank ist das, wonach der Betreiber im Log sucht.
        log.error("api_db_restore_list: %s", e, exc_info=True)
        return jsonify(ok=False, error=_fehler_text(e, "api_db_restore_list")), 500


@bp.route("/api/db/restore/prepare", methods=["POST"])
def api_db_restore_prepare():
    """v4.2-W96: ein Archiv zu einer NEUEN, geprueften Datenbankdatei machen.

    Ruehrt die laufende Datenbank nicht an. Das Ergebnis ist eine Datei
    daneben, samt Zeilen je Tabelle — damit der Betreiber VOR dem Einsetzen
    sieht, ob die Zahlen plausibel sind."""
    data = request.get_json(silent=True) or {}
    name = _nc_koerper.text(data, "archiv")
    if not name:
        return jsonify(ok=False, error=_t("archiv erforderlich")), 400
    try:
        verz = _sicherungsverzeichnis()
        if not verz:
            return jsonify(ok=False, error=_t("LOCAL_BACKUP_DIR nicht gesetzt")), 400
        # Der Name kommt von aussen: ueber nc.sicherpfad, nicht von Hand.
        archiv = _nc_sicherpfad.sicher_join(verz, name, "archiv.tar.gz")
        if not os.path.isfile(archiv):
            return jsonify(ok=False, error=_t("Archiv nicht gefunden")), 404
        db_pfad = _c().cfg["DB_PATH"]
        stempel = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        ziel = os.path.join(os.path.dirname(os.path.abspath(db_pfad)),
                            "wiederhergestellt_%s.db" % stempel)
        ok_, befund, tabellen = _nc_dbrest.vorbereiten(archiv, ziel)
        if not ok_:
            return jsonify(ok=False, error=befund), 400
        return jsonify(ok=True, datei=os.path.basename(ziel), befund=befund,
                       zeilen=sum(n for _n, n in tabellen),
                       tabellen=[{"name": n, "zeilen": c} for n, c in tabellen],
                       hinweis=_t("Zahlen pruefen, dann einsetzen. Danach ist "
                                  "ein Neustart noetig."))
    except Exception as e:
        # Ausdruecklich auf error: ein misslungener Eingriff an der
        # Datenbank ist das, wonach der Betreiber im Log sucht.
        log.error("api_db_restore_prepare: %s", e, exc_info=True)
        return jsonify(ok=False, error=_fehler_text(e, "api_db_restore_prepare")), 500


# Genau der Name, den api_db_restore_prepare vergibt ("wiederhergestellt_%s.db",
# Stempel %Y%m%d_%H%M%S). Eine Erlaubnisliste: was nicht passt, geht nicht.
_WIEDERHERGESTELLT = re.compile(r"wiederhergestellt_\d{8}_\d{6}\.db")


@bp.route("/api/db/restore/apply", methods=["POST"])
def api_db_restore_apply():
    """v4.2-W96: die vorbereitete Datei an die Stelle der laufenden setzen.

    confirm=true noetig. Legt Hauptdatei UND -wal/-shm zur Seite: bleibt das
    WAL liegen, spielt SQLite es auf die neue Datei und liefert den ALTEN
    Stand zurueck, mit sauberem integrity_check — die Wiederherstellung
    waere lautlos verschwunden."""
    data = request.get_json(silent=True) or {}
    if not data.get("confirm"):
        return jsonify(ok=False, error=_t("confirm=true erforderlich")), 400
    name = _nc_koerper.text(data, "datei")
    if not name:
        return jsonify(ok=False, error=_t("datei erforderlich")), 400
    try:
        db_pfad = _c().cfg["DB_PATH"]
        # SEC-2: unter MariaDB liest der Bot DB_PATH gar nicht. Ein Tausch
        # dort meldete "eingesetzt, neu starten" — und nach dem Neustart
        # stuende derselbe Bestand da wie vorher. Eine Wirkung zusagen, die
        # nicht eintritt, ist schlimmer als abzulehnen.
        if str(_c().cfg.get("DB_BACKEND") or "sqlite").lower() == "mariadb":
            return jsonify(ok=False, error=_t(
                "Der Betrieb läuft auf MariaDB (DB_BACKEND=mariadb) — der Bot "
                "liest diese SQLite-Datei nicht, ein Einsetzen hätte keine "
                "Wirkung. Eine MariaDB-Sicherung spielt auf dem Server "
                "tools/dbwiederher.py ein.")), 409
        verz = os.path.dirname(os.path.abspath(db_pfad))
        if name == os.path.basename(db_pfad):
            return jsonify(ok=False, error=_t(
                "Das ist die laufende Datenbank selbst.")), 400
        # SEC-2: NUR, was der Vorbereiten-Schritt baut. Bis hierher durfte
        # `datei` jede Datei im Datenbankverzeichnis sein — bot.py, .env, eine
        # alte .vor_wiederherstellung_* —, und die laufende Datenbank ging
        # fuer sie zur Seite. Der Name ist eine Erlaubnisliste, kein Filter.
        if not _WIEDERHERGESTELLT.fullmatch(name):
            return jsonify(ok=False, error=_t(
                "Nur eine vorbereitete Sicherung (wiederhergestellt_<Zeitstempel>.db) "
                "lässt sich einsetzen.")), 400
        # Den Pfad NICHT aus der Anfrage bauen (CLAUDE.md W98: ein dichter
        # Riegel ist fuer CodeQL kein Riegel — py/path-injection). Er kommt
        # aus dem serverseitigen Verzeichnis; der Name aus der Anfrage wirkt
        # nur als Filter per Zeichenketten-Vergleich.
        neu = next((os.path.join(verz, e) for e in sorted(os.listdir(verz))
                    if e == name and _WIEDERHERGESTELLT.fullmatch(e)
                    and os.path.isfile(os.path.join(verz, e))), None)
        if neu is None:
            return jsonify(ok=False, error=_t("Datei nicht gefunden")), 404
        # Und der Inhalt: Kopf und integrity_check == "ok", bevor irgendetwas
        # zur Seite geht. einsetzen() prueft dasselbe noch einmal (fuer jeden
        # anderen Aufrufer); hier, damit das Deck 422 statt 500 bekommt.
        heil, grund = _nc_dbrest.pruefen(neu)
        if not heil:
            log.error("Wiederherstellung abgelehnt: %s", grund)
            return jsonify(ok=False, error=grund), 422
        ok_, meldung, weggeraeumt = _nc_dbrest.einsetzen(db_pfad, neu)
        if not ok_:
            log.error("Wiederherstellung fehlgeschlagen: %s", meldung)
            return jsonify(ok=False, error=meldung), 500
        log.warning("Datenbank aus Sicherung eingesetzt (%s). Neustart noetig; "
                    "der vorige Stand liegt unter %s", name,
                    ", ".join(os.path.basename(w) for w in weggeraeumt))
        return jsonify(ok=True, meldung=meldung,
                       weggeraeumt=[os.path.basename(w) for w in weggeraeumt])
    except Exception as e:
        # Ausdruecklich auf error: ein misslungener Eingriff an der
        # Datenbank ist das, wonach der Betreiber im Log sucht.
        log.error("api_db_restore_apply: %s", e, exc_info=True)
        return jsonify(ok=False, error=_fehler_text(e, "api_db_restore_apply")), 500


# SEC-3: was im Snapshot an Stelle eines Geheimnisses steht. Unverwechselbar
# gewaehlt, weil die Wiederherstellung es wiedererkennen MUSS — ein "***",
# das auch ein echter Wert sein koennte, waere kein Marker.
MASKE = "***geschwaerzt***"
# Namensteile, die geheim() fuer Umgebungsvariablen nicht braucht, in
# app_config aber vorkommen: der PKCE-Verifier in kick.oauth_pending.
_GEHEIM_ZUSATZ = {"VERIFIER"}


def _geheimer_name(name):
    """Traegt dieser Schluessel ein Geheimnis? Dieselbe Erkennung wie die
       Einstellungen im Deck (nc.einstellungen.geheim, Namensteile statt
       Teilzeichenketten), nur auf app_config-Schluessel umgelegt:
       "ai.anthropic_key" -> AI_ANTHROPIC_KEY, "accessToken" -> ACCESS_TOKEN."""
    roh = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(name))
    teile = [t for t in re.split(r"[^A-Za-z0-9]+", roh.upper()) if t]
    return _nc_einst.geheim("_".join(teile)) or bool(_GEHEIM_ZUSATZ.intersection(teile))


def _schwaerzen(wert, geheim=False):
    """Struktur bleibt, Blaetter unter einem geheimen Namen werden MASKE.

    Rekursiv, weil die Geheimnisse hier nicht nur oben stehen:
    kick.user_token ist ein Woerterbuch mit access_token/refresh_token,
    mcp.server eine Liste mit `token` je Eintrag. Wahrheitswerte und leere
    Werte bleiben — "kein Token gesetzt" ist eine Auskunft, kein Geheimnis."""
    if isinstance(wert, dict):
        return {k: _schwaerzen(v, geheim or _geheimer_name(k)) for k, v in wert.items()}
    if isinstance(wert, list):
        return [_schwaerzen(v, geheim) for v in wert]
    if geheim and wert is not None and wert != "" and not isinstance(wert, bool):
        return MASKE
    return wert


def _snapshot_wert(k, v):
    """Ein app_config-Wert fuer den Snapshot. -> (wert, geschwaerzt?)

    Das Format bleibt das alte (JSON-Text je Schluessel), damit ein Snapshot
    in /api/config/restore weiter passt. Neu geschrieben wird nur, was sich
    durch das Schwaerzen geaendert hat."""
    try:
        geladen = json.loads(v) if isinstance(v, str) else v
    except ValueError:
        # Altbestand ohne JSON: der rohe Text ist der Wert und wird als
        # solcher geschwaerzt. Kein Fehler, nur eine Auskunft.
        log.debug("Config-Snapshot: %s ist kein JSON, roh uebernommen", k)
        geladen = v
    neu = _schwaerzen(geladen, _geheimer_name(k))
    if neu == geladen:
        return v, False
    return json.dumps(neu, ensure_ascii=False), True


def _traegt_maske(v):
    """Steht irgendwo in diesem Snapshot-Wert die MASKE?"""
    return MASKE in (v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))


@bp.route("/api/config/snapshot")
def api_config_snapshot():
    """Exportiert app_config + learned_params als JSON-Snapshot (Backup).

    SEC-3: Geheimnisse geschwaerzt. Bis hierher stand app_config im Klartext
    darin — ai.anthropic_key und kick.user_token samt Access- und
    Refresh-Token —, waehrend die Route, die den Schluessel setzt, zusagt,
    ihn nie zurueckzugeben. Ein Snapshot ist eine Datei, die man ablegt,
    verschickt und in Tickets haengt; dort hat ein Kanal-Schluessel nichts
    zu suchen."""
    try:
        with db_conn() as conn:
            roh = {r["k"]: r["v"] for r in conn.execute("SELECT k, v FROM app_config").fetchall()}
            learned = [dict(r) for r in conn.execute(
                "SELECT k, v, confidence, samples, category FROM learned_params ORDER BY k").fetchall()]
        cfg, geschwaerzt = {}, []
        for k, v in roh.items():
            cfg[k], maskiert = _snapshot_wert(k, v)
            if maskiert:
                geschwaerzt.append(k)
        return jsonify(ok=True, generated_at=datetime.now(timezone.utc).isoformat(),
                       app_config=cfg, learned_params=learned,
                       geschwaerzt=sorted(geschwaerzt),
                       counts={"config": len(cfg), "learned": len(learned)})
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_config_snapshot")), 500


@bp.route("/api/config/restore", methods=["POST"])
def api_config_restore():
    """Stellt app_config aus einem Snapshot wieder her. confirm=true nötig.
       Setzt NUR app_config-Schlüssel (keine learned_params, kein Schema)."""
    data = request.get_json(silent=True) or {}
    if not data.get("confirm"):
        return jsonify(ok=False, error=_t("confirm=true erforderlich")), 400
    cfg = data.get("app_config") or {}
    if not isinstance(cfg, dict):
        return jsonify(ok=False, error=_t("app_config muss ein Objekt sein")), 400
    try:
        restored = 0
        failed = 0
        uebersprungen = []
        for k, v in cfg.items():
            # SEC-3: ein geschwaerzter Wert geht NIE zurueck in die Datenbank.
            # Sonst machte das Rueckspielen eines Snapshots aus dem echten
            # Kick-Token ein "***geschwaerzt***" — Kick antwortet danach mit
            # 401, und AZRAEL schweigt, ohne dass jemand weiss, warum. Der
            # bestehende Wert bleibt, der Schluessel wird genannt.
            if _traegt_maske(v):
                uebersprungen.append(k)
                continue
            try:
                _cfg_set(k, json.loads(v) if isinstance(v, str) else v)
                restored += 1
            except Exception:
                # BUG-FIX: vorher wurde auch nach Fehler restored+=1 gezählt
                # weil der äußere except auf _cfg_set(k,v) fiel und ebenfalls
                # restored+=1 ausführte. Jetzt: getrennter Fehler-Zähler.
                try:
                    _cfg_set(k, v)
                    restored += 1
                except Exception:
                    failed += 1
        if uebersprungen:
            log.info("Config-Restore: %d geschwaerzte Schluessel nicht zurueckgeschrieben: %s",
                     len(uebersprungen), ", ".join(sorted(uebersprungen)))
            return jsonify(ok=True, restored=restored, failed=failed,
                           uebersprungen=sorted(uebersprungen),
                           hinweis=_t("Geschwärzte Geheimnisse wurden nicht "
                                      "zurückgeschrieben — dort bleibt der "
                                      "bestehende Wert."))
        return jsonify(ok=True, restored=restored, failed=failed)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_config_restore")), 500


@bp.route("/api/schedule/list")
def api_schedule_list():
    """Listet geplante Aufnahmefenster (in app_config gespeichert)."""
    try:
        sched = _nc_aufnahmefenster.uebersicht(
            _nc_cfgstore.lesen(_nc_aufnahmefenster.SCHLUESSEL, []) or [])
        return jsonify(ok=True, count=len(sched), schedules=sched,
                       zone=ortszeit.name())
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_schedule_list")), 500


@bp.route("/api/schedule/add", methods=["POST"])
def api_schedule_add():
    """Fügt ein geplantes Aufnahmefenster hinzu.
       Body: {username, weekday(0-6), hour(0-23, Ortszeit), duration_min}"""
    data = request.get_json(silent=True) or {}
    u = clean_username(_nc_koerper.text(data, "username"))
    if not is_valid_tiktok_username(u):
        return jsonify(ok=False, error=_t("Das ist kein TikTok-Name.")), 400
    # BUG-FIX: int(datetime.now().timestamp()) hat Sekunden-Granularität.
    # Zwei Einträge in derselben Sekunde bekommen die gleiche ID →
    # api_schedule_remove löscht beide. Fix: Mikrosekunden-Timestamp.
    entry = _nc_aufnahmefenster.eintrag(
        data, u, int(datetime.now(timezone.utc).timestamp() * 1_000_000))
    try:
        # v5.8-W199: streng gelesen. Mit get(…, []) schrieb ein Klick bei
        # gesperrter Datenbank eine Liste mit nur diesem Eintrag — alle
        # anderen Zeitpläne waren weg (nc/cfgstore.aendern).
        sched = _nc_cfgstore.aendern(_nc_aufnahmefenster.SCHLUESSEL, lambda alt: alt + [entry],
                                     fehlt=[], art=list)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_schedule_add")), 503
    return jsonify(ok=True, added=entry, count=len(sched))


@bp.route("/api/schedule/remove", methods=["POST"])
def api_schedule_remove():
    """Entfernt ein geplantes Fenster per id."""
    data = request.get_json(silent=True) or {}
    sid = data.get("id")
    vorher = []

    def _ohne(alt):
        vorher.append(len(alt))
        return [s for s in alt if not (isinstance(s, dict) and str(s.get("id")) == str(sid))]

    try:
        new = _nc_cfgstore.aendern(_nc_aufnahmefenster.SCHLUESSEL, _ohne, fehlt=[], art=list)
    except Exception as e:
        return jsonify(ok=False, error=_fehler_text(e, "api_schedule_remove")), 503
    return jsonify(ok=True, removed=vorher[0] - len(new), count=len(new))
