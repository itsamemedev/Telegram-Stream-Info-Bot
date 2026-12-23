"""nc.dbexport — Datenbank als portables SQL exportieren und importieren.

Zweck: der Umstieg SQLite -> MariaDB (und zurueck) ohne Handarbeit.

WARUM NICHT `sqlite3 .dump` / `mysqldump`?
Beide erzeugen dialekt-spezifische DDL. `.dump` schreibt
"INTEGER PRIMARY KEY AUTOINCREMENT" und "BEGIN TRANSACTION" — MariaDB frisst
das nicht. mysqldump schreibt Backticks und ENGINE=InnoDB — SQLite frisst das
nicht. Ein DDL-Uebersetzer waere eine eigene Baustelle mit vielen Sonderfaellen.

DER WEG HIER: **nur Daten exportieren, das Schema baut das Ziel selbst.**
bot._init_db() legt alle 42 Tabellen bereits in beiden Dialekten korrekt an
(_schema_pk(), txt_idx/txt_big/tbl_opts). Also: Bot einmal gegen das neue
Backend starten -> Schema steht -> dieses SQL einspielen. Das ist robust, weil
die Schema-Wahrheit an genau EINER Stelle bleibt.

DER DIALEKT-FALLSTRICK (echt, nicht theoretisch):
MySQL/MariaDB behandeln den Backslash in String-Literalen als Escape-Zeichen,
SQLite NICHT. 'C:\\pfad' ist in SQLite der Text C:\\pfad, in MariaDB wird daraus
C:pfad — Dateipfade und Regexe waeren still zerstoert. Deshalb kennt der Export
seinen ZIEL-Dialekt und escaped entsprechend; der Header haelt ihn fest und der
Import prueft ihn.
"""
import datetime
import logging

from nc import dbwrap as _dbwrap
from nc.dbwrap import db_conn
from nc.i18n import t as _t

log = logging.getLogger("TikTokBot")

HEADER_MARK = "-- NIGHTCRAWLER-DB-EXPORT"
ENDE_MARK = "-- Export vollstaendig:"
DIALECTS = ("sqlite", "mariadb")

# Tabellen, die beim Umzug nichts verloren haben (Laufzeit-/Cache-Daten).
# Werden per default uebersprungen; skip_tables=() holt sie doch mit.
DEFAULT_SKIP = ("sqlite_sequence", "sqlite_stat1")


# v5.29: die Einstellungen der Import-Sitzung setzt der IMPORT, nie die Datei.
#
# Bis dahin stand `SET sql_mode='';` in jedem MariaDB-Export, und der Import
# fuehrte es aus. Ohne strengen Modus kuerzt MariaDB einen zu langen Wert
# still auf die Spaltenbreite und macht aus einer zu grossen Zahl die
# groesste, die passt — gemessen: 300 Zeichen kamen als 255 an, „ok: true“,
# Zeilenzahl gleich. Und weil Verbindungen aus einem Pool kommen, blieb die
# Einstellung danach haengen: der laufende Bot schrieb auf dieser Verbindung
# ebenso ohne strengen Modus und ohne Fremdschluesselpruefung weiter.
#
# NO_AUTO_VALUE_ON_ZERO wie bei mysqldump: sonst wird aus der id 0 eine neue.
SQL_MODE = "STRICT_ALL_TABLES,NO_AUTO_VALUE_ON_ZERO,NO_ENGINE_SUBSTITUTION"

# Was in einem Datenimport stehen darf. Alles andere wird vor dem ersten
# Schreibzugriff abgelehnt: DDL und LOCK TABLES schliessen in MariaDB die
# laufende Transaktion ab, auch wenn sie scheitern — das Zurueckrollen unten
# haette dann nichts mehr zurueckzurollen und meldete trotzdem „unveraendert“.
ERLAUBT = ("INSERT", "REPLACE", "DELETE", "UPDATE")
SITZUNG = ("SET", "PRAGMA")

# MariaDB-Fehler, bei denen der WERT nicht in die Spalte passt.
_PASST_NICHT = {1406, 1264, 1265, 1366, 1292}


