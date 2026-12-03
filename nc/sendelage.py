"""nc.sendelage — v5.15: das Panel „Sendung · live" der Übersicht.

Im Video des Betreibers stand unten rechts ein „· live"-Panel: große Zähler,
eine Zeitleiste, ein Säulendiagramm und zwei Messwerte (Kontext, Latenz).
Hier sind das die Zahlen, die seit v5.14 von allen drei Plattformen kommen —

    Zuschauer      Summe der frischen Werte (nc.zuschauer), je Plattform
    Chat je Min.   alle Chats zusammen (nc.highlights)
    AZRAEL         beantwortete gegen angesprochene Zeilen (nc.antwortquote)
    Sendungen      laufende Restreams
    Latenz         p99 und Spitze des Event-Loops (nc.looplag)
    KI-Plätze      belegt gegen vorhanden (brain/llm)

Die Lage des Panels entscheidet dieses Modul. Zwei Regeln aus dem Bestand:

**Keine Zahl ist nicht null.** Ohne frischen Zuschauerwert steht `None` da,
nicht 0 — eine eingefrorene oder erfundene Null sähe aus wie „niemand schaut"
(v5.14, nc.zuschauer). Ebenso die Antwortquote ohne eine einzige Ansprache.

**Ein Loop ohne Takt hat keine Latenz von 0 ms.** `nc.looplag.lage()` meldet
dann `aktiv: False`; die Latenz ist „unbekannt", kein grünes Licht (W117).

Rein: keine Datenbank, kein Netz; die Uhr kommt herein. Ob AZRAEL auf einer
Plattform stumm ist, entscheidet nc.antwortquote — derselbe Massstab wie beim
Waechter `antwort`.
"""
from __future__ import annotations

from nc import antwortquote as _nc_antwortquote

# Ab hier steht der Loop spürbar: Discord-Heartbeats werden knapp, Befehle
# kommen verzögert an. Die Schwelle der Meldung im Log liegt bei 3 s (W48) —
# hier geht es um das, was man im Deck schon vorher sehen soll.
LATENZ_WARN_MS = 250.0
LATENZ_FEHLER_MS = 1000.0

# Die Zeitleiste: eine Stunde, höchstens so viele Punkte je Plattform.
VERLAUF_S = 3600.0
MAX_PUNKTE = 60

PLATTFORMEN = ("kick", "twitch", "youtube")


def _latenz(loop):
    if not loop or not loop.get("aktiv"):
        return None, None, "unbekannt"
    p99, spitze = float(loop.get("p99_ms") or 0.0), float(loop.get("max_ms") or 0.0)
    if p99 >= LATENZ_FEHLER_MS:
        lage = "fehler"
    elif p99 >= LATENZ_WARN_MS:
        lage = "warn"
    else:
        lage = "ok"
    return round(p99, 1), round(spitze, 1), lage


def _punkte(roh_punkte, jetzt):
    """[(t, zahl)] der letzten Stunde -> höchstens MAX_PUNKTE [[sek_vor_jetzt, zahl]],
    gleichmäßig ausgedünnt; der jüngste Punkt bleibt immer."""
    p = [(float(t), int(c)) for t, c in (roh_punkte or ()) if float(jetzt) - float(t) <= VERLAUF_S]
    if len(p) > MAX_PUNKTE:
        schritt = len(p) / float(MAX_PUNKTE)
        p = [p[int(i * schritt)] for i in range(MAX_PUNKTE - 1)] + [p[-1]]
    return [[round(float(jetzt) - t, 1), c] for t, c in p]


def bauen(roh, gelesen, jetzt) -> dict:
    """roh: {"sendung": {"je", "verlauf", "antwort", "loop"}, "restream": [...],
    "community": {"chat_rate"}, "ki": {"llm": {...}}}; gelesen: {quelle: bool}."""
    roh, gelesen = roh or {}, gelesen or {}
    if gelesen.get("sendung") is not True:
        return {"lage": "unbekannt", "grund": "nicht_geladen"}
    s = roh.get("sendung") or {}
    je = {p: s["je"][p] for p in PLATTFORMEN if p in (s.get("je") or {})}
    zuschauer = sum(je.values()) if je else None
    ant = s.get("antwort") or {}
    gefragt, beantwortet = int(ant.get("gefragt") or 0), int(ant.get("beantwortet") or 0)
    quote = round(100.0 * beantwortet / gefragt, 1) if gefragt else None
    p99, spitze, latenz_lage = _latenz(s.get("loop"))
    sendend = len(roh.get("restream") or ()) if gelesen.get("restream") is True else None
    com = (roh.get("community") or {}) if gelesen.get("community") is True else {}
    llm = (((roh.get("ki") or {}).get("llm") or {}) if gelesen.get("ki") is True else {})
    stumm = [p for p, _n in _nc_antwortquote.stumme(ant)]
    if latenz_lage == "fehler":
        lage, grund = "fehler", "latenz"
    elif stumm:
        lage, grund = "warn", "azrael_stumm"
    elif latenz_lage == "warn":
        lage, grund = "warn", "latenz_zaeh"
    elif sendend:
        lage, grund = "aktiv", "sendet"
    else:
        lage, grund = "ok", "ruhig"
    return {
        "lage": lage, "grund": grund,
        "zuschauer": zuschauer,
        "je": [{"plattform": p, "zahl": je.get(p)} for p in PLATTFORMEN],
        "verlauf": [{"plattform": p, "punkte": _punkte((s.get("verlauf") or {}).get(p), jetzt)}
                    for p in PLATTFORMEN],
        "chat_rate": com.get("chat_rate"),
        "quote": quote, "gefragt": gefragt, "stumm": stumm,
        "sendend": sendend,
        "latenz_p99_ms": p99, "latenz_max_ms": spitze, "latenz_lage": latenz_lage,
        "plaetze": llm.get("plaetze"), "belegt": llm.get("belegt"),
    }
