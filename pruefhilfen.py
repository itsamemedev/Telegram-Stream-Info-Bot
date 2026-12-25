"""pruefhilfen.py — v4.2-W90: temporaere Verzeichnisse und Attrappen-Dateien
fuer die vier Vertragssuiten.

════════════════════════════════════════════════════════════════════════
WARUM DIESE DATEI
════════════════════════════════════════════════════════════════════════
Die Suiten legten 35 temporaere Verzeichnisse mit `tempfile.mkdtemp()` an
und raeumten drei davon weg. Der Rest blieb liegen — pro Lauf. Auf der
Maschine, auf der W89 entstand, waren nach einem Tag Arbeit **5093
Verzeichnisse mit rund 30 GB** aufgelaufen, und die Pruefkette brach
mitten im Lauf mit `ENOSPC` ab: `df` meldete 1,1 MB frei bei 38 GB
belegt. Kein Vertrag war rot, keine Sperre fiel — es ging nur nichts mehr.

In der CI faellt das nicht auf: ein Lauf, frischer Container, danach ist
die Maschine weg. Genau deshalb konnte es wachsen.

Der Kostentreiber war dabei nicht die Zahl der Verzeichnisse, sondern
**eine einzige Zeile**. `_test_v42_w11_videoteil` brauchte eine Aufnahme
von 300 MB, weil `nc/videoteil.kopier_teilen()` aus Dateigroesse und
Laufzeit die Bitrate rechnet (300 MB / 600 s = 0,5 MB/s -> 81 s je
Segment). Sie stand als:

    f.write(b"\\0" * (300 * 1024 * 1024))    # 300 MB (sparse)

Der Kommentar sagt „sparse", der Code ist das Gegenteil: `b"\\0" * 300MB`
legt erst ein 300-MB-`bytes`-Objekt im RAM an und schreibt dann 300 MB
echte Nullen auf die Platte. Gemessen 0,31 s und +300 MB RSS-Spitze, je
Lauf, fuer eine Zahl, die `os.path.getsize()` auch von einer leeren Datei
mit gesetzter Groesse bekommt.

Dieses Modul stellt beides bereit: Verzeichnisse, die sich selbst
wegraeumen, und Attrappen, die nur so gross *aussehen*. `tools/testmuell.py`
haelt die Suiten darauf fest.
"""

import atexit
import contextlib
import os
import shutil
import tempfile

# Wohin das cwd beim Aufraeumen ausweicht. `test_smoke.py` wechselt absichtlich
# in ein leeres Verzeichnis, damit der Import von `bot.py` nichts ins Repo
# schreibt — liegt das cwd beim Aufraeumen unter einem Pfad, den wir gerade
# loeschen, braucht es einen anderen Ort.
#
# v5.20: bis dahin war das das STARTverzeichnis, also das Repo — auf dem
# Server das Installationsverzeichnis. Die Waechter-Threads aus dem Import von
# `bot.py` leben beim Prozessende noch und oeffnen `tiktok_bot.db` RELATIV:
# nach dem Wechsel genau die echte Datenbank. Gefunden an einer Mutationsprobe,
# nach der `tiktok_bot.db-wal` und `-shm` im Repo lagen. Im Temp-Verzeichnis
# kostet ein spaeter Schreibzugriff nichts. Ein Rueckfall auf das Start-
# verzeichnis waere die Luecke wieder; schlaegt der Wechsel fehl, bleibt im
# schlimmsten Fall ein Verzeichnis liegen — und das meldet `aufraeumen()` laut.
_AUSWEICH = tempfile.gettempdir()

_ANGELEGT = []


def verzeichnis(praefix="nc-pruef-"):
    """Ein temporaeres Verzeichnis, das am Prozessende wieder verschwindet.

    Ersatz fuer `tempfile.mkdtemp()` in den Suiten. Der Praefix macht die
    Herkunft im Dateisystem sichtbar: wer `nc-pruef-*` in `/tmp` findet,
    weiss, dass ein Lauf abgebrochen ist, statt zu raten.
    """
    d = tempfile.mkdtemp(prefix=praefix)
    _ANGELEGT.append(d)
    return d


