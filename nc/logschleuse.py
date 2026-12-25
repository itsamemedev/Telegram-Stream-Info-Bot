"""nc.logschleuse — v4.2-W97: das Logging vom Event-Loop abkoppeln.

════════════════════════════════════════════════════════════════════════
DER BEFUND
════════════════════════════════════════════════════════════════════════
Am 18.09. stand der Bot zwischen 22:14 und 22:39 immer wieder still. Der
Wachhund meldete den Loop bis zu **176,5 s blockiert**, dreimal fiel die
Stufe darunter ("LOOP-STALL erkannt"), der Bridge-Tick stand 182 s, eine
Restream-Sitzung lief 225 s ohne ein Bild in den Stillstands-Riegel, der
Discord-Heartbeat war "blocked for more than 10 seconds", und am Ende kam
ein `database is locked`.

Der Voll-Stack-Dump nennt die Stelle, und sie ist nicht die, die man
vermutet. Der Loop-Thread hing nicht in einer Netzoperation, sondern hier:

    File "httpx/_client.py", line 1740, in _send_single_request
        logger.info(
    File "logging/__init__.py", line 1681, in handle
        self.callHandlers(record)
    File "logging/__init__.py", line 1026, in handle
        with self.lock:                     <<< hier stand der Event-Loop

Der Loop wartete auf die **Sperre eines Log-Handlers**. Am Wurzel-Logger
haengen drei synchrone Handler — ein `StreamHandler` auf die Konsole (unter
systemd eine Pipe nach journald, die volllaufen kann) und zwei
`RotatingFileHandler` auf `error.log` und `debug.log`. Jeder `emit()`
schreibt unter dieser Sperre auf die Platte, und 21 Threads teilen sie sich
mit dem Event-Loop.

Was die Sperre in dieser Nacht so lange hielt, stand daneben im Log: eine
787-MB-Aufnahme wurde in immer kleinere Teile zerlegt (`re-split #2 mit
target=11 MB`), Whisper transkribierte im Sekundentakt, der Resolver schrieb
zehn Zeilen pro Minute (siehe `nc.meldetakt`, derselbe Tag), und die
`disk-guard`-Schleife meldete sich 444 s nicht. Auf einer Platte, die unter
Volllast steht, dauert ein Log-Schreibvorgang Sekunden — und **jeder**
`log.info` im Loop wartet mit.

Das ist dieselbe Klasse wie die stillen `except`-Bloecke und die stillen
`return`s: nichts stuerzt ab, nichts meldet sich, es geht bloss nichts. Nur
ist die Ursache diesmal die Meldung selbst.

════════════════════════════════════════════════════════════════════════
DIE ABHILFE
════════════════════════════════════════════════════════════════════════
Eine Schleuse zwischen Logger und Platte: am Wurzel-Logger haengt nur noch
ein `QueueHandler`, der den Datensatz in eine Schlange legt und sofort
zurueckkehrt. Die drei echten Handler bedient ein einziger Hintergrund-
Thread. Damit kostet ein `log.info` im Event-Loop ein `put_nowait` statt
eines Plattenschreibvorgangs, und die Handler-Sperre wird nur noch von
diesem einen Thread genommen — es gibt keinen Wettbewerb mehr.

Zwei Dinge, die dabei nicht untergehen duerfen:

**Die Schlange ist begrenzt.** Eine unbegrenzte Schlange tauscht das
Blockieren gegen einen Speicherverbrauch, der bei haengender Platte
unbegrenzt waechst — aus einem eingefrorenen Loop wuerde ein OOM-Kill. Bei
`MAX_WARTEND` wird der neue Datensatz **verworfen und gezaehlt**, nie
gewartet: eine Schleuse, die blockieren kann, ist keine.

**Verluste werden gemeldet.** Ein stiller Verlust waere genau der Fehler,
gegen den dieses Projekt seine Sperren hat. Der Horcher-Thread schiebt
deshalb vor dem naechsten Datensatz eine eigene Zeile ein, sobald etwas
verlorenging — aus dem Horcher heraus, nicht aus dem Logger, sonst stuende
die Meldung wieder in der Schlange, die gerade voll ist.

Dieses Modul ist **bot-frei**: es kennt nur `logging` und `queue` aus der
Standardbibliothek, richtet nichts ein und oeffnet keine Datei. Es bekommt
den fertig bestueckten Wurzel-Logger hereingereicht und haengt um.
"""
from __future__ import annotations

