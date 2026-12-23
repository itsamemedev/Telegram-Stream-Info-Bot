"""nc.mariadbrestore — v5.29-W17: eine MariaDB-Sicherung zurueckholen.

Seit der Betrieb auf MariaDB laeuft, traegt das taegliche Systemarchiv einen
mysqldump. Zurueckspielen konnte ihn nichts: `tools/dbwiederher.py` baute aus
einem SQLite-Dump eine Datei und lehnte diesen hier als „sieht nicht nach
einem Systemarchiv-Dump aus“ ab, der Deck-Import nimmt nur seinen eigenen
Export, und in keiner Anleitung stand ein Befehl. Eine Sicherung, die niemand
einspielen kann, ist keine.

Der Weg ist derselbe wie bei SQLite (W95): eine NEUE Datenbank daneben bauen,
pruefen, Zahlen zeigen — die laufende bleibt unberuehrt. Umgestellt wird mit
einer Zeile in der .env (MARIADB_DB), und zurueck geht es mit derselben Zeile.

Gesprochen wird mit dem Server ueber den mitgelieferten Client, nicht ueber
PyMySQL: ein Dump ist fuer ihn geschrieben (bedingte Kommentare, die
Sandbox-Zeile neuerer Fassungen). Kein Import aus bot.py.
"""
import os
import re
import shutil
import subprocess

from nc import sicherungspruefung as _pruefung
from nc.schema import KOLLATION

_NAME = re.compile(r"[A-Za-z0-9_]{1,64}")
_NUTZER = re.compile(r"[A-Za-z0-9_.\-]{1,80}")


class Abgebrochen(Exception):
    """Ein Grund, nicht weiterzumachen — mit Abhilfe im Text."""


def ist_mariadb_dump(kopf) -> bool:
    """Beginnt so ein mysqldump/mariadb-dump? Die ersten 2000 Zeichen genuegen."""
    return "-- MariaDB dump" in kopf or "-- MySQL dump" in kopf


def tabellen_im_dump(pfad):
    """Namen der Tabellen, die der Dump anlegt. Wirft Abgebrochen.

    Ein Dump mit `USE` oder `CREATE DATABASE` (mysqldump --databases) sucht
    sich seine Datenbank selbst — er liefe in die LAUFENDE, egal welche der
    Client gewaehlt hat. Datenzeilen koennen das nicht vortaeuschen: der Dump
    schreibt einen Zeilenumbruch im Wert als \\n."""
    namen = []
    with open(pfad, encoding="utf-8", errors="replace") as f:
        for zeile in f:
            if zeile.startswith("CREATE TABLE `"):
                namen.append(zeile.split("`")[1])
            elif re.match(r"(/\*!\d+ )?(USE `|CREATE DATABASE|DROP DATABASE)", zeile):
                raise Abgebrochen(
                    "Der Dump waehlt seine Datenbank selbst (%s) — er wuerde die laufende "
                    "ueberschreiben. Hier geht nur ein Dump EINER Datenbank ohne "
                    "--databases." % zeile.strip()[:60])
    return namen


class Klient:
    """Der mariadb-Client mit den Zugangsdaten — das Passwort nie in argv."""

    def __init__(self, env, als_root=False, lauf=subprocess.run):
        programm = shutil.which("mariadb") or shutil.which("mysql")
        if not programm:
            raise Abgebrochen("Weder mariadb noch mysql gefunden — Debian/Ubuntu: "
                              "sudo apt install mariadb-client")
        self.argv = [programm, "--default-character-set=utf8mb4",
                     *_pruefung.client_schalter(env.get("MARIADB_HOST"))]
        self.umgebung = {k: v for k, v in os.environ.items() if k != "MYSQL_PWD"}
        self.lauf = lauf
        # root am lokalen Socket braucht kein Passwort und darf Datenbanken
        # anlegen; das Konto aus der .env darf nur in seine eigene.
        self.root = als_root and env.get("MARIADB_HOST", "") in _pruefung.LOKAL and self._socket()
        if not self.root:
            self.argv += ["-h", env.get("MARIADB_HOST") or "127.0.0.1",
                          "-P", str(env.get("MARIADB_PORT") or 3306),
                          "-u", env.get("MARIADB_USER") or "nightcrawler"]
            self.umgebung["MYSQL_PWD"] = env.get("MARIADB_PASSWORD") or ""

    def _socket(self) -> bool:
        """Kommt root ohne Passwort hinein? Ein anderer Socket-Pfad oder ein
        root mit Passwort heisst: weiter mit dem Konto aus der .env."""
        return self.lauf(self.argv + ["-e", "SELECT 1"], env=self.umgebung,
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL).returncode == 0

    def _rufen(self, argv, **k):
        r = self.lauf(self.argv + argv, env=self.umgebung, stdout=subprocess.PIPE,
                      stderr=subprocess.PIPE, **k)
        if r.returncode:
            text = (r.stderr or b"").decode("utf-8", "replace").strip()
            text = text[max(0, text.rfind("ERROR ")):][:300]   # davor steht die Anweisung
            if "1044" in text or "1045" in text:
                text += " — dieses Konto darf das nicht; mit sudo starten."
            raise Abgebrochen(text + _pruefung.tls_rat(text) or "Exitcode %d ohne Meldung" % r.returncode)
        return (r.stdout or b"").decode("utf-8", "replace")

    def sql(self, text, db=None):
        """-> Zeilen als Listen von Feldern"""
        aus = self._rufen((["-D", db] if db else []) + ["-N", "-B"],
                          input=text.encode("utf-8"))
        return [z.split("\t") for z in aus.splitlines()]

    def laden(self, pfad, db):
        with open(pfad, "rb") as f:
            self._rufen(["-D", db], stdin=f)