def attrappe(pfad, bytes_):
    """Eine Datei, die `bytes_` gross *ist*, ohne `bytes_` zu kosten.

    `truncate()` setzt die Groesse in den Metadaten; die Bloecke werden erst
    beim Schreiben belegt. `os.path.getsize()` und `st.st_size` liefern
    danach denselben Wert wie bei einer echt geschriebenen Datei — und
    genau die beiden liest der Produktionscode, der hier geprueft wird
    (`nc/videoteil` sechsmal `getsize`, `nc/storage` zweimal `st_size`,
    `nc/archiverules` einmal `getsize`). Wer stattdessen `st_blocks` oder
    `du` auswerten wuerde, saehe einen Unterschied — dann ist eine echte
    Datei noetig und diese Funktion die falsche Wahl.

    Gemessen fuer 300 MB: 0,000 s statt 0,31 s, 0 statt 614.400 Bloecke,
    und die 300-MB-Spitze im RAM entfaellt ganz.
    """
    with open(pfad, "wb") as f:
        f.truncate(bytes_)
    return pfad


def frische_uhr():
    """Die monotone Uhr auf 0 stellen — ein Rechner, der gerade hochgefahren ist.

    Der Rauchtest war im Pull Request gruen und auf `main` rot: der eine Runner
    lief laenger als 75 s, der andere nicht (v5.37.1). Wer nur auf einem lange
    laufenden Rechner prueft, sieht diese Fehler nie; der schlechteste Fall gilt
    deshalb immer. Vor dem Import des Bots rufen."""
    import time
    echt = time.monotonic
    null = echt()
    time.monotonic = lambda: echt() - null


def aufraeumen():
    """Alles wegraeumen, was `verzeichnis()` angelegt hat.

    Laeuft per `atexit` und ist damit auch nach einem gefallenen Vertrag
    noch dran — ein `finally` je Vertrag waere 35-mal dieselbe Zeile und
    genau die, die 32-mal vergessen wurde.
    """
    # Liegt das Arbeitsverzeichnis unter einem der Pfade, die jetzt fallen,
    # erst heraus: unter Linux gelingt das Loeschen zwar trotzdem (das cwd
    # wird nur ungueltig), unter Windows nicht.
    try:
        hier = os.getcwd()
    except OSError:
        hier = None                      # cwd schon weg — dann sowieso wechseln
    if hier is None or any(hier == d or hier.startswith(d + os.sep)
                           for d in _ANGELEGT):
        try:
            os.chdir(_AUSWEICH)
        except OSError:
            pass                         # nicht zu retten; rmtree versucht es dennoch
    # Zwei Durchgaenge, und der zweite ist nicht Zierde: `test_smoke.py`
    # importiert `bot.py`, und dieser Import startet Waechter-Threads, die
    # beim Prozessende noch leben. SQLite legt seine `-wal`/`-shm` neben der
    # Datenbank NEU an, sobald einer davon schreibt — entsteht das zwischen
    # dem Listing von rmtree und dem abschliessenden rmdir, faellt rmdir mit
    # ENOTEMPTY, und `ignore_errors` verschluckt es. Genau so blieb hier ein
    # Verzeichnis mit `tiktok_bot.db-shm` und `-wal` zurueck, waehrend die
    # Datenbank selbst schon weg war.
    uebrig = []
    while _ANGELEGT:
        d = _ANGELEGT.pop()
        shutil.rmtree(d, ignore_errors=True)
        if os.path.exists(d):
            shutil.rmtree(d, ignore_errors=True)
        if os.path.exists(d):
            uebrig.append(d)
    if uebrig:
        # Nicht still: ein Aufraeumer, der lautlos nichts tut, ist genau der
        # Grund, aus dem hier 30 GB aufgelaufen sind.
        import sys
        print("pruefhilfen: %d Verzeichnis(se) liessen sich nicht raeumen, "
              "vermutlich schreibt noch ein Thread hinein: %s"
              % (len(uebrig), ", ".join(uebrig)), file=sys.stderr)


atexit.register(aufraeumen)