import logging
import queue
import re as _re
import sys as _sys
import threading
from logging.handlers import QueueHandler, QueueListener

# Wieviele Datensaetze warten duerfen. 20000 Zeilen sind bei der Formatlaenge
# dieses Projekts rund 4 MB — genug, um jede gemessene Stockung zu ueberbruecken
# (die laengste war 176 s bei rund 10 Zeilen/s), und klein genug, dass eine
# dauerhaft haengende Platte den Prozess nicht auffrisst.
MAX_WARTEND = 20000

# Zaehler der verworfenen Datensaetze. Unter `_SPERRE`, weil ihn jeder
# loggende Thread erhoeht und der Horcher ihn abraeumt.
_SPERRE = threading.Lock()
_VERLOREN = [0]
# v4.2-W146: der GESAMTzaehler, der nur waechst. `_VERLOREN` oben ist „noch
# nicht gemeldet" und wird vom Horcher nach der Meldezeile genullt — und
# genau den lasen /healthz (`log_verloren`) und /metrics. Millisekunden nach
# einem Verlust stand dort wieder 0: Prometheus fragt alle 30 s und sah den
# Verlust praktisch nie, die Regel NightcrawlerLogVerluste feuerte nie, und
# der W97-Vertrag fiel je nach Thread-Takt (3 von 8 Laeufen). Ein Zaehler,
# der beim Melden verschwindet, meldet nichts.
_VERLOREN_GESAMT = [0]

# Der laufende Horcher, damit `entkoppeln` zweimal aufgerufen werden kann,
# ohne zwei Threads auf dieselben Handler zu setzen (Import-Reihenfolge,
# Test-Wiederholung). Eine Liste und keine Modul-Konstante: wer zuruecksetzt,
# muss es fuer ALLE Leser tun.
_HORCHER: list = [None]


# v4.2-W132: Telegram-Bot-Token im Log. httpx loggt jede Anfrage auf INFO mit
# voller Adresse, und die Bot-API traegt den Token IM PFAD:
#     POST https://api.telegram.org/bot<id>:<geheimnis>/getUpdates
# Im debug.log vom 30.10. stand er 773-mal im Klartext — in einer Datei, die
# der Betreiber zur Fehlersuche weitergibt. Geschwaerzt wird der geheime Teil;
# die Bot-ID davor ist oeffentlich (sie steht in jedem t.me-Link) und hilft
# beim Zuordnen. Hier und nicht an einem Logger: jede Zeile jeder Bibliothek
# laeuft durch die Schleuse, und erst `prepare` hat den Traceback zum Text
# gemacht — ein Token in einer Ausnahme-Meldung wird so mit erfasst.
_TOKEN_MUSTER = _re.compile(r"(?<!\d)(\d{6,12}):[A-Za-z0-9_-]{30,}")


def schwaerzen(text: str) -> str:
    """Telegram-Bot-Tokens in `text` unkenntlich machen."""
    if not text or ":" not in text:
        return text
    return _TOKEN_MUSTER.sub(r"\1:<geschwaerzt>", text)


# v5.37-W25: ein Eintrag im Log beginnt mit einem Zeitstempel. Bringt ein
# fremder Text (Chatzeile, Fehlerantwort einer API) einen Zeilenumbruch mit,
# schriebe er sich sonst einen eigenen Eintrag samt Stufe — und Deck, `grep`
# und der Betreiber lesen ihn als echten. ESC faerbt und loescht im Terminal.
_KOPF_MUSTER = _re.compile(r"\n(?=\d{4}-\d\d-\d\d[ T]\d\d:)")
_STEUER_MUSTER = _re.compile("[\x00-\x08\x0b-\x1f\x7f-\x9f]")


def eine_zeile(text: str) -> str:
    """Fremdtext kann keinen Logeintrag faelschen; Tracebacks bleiben ganz."""
    text = _STEUER_MUSTER.sub(lambda m: "\\x%02x" % ord(m.group(0)), text)
    return _KOPF_MUSTER.sub("\n | ", text) if "\n" in text else text


