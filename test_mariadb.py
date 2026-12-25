"""test_mariadb.py — v5.29-W17: der Bot gegen einen ECHTEN MariaDB-Server.

    NC_TEST_MARIADB=127.0.0.1:3306:nutzer:passwort python test_mariadb.py

Der Betrieb laeuft auf MariaDB, die Suiten sahen bis v5.28 nur SQLite. Was hier
steht, laesst sich mit einer Attrappe nicht pruefen: ob dieselben Daten in
beiden Datenbanken dieselbe Antwort geben, ob ein Export hin und zurueck
nichts verliert, ob ein zu langer Wert auffaellt, ob die naechtliche
Sicherung sich einspielen laesst.

Der Nutzer braucht Rechte fuer CREATE/DROP DATABASE. Angelegt und am Ende
entfernt werden nur Datenbanken namens nct_*. Ohne Server endet der Lauf mit
Exitcode 2 — ein uebersprungener Lauf ist kein gruener.

Der Routenvergleich faehrt DREI Prozesse mit denselben Zeilen: SQLite, noch
einmal SQLite, MariaDB. Was schon zwischen den beiden SQLite-Laeufen abweicht
(Laufzeiten, CPU, Zufall), ist kein Unterschied der Datenbank — das spart eine
von Hand gepflegte Ausnahmeliste, die mit jeder Route waechst.
"""
import datetime
import json
import logging
import os
import random
import re
import shutil
import sqlite3
import subprocess
import sys
import tarfile

import pruefhilfen as _ph

ROOT = os.path.dirname(os.path.abspath(__file__))
PASS = 0

# Felder, die die Datenbank selbst beschreiben — hier MUSS etwas anderes stehen.
# (dazu Uhr und eigene Prozesse: die aendern sich auch ohne Datenbank)
EIGEN = re.compile(r"start\.quelle$|_procs$|\.cpu\.load\.|rss_mb$|fresser|preflight_history|uptime|since_seconds$|laufzeit|"
                   r"backend|dialect|mariadb|sqlite|\.other$|vorrat|\.wal|"
                   r"groesse|\.db_|datenbank|\.pfad$|\.datei$|\.path$|config_drift|open_fds|"
                   r"gegendruck\.fd|^/api/einstellungen\.eintraege\[\d+\]\.(wert|gesetzt|quelle)$")
# Netz, Update und endlose Stroeme gehoeren nicht in einen Vergleich.
AUSSEN = ("/static", "/api/update", "/api/tunnel/test", "/stream", "/api/logs/stream",
          "/api/events", "/api/db/export", "/api/ops/log-tail", "/api/ops/logtail")


def ok(msg):
    global PASS
    PASS += 1
    print("  ✓ %s" % msg)


# ── dieselben Zeilen fuer beide ──────────────────────────────────────────────