def _rechte(klient, db, nutzer):
    """Dem Konto des Bots die neue Datenbank geben — an jedem Host, den es hat."""
    if not klient.root:
        return                       # das Konto hat sie selbst angelegt
    if not _NUTZER.fullmatch(nutzer):
        raise Abgebrochen("MARIADB_USER traegt Zeichen, die hier nicht gehen.")
    hosts = [z[0] for z in klient.sql("SELECT host FROM mysql.user WHERE user='%s'" % nutzer)]
    if not hosts:
        raise Abgebrochen("Das Konto %s gibt es im Server nicht — bash tools/update.sh "
                          "legt es an." % nutzer)
    for h in hosts:
        klient.sql("GRANT ALL PRIVILEGES ON `%s`.* TO '%s'@'%s'"
                   % (db, nutzer, h.replace("\\", "\\\\").replace("'", "''")))


def wiederherstellen(dump, *, env, stempel, als_root=False, lauf=subprocess.run):
    """Dump -> NEUE Datenbank. -> (name, [(tabelle, zeilen), …]); wirft Abgebrochen.

    Scheitert ein Schritt, ist die neue Datenbank wieder weg: eine halbe
    Wiederherstellung sieht spaeter aus wie eine ganze."""
    heil, grund = _pruefung.dump_vollstaendig(dump, "mariadb")
    if not heil:
        raise Abgebrochen(grund)
    erwartet = tabellen_im_dump(dump)
    if not erwartet:
        raise Abgebrochen("Der Dump legt keine einzige Tabelle an.")
    stamm = re.sub(r"_wh_\d{8}_\d{6}$", "", env.get("MARIADB_DB") or "nightcrawler")
    neu = "%s_wh_%s" % (stamm[:40], stempel)
    if not _NAME.fullmatch(neu):
        raise Abgebrochen("MARIADB_DB traegt Zeichen, die hier nicht gehen.")
    klient = Klient(env, als_root, lauf)
    # Ohne IF NOT EXISTS: gibt es den Namen, gehoert er jemand anderem.
    klient.sql("CREATE DATABASE `%s` CHARACTER SET utf8mb4 COLLATE %s" % (neu, KOLLATION))
    try:
        klient.laden(dump, neu)
        da = {z[0] for z in klient.sql("SHOW TABLES", neu)}
        fehlt = [t for t in erwartet if t not in da]
        if fehlt:
            raise Abgebrochen("Nach dem Einspielen fehlen Tabellen: %s" % ", ".join(fehlt[:5]))
        zahlen = klient.sql(";".join("SELECT '%s', COUNT(*) FROM `%s`" % (t, t)
                                     for t in erwartet), neu)
        _rechte(klient, neu, env.get("MARIADB_USER") or "nightcrawler")
    except BaseException:
        klient.sql("DROP DATABASE `%s`" % neu)
        raise
    return neu, [(z[0], int(z[1])) for z in zahlen]


def benutzbar(db, *, env, lauf=subprocess.run):
    """Kommt das Konto des Bots an diese Datenbank, und steht etwas darin?
    -> Zahl der Tabellen; wirft Abgebrochen. Gefragt wird mit SEINEM Konto,
    nicht als root: was root sieht, sagt nichts ueber den Start danach."""
    if not _NAME.fullmatch(db):
        raise Abgebrochen("%r ist kein Datenbankname." % db)
    n = len(Klient(env, False, lauf).sql("SHOW TABLES", db))
    if not n:
        raise Abgebrochen("Die Datenbank %s ist leer." % db)
    return n