class Schleuse(QueueHandler):
    """Legt den Datensatz in die Schlange — und wartet dabei nie.

    `QueueHandler.enqueue` ruft `put_nowait`, faengt aber nichts: bei voller
    Schlange flogen `queue.Full` bis in den Aufrufer, also mitten in den
    Event-Loop. Genau dort darf aus einer Logzeile kein Fehler werden.
    """

    def prepare(self, record):
        record = super().prepare(record)
        if isinstance(record.msg, str):
            record.msg = eine_zeile(schwaerzen(record.msg))
        return record

    def enqueue(self, record):
        try:
            self.queue.put_nowait(record)
        except queue.Full:
            with _SPERRE:
                _VERLOREN[0] += 1
                _VERLOREN_GESAMT[0] += 1


class _Horcher(QueueListener):
    """Der eine Thread, der die echten Handler bedient.

    Er meldet Verluste selbst, statt sie einem Aufrufer zu ueberlassen: wer
    die Zahl kennt, ist dieser Thread, und er ist der einzige, der sie
    ausgeben kann, ohne sie wieder in die volle Schlange zu legen.
    """

    def handle(self, record):
        n = _verluste_abraeumen()
        if n:
            super().handle(_verlustsatz(n))
        super().handle(record)


def _verluste_abraeumen() -> int:
    with _SPERRE:
        n, _VERLOREN[0] = _VERLOREN[0], 0
    return n


def _verlustsatz(n: int) -> logging.LogRecord:
    """Die Zeile ueber verworfene Datensaetze — mit Abhilfe, nicht nur mit
       der Zahl. Ein blankes "n verloren" ist dieselbe Art Meldung wie ein
       blankes 'HTTP 403'."""
    satz = logging.LogRecord(
        name="TikTokBot", level=logging.ERROR, pathname=__file__, lineno=0,
        msg=("Log-Schleuse: %d Zeilen verworfen — die Schlange (%d Plaetze) "
             "war voll. Die Platte kommt beim Schreiben nicht nach. Pruefen: "
             "Plattenlast (iostat), freier Platz, und ob gerade eine grosse "
             "Aufnahme zerlegt wird. Der Bot laeuft weiter, es fehlen nur "
             "diese Zeilen."),
        args=(n, MAX_WARTEND), exc_info=None)
    satz.funcName = "Schleuse"
    return satz


def entkoppeln(wurzel: logging.Logger, max_wartend: int = None) -> QueueListener:
    """Alle Handler des Wurzel-Loggers hinter eine Schlange haengen.

    Gibt den laufenden Horcher zurueck. Ein zweiter Aufruf gibt denselben
    zurueck und haengt nichts um — sonst stuenden zwei Threads auf denselben
    Handlern und das Log waere doppelt.

    `respect_handler_level=True` ist nicht Beiwerk: ohne das schreibt der
    Horcher JEDEN Datensatz in JEDEN Handler, und `error.log` bekaeme die
    kompletten DEBUG-Zeilen. Die Trennung der beiden Dateien haengt genau
    daran.
    """
    if _HORCHER[0] is not None:
        return _HORCHER[0]
    echte = [h for h in wurzel.handlers if not isinstance(h, QueueHandler)]
    if not echte:
        raise ValueError("Wurzel-Logger hat keine Handler zum Entkoppeln")
    schlange = queue.Queue(maxsize=int(max_wartend or MAX_WARTEND))
    for h in echte:
        wurzel.removeHandler(h)
    wurzel.addHandler(Schleuse(schlange))
    horcher = _Horcher(schlange, *echte, respect_handler_level=True)
    horcher.daemon = True
    horcher.start()
    _HORCHER[0] = horcher
    return horcher


def stoppen(zeitlimit: float = 5.0) -> bool:
    """Schlange leeren und den Horcher beenden. -> lief einer?

    Gehoert an das Ende des Prozesses: ohne das gehen die letzten Zeilen
    verloren, und ausgerechnet die letzten sind beim Absturz die
    interessanten. `zeitlimit` greift nicht in `QueueListener.stop()` — es
    ist der Deckel fuer das Warten auf den Thread, damit ein haengender
    Handler den Abschied nicht verhindert.
    """
    horcher = _HORCHER[0]
    if horcher is None:
        return False
    _HORCHER[0] = None
    try:
        horcher.enqueue_sentinel()
    except Exception as e:
        # NICHT still: ist die Schlange voll, kommt das Wachtzeichen nicht
        # hinein, der Horcher endet als Daemon mit dem Prozess — und die
        # letzten Zeilen sind weg. Ausgerechnet die letzten sind beim
        # Absturz die interessanten, also gehoert das gesagt.
        #
        # Auf stderr und nicht ueber `logging`: hier wird das Log gerade
        # abgebaut, eine Logzeile landete in genau der Schlange, die das
        # Problem ist. Denselben Weg nimmt bot.py beim Aufbau der Schleuse.
        print(f"[exit] Log-Schleuse: Wachtzeichen kam nicht durch ({e}) — "
              f"die letzten Logzeilen koennen fehlen.", file=_sys.stderr,
              flush=True)
    t = getattr(horcher, "_thread", None)
    if t is not None:
        t.join(timeout=float(zeitlimit))
        horcher._thread = None
    return True


