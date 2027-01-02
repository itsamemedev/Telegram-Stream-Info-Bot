"""nc.envnum — v4.0-W32: reine Zahl-/Env-Parser, aus bot.py gebündelt.

Drei Helfer, die vorher im Monolithen lagen und dieselbe Aufgabe an mehreren
Stellen lösten — jetzt zentral, rein und bitgenau geprüft:

* env_int(name, default)                 — int aus os.getenv, Fallback + WARN.
* env_int_range(name, default, lo, hi)   — dito, auf [lo, hi] geklemmt.
* clamp_int(raw, default, lo, hi)        — der reine Kern: einen bereits gelesenen
                                           Rohwert robust nach int wandeln + klemmen.
                                           (Basis für den Flask-Query-Parser _arg_int
                                           und überall dort, wo `int(x)` sonst 500t.)

env_int/env_int_range lesen os.getenv direkt (verbatim übernommen); clamp_int ist
reine Eingabe→Ausgabe-Logik ohne jede Kopplung.

v5.21 „Grenze“ dazu:

* ziffern(s)                             — ist dieser Text eine ganze Zahl, die int()
                                           liest und SQLite speichert? Ersatz für
                                           str.isdigit(), das "²" für eine Ziffer hält.
* SQL_GANZ_MIN / SQL_GANZ_MAX            — was eine Ganzzahl in SQLite (und BIGINT in
                                           MariaDB) sein darf: 64 Bit mit Vorzeichen.
"""

import logging
import math
import os

# SQLite speichert INTEGER mit Vorzeichen in 64 Bit, MariaDB BIGINT ebenso. Eine
# groessere Python-Zahl als Parameter ist kein Treffer-oder-nicht, sondern
# `OverflowError: Python int too large to convert to SQLite INTEGER` — gemessen
# in v5.21 an 33 Routen, je ein 500 mit ERROR-Zeile. orjson schrieb sie in einer
# Antwort ebenso wenig („Integer exceeds 64-bit range“; bis v5.24 das Deck).
SQL_GANZ_MIN = -(2 ** 63)
SQL_GANZ_MAX = 2 ** 63 - 1


def ziffern(s, hoechstens: int = 19) -> bool:
    """True, wenn `s` ein Text aus ASCII-Ziffern ist, den int() liest und
    SQLite speichert: 1 bis `hoechstens` Stellen, Wert hoechstens 2**63 - 1.

    Nicht str.isdigit(): "²".isdigit() und "٣".isdigit() sind wahr, int("²")
    wirft ValueError — vor einem int() ist isdigit() deshalb keine Pruefung,
    sondern ein Absturz mit Ansage. In v5.21 genau so gefunden: das
    Anmelde-Cookie des Decks (`nc_auth=².x`) machte aus JEDER Anfrage eines
    nicht angemeldeten Clients ein 500 mit ERROR-Zeile.

    19 Stellen ist die Vorgabe, weil Discord-Snowflakes und TikTok-Raumkennungen
    so lang sind und trotzdem unter 2**63 liegen; der Wertvergleich kostet nur
    bei genau 19 Stellen ein int(). Ohne Laengengrenze waere "9" * 5000 eine
    Ziffernfolge, und int() wirft seit Python 3.11 auch dort ValueError (Grenze
    4300 Stellen). Kein Minus: wer negative Zahlen will, prueft das Zeichen
    selbst und reicht den Rest herein."""
    if not (isinstance(s, str) and 0 < len(s) <= min(hoechstens, 19)
            and all("0" <= z <= "9" for z in s)):
        return False
    return len(s) < 19 or int(s) <= SQL_GANZ_MAX


def env_int(name: str, default: int) -> int:
    """F24-B14: int(os.getenv(...)) crasht hart bei Tippfehlern in .env.
       Mit dieser Hilfsfunktion wird auf den Default gefallen + gewarnt."""
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw.strip())
    except (ValueError, TypeError):
        # Logger ist hier evtl. noch nicht initialisiert → print
        print(f"[boot] WARN: env {name}={raw!r} nicht als int parsebar → benutze {default}",
              flush=True)
        return default