# ═══════════════════════════════════════════════════════════════════════════
# v5.29-W17: dieselben Vertraege gegen einen ECHTEN MariaDB-Server
# ═══════════════════════════════════════════════════════════════════════════
#
# Der Betrieb laeuft auf MariaDB, die Suiten sahen nur SQLite. v5.28 hat die
# Folgen gezaehlt: der Export brach nach 608 Bytes ab, `brain.db` fehlte in
# jeder Sicherung, „die letzten N Tage" meinte je Backend etwas anderes —
# und jede Suite war gruen.
#
# Statt die 59 Stellen umzuschreiben, die in den Vertraegen eine Datenbank
# einstellen, wird die eine Funktion umgelenkt, durch die alle gehen: mit
# NC_TEST_MARIADB=host:port:nutzer:passwort bekommt jeder SQLite-Pfad seine
# eigene, leere MariaDB-Datenbank. Der Pfad bleibt der Schluessel, damit
# `configure_db(db_path=alt[0], backend=alt[1])` am Ende eines Vertrags
# wieder dieselbe trifft.
UMLENKUNG = {"zugang": None, "an": False, "namen": {}, "echt": None}


def mariadb_zugang():
    """-> dict(host, port, user, password) oder None (Schalter nicht gesetzt)."""
    roh = os.getenv("NC_TEST_MARIADB", "").strip()
    if not roh:
        return None
    teile = roh.split(":", 3)
    if len(teile) != 4:
        raise SystemExit("NC_TEST_MARIADB: host:port:nutzer:passwort erwartet")
    return {"host": teile[0], "port": int(teile[1]), "user": teile[2], "password": teile[3]}


def mariadb_verwalten(sql):
    """Eine Anweisung ohne gewaehlte Datenbank (CREATE/DROP DATABASE)."""
    import pymysql
    c = pymysql.connect(charset="utf8mb4", autocommit=True, connect_timeout=10,
                        **UMLENKUNG["zugang"])
    try:
        c.cursor().execute(sql)
    finally:
        c.close()


def mariadb_datenbank(pfad):
    """Name der Datenbank zu einem SQLite-Pfad; beim ersten Mal frisch angelegt.

    Ein Pfad in einem Ordner, den es nicht gibt, heisst in den Vertraegen „die
    Datenbank ist kaputt" — dafuer wird die Datenbank NICHT angelegt, und der
    Zugriff faellt mit 1049, wie er bei SQLite am Ordner faellt."""
    pfad = os.path.abspath(pfad)
    if pfad not in UMLENKUNG["namen"]:
        name = "nct_%d_%d" % (os.getpid(), len(UMLENKUNG["namen"]))
        if os.path.isdir(os.path.dirname(pfad)):
            from nc.schema import KOLLATION
            mariadb_verwalten("CREATE DATABASE `%s` CHARACTER SET utf8mb4 "
                              "COLLATE %s" % (name, KOLLATION))
        UMLENKUNG["namen"][pfad] = name
    return UMLENKUNG["namen"][pfad]


def _pool_wechseln():
    """Der Pool haelt Verbindungen zur vorigen Datenbank."""
    from nc import dbwrap
    dbwrap._mariadb_pool_leeren()
    dbwrap.set_pool(None)


def _umgelenkt(*, db_path=None, backend=None, mariadb=None):
    if not UMLENKUNG["an"] or mariadb is not None or not db_path:
        return UMLENKUNG["echt"](db_path=db_path, backend=backend, mariadb=mariadb)
    _pool_wechseln()
    return UMLENKUNG["echt"](db_path=db_path, backend="mariadb", mariadb=dict(
        UMLENKUNG["zugang"], db=mariadb_datenbank(db_path)))


def mariadb_umlenken():
    """Einschalten, wenn NC_TEST_MARIADB gesetzt ist. -> bool

    Muss laufen, BEVOR eine Suite `configure_db` beim Namen importiert."""
    zugang = mariadb_zugang()
    if zugang is None or UMLENKUNG["echt"] is not None:
        return UMLENKUNG["an"]
    from nc import dbwrap
    UMLENKUNG.update(zugang=zugang, an=True, echt=dbwrap.configure_db)
    dbwrap.configure_db = _umgelenkt
    atexit.register(mariadb_raeumen)
    return True


