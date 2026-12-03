"""nc.zuschauer — v5.14: Zuschauer-Stichproben fuer Kick, Twitch UND YouTube.

DER ANLASS (03.12.)
  „Twitch und YouTube haben noch nicht die selben Funktionen wie Kick." Die
  Zuschauerkurve (Deck, /metrics, Tagesbericht) las bis v5.13 nur Kick
  (`_viewer_sample_loop`). Wer gleichzeitig auf drei Plattformen sendet, sah
  im Deck die Kick-Zahl und hielt sie fuer das Publikum.

DIE ZAEHLUNG
  Je Plattform ein Ring (Zeit, Zahl). Die Summe — die Zahl, die das Deck
  zeigt — entsteht aus dem jeweils JUENGSTEN Wert jeder Plattform, solange er
  nicht aelter als `HALTEN_S` ist. YouTube wird seltener gefragt (Kontingent),
  sein Wert gilt bis zur naechsten Frage weiter; eine Plattform, die seit
  HALTEN_S nichts geliefert hat, zaehlt nicht mehr mit — eine eingefrorene
  Zahl waere schlimmer als eine fehlende (dieselbe Lehre wie stats.json, W99).

Bot-frei, ohne Uhr: die Zeit kommt vom Aufrufer.
"""

import collections
import logging
import os
import threading

log = logging.getLogger("TikTokBot")

PLATTFORMEN = ("kick", "twitch", "youtube")
HALTEN_S = 900.0
_JE = {p: collections.deque(maxlen=720) for p in PLATTFORMEN}
_SPERRE = threading.Lock()


# (Plattform, env-Name, Vorgabe in s) — Literal-Tupel fuer gen_env_example (W99).
TAKTE = (("kick", "ZUSCHAUER_TAKT_KICK_S", 60.0),
         ("twitch", "ZUSCHAUER_TAKT_TWITCH_S", 60.0),
         ("youtube", "ZUSCHAUER_TAKT_YOUTUBE_S", 300.0))

_GEMELDET = set()


def _unlesbar_melden(name, roh, vorgabe):
    """Ein Tippfehler in der .env („30min") faellt auf die Vorgabe zurueck —
    das sagt der Bot, einmal je Wert. Still haette der Betreiber einen Takt
    gesetzt, der nie galt (dieselbe Klasse wie W99)."""
    if (name, roh) not in _GEMELDET:
        _GEMELDET.add((name, roh))
        log.warning("%s=%r ist keine Zahl in Sekunden — es gilt die Vorgabe %.0f s.",
                    name, roh, vorgabe)


def takt_s(plattform) -> float:
    """Wie oft eine Plattform gefragt wird. YouTube: Vorgabe 300 s — die Data
    API kostet je Abfrage drei Einheiten vom Tageskontingent (10 000), jede
    Minute waeren das 4 320 am Tag, ohne dass die Kurve dadurch besser wird."""
    for p, name, vorgabe in TAKTE:
        if p != plattform:
            continue
        roh = (os.getenv(name, "") or "").strip()
        try:
            return max(60.0, float(roh)) if roh else vorgabe
        except ValueError:
            _unlesbar_melden(name, roh, vorgabe)
            return vorgabe
    return 60.0


def merken(plattform, zahl, jetzt) -> None:
    if plattform not in _JE or zahl is None:
        return
    with _SPERRE:
        _JE[plattform].append((float(jetzt), max(0, int(zahl))))


def jetzt_je(jetzt, halten_s=HALTEN_S) -> dict:
    """-> {plattform: juengste Zahl} — nur Plattformen mit frischem Wert."""
    aus = {}
    with _SPERRE:
        for p, ring in _JE.items():
            if ring and float(jetzt) - ring[-1][0] <= halten_s:
                aus[p] = ring[-1][1]
    return aus


def summe(jetzt, halten_s=HALTEN_S):
    """-> Summe der frischen Werte, oder None, wenn keine Plattform frisch ist."""
    je = jetzt_je(jetzt, halten_s)
    return sum(je.values()) if je else None


def verlauf(plattform, seit=None) -> list:
    with _SPERRE:
        return [(t, c) for (t, c) in _JE.get(plattform, ()) if not seit or t >= seit]


def leeren() -> None:
    with _SPERRE:
        for ring in _JE.values():
            ring.clear()