# Antwort von `wartend()`, wenn gar keine Schleuse laeuft. Bewusst KEINE 0:
# null Wartende liest sich gesund, und "es laeuft keine Schleuse" ist das
# Gegenteil davon — dann schreibt der Event-Loop wieder selbst auf die Platte,
# also genau der Zustand, den diese Welle behebt. Dieselbe Lehre wie bei
# nc.webserver.tls_lage (W93): eine eindeutige Antwort schlaegt einen Wert,
# der nach Normalbetrieb aussieht.
KEINE_SCHLEUSE = -1


def wartend() -> int:
    """Wieviele Datensaetze gerade in der Schlange stehen — fuer /healthz.

    Eine Schlange, die dauerhaft voll steht, ist die Vorstufe zum Verlust
    und gehoert sichtbar, bevor die erste Zeile faellt. `KEINE_SCHLEUSE`
    heisst: es gibt keine Schlange, das Logging laeuft synchron.
    """
    horcher = _HORCHER[0]
    if horcher is None:
        return KEINE_SCHLEUSE
    return horcher.queue.qsize()


def verloren() -> int:
    """Seit dem Start verworfene Datensaetze — waechst nur (ein Zaehler fuer
    Prometheus: increase() ueber 15 min ist der Alarm)."""
    with _SPERRE:
        return _VERLOREN_GESAMT[0]


def zuruecksetzen() -> None:
    """Nur fuer die Vertraege: Horcher vergessen und Zaehler nullen."""
    stoppen(zeitlimit=2.0)
    with _SPERRE:
        _VERLOREN[0] = 0
        _VERLOREN_GESAMT[0] = 0


# ═════════════════════════════════════════════════════════════════════════
# v4.2-W117: Handler, die NACH dem Umhaengen dazukommen
# ═════════════════════════════════════════════════════════════════════════
#
# `entkoppeln` haengt einmal um, beim Import von bot.py. Alles, was danach
# einen Handler setzt, schreibt wieder synchron — und davon gibt es mehr
# Kandidaten als man denkt: `discord.utils.setup_logging` (ruft discord.py
# selbst, sobald jemand `client.run()` statt `client.start()` benutzt),
# `logging.basicConfig(force=True)` in einer Bibliothek, ein Werkzeug, das
# sich seinen eigenen `StreamHandler` an den eigenen Logger haengt. Keiner
# davon meldet sich. Der Loop steht dann wieder an der Handler-Sperre, und
# /healthz zeigte bis hierher `log_wartend` wie im Normalbetrieb.
#
# Gezaehlt werden nur Handler, die SCHREIBEN (`StreamHandler` und damit auch
# jeder `FileHandler`). Ein Handler, der nur in den Speicher legt — der
# Discord-Fehlerspiegel aus nc.logfilters haengt eine Zeile an eine deque —
# blockiert nicht und gehoert nicht in diese Zahl.

def _schreibend(h) -> bool:
    return isinstance(h, logging.StreamHandler) and not isinstance(h, QueueHandler)


def synchrone_handler() -> list:
    """Alle schreibenden Handler, die an der Schleuse vorbei laufen.
       -> [(logger_name, handler_klasse), …], fuer /healthz.

       Nur Namen, keine Pfade: /healthz ist ohne Anmeldung erreichbar, und
       der Pfad einer Logdatei verraet das Installationsverzeichnis."""
    aus = []
    wurzel = logging.getLogger()
    for h in list(wurzel.handlers):
        if _schreibend(h):
            aus.append(("root", type(h).__name__))
    # loggerDict kann waehrend des Durchlaufs wachsen (ein Thread legt einen
    # Logger an) — deshalb die Kopie.
    for name, lg in list(logging.Logger.manager.loggerDict.items()):
        if not isinstance(lg, logging.Logger):
            continue        # PlaceHolder fuer noch nicht angelegte Eltern
        for h in list(lg.handlers):
            if _schreibend(h):
                aus.append((name, type(h).__name__))
    return aus


