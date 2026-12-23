#!/usr/bin/env python3
"""tools/dbwiederher.py — v4.2-W95: die Datenbank aus einem Systemarchiv zurueckholen.

════════════════════════════════════════════════════════════════════════
DER ANLASS
════════════════════════════════════════════════════════════════════════
Der Betreiber am 18.09., nachdem die Datenbank ueberschrieben war:

    "Über die Backup Funktion im dashboard lassen sich keine SQL Dateien
     importieren da sämtliche Tabellen schon existieren."

Das stimmt, und es sind ZWEI Formate, die niemand gegeneinander gehalten
hat:

  nc/dbexport.py        Kopfzeile `-- NIGHTCRAWLER-DB-EXPORT`, **nur Daten**.
  (Deck: Export/Import) Gebaut fuer den Umzug SQLite <-> MariaDB; das Schema
                        legt das Ziel selbst an. Steht so im Modulkopf.

  _system_backup()      `sqlite3 .iterdump()`, also **Schema UND Daten**,
  (Archiv, taeglich 04:00) beginnend mit BEGIN TRANSACTION; CREATE TABLE ...

Die Sicherung schreibt also genau das Format, das der Importer nicht lesen
kann. Nachgestellt ergab das:

    ok: False | Statements: 9 | angewandt: 7
      CREATE TABLE recordings ...: table recordings already exists

Die CREATE fallen, **die INSERT laufen durch**. Der Import bricht nicht ab,
er spielt TEILWEISE ein und mischt alte Zeilen in den laufenden Bestand.
Auf einer gesunden Datenbank waere das ein Datenschaden.

════════════════════════════════════════════════════════════════════════
WARUM EIN EIGENES WERKZEUG UND NICHT "DEN IMPORTER REPARIEREN"
════════════════════════════════════════════════════════════════════════
Zwei Gruende, und beide sind Lage, nicht Geschmack:

  * **Das Deck laeuft nicht.** Ist die Datenbank unlesbar, bricht der Start
    mit Exitcode 3 ab (W92) — es gibt kein Dashboard, in das man etwas
    hochladen koennte. Ein Wiederherstellungsweg, der den laufenden Bot
    voraussetzt, ist genau dann weg, wenn man ihn braucht.
  * **In eine belegte Datenbank laesst sich das nicht sauber einspielen.**
    Der Bot haelt die Datei offen, die Tabellen stehen, und ein Dump mit
    Schema gehoert in eine LEERE Datei. Alles andere ist Mischen.

Deshalb: neu bauen, pruefen, und der Betreiber tauscht selbst. Dieses
Werkzeug entscheidet nie, was weg darf — W91 hat gezeigt, wohin das fuehrt.

v5.29: unter MariaDB traegt das Archiv einen mysqldump. Daraus wird eine neue
Datenbank neben der laufenden (nc/mariadbrestore.py); umgestellt wird mit
MARIADB_DB in der .env, zurueck genauso.

    sudo venv/bin/python tools/dbwiederher.py <archiv.tar.gz>        bauen, Zahlen zeigen
    sudo venv/bin/python tools/dbwiederher.py --umstellen <name>     .env auf diese Datenbank
    venv/bin/python tools/dbwiederher.py <archiv.tar.gz> --brain -o brain_neu.db
"""
from __future__ import annotations

import argparse
import os
import sys
import tarfile
import tempfile
from datetime import datetime, timezone

# Mit sudo gestartet, legte Python sonst __pycache__ als root in nc/ an, und
# der Dienstnutzer koennte ihn nie wieder erneuern (v5.24.1).
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# v4.2-W96: EINE Implementierung, nicht zwei. Bis hierher stand der Kern
# doppelt — hier und (neu) hinter den Deck-Routen. Zwei Fassungen derselben
# Rettung sind genau die Lage, in der eine davon die WAL-Falle kennt und die
# andere nicht. nc/ ist bot-frei, also laesst sich das Modul auch hier
# benutzen, ohne den Bot zu ziehen.
from nc import dbrestore as _rest        # noqa: E402
from nc import envdatei as _envdatei     # noqa: E402
from nc import mariadbrestore as _maria  # noqa: E402

OK, NICHT_BRAUCHBAR, NICHT_LESBAR = 0, 1, 2


def _zahlen(tabellen):
    for name, n in sorted(tabellen, key=lambda x: -x[1])[:15]:
        if n:
            print("   %-28s %d" % (name, n))
    leer = [n for n, c in tabellen if not c]
    if leer:
        print("   (%d Tabellen leer: %s%s)"
              % (len(leer), ", ".join(leer[:6]),
                 " …" if len(leer) > 6 else ""))


