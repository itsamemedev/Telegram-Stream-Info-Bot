"""nc.logfilters — Logging-Filter/-Handler ohne Bot-Abhängigkeiten.

_WerkzeugScannerFilter: dämpft Portscanner-Noise im Flask-Access-Log.
_TikTokLiveParseFilter: ein unlesbares Webcast-Ereignis als EINE Zeile je Typ.
_DiscordErrorHandler: throttled Fehler-Spiegelung (Callback-injiziert)."""

import logging
import re
import time as _time_mod

from nc.logschleuse import schwaerzen   # v4.2-W132: Bot-Token nie nach aussen

_DC_ERR_QUEUE = None     # vom Bot via configure_logfilters gesetzt (deque)


def configure_logfilters(dc_err_queue=None):
    global _DC_ERR_QUEUE
    if dc_err_queue is not None:
        _DC_ERR_QUEUE = dc_err_queue


class _WerkzeugScannerFilter(logging.Filter):
    """Klassifiziert Port-Scanner-Hits als WARNING statt ERROR. Echte 400er
       von legitimem Traffic (z.B. malformed JSON von eigenem Frontend) bleiben
       ERROR. Heuristik: 400-Antworten auf TLS-/Binary-/Protokoll-Probe-Bytes
       sind keine echten Probleme."""
    # Patterns die typisch für Port-Scanner sind (in lowercase verglichen)
    _SCANNER_HINTS = (
        "bad request version",        # TLS ClientHello bytes
        # v4.2-W133: ein Scanner, der HTTP/2 im Klartext probiert — werkzeug
        # antwortet 505 und loggt das auf ERROR (Log vom 31.10., 167.94.x).
        "invalid http version",
        "bad http/0.9 request type",  # malformed HTTP-Versions
        "bad request syntax",         # binary payloads
        "jdwp-handshake",             # Java Debug Wire Protocol scanner
        "jrmi",                       # Java RMI scanner
        "rtsp/1.0", "sip/2.0",        # streaming protocols
        "giop", "amqp", "mssqlserver",
        "tnmp", "dmdt",
    )
    # B120: Abgebrochene Verbindungen sind KEIN Serverfehler.
    # Das Dashboard haelt SSE-/Streaming-Antworten offen. Schliesst der
    # Browser den Tab, wechselt das Handy von WLAN auf Mobilfunk oder
    # laeuft ein Fetch in seinen Timeout, bricht werkzeug mitten im
    # chunked write ab und loggt einen zweistufigen ERROR-Traceback
    # (BrokenPipeError -> SSLError UNEXPECTED_EOF_WHILE_READING).
    # Im Produktionslog waren das 11 Tracebacks a ~35 Zeilen fuer reine
    # Client-Abbrueche — Rauschen, das echte Fehler zudeckt.
    _CLIENT_ABORT_HINTS = (
        "brokenpipeerror",
        "connectionreseterror",
        "unexpected_eof_while_reading",
        "connectionabortederror",
        "[errno 32] broken pipe",
        "[errno 104] connection reset",
        "ssl: application_data_after_close_notify",
    )

    def filter(self, record):
        if record.levelno != logging.ERROR:
            return True
        msg = record.getMessage().lower()
        # Traceback-Text mitpruefen: bei "Error on request:" steht der
        # eigentliche Fehler im exc_info, nicht in der Message.
        if record.exc_info:
            try:
                import traceback as _tb
                msg += " " + "".join(
                    _tb.format_exception(*record.exc_info)).lower()
            except Exception:
                pass
        if any(hint in msg for hint in self._CLIENT_ABORT_HINTS):
            record.levelno = logging.DEBUG
            record.levelname = "DEBUG"
            record.exc_info = None          # Traceback komplett unterdruecken
            return True
        if any(hint in msg for hint in self._SCANNER_HINTS):
            # Demote to DEBUG — bleibt im Log wenn man's wirklich braucht,
            # aber spammt nicht mehr das ERROR-Level.
            record.levelno = logging.DEBUG
            record.levelname = "DEBUG"
        return True


class _DiscordErrorHandler(logging.Handler):
    def emit(self, record):
        try:
            if record.levelno < logging.ERROR:
                return
            if record.name.startswith(("discord", "websockets")):
                return          # keine Rekursion über Fehler des Discord-Stacks selbst
            # v4.2-W132: geschwaerzt wie in der Schleuse — dieser Spiegel
            # haengt neben ihr und geht nach Discord, also nach aussen.
            _msg = schwaerzen(self.format(record))[:900]
            _DC_ERR_QUEUE.append({"ts": _time_mod.time(), "msg": _msg})
            _bp = globals().get("_browser_push")
            if _bp:
                _bp("log.error", "error", schwaerzen(record.getMessage())[:120], "")   # F98
        except Exception:
            pass


class _TikTokLiveParseFilter(logging.Filter):
    """v5.13.1: ein Webcast-Ereignis, das TikTokLive nicht dekodieren kann —
    einmal je Typ als WARNING mit Grund und Abhilfe, danach auf DEBUG.

    Im Error-Log vom 02./03.12. standen dreizehn Bloecke dieser Art, je rund
    15 Zeilen Traceback durch die Bibliothek plus der rohe Payload:

        AttributeError: property 'type' of 'CompetitionEvent' object has no setter
        Broken Payload: b'\\n8\\n\\x19WebcastCompetitionMessage…

    Der Fehler liegt in TikTokLive/betterproto (unter Python 3.14), nicht im
    Bot; betroffen ist nur dieses eine Ereignis, Chat und Geschenke laufen
    weiter. Als ERROR verdeckt er die Zeilen, die wirklich etwas bedeuten —
    dieselbe Klasse wie die Scanner-Zeilen oben. Herabgestuft, nicht
    verschluckt: die erste Meldung je Typ bleibt sichtbar."""

    _TYP = re.compile(r"Webcast\w+Message")
    _GRUND = re.compile(r"^(\w+(?:Error|Exception): .+)$", re.M)

    def __init__(self):
        super().__init__()
        self.gesehen = {}          # Typ -> Zahl der Faelle

    def filter(self, record):
        if record.levelno < logging.ERROR:
            return True
        msg = record.getMessage()
        if "Broken Payload" not in msg:
            return True
        m = self._TYP.search(msg)
        typ = m.group(0) if m else "unbekanntes Ereignis"
        g = self._GRUND.search(msg)
        grund = g.group(1)[:160] if g else "Dekodierfehler"
        n = self.gesehen.get(typ, 0) + 1
        self.gesehen[typ] = n
        record.exc_info = None
        if n == 1:
            record.levelno, record.levelname = logging.WARNING, "WARNING"
            record.msg = ("TikTokLive kann %s nicht lesen (%s) — das Ereignis wird "
                          "uebersprungen, Chat und Geschenke laufen weiter. Ein Fehler "
                          "der Bibliothek, nicht des Bots; Abhilfe: pip install -U "
                          "TikTokLive betterproto. Weitere Faelle stehen auf DEBUG.")
            record.args = (typ, grund)
        else:
            record.levelno, record.levelname = logging.DEBUG, "DEBUG"
            record.msg = "TikTokLive: %s erneut nicht lesbar (%d. Fall)"
            record.args = (typ, n)
        return True