def _wert(spalte, typ, i, wuerfel, jetzt, tabelle):
    """Ein plausibler, aber unbequemer Wert: Umlaute, Emoji, Backslash,
    Zeilenumbruch, gleiche Namen in anderer Schreibung, leere Felder."""
    s = spalte.lower()
    zeit = jetzt - datetime.timedelta(days=i * 2.3, hours=i, minutes=i * 7)
    if typ.startswith(("INT", "BIGINT", "REAL", "DOUBLE")):
        if s.endswith("_ts") or s in ("ts", "updated"):
            return int(zeit.timestamp())
        if s.endswith("_id"):
            return i + 1
        if s in ("enabled", "ok", "archived", "paused", "recording", "announced",
                 "last_live", "transcode"):
            return i % 2
        return round(i * 1.37, 2) if typ in ("REAL", "DOUBLE") else wuerfel.choice([0, 1, 7, 100, 999999])
    if s == "deleted_at" and i % 5:      # v5.38: sonst liegt alles im Papierkorb, und Archiv,
        return None                      # Liste und Suche vergleichen leer mit leer
    if s.endswith(("_at", "_ts")) or s in ("ts", "updated", "booked_on"):
        return zeit.isoformat()
    if s in ("username", "streamer", "name", "actor", "uploader", "author"):
        return ["anna.live", "Anna.Live", "bob_99", "käthe", "straße", "zoe", "ZOE", "x"][i % 8]
    if s == "platform":
        return ["kick", "twitch", "youtube", "manual", "tiktok", "", None][i % 7]
    if s == "kind":
        # Spenden auf vier Plattformen: mit i % 7 wie oben gab es nur welche von Kick.
        return ["donation", "follow", "donation", "donation", "donation", "ban", "timeout",
                "gift", "chat", "reply", "reaction", "warn", "stumm", "gift"][i % 14]
    if s == "amount":
        return ["5.00", "12,50", "3 €", "", None, "1.000,00"][i % 6]
    if s == "label":
        return ["ZOE", "anna.live", None][i % 3]
    if s == "filename":
        return "%s_%02d.%s" % (tabelle, i, ["mp4", "MP3", "jpg", "bin"][i % 4])
    if s in ("filepath", "path"):
        return "/rec/%s_%02d.mp4" % (tabelle, i)
    if s in ("meta", "data", "payload", "json", "tags", "config"):
        return json.dumps({"a": i, "name": "ü%d" % i})
    if s == "outcome":
        return ["ok", "success", "stall_killed", "error", "offline", "running"][i % 6]
    if s in ("status", "lang", "action", "source", "engine"):
        return ["done", "proposed", "de"][i % 3]
    return ["Text %d mit 'Quote' und %% 100%%" % i, "Ärger \\ Backslash 😀 %d" % i, "",
            "Zeile1\nZeile2; %d" % i][i % 4]


def saeen(pfad, jetzt):
    """Das echte Schema als SQLite-Datei mit je 14 Zeilen. -> {tabelle: zeilen}"""
    from nc import dbwrap, schema
    dbwrap.configure_db(db_path=pfad, backend="sqlite")
    with dbwrap.db_conn() as c:
        schema.anlegen(c, backend="sqlite", mariadb_db="", log=logging.getLogger("saat"))
    dbwrap.vorrat_leeren()
    wuerfel = random.Random(7)
    con = sqlite3.connect(pfad)
    con.row_factory = sqlite3.Row
    zahlen = {}
    # Das Steuer-Journal bleibt leer: seine Hash-Kette laesst sich nicht wuerfeln.
    for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT "
                            "LIKE 'sqlite_%' AND name NOT LIKE '%schema%' ORDER BY name").fetchall():
        if t in ("einstellungen", "revenue_entries"):
            continue
        if t == "aufnahme_text":         # gefaltet und als JSON: nur der echte Schreibweg taugt
            from nc import volltext
            saetze = ["Ärger auf der Straße", "100% SICHER, snake_case", "𝓗𝓪𝓵𝓵𝓸 zoe 😀", "Backslash \\ und 'Quote'"]
            for rid in range(1, 15):
                volltext.ablegen(con, rid, ton=[(i * 25, "", saetze[(i + rid) % 4]) for i in range(8)],
                                 chat=[(i * 9, "ZOE" if i % 2 else "käthe", saetze[i % 4]) for i in range(rid)])
            zahlen[t] = con.execute("SELECT COUNT(*) FROM aufnahme_text").fetchone()[0]
            continue
        spalten = con.execute("PRAGMA table_info(%s)" % t).fetchall()
        for i in range(14):
            zeile = {}
            for sp in spalten:
                if sp["name"] == "id":
                    continue
                v = _wert(sp["name"], (sp["type"] or "").upper(), i, wuerfel, jetzt, t)
                if v is None and (sp["notnull"] or sp["pk"]):
                    v = "v%d" % i
                if sp["pk"] and isinstance(v, str):
                    v = "%s_%d" % (v, i)
                zeile[sp["name"]] = v
            try:
                con.execute("INSERT INTO %s (%s) VALUES (%s)" % (
                    t, ",".join("`%s`" % k for k in zeile), ",".join("?" * len(zeile))),
                    list(zeile.values()))
            except sqlite3.IntegrityError:      # UNIQUE — dann eben weniger Zeilen
                continue
            zahlen[t] = zahlen.get(t, 0) + 1
    con.commit()
    con.close()
    return zahlen