def _nach_mariadb(dump, envpfad) -> int:
    """v5.29: ein MariaDB-Dump wird eine neue Datenbank NEBEN der laufenden."""
    env = _envdatei.lesen(envpfad)
    if not env.get("MARIADB_DB"):
        print("NICHT eingespielt: in %s steht kein MARIADB_DB — mit --dir die "
              "Installation nennen." % envpfad)
        return NICHT_LESBAR
    try:
        neu, tabellen = _maria.wiederherstellen(
            dump, env=env, als_root=os.geteuid() == 0,
            stempel=datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S"))
    except _maria.Abgebrochen as e:
        print("\nNICHT eingespielt: %s" % e)
        return NICHT_BRAUCHBAR
    print("\nEINGESPIELT: Datenbank %s — %d Tabellen, %d Zeilen. Die laufende (%s) ist "
          "unberuehrt." % (neu, len(tabellen), sum(n for _n, n in tabellen), env["MARIADB_DB"]))
    _zahlen(tabellen)
    print("\nErst die Zahlen pruefen. Sehen sie plausibel aus:\n"
          "   sudo %s tools/dbwiederher.py --umstellen %s\n"
          "   sudo systemctl restart tiktok-bot" % (sys.executable, neu))
    return OK


def _umstellen(name, envpfad) -> int:
    """MARIADB_DB in der .env — hin zur wiederhergestellten oder zurueck."""
    env = _envdatei.lesen(envpfad)
    if not env.get("MARIADB_DB"):
        print("NICHT umgestellt: in %s steht kein MARIADB_DB — mit --dir die "
              "Installation nennen." % envpfad)
        return NICHT_LESBAR
    try:
        n = _maria.benutzbar(name, env=env)
    except _maria.Abgebrochen as e:
        print("NICHT umgestellt: %s" % e)
        return NICHT_BRAUCHBAR
    gesichert = _envdatei.setzen(envpfad, {"MARIADB_DB": name}, "vor-wiederherstellung")
    print("Umgestellt: MARIADB_DB=%s (%d Tabellen). Die alte .env liegt als %s daneben.\n"
          "   sudo systemctl restart tiktok-bot\n"
          "Zurueck: sudo %s tools/dbwiederher.py --umstellen %s"
          % (name, n, os.path.basename(gesichert), sys.executable, env["MARIADB_DB"]))
    return OK


def main() -> int:
    p = argparse.ArgumentParser(
        description="Baut aus einem Systemarchiv (oder einem SQL-Dump) eine "
                    "neue Datenbankdatei. Die laufende Datenbank wird nie "
                    "angefasst.")
    p.add_argument("quelle", nargs="?", help="nightcrawler_sys_*.tar.gz oder *.sql")
    p.add_argument("-o", "--ziel", default="wiederhergestellt.db",
                   help="die neue Datei (Vorgabe: wiederhergestellt.db)")
    p.add_argument("--brain", action="store_true",
                   help="das Gedaechtnis des Brains (brain.db) statt der Hauptdatenbank")
    p.add_argument("--dir", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   help="Installation mit der .env (nur fuer einen MariaDB-Dump)")
    p.add_argument("--umstellen", metavar="DATENBANK",
                   help="MariaDB, statt eines Archivs: MARIADB_DB in der .env auf diese "
                        "Datenbank setzen (die wiederhergestellte, oder zurueck auf die alte)")
    a = p.parse_args()
    if a.umstellen:
        return _umstellen(a.umstellen, os.path.join(a.dir, ".env"))
    if not a.quelle:
        p.error("ein Archiv oder --umstellen DATENBANK angeben")

    if not os.path.isfile(a.quelle):
        print("dbwiederher: %s gibt es nicht." % a.quelle)
        return NICHT_LESBAR
    with tempfile.TemporaryDirectory(prefix="dbwh-") as tmp:
        dump = a.quelle
        if a.quelle.endswith((".tar.gz", ".tgz")):
            print("Archiv:  %s" % a.quelle)
            try:
                dump, grund = _rest.dump_aus_archiv(
                    a.quelle, tmp, "brain_" if a.brain else "tiktok_bot_")
            except (tarfile.TarError, OSError, EOFError) as e:
                dump, grund = None, "Das Archiv ist nicht zu lesen: %s" % e
            if not dump:
                print("\nNICHT eingespielt: %s" % grund)
                return NICHT_BRAUCHBAR
        with open(dump, encoding="utf-8", errors="replace") as f:
            kopf = f.read(2000)
        if _maria.ist_mariadb_dump(kopf):
            return _nach_mariadb(dump, os.path.join(a.dir, ".env"))
        return _in_datei(dump, a.ziel, "brain.db" if a.brain else "tiktok_bot.db")


def _in_datei(dump, ziel, name) -> int:
    if os.path.exists(ziel):
        # Niemals ueberschreiben: das Ziel koennte die laufende Datenbank oder
        # ein frueherer Rettungsversuch sein.
        print("dbwiederher: %s gibt es schon — ich ueberschreibe nichts."
              % ziel)
        print("Waehle einen anderen Namen mit -o.")
        return NICHT_LESBAR

    ok, befund, tabellen = _rest.vorbereiten(dump, ziel)
    if not ok:
        print("\nNICHT eingespielt: %s" % befund)
        return NICHT_BRAUCHBAR

    gesamt = sum(n for _n, n in tabellen)
    print("\nEINGESPIELT: %s — %d Tabellen, %d Zeilen, integrity_check: ok"
          % (ziel, len(tabellen), gesamt))
    _zahlen(tabellen)
    print("\nErst die Zahlen pruefen. Sehen sie plausibel aus, dann tauschen:")
    print("   sudo systemctl stop tiktok-bot")
    # -wal und -shm muessen mit zur Seite: sonst spielt SQLite das alte
    # Journal auf die neue Datei und liefert den ALTEN Stand (W96).
    print("   for f in %s %s-wal %s-shm; do [ -e $f ] && mv $f $f.kaputt; done"
          % (name, name, name))
    print("   cp %s %s" % (ziel, name))
    print("   sudo systemctl start tiktok-bot")
    return OK


if __name__ == "__main__":
    raise SystemExit(main())
