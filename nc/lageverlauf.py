"""nc.lageverlauf — v5.15: die Lagematrix der Übersicht, eine Spalte je Minute.

Die Tafeln der Übersicht zeigen die Lage JETZT. Eine Tafel, die vor zwölf
Minuten zwei Minuten lang rot war und wieder grün ist, sah man nur, wenn man
gerade hinsah — danach stand nirgends, dass es sie gab. Der Betreiber zeigte
dazu ein Video mit einer „Risk Matrix"; hier ist das die Lage je Bereich über
die letzten 30 Minuten.

Drei Entscheidungen, die zählen:

**Die schlechteste Lage einer Minute gewinnt.** Die Übersicht fragt alle acht
Sekunden. Gälte die letzte Lage der Minute, verschwände ein Fehler von 20
Sekunden, sobald die Minute grün endet — genau die Delle, für die es diese
Matrix gibt.

**Eine Minute, in der niemand hingesehen hat, ist leer — nicht grün.** Gefüllt
wird die Matrix beim Abruf von /api/leitstand. Hatte niemand das Deck offen,
gibt es für diese Minute keine Messung; sie als „ok" zu zeichnen wäre die
Falschanzeige aus W99 (nichts geladen ist nicht dasselbe wie nichts da).

**Der Störanteil zählt nur beobachtete Minuten.** Fünf beobachtete Minuten,
davon eine rot, sind 20 % — nicht 1/30.

Rein bis auf den Ring: keine Datenbank, kein Netz. Die Uhr kommt herein.
"""
from __future__ import annotations

import collections
import threading

SCHRITT_S = 60.0
TIEFE = 30

# Rang: kleiner ist schlechter. „unbekannt" steht vor „aktiv" und „ok": eine
# Minute, in der eine Quelle ausfiel, ist nicht grün, auch wenn sie danach
# wieder las. Dieselbe Reihenfolge wie nc.leitstand.LAGEN.
_RANG = {"fehler": 0, "warn": 1, "unbekannt": 2, "aktiv": 3, "ok": 4, "aus": 5}
STOERUNG = ("fehler", "warn")

_RING = collections.OrderedDict()      # minute -> {tab: lage}
_SPERRE = threading.Lock()


def _minute(jetzt) -> int:
    return int(float(jetzt) // SCHRITT_S)


def merken(tafeln, jetzt) -> None:
    """Die Tafeln eines Abrufs in die Spalte der laufenden Minute — je Tab die
    schlechtere Lage aus Bestand und neuem Abruf."""
    m = _minute(jetzt)
    with _SPERRE:
        spalte = _RING.setdefault(m, {})
        for t in tafeln or ():
            tab, lage = t.get("tab"), t.get("lage")
            if not tab or lage not in _RANG:
                continue
            alt = spalte.get(tab)
            if alt is None or _RANG[lage] < _RANG[alt]:
                spalte[tab] = lage
        for alt_m in [k for k in _RING if k <= m - TIEFE]:
            del _RING[alt_m]


def matrix(tabs, jetzt) -> dict:
    """-> {"minuten": [Minute, …] (alt -> neu), "zeilen": [{"tab", "verlauf",
    "stoer_anteil", "beobachtet"}]}.

    `verlauf` hat TIEFE Einträge, None heisst „nicht beobachtet". Der
    Störanteil ist None, solange keine Minute beobachtet wurde — 0 % wäre eine
    Aussage, die niemand gemessen hat."""
    m = _minute(jetzt)
    minuten = list(range(m - TIEFE + 1, m + 1))
    with _SPERRE:
        spalten = [dict(_RING.get(k) or {}) for k in minuten]
    zeilen = []
    for tab in tabs:
        verlauf = [s.get(tab) for s in spalten]
        gesehen = [v for v in verlauf if v is not None]
        stoer = sum(1 for v in gesehen if v in STOERUNG)
        zeilen.append({"tab": tab, "verlauf": verlauf, "beobachtet": len(gesehen),
                       "stoer_anteil": round(stoer / len(gesehen), 3) if gesehen else None})
    return {"minuten": [k * int(SCHRITT_S) for k in minuten], "zeilen": zeilen}


def leeren() -> None:
    with _SPERRE:
        _RING.clear()