def inhalt(tabellen):
    """{tabelle: Zeilen als Text} — sortiert, damit nur der Inhalt zaehlt."""
    from nc.dbwrap import db_conn
    aus = {}
    with db_conn() as c:
        for t in tabellen:
            aus[t] = sorted(repr(tuple(r)) for r in c.execute("SELECT * FROM %s" % t).fetchall())
    return aus


# ── Export, Import, Kuerzung ─────────────────────────────────────────────────

def pruefe_rundlauf(saat_db, zahlen):
    """SQLite → MariaDB → SQLite, jede Zelle gleich. -> der MariaDB-Pfad."""
    from nc import dbexport as D
    from nc import dbwrap as W
    from nc import schema

    def nach(pfad, umlenken):
        _ph.UMLENKUNG["an"] = umlenken
        W.configure_db(db_path=pfad, backend="sqlite")
        with W.db_conn() as c:
            schema.anlegen(c, backend=W.DB_BACKEND, mariadb_db=W.MARIADB_DB,
                           log=logging.getLogger("rund"))
            c.commit()

    _ph.UMLENKUNG["an"] = False
    W.configure_db(db_path=saat_db, backend="sqlite")
    quelle = inhalt(zahlen)
    hin = "".join(D.db_export_sql("mariadb"))
    maria = saat_db + ".maria"
    nach(maria, True)
    rep = D.db_import_sql(hin, expect_dialect="mariadb")
    assert rep["ok"], rep["errors"][:3]
    drueben = inhalt(zahlen)
    for t in zahlen:
        assert drueben[t] == quelle[t], (t, [z for z in drueben[t] if z not in quelle[t]][:2])
    zurueck = "".join(D.db_export_sql("sqlite"))
    nach(saat_db + ".zurueck", False)
    rep = D.db_import_sql(zurueck, expect_dialect="sqlite")
    assert rep["ok"] and inhalt(zahlen) == quelle, rep["errors"][:3]
    ok("Rundlauf SQLite → MariaDB → SQLite: %d Tabellen, %d Zeilen, jede Zelle gleich"
       % (len(zahlen), sum(zahlen.values())))
    _ph.UMLENKUNG["an"] = True
    W.configure_db(db_path=maria, backend="sqlite")
    return maria


def pruefe_import():
    """Zu langer Wert, alte Datei mit `sql_mode=''`, DDL, Sitzung."""
    from nc import dbexport as D
    from nc.dbwrap import db_conn

    def sitzung():
        with db_conn() as c:
            return tuple(c.execute("SELECT @@SESSION.sql_mode, @@SESSION.foreign_key_checks"
                                   ).fetchone())

    def stand():
        with db_conn() as c:
            return [tuple(r) for r in c.execute("SELECT id, username FROM trackings ORDER BY id")]

    def datei(*zeilen, ende=True):
        return "\n".join([D.HEADER_MARK, "-- Ziel-Dialekt: mariadb"] + list(zeilen)
                         + ([D.ENDE_MARK + " 1 Tabellen, 1 Zeilen"] if ende else [])) + "\n"
    vorher, modus = stand(), sitzung()
    assert vorher and "STRICT" in modus[0], (vorher[:1], modus)
    lang = "INSERT INTO trackings (group_id, username) VALUES (1, '%s');" % ("x" * 300)
    # So sah jeder Export bis v5.28 aus: er schaltete den strengen Modus ab.
    alt = datei("SET FOREIGN_KEY_CHECKS=0;", "SET sql_mode='';", "DELETE FROM trackings;", lang)
    rep = D.db_import_sql(alt, expect_dialect="mariadb")
    assert not rep["ok"] and rep["applied"] == 0, rep
    assert any("username" in e and "passt nicht" in e for e in rep["errors"]), rep["errors"]
    assert stand() == vorher, "der Bestand hat sich geaendert"
    assert sitzung() == modus, "die Import-Einstellungen haengen an der Verbindung im Pool"
    ok("Import: ein zu langer Wert wird gemeldet statt gekuerzt, der Bestand bleibt")
    for kaputt in ("CREATE TABLE neu (i INT);", "LOCK TABLES trackings WRITE;",
                   "TRUNCATE TABLE trackings;"):
        rep = D.db_import_sql(datei("DELETE FROM trackings;", kaputt), expect_dialect="mariadb")
        assert not rep["ok"] and stand() == vorher, (kaputt, rep)
    ok("Import: Anweisungen, die eine Transaktion abschliessen, fallen vor dem ersten Schreiben")
    rep = D.db_import_sql(datei("DELETE FROM trackings;", ende=False), expect_dialect="mariadb")
    assert not rep["ok"] and stand() == vorher, rep
    ok("Import: ein abgebrochener Export wird abgelehnt")