def _maria():
    return _dbwrap.DB_BACKEND == "mariadb"


def _tables(conn):
    """Tabellennamen im eingestellten Backend."""
    cur = conn.cursor()
    cur.execute("SHOW TABLES" if _maria() else
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    return sorted(r[0] for r in cur.fetchall())


def _columns(conn, table):
    cur = conn.cursor()
    cur.execute("SELECT * FROM %s LIMIT 0" % table)
    return [d[0] for d in cur.description]


def _lit(v, dialect):
    """Ein Python-Wert -> SQL-Literal fuer den ZIEL-Dialekt."""
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        # inf/nan sind in keinem der beiden Dialekte darstellbar
        if v != v or v in (float("inf"), float("-inf")):
            return "NULL"
        return repr(v)
    if isinstance(v, (bytes, bytearray)):
        # X'..' versteht SQLite wie MariaDB
        return "X'%s'" % bytes(v).hex()
    if isinstance(v, (datetime.datetime, datetime.date)):
        v = v.isoformat(sep=" ")
    s = str(v)
    s = s.replace("'", "''")
    if dialect == "mariadb":
        # DER Fallstrick: Backslash ist in MySQL ein Escape, in SQLite nicht.
        s = s.replace("\\", "\\\\")
    return "'%s'" % s


def _split_statements(sql, dialect="mariadb"):
    """SQL-Text in Statements zerlegen.

    Naiv auf ';' zu splitten zerreisst jeden Wert, der ein Semikolon enthaelt
    (Chat-Nachrichten, HTML-Entities, Regexe) — deshalb wird hier zeichenweise
    geparst und der String-Zustand mitgefuehrt.

    v5.28: der Backslash ist nur in MariaDB ein Escape (_lit). In einem
    SQLite-Dump galt er hier trotzdem als einer, und ein Wert, der auf `\\`
    endet, verschluckte sein schliessendes Hochkomma: aus zwei Anweisungen
    wurde eine, und der ganze Import scheiterte.
    """
    out, buf = [], []
    in_str = False
    esc_backslash = False
    i, n = 0, len(sql)
    while i < n:
        ch = sql[i]
        if in_str:
            buf.append(ch)
            if esc_backslash:
                esc_backslash = False
            elif ch == "\\" and dialect == "mariadb":
                esc_backslash = True
            elif ch == "'":
                if i + 1 < n and sql[i + 1] == "'":   # '' = escaptes Quote
                    buf.append("'")
                    i += 2
                    continue
                in_str = False
            i += 1
            continue
        if ch == "'":
            in_str = True
            buf.append(ch)
        elif ch == "-" and sql.startswith("--", i):
            j = sql.find("\n", i)
            i = n if j < 0 else j + 1
            continue
        elif ch == ";":
            st = "".join(buf).strip()
            if st:
                out.append(st)
            buf = []
        else:
            buf.append(ch)
        i += 1
    st = "".join(buf).strip()
    if st:
        out.append(st)
    return out


def db_export_sql(dialect="mariadb", skip_tables=DEFAULT_SKIP,
                  batch=200, truncate=True):
    """Generator: liefert den SQL-Export zeilenweise (streamt, kein RAM-Berg).

    dialect: fuer welches ZIEL-Backend die Literale escaped werden.
    truncate: DELETE FROM vor jedem Insert-Block (Wiedereinspielen ohne Dubletten).
    """
    if dialect not in DIALECTS:
        raise ValueError("dialect muss sqlite oder mariadb sein, nicht %r" % dialect)
    skip = set(skip_tables or ())
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")

    with db_conn() as conn:
        tables = [t for t in _tables(conn) if t not in skip]
        total = 0
        counts = {}
        for t in tables:
            cur = conn.cursor()
            # v5.29: ohne Fang. Eine Tabelle, die sich nicht zaehlen liess,
            # stand bis hierher als „0 Zeilen“ im Export — mit einem DELETE
            # davor und ohne ein INSERT dahinter. Wer die Datei einspielte,
            # leerte sie.
            cur.execute("SELECT COUNT(*) FROM %s" % t)
            c = cur.fetchone()[0] or 0
            counts[t] = c
            total += c

        yield HEADER_MARK + "\n"
        yield "-- Erzeugt:      %s\n" % now
        yield "-- Ziel-Dialekt: %s\n" % dialect
        yield "-- Tabellen:     %d\n" % len(tables)
        yield "-- Zeilen:       %d\n" % total
        yield "--\n"
        yield "-- NUR DATEN. Das Schema legt der Bot selbst an (_init_db kennt\n"
        yield "-- beide Dialekte). Vorgehen beim Umstieg:\n"
        yield "--   1) .env auf das neue Backend stellen (DB_BACKEND=mariadb + MARIADB_*)\n"
        yield "--   2) Bot einmal starten -> Schema wird angelegt -> wieder stoppen\n"
        yield "--   3) Diesen Export einspielen (Dashboard -> Wartung -> Import)\n"
        yield "--\n"
        if dialect == "mariadb":
            yield "SET FOREIGN_KEY_CHECKS=0;\n"
            yield "SET sql_mode='%s';\n" % SQL_MODE   # fuer `mariadb < datei`
        else:
            yield "PRAGMA foreign_keys=OFF;\n"
        yield "\n"

        for t in tables:
            cols = _columns(conn, t)
            if not cols:
                continue
            yield "-- ---- %s (%d Zeilen) ----\n" % (t, counts.get(t, 0))
            if truncate:
                yield "DELETE FROM %s;\n" % t
            if not counts.get(t):
                yield "\n"
                continue
            # v4.2-W143: Spaltennamen in Backticks. Zwei Spalten des Schemas
            # heissen wie MariaDB-Schluesselwoerter (`lines`, `trigger`); ohne
            # Anfuehrung brach der Import dort mit 1064 ab — gemessen beim
            # ersten Umzug gegen einen echten Server. SQLite liest Backticks
            # genauso (MySQL-Kompatibilitaet), die Ausgabe bleibt fuer beide gueltig.
            collist = ", ".join("`%s`" % c for c in cols)
            cur = conn.cursor()
            cur.execute("SELECT %s FROM %s" % (collist, t))
            rows, buf = 0, []
            while True:
                chunk = cur.fetchmany(batch)
                if not chunk:
                    break
                for row in chunk:
                    vals = [row[c] if isinstance(row, dict) else row[i]
                            for i, c in enumerate(cols)]
                    buf.append("(%s)" % ", ".join(_lit(v, dialect) for v in vals))
                    rows += 1
                yield "INSERT INTO %s (%s) VALUES\n%s;\n" % (
                    t, collist, ",\n".join(buf))
                buf = []
            yield "\n"

        if dialect == "mariadb":
            yield "SET FOREIGN_KEY_CHECKS=1;\n"
        else:
            yield "PRAGMA foreign_keys=ON;\n"
        yield "%s %d Tabellen, %d Zeilen\n" % (ENDE_MARK, len(tables), total)


def export_summary(skip_tables=DEFAULT_SKIP):
    """Zeilen pro Tabelle — fuers Dashboard, ohne den Export zu bauen."""
    skip = set(skip_tables or ())
    out = {}
    with db_conn() as conn:
        for t in _tables(conn):
            if t in skip:
                continue
            try:
                cur = conn.cursor()
                cur.execute("SELECT COUNT(*) FROM %s" % t)
                r = cur.fetchone()
                out[t] = (list(r.values())[0] if isinstance(r, dict) else r[0]) or 0
            except Exception:
                out[t] = -1
    return out


def parse_header(sql_text):
    """Dialekt + Kennzahlen aus dem Export-Header lesen. {} wenn kein Header."""
    head = sql_text[:2000]
    if HEADER_MARK not in head:
        return {}
    info = {}
    for line in head.splitlines():
        if not line.startswith("--"):
            continue
        if "Ziel-Dialekt:" in line:
            info["dialect"] = line.split(":", 1)[1].strip()
        elif "Zeilen:" in line:
            try:
                info["rows"] = int(line.split(":", 1)[1].strip())
            except ValueError:
                pass
        elif "Tabellen:" in line:
            try:
                info["tables"] = int(line.split(":", 1)[1].strip())
            except ValueError:
                pass
        elif "Erzeugt:" in line:
            info["created"] = line.split(":", 1)[1].strip()
    return info


def _ist_systemdump(sql_text) -> bool:
    """Sieht das nach `sqlite3 .iterdump()` aus? -> bool

    Gefragt ist Schema-DDL, denn genau die kollidiert mit dem bestehenden
    Bestand. `INSERT INTO` allein taugt NICHT — das steht auch in jedem
    regulaeren Export dieses Moduls, und dann waere jeder normale Import
    abgelehnt.
    """
    kopf = sql_text[:200000]
    return "CREATE TABLE" in kopf or "BEGIN TRANSACTION" in kopf


def _vorab_gruende(sql_text, info, stmts):
    """Warum dieser Text gar nicht erst angefasst wird — alle Gruende."""
    gruende = []
    if not stmts:
        gruende.append(_t("Keine Statements gefunden — leere oder kaputte Datei?"))
    # v5.29: ein Export, der mitten im Stream abbrach (oder ein Download, der
    # abriss), traegt je Tabelle DELETE und dann nur einen Teil der Zeilen.
    # Die Datei warnt selbst („UNVOLLSTAENDIG, nicht einspielen!“) — gelesen
    # hat das nur ein Mensch, der hineinsah.
    if info and ENDE_MARK not in sql_text[-400:]:
        gruende.append(_t(
            "Der Export ist unvollständig: die Schlusszeile „-- Export vollstaendig“ "
            "fehlt. Ein Import würde Tabellen leeren und nur zum Teil wieder füllen. "
            "Bitte neu exportieren."))
    fremd = [st for st in stmts if st.split(None, 1)[0].upper() not in ERLAUBT]
    if fremd:
        gruende.append(_t(
            "Nicht erlaubt in einem Datenimport: %s. Hier gehen nur INSERT, REPLACE, "
            "UPDATE und DELETE — alles andere lässt sich nicht zurückrollen."
        ) % fremd[0][:60].replace("\n", " "))
    return gruende


def _sitzung_beginnen(cur):
    """Streng und ohne Fremdschluesselpruefung. -> was vorher galt."""
    if not _maria():
        vorher = cur.execute("PRAGMA foreign_keys").fetchone()[0]
        cur.execute("PRAGMA foreign_keys=OFF")
        return vorher
    vorher = tuple(cur.execute(
        "SELECT @@SESSION.sql_mode, @@SESSION.foreign_key_checks").fetchone())
    cur.execute("SET SESSION sql_mode=?, foreign_key_checks=0", (SQL_MODE,))
    return vorher


def _sitzung_beenden(cur, vorher):
    """Die Verbindung geht in den Pool zurueck — so, wie sie herauskam."""
    if _maria():
        cur.execute("SET SESSION sql_mode=?, foreign_key_checks=?", vorher)
    else:
        cur.execute("PRAGMA foreign_keys=%d" % int(vorher))


def _anweisungen_ausfuehren(cur, stmts, rep):
    """Jede Anweisung; Fehler sammeln statt beim ersten aufzugeben."""
    for st in stmts:
        kurz = st[:70].replace("\n", " ")
        try:
            cur.execute(st)
            rep["applied"] += 1
        except Exception as e:
            text = "%s: %s" % (kurz, e)
            if e.args and e.args[0] in _PASST_NICHT:
                text += " — " + _t("der Wert passt nicht in die Spalte. Gekürzt wird nichts; "
                                   "in der Quelle berichtigen und neu exportieren.")
            rep["errors"].append(text)
            # v4.2-W95: nicht still. Ein Import ist ein Handgriff, kein
            # Dauerlaeufer, und gedeckelt ist es bei 25.
            log.warning("DB-Import: Statement abgelehnt (%s): %s", kurz, e)
            if len(rep["errors"]) > 25:
                rep["errors"].append(_t("… weitere Fehler unterdrückt, Abbruch."))
                log.error("DB-Import abgebrochen: mehr als 25 Statements "
                          "abgelehnt. Nichts wird uebernommen.")
                return


def db_import_sql(sql_text, expect_dialect=None, dry_run=False):
    """Spielt einen Export ein. Gibt einen Bericht zurueck.

    expect_dialect: aktuelles Backend. Passt der Header nicht dazu, wird
    abgebrochen — ein mariadb-escapter Dump in SQLite wuerde Backslashes
    verdoppeln und Pfade still zerstoeren.
    dry_run: nur zaehlen und pruefen, nichts schreiben.
    """
    info = parse_header(sql_text)
    rep = {"ok": False, "header": info, "statements": 0, "applied": 0,
           "errors": [], "dry_run": bool(dry_run)}

    # v4.2-W95: der Dump aus dem taeglichen Systemarchiv gehoert NICHT hierher,
    # und das muss vor dem ersten Schreibzugriff auffallen.
    #
    # Der Betreiber am 18.09.: "Über die Backup Funktion im dashboard lassen
    # sich keine SQL Dateien importieren da sämtliche Tabellen schon
    # existieren." Genau so ist es — `_system_backup()` schreibt
    # `sqlite3 .iterdump()`, also Schema UND Daten, dieses Modul erwartet aber
    # NUR Daten (siehe Modulkopf: das Schema baut das Ziel selbst).
    #
    # Ohne diesen Riegel lief es so: die CREATE TABLE fallen auf "already
    # exists", **die INSERT laufen durch**, und db_conn committet beim sauberen
    # Verlassen. Gemessen: "ok: False | Statements: 9 | angewandt: 7". Der
    # Import bricht also nicht ab, er mischt alte Zeilen in den laufenden
    # Bestand — auf einer gesunden Datenbank ein Datenschaden.
    if not info and _ist_systemdump(sql_text):
        rep["errors"].append(_t(
            "Das ist ein Dump aus dem Systemarchiv (Schema und Daten), kein "
            "NIGHTCRAWLER-DB-EXPORT. Er gehört in eine LEERE Datenbank, nicht in die "
            "laufende. Der Weg dafür, auf dem Server: python3 tools/dbwiederher.py "
            "<archiv.tar.gz> — das baut eine neue Datenbank daneben, prüft sie und "
            "lässt die laufende unberührt."))
        return rep

    if expect_dialect and info.get("dialect") and info["dialect"] != expect_dialect:
        rep["errors"].append(_t(
            "Der Export ist für „%s“ geschrieben, hier läuft „%s“. Backslashes in "
            "Pfaden gingen dabei still kaputt. Bitte neu exportieren, mit diesem Backend "
            "als Ziel.") % (info["dialect"], expect_dialect))
        return rep

    stmts = _split_statements(sql_text, info.get("dialect") or expect_dialect or "mariadb")
    stmts = [s for s in stmts if s.split(None, 1)[0].upper() not in SITZUNG]
    rep["statements"] = len(stmts)
    rep["errors"] += _vorab_gruende(sql_text, info, stmts)
    if rep["errors"]:
        return rep
    if dry_run:
        rep["ok"] = True
        return rep

    with db_conn() as conn:
        cur = conn.cursor()
        vorher = _sitzung_beginnen(cur)
        try:
            _anweisungen_ausfuehren(cur, stmts, rep)
            # v4.2-W95: alles oder nichts. db_conn committet beim SAUBEREN
            # Verlassen — ein abgefangener Fehler ist fuer den Kontextmanager
            # sauber, und genau so wurde frueher eine halbe Einspielung
            # festgeschrieben. Abgeschlossen wird hier und nicht erst dort:
            # PRAGMA foreign_keys wirkt nur ausserhalb einer Transaktion.
            if rep["errors"]:
                conn.rollback()
                rep["applied"] = 0
                rep["errors"].append(_t(
                    "Nichts übernommen — die Datenbank steht unverändert wie vorher."))
            else:
                conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            _sitzung_beenden(cur, vorher)
    rep["ok"] = not rep["errors"]
    log.info("DB-Import: %d/%d Statements, %d Fehler",
             rep["applied"], rep["statements"], len(rep["errors"]))
    return rep
