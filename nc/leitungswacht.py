"""nc.leitungswacht — die Runde zu nc.zielleitung: messen, nachschlagen, sagen.

v5.35-W23. Die Buchfuehrung (nc/zielleitung.py) kennt weder Netz noch Uhr noch
Sprache; hier steht, was sie dafuer braucht. Alles in diesem Modul darf warten
(DNS) oder liest `/proc` — der Aufrufer ruft es im Thread.
"""

import socket

from nc import tcpmessung
from nc.restream_util import url_host
from nc.zielleitung import FLATTERN_N, FLATTERN_S

TAKT_S = 2.0
RUHE_S = 10.0            # ohne laufenden Sender
DNS_S = 30.0             # so oft wird nach einem fehlenden Ziel nachgesehen
OHNE_HEILUNG_S = 1800.0  # so lange faehrt ein flatterndes Ziel ohne `fifo`


def messen(pids):
    """-> {pid: [Verbindung, …]}. OSError, wenn der Kernel nichts sagt."""
    return tcpmessung.verbindungen(pids)


def nachschlagen(offene):
    """[(name, host, port)] -> ({name: {ip, …}}, {name: warum nicht})."""
    raus, fehlt = {}, {}
    for name, host, port in offene:
        try:
            raus[name] = {e[4][0] for e in socket.getaddrinfo(
                host, port, type=socket.SOCK_STREAM)}
        except OSError as e:
            # ffmpeg sagt dazu nur „Input/output error".
            fehlt[name] = "DNS kennt %s nicht: %s" % (host, e.strerror or e)
    return raus, fehlt


def unerreichbar(url, port, zeit_s=4.0):
    """Warum nimmt dieser Ingest keine Verbindung an? "" = er nimmt sie an."""
    try:
        socket.create_connection((url_host(url), port), timeout=zeit_s).close()
        grund = ""
    except OSError as e:
        grund = str(e) or type(e).__name__
    return grund


def dauer(s):
    s = int(s)
    return "%d s" % s if s < 120 else "%d min" % round(s / 60.0)


def zeile(l):
    """Der laufende Zustand eines Ziels als Fehlertext (Deck, Selbsttest)."""
    if l["lage"] == "aus":
        return ("Leitung weg und aufgegeben%s — kommt erst mit dem naechsten "
                "Neuaufbau zurueck" % _grund(l["grund"]))
    return "Leitung weg seit %s%s — verbindet selbst neu" % (
        dauer(l["seit_s"] or 0), _grund(l["grund"]))


def _grund(g):
    return " (%s)" % g if g else ""


_STUFE = {"weg": "warning", "wieder": "info", "eng": "warning"}     # sonst error


def satz(e, leitung):
    """Ereignis -> (Log-Stufe, Text)."""
    return _STUFE.get(e.art, "error"), _text(e, leitung)


def _text(e, leitung):
    z = e.ziel or "eines der Ziele"
    g, rest = _grund(e.grund), leitung.allein()
    if e.art == "weg":
        return "Leitung zu %s ist weg%s — %s%s." % (
            z, g, "sie verbindet sich selbst neu" if leitung.verbindet(e.ziel)
            else "der Sender baut neu auf",
            ", die anderen Ziele senden weiter" if rest == "andere" else "")
    if e.art == "weg_lang":
        was = {"andere": "Die anderen Ziele senden weiter, also liegt es an diesem: "
                         "Stream-Schluessel und Status der Plattform pruefen.",
               "alle": "KEIN Ziel sendet gerade — das Netz des Servers pruefen.",
               "einzig": "Netz des Servers, Stream-Schluessel und Status der "
                         "Plattform pruefen."}[rest]
        return "Leitung zu %s ist seit %s weg%s, %d Versuch(e). %s" % (
            z, dauer(e.dauer_s), g, e.versuche, was)
    if e.art == "wieder":
        return "%s sendet wieder, die Leitung war %s weg%s." % (z, dauer(e.dauer_s), g)
    if e.art == "eng":
        return ("Die Leitung zu %s ist zu eng — %d s Rueckstand im Sendepuffer. Dort "
                "fehlen gleich Bilder. Abhilfe: RESTREAM_BITRATE_K senken oder ein "
                "Ziel weniger." % (z, round(e.dauer_s)))
    if e.art == "aus":
        return ("%s hat die Leitung nach %d Versuch(en) endgueltig verloren%s. Der "
                "Waechter baut den Sender neu auf." % (z, e.versuche, g))
    return ("%s nimmt den Strom an und wirft ihn gleich wieder raus, %d-mal in %d s%s. "
            "Meist laeuft derselbe Stream-Schluessel schon woanders, oder er wurde in "
            "der Plattform zurueckgesetzt. Der Sender baut einmal neu auf; dieses "
            "Ziel verbindet sich danach %d min lang nicht mehr von selbst, die anderen schon."
            % (z, FLATTERN_N, FLATTERN_S, g, OHNE_HEILUNG_S // 60))