def nachziehen(wurzel: logging.Logger = None) -> int:
    """Schreibende Handler, die nachtraeglich am Wurzel-Logger haengen, in
       den laufenden Horcher umziehen. -> wieviele umgezogen sind.

       Nur am Wurzel-Logger: dort ist die Zuordnung eindeutig, der Horcher
       bedient genau diese Handler. Ein Handler an einem Unter-Logger
       bekommt nur DESSEN Datensaetze — ihn an den Horcher zu haengen,
       wuerde ihm alle geben. Die bleiben gemeldet (`synchrone_handler`),
       aber unangetastet.

       Das Tupel wird als Ganzes ersetzt, nicht veraendert: der Horcher
       iteriert `self.handlers` in seinem eigenen Thread, und eine einzelne
       Zuweisung ist unter dem GIL atomar.
    """
    horcher = _HORCHER[0]
    wurzel = wurzel or logging.getLogger()
    # Ohne laufenden Horcher gibt es kein Ziel — dann bleibt alles, wo es
    # ist, und `synchrone_handler()` meldet es. `wartend()` sagt in dem
    # Fall ohnehin KEINE_SCHLEUSE.
    neu = [] if horcher is None else [
        h for h in list(wurzel.handlers) if _schreibend(h)]
    if neu:
        for h in neu:
            wurzel.removeHandler(h)
        horcher.handlers = tuple(horcher.handlers) + tuple(neu)
    return len(neu)


# ═════════════════════════════════════════════════════════════════════════
# v4.2-W132: zwei bekannte Unter-Logger hinter die Schleuse holen
# ═════════════════════════════════════════════════════════════════════════
#
# `nachziehen` laesst Handler an Unter-Loggern bewusst in Ruhe (Begruendung
# dort), und `synchrone_handler` meldet sie. Das error.log vom 30.10. traegt
# diese Meldung alle 15 Minuten, immer mit denselben zwei Namen — eine
# Meldung, die sich nie aendert und an der niemand etwas tun kann, erzieht
# zum Wegsehen (W85).
#
# Beide Bibliotheken legen ihren Handler genau EINMAL an und schalten dabei
# `propagate` ab, nachgesehen im Quelltext:
#   TikTokLive 7.0  client/logger.py   get_logger(): nur `if not cls.LOGGER`
#   huggingface_hub utils/logging.py   _configure_library_root_logger()
# Beide schreiben auf stderr — unter systemd eine Pipe nach journald, also
# genau der synchrone Weg, den W97 vom Loop genommen hat. Umgehaengt wird nur
# ein KONSOLEN-Handler (Strom stderr/stdout); eine Datei, die jemand bewusst
# an diesen Logger gehaengt hat, bleibt, wo sie ist, und weiter gemeldet.
EINREIHEN = ("TikTokLive", "huggingface_hub")


def _konsole(h) -> bool:
    # Allein am Strom entschieden: ein FileHandler schreibt in seine Datei,
    # nie auf stderr/stdout — ein eigener isinstance-Riegel daneben war
    # nachweislich wirkungslos (Mutationsprobe W132).
    return (_schreibend(h)
            and getattr(h, "stream", None) in (_sys.stderr, _sys.stdout,
                                               _sys.__stderr__, _sys.__stdout__))


def einreihen(namen=EINREIHEN) -> int:
    """Konsolen-Handler der genannten Logger entfernen und `propagate`
       einschalten — ihre Zeilen laufen danach ueber den Wurzel-Logger und
       damit ueber die Schleuse. -> wieviele Handler entfernt wurden.

       Ohne laufenden Horcher wird nichts angefasst: dann haengen am
       Wurzel-Logger die synchronen Handler, und der Gewinn waere null."""
    n = 0
    vorhanden = logging.Logger.manager.loggerDict
    for name in (namen if _HORCHER[0] is not None else ()):
        lg = vorhanden.get(name)
        if not isinstance(lg, logging.Logger):
            continue        # noch nicht angelegt — die naechste Runde sieht ihn
        weg = [h for h in list(lg.handlers) if _konsole(h)]
        for h in weg:
            lg.removeHandler(h)
        if weg:
            lg.propagate = True
            n += len(weg)
    return n