def env_int_range(name: str, default: int, lo: int, hi: int) -> int:
    """B38: Wie env_int, aber clamped auf [lo, hi]. Bei out-of-range wird
       gewarnt und der nächstgelegene gültige Wert returnt. Wichtig für
       hour-Werte (0-23) und Prozent-Thresholds (1-100) — sonst crasht der
       DAILY_SUMMARY_HOUR=25-Fall im datetime.replace(hour=25) hart in einem
       1h-Retry-Loop. Bessere UX: clampen + WARN-Log."""
    v = env_int(name, default)
    if v < lo:
        print(f"[boot] WARN: env {name}={v} unter Minimum {lo} → benutze {lo}",
              flush=True)
        return lo
    if v > hi:
        print(f"[boot] WARN: env {name}={v} über Maximum {hi} → benutze {hi}",
              flush=True)
        return hi
    return v


def clamp_int(raw, default: int, lo=None, hi=None) -> int:
    """Reiner Kern: einen bereits gelesenen Rohwert (z. B. Query-Parameter) robust
       nach int wandeln — ungültig/None/leer → default — und optional auf [lo, hi]
       klemmen. Wirft nie: ersetzt `int(request.args.get(x, N))`, das bei 'abc'
       einen Flask-500 auslöste."""
    if raw is None or raw == "":
        v = default
    else:
        try:
            v = int(raw)
        except (TypeError, ValueError, OverflowError):     # int(inf) -> OverflowError
            v = default
    if lo is not None:
        v = max(lo, v)
    if hi is not None:
        v = min(hi, v)
    # v5.21: was SQLite nicht halten kann, ist keine gueltige Zahl — wie 'abc'.
    # Mit Grenzen [lo, hi] kommt das nie vor; ohne lief 2**64 als id bis in
    # `DELETE … WHERE id=?` und starb dort mit 500 (/api/scheduler/delete).
    if isinstance(v, int) and not SQL_GANZ_MIN <= v <= SQL_GANZ_MAX:
        return default
    return v


def env_float(name: str, default: float) -> float:
    """v4.0-W78: float-Pendant zu env_int. WICHTIG: float(os.getenv(name, "d"))
       nutzt den Default NUR bei ungesetzter Variable — ist sie in der .env
       gesetzt-aber-LEER (name=), liefert getenv "" und float("") wirft
       ValueError('could not convert string to float: ''). Genau daran ist die
       Brain-Bridge beim Import gestorben. Hier: leer/None/unparsebar → default,
       wirft nie.

       v5.43.1: das Komma gilt („0,92" ist auf Deutsch eine Zahl), und `nan`/`inf`
       gelten nicht — float() nimmt beide, und als Takt einer Schleife ist das
       eine, die nie mehr oder ohne Pause laeuft."""
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    text = raw.strip()
    try:
        v = float(text.replace(",", ".") if text.count(",") == 1 and "." not in text else text)
        if not math.isfinite(v):
            raise ValueError(text)
        return v
    except (ValueError, TypeError):
        print(f"[boot] WARN: env {name}={raw!r} nicht als float parsebar → benutze {default}",
              flush=True)
        return default


def clamp_float(raw, default: float, lo=None, hi=None) -> float:
    """Reiner Kern (analog clamp_int): Rohwert robust nach float — leer/None/
       ungültig → default — optional auf [lo, hi] geklemmt. Wirft nie; ersetzt
       float(request.args.get(x, N)), das bei '' oder 'abc' 500t."""
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        v = default
    else:
        try:
            v = float(raw)
        except (TypeError, ValueError):
            v = default
    if lo is not None:
        v = max(lo, v)
    if hi is not None:
        v = min(hi, v)
    return v


def log_stufe(name: str, default: str) -> str:
    """v5.43.1: LOG_LEVEL als Stufe, die logging kennt — sonst der Vorgabewert.
       setLevel("verbose") wirft, und das stand vor der ersten Logzeile: der
       Bot starb beim Start an einem Tippfehler im Log-Pegel."""
    raw = (os.getenv(name) or "").strip().upper()
    if not raw:
        return default
    if raw not in logging.getLevelNamesMapping():
        print(f"[boot] WARN: env {name}={raw!r} ist keine Log-Stufe → benutze {default}",
              flush=True)
        return default
    return raw