# ── Sicherung und Rueckweg ───────────────────────────────────────────────────

def pruefe_sicherung(arbeit, zahlen):
    """mysqldump → Archiv → tools/dbwiederher.py → neue Datenbank, gleicher Inhalt."""
    from nc import dbwrap as W
    from nc import sicherungspruefung as P
    from nc.dbwrap import db_conn
    z = _ph.UMLENKUNG["zugang"]
    programm = shutil.which("mariadb-dump") or shutil.which("mysqldump")
    assert programm, "mariadb-client fehlt — ohne ihn gibt es weder Sicherung noch Rueckweg"
    quelle, name = inhalt(zahlen), W.MARIADB_DB
    dump = os.path.join(arbeit, "tiktok_bot_20261223_0400.sql")
    with open(dump, "w", encoding="utf-8") as f:
        P.mysqldump(programm, f, name, z["host"], z["port"], z["user"], z["password"])
    archiv = os.path.join(arbeit, "nightcrawler_sys_20261223_0400.tar.gz")
    with tarfile.open(archiv, "w:gz") as tar:
        tar.add(dump, arcname="db/" + os.path.basename(dump))
    # Der Zugang zum Wegwerf-Server: das Werkzeug liest ihn aus der .env.
    zeilen = ["DB_BACKEND=mariadb", "MARIADB_DB=" + name]
    zeilen += ["MARIADB_%s=%s" % paar for paar in zip(
        ("HOST", "PORT", "USER", "PASSWORD"), os.environ["NC_TEST_MARIADB"].split(":", 3))]
    with open(os.path.join(arbeit, ".env"), "w", encoding="utf-8") as f:
        f.write("\n".join(zeilen) + "\n")

    def rufen(*argv):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "dbwiederher.py"),
                            "--dir", arbeit, *argv], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def eingestellt():
        with open(os.path.join(arbeit, ".env"), encoding="utf-8") as f:
            return re.search(r"^MARIADB_DB=(.*)$", f.read(), re.M).group(1)
    rc, text = rufen(archiv)
    assert rc == 0, text
    neu = re.search(r"Datenbank (nct_\w+_wh_\d{8}_\d{6})", text).group(1)
    _ph.UMLENKUNG["namen"]["wh:" + neu] = neu          # damit sie am Ende faellt
    assert eingestellt() == name, "umgestellt, bevor jemand die Zahlen gesehen hat"
    for ziel, erwartet in ((neu, 0), ("gibt_es_nicht", 1), ("a`b", 1), (name, 0)):
        vorher = eingestellt()
        rc, text = rufen("--umstellen", ziel)
        assert rc == erwartet and eingestellt() == (vorher if rc else ziel), (ziel, rc, text)
    with db_conn() as c:
        for t in zahlen:
            da = sorted(repr(tuple(r)) for r in c.execute("SELECT * FROM %s.%s" % (neu, t)))
            assert da == quelle[t], (t, len(da), len(quelle[t]))
    assert inhalt(zahlen) == quelle, "die laufende Datenbank wurde angefasst"
    ok("Sicherung: ein mysqldump aus dem Archiv kommt mit tools/dbwiederher.py vollstaendig zurueck")

    # Was NICHT gehen darf: ein Dump, der sich seine Datenbank selbst sucht,
    # ein abgeschnittener, einer, der beim Laden faellt.
    with open(dump, encoding="utf-8") as f:
        ganz = f.read()

    def eigene():
        with db_conn() as c:
            return {r[0] for r in c.execute("SHOW DATABASES") if r[0].startswith(name)}
    vorher = eigene()
    for was, inhalt_, grund in (
            ("use", ganz.replace("-- Table structure", "USE `%s`;\n-- Table structure" % name, 1),
             "waehlt seine Datenbank selbst"),
            ("halb", ganz[:len(ganz) // 2], "Dump endet ohne"),
            ("kaputt", ganz.replace("ENGINE=InnoDB", "ENGIN=InnoDB", 1), "ERROR")):
        pfad = os.path.join(arbeit, was + ".sql")
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(inhalt_)
        rc, text = rufen(pfad)
        assert rc == 1 and grund in text, (was, rc, text)
    assert eigene() == vorher, "eine halbe Datenbank blieb liegen"
    assert inhalt(zahlen) == quelle, "die laufende Datenbank wurde angefasst"
    ok("Rueckweg: fremde Datenbankwahl, halber und kaputter Dump — abgelehnt, nichts bleibt liegen")


# ── jede GET-Route, gleiche Daten ────────────────────────────────────────────

def maschine_festhalten():
    """Last, Speicher, Netz und Platte stehen in jedem Lauf auf demselben Wert.

    Die Feldnamen einzeln auszunehmen war viermal zu wenig (zuletzt `daten.ram`,
    rot nur unter Last) und zugleich zu viel: `_mb$` nahm auch die
    Aufnahmegroessen aus der Datenbank aus dem Vergleich."""
    import builtins
    import collections
    import io
    proc = {
        "/proc/meminfo": "MemTotal: 16000000 kB\nMemFree: 8000000 kB\nMemAvailable: 12000000 kB\n"
                         "Buffers: 100000 kB\nCached: 3000000 kB\nSwapTotal: 2000000 kB\nSwapFree: 2000000 kB\n",
        "/proc/loadavg": "0.50 0.40 0.30 1/300 4242\n",
        "/proc/net/dev": "Inter-|   Receive  |  Transmit\n face |bytes    packets|bytes    packets\n"
                         "  eth0: 1000 1 0 0 0 0 0 0 2000 2 0 0 0 0 0 0\n"}
    echt = builtins.open

    def auf(pfad, *a, **k):
        return io.StringIO(proc[pfad]) if isinstance(pfad, str) and pfad in proc else echt(pfad, *a, **k)
    builtins.open = auf
    os.getloadavg = lambda: (0.5, 0.4, 0.3)
    platte = collections.namedtuple("usage", "total used free")(500 * 2**30, 200 * 2**30, 300 * 2**30)
    shutil.disk_usage = lambda pfad: platte


# Was erst mit einer Frage etwas sagt. Verglichen wird bytegenau und ohne
# Hilfe der Datenbank — hier zeigt sich, ob das auf beiden Seiten stimmt.
FRAGEN = ["/api/suche?k=30&q=" + q for q in (
    "strasse", "%C3%84RGER", "arger", "100%25", "100_", "snake_case", "%22hallo+zoe%22", "%F0%9F%98%80",
    "backslash+%5C", "%27quote%27", "sicher+strasse&art=ton", "hallo&art=chat", "hallo+@zoe", "@zoe", "@straße",
    "hallo&vor=9", "hallo&nur=5", "text+quote", "kommtnichtvor")] + [
    "/api/suche?q=hallo&k=2", "/api/search?q=100%25", "/api/search?q=bob_", "/api/search?q=%C3%A4rger",
    "/api/recordings/3/text?um=60", "/api/archive?from=2026-01-01&to=2030-12-31", "/api/archive?from=gestern",
    "/api/archive?kind=video&sort=size&dir=asc",
    "/api/stats/failures-by-pattern?hours=9000", "/api/recordings/disconnects?days=60"]


def routen_lauf(backend, arbeit, ziel):
    """Kindprozess: Bot starten, jede GET-Route rufen, Antworten ablegen."""
    import socket
    import test_smoke
    erlaubt = _ph.mariadb_zugang()
    echt = socket.socket.connect

    def nur_datenbank(self, adresse):
        # Ohne Netz antworten fremde Dienste immer gleich: gar nicht.
        if isinstance(adresse, tuple) and tuple(adresse[:2]) != (erlaubt["host"], erlaubt["port"]):
            raise OSError(101, "Netz gesperrt (Vergleichslauf)")
        return echt(self, adresse)
    socket.socket.connect = nur_datenbank
    maschine_festhalten()
    os.chdir(arbeit)
    m = test_smoke.bot_laden()
    from nc import dbwrap
    assert dbwrap.DB_BACKEND == backend, dbwrap.DB_BACKEND
    if backend == "sqlite":
        dbwrap.configure_db(db_path=os.path.join(arbeit, "tiktok_bot.db"))
    m.init_db()
    # Ein SQL-Fehler hinter einem stillen `except` macht in BEIDEN Laeufen
    # dieselbe leere Antwort — der Vergleich allein saehe ihn nie.
    sqlfehler = []

    def mitschreiben(echt):
        def execute(self, sql, *a, **k):
            try:
                return echt(self, sql, *a, **k)
            except Exception as e:
                sqlfehler.append("%s: %s — %s" % (type(e).__name__, e,
                                                  " ".join(str(sql).split())[:160]))
                raise
        return execute
    # Die SQLite-Huelle reicht per __getattr__ durch: hier bekommt sie eine
    # eigene Methode, die dasselbe tut und mitschreibt.
    dbwrap._SQLiteConnWrap.execute = mitschreiben(
        lambda self, sql, *a: self._conn.execute(sql, *a))
    dbwrap._MariaDBCursorWrap.execute = mitschreiben(dbwrap._MariaDBCursorWrap.execute)

    class Mithoerer(logging.Handler):
        zeilen = []

        def emit(self, r):
            self.zeilen.append(re.sub(r"\d+", "N", "%s %s" % (r.levelname, r.getMessage()))[:200])
    logging.getLogger("TikTokBot").addHandler(Mithoerer(logging.WARNING))
    app = m.dashboard_app
    c = app.test_client()
    antworten = {}
    for regel in sorted(app.url_map.iter_rules(), key=str) + [None]:
        if regel is not None and ("GET" not in regel.methods or str(regel).startswith(AUSSEN)):
            continue
        pfade = FRAGEN if regel is None else [str(regel)]
        if regel is not None and regel.arguments:
            pfade = [re.sub(r"<(\w+:)?\w+>", lambda g, zahl=zahl, name=name:
                            zahl if (g.group(1) or "").startswith("int") else name, str(regel))
                     for zahl, name in (("3", "anna.live"), ("9", "ZOE"))]
        for p in pfade:
            Mithoerer.zeilen = []
            sqlfehler.clear()
            try:
                r = c.get(p)
                koerper = r.get_json(silent=True)
                code = r.status_code
            except Exception as e:                   # eine Ausnahme ist auch eine Antwort
                code, koerper = "AUSNAHME", "%s: %s" % (type(e).__name__, e)
            antworten[p] = {"code": code, "body": koerper, "log": sorted(set(Mithoerer.zeilen)),
                            "sql": sorted(set(sqlfehler))}
    with open(ziel, "w", encoding="utf-8") as f:
        json.dump(antworten, f, ensure_ascii=False, default=str)
    os._exit(0)                       # die Dauerlaeufer aus dem Import nicht abwarten


def abweichungen(a, b, wo=""):
    """Pfade der Felder, in denen sich zwei Antworten unterscheiden."""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                yield "%s.%s" % (wo, k), a.get(k, "—"), b.get(k, "—")
            else:
                yield from abweichungen(a[k], b[k], "%s.%s" % (wo, k))
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from abweichungen(x, y, "%s[%d]" % (wo, i))
    elif a != b:
        yield wo, a, b


# v5.38: zwei leere Antworten sind immer gleich. Bis dahin lag jede Aufnahme der
# Saat im Papierkorb und das Archiv war aus: hier verglich der Lauf nichts.
NIE_LEER = {"/api/recordings/list": "", "/api/recordings/starred": "recordings", "/api/recordings/by-label/ZOE": "recordings",
            "/api/recordings/sessions": "sessions", "/api/recordings/trash": "trash", "/api/archive": "entries",
            "/api/archive?from=2026-01-01&to=2030-12-31": "entries",
            "/api/donations/manual": "items", "/api/bookmarks": "bookmarks", "/api/azrael/reactions": "reactions",
            "/api/stats/failures-by-pattern?hours=9000": "patterns", "/api/suche?k=30&q=strasse": "treffer",
            "/api/suche?k=30&q=hallo&art=chat": "treffer", "/api/suche?q=hallo&k=2": "treffer"}
OHNE_VERSATZ = re.compile(r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d(:\d\d(\.\d+)?)?")


def texte(o, wo=""):
    """(Pfad, Text) jeder Zeichenkette einer Antwort."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from texte(v, "%s.%s" % (wo, k))
    elif isinstance(o, list):
        for v in o:
            yield from texte(v, wo + "[]")
    elif isinstance(o, str):
        yield wo, o


def gleiche_zeit(x, y):
    """Zwei Uhrzeiten, hoechstens zwei Minuten auseinander? Dann rechnet die
    Route vom Augenblick aus („vor 59 Minuten"), und die Laeufe erreichen sie
    nacheinander. Was in der Datenbank steht, liegt in der Saat Stunden
    auseinander, und ob jede Zelle stimmt, prueft der Rundlauf."""
    def stempel(v):
        if isinstance(v, str):
            v = datetime.datetime.fromisoformat(v.replace("Z", "+00:00"))
            v = (v if v.tzinfo else v.replace(tzinfo=datetime.timezone.utc)).timestamp()
        return float(v)
    try:
        a, b = stempel(x), stempel(y)
    except (TypeError, ValueError):
        return False
    return min(a, b) > 1e9 and abs(a - b) < 120


def pruefe_routen(saat_db, maria_db, arbeit):
    laeufe = {}
    for kennung, backend in (("sqlite1", "sqlite"), ("sqlite2", "sqlite"), ("maria", "mariadb")):
        ordner = os.path.join(arbeit, kennung, "lauf")
        os.makedirs(ordner)
        env = dict(os.environ, DB_BACKEND=backend, TZ="Europe/Berlin", ARCHIVE_ENABLED="1",
                   ARCHIVE_DIR=os.path.join(arbeit, "archiv"))
        if backend == "sqlite":
            shutil.copy(saat_db, os.path.join(ordner, "tiktok_bot.db"))
        else:
            z = _ph.UMLENKUNG["zugang"]
            env.update(MARIADB_HOST=z["host"], MARIADB_PORT=str(z["port"]), MARIADB_USER=z["user"],
                       MARIADB_PASSWORD=z["password"], MARIADB_DB=maria_db)
        ziel = os.path.join(arbeit, kennung + ".json")
        with open(os.path.join(arbeit, kennung + ".log"), "w", encoding="utf-8") as log:
            laeufe[kennung] = (ziel, log.name, subprocess.Popen(
                [sys.executable, os.path.join(ROOT, "test_mariadb.py"), "--routen",
                 backend, ordner, ziel], env=env, stdout=log, stderr=subprocess.STDOUT))
    a = {}
    for kennung, (ziel, log, p) in laeufe.items():
        rc = p.wait(timeout=600)
        if rc or not os.path.exists(ziel):
            with open(log, encoding="utf-8", errors="replace") as f:
                raise AssertionError("%s endete mit %s:\n%s" % (kennung, rc, f.read()[-2000:]))
        with open(ziel, encoding="utf-8") as f:
            a[kennung] = json.load(f)
    assert len(a["maria"]) > 200, len(a["maria"])
    leer = [p for p, feld in NIE_LEER.items() if not (a["sqlite1"][p]["body"][feld] if feld else a["sqlite1"][p]["body"])]
    assert not leer, "ohne Inhalt verglichen — die Saat trifft diese Routen nicht mehr: %s" % leer
    # v5.38: ein Stempel ohne Versatz ist fuer den Browser Ortszeit; er steht
    # aber in UTC da. Bei 24 Feldern war das so, und das Deck ging eine Stunde nach.
    ohne = sorted({"%s%s = %s" % (pfad, wo, wert) for lauf in ("sqlite1", "maria")
                   for pfad, r in a[lauf].items() for wo, wert in texte(r["body"]) if OHNE_VERSATZ.fullmatch(wert)})
    assert not ohne, "%d Zeitstempel ohne Versatz (nc.ortszeit.iso nehmen):\n  %s" % (len(ohne), "\n  ".join(ohne[:20]))
    befunde = ["%s: SQL-Fehler unter %s: %s" % (pfad, k, z)
               for k in ("sqlite1", "maria") for pfad, r in a[k].items() for z in r.pop("sql")
               if "(1061," not in z]       # „Index gibt es schon": das Ledger legt wiederholbar an
    for pfad, s1 in a["sqlite1"].items():
        s2 = a["sqlite2"][pfad]
        if s1["code"] != s2["code"]:       # sonst gaelte die ganze Antwort als Rauschen
            befunde.append("%s: zweimal SQLite, zweierlei Status: %s und %s — %s" % (
                pfad, s1["code"], s2["code"], str(s2["body"])[:200]))
        rauschen = {w for w, _x, _y in abweichungen(s1, s2)}
        for wo, x, y in abweichungen(s1, a["maria"][pfad]):
            wo_kurz = pfad + wo.replace(".body", "", 1)
            if wo in rauschen or EIGEN.search(wo_kurz) or gleiche_zeit(x, y):
                continue
            befunde.append("%s: SQLite %s | MariaDB %s" % (wo_kurz, str(x)[:90], str(y)[:90]))
    # Je Route hoechstens drei Felder nennen: eine andere Reihenfolge allein
    # macht sonst hundert Zeilen und verdeckt die naechste Route.
    kurz = {}
    for b in befunde:
        kurz.setdefault(re.split(r"[.\[]", b, maxsplit=1)[0], []).append(b)
    assert not befunde, "%d Abweichungen in %d Routen:\n  %s" % (
        len(befunde), len(kurz), "\n  ".join(z for k in kurz for z in kurz[k][:3]))
    ok("Routen: %d GET-Antworten ueber dieselben Zeilen, SQLite und MariaDB gleich" % len(a["maria"]))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--routen":
        return routen_lauf(*sys.argv[2:5])
    if not _ph.mariadb_umlenken():
        print("test_mariadb: kein Server. NC_TEST_MARIADB=host:port:nutzer:passwort setzen, z. B.\n"
              "  docker run -d -p 3306:3306 -e MARIADB_ROOT_PASSWORD=nc mariadb:10.11\n"
              "  NC_TEST_MARIADB=127.0.0.1:3306:root:nc python test_mariadb.py", file=sys.stderr)
        return 2
    from nc import dbwrap as W
    arbeit = _ph.verzeichnis()
    os.chdir(arbeit)
    sys.path.insert(0, ROOT)
    saat_db = os.path.join(arbeit, "saat.db")
    _ph.UMLENKUNG["an"] = False
    zahlen = saeen(saat_db, datetime.datetime.now(datetime.timezone.utc))
    assert len(zahlen) > 35, len(zahlen)
    pruefe_rundlauf(saat_db, zahlen)
    maria_db = W.MARIADB_DB
    pruefe_import()
    pruefe_sicherung(arbeit, zahlen)
    pruefe_routen(saat_db, maria_db, arbeit)
    print("test_mariadb OK — %d Pruefungen gruen" % PASS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