@contextlib.contextmanager
def nur_sqlite():
    """Fuer Vertraege, deren Gegenstand SQLite selbst ist (Datei, WAL, Dump)."""
    vorher, UMLENKUNG["an"] = UMLENKUNG["an"], False
    try:
        yield
    finally:
        UMLENKUNG["an"] = vorher


def mariadb_raeumen():
    _pool_wechseln()
    for name in UMLENKUNG["namen"].values():
        mariadb_verwalten("DROP DATABASE IF EXISTS `%s`" % name)
    UMLENKUNG["namen"].clear()


# ── v5.36-W24: der Chatweg mit aufgezeichneten Haken ─────────────────────

class Chatprobe:
    """Der echte nc.chatweg.Chatweg; nur Plattform, KI und Uhr sind nachgebaut.

    `spur` haelt fest, was in welcher Reihenfolge geschah. `sagt` bestimmt, was
    ein Aufruf der Plattform antwortet: {"auszeit": (False, "HTTP 403")}."""

    def __init__(self, sagt=None, azrael="", geht=("senden", "auszeit", "loeschen"), **cfg):
        import types
        from nc import chatweg, modheuristics
        self.cw, self.spur, self.sagt, self.geht = chatweg, [], dict(sagt or {}), geht
        self.jetzt, self.epoche = 1000.0, 1_800_000_000.0
        self.azrael, self._offen, self._nr = azrael, [], 0
        self.mod = types.SimpleNamespace(stats={}, cfg={
            "auto_moderate": True, "auto_reply": False, "sensitivity": 0.85, "spam_filter": True,
            "banned_words": [], "auto_timeout_max_min": 10, "escalate": True, "loeschen": True, **cfg})

        def merken(was):
            return lambda *a: self.spur.append((was,) + a)

        async def zeigen(*a):
            self.spur.append(("anzeige",) + a)

        async def befehl(n):
            self.spur.append(("befehl", n.text))

        async def einstufen(n, k, fragen):
            self.spur.append(("einstufen", n.text, fragen))

        self.weg = chatweg.Chatweg(chatweg.Haken(
            moderator=lambda: self.mod,
            ausgenommen=lambda rollen, c: modheuristics.is_exempt(rollen),
            eigenes=lambda: ({"kick.com", "twitch.tv", "youtube.com", "meinkanal"}, {"discord.gg/meiner"}),
            warnen_zuerst=lambda c: True, anzeigen=zeigen, protokoll=merken("protokoll"),
            melden=merken("melden"), hype=merken("hype"),
            ist_befehl=lambda t: t.startswith("!"), befehl=befehl,
            azrael=lambda n, k: self.azrael, einstufen=einstufen,
            starten=lambda coro, name: self._offen.append(coro),
            uhr=lambda: self.jetzt, zeit=lambda: self.epoche))

    def _tun(self, was):
        async def tun(*a):
            self.spur.append((was,) + tuple(getattr(x, "text", x) for x in a))
            return self.sagt.get(was, (True, ""))
        return tun if was in self.geht else None

    def kanal(self, **mehr):
        return self.cw.Kanal(senden=self._tun("senden"), auszeit=self._tun("auszeit"),
                             loeschen=self._tun("loeschen"), **mehr)

    def sagen(self, text, plattform="kick", name="max", kanal=None, vor=0.0, **mehr):
        """Eine Zeile durch die ganze Kette. -> was annehmen() daraus machte."""
        import asyncio
        self._nr += 1
        mehr.setdefault("kennung", "m%d" % self._nr)
        mehr.setdefault("uid", "id-" + name)
        n = self.cw.Nachricht(plattform, name, text, geschrieben=self.epoche - vor, **mehr)

        async def lauf():
            aus = await self.weg.annehmen(n, kanal or self.kanal())
            sofort = len(self.spur)
            while self._offen:
                await self._offen.pop(0)
            return aus, sofort
        aus, self.sofort = asyncio.run(lauf())
        return aus

    def warten(self, s):
        self.jetzt += s
        self.epoche += s

    def was(self, *arten):
        return [e for e in self.spur if e[0] in arten]
