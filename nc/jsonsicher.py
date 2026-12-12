"""JSON ohne orjson — fuer das Deck und fuer discord.py (v5.24-W12).

Seit V37-PERF las und schrieb das Deck JSON mit orjson, und discord.py nimmt
orjson von selbst, sobald es installiert ist (`discord.utils.HAS_ORJSON`). Am
10.12.2026 wurden drei Luecken oeffentlich, fuer die es keine behobene Fassung
gibt — betroffen ist jede Fassung bis 3.13.0, auch die auf dem Server (3.11.9):

  PYSEC-2026-4405  Use-after-free in loads() auf einem freigegebenen memoryview
  PYSEC-2026-4403  Kollisionen im 64-Bit-Schluesselcache von loads(). Der Cache
                   lebt ueber Anfragen hinweg im selben Prozess: ein frueherer
                   Koerper kann bestimmen, als welcher Schluessel ein spaeterer
                   gelesen wird (aus "admin" wird ein anderer Name, oder
                   umgekehrt)
  PYSEC-2026-4406  Pufferueberlauf in dumps() beim Schliessen verschachtelter
                   Listen — Codeausfuehrung vorgefuehrt

Das Deck liest mit loads() jeden fremden Koerper einer schreibenden Route, und
der Discord-Teil jede Nachricht vom Gateway. Genau dort wirken die Luecken.

Gemessen in W12 (Python 3.13): die Standardbibliothek ist rund dreimal so
langsam — eine Antwort mit 480 KB kostet 3,7 statt 1,1 ms, Lesen 4,6 statt
1,9 ms. Fuer ein Deck im 20-Sekunden-Takt ist das nichts; ein Prozess, den ein
Koerper uebernehmen kann, ist alles.

**Der Tausch darf nichts lockern.** orjson hat beim Lesen mehr abgelehnt als
die Standardbibliothek, und der Bestand hat sich darauf verlassen (W8, W9).
`loads()` lehnt deshalb selbst ab:

  NaN, Infinity, 1e400   orjson verwarf sie. Ohne diesen Riegel fiele der
                         Koerper erst dem Koerper-Riegel als „nicht_endlich"
                         auf — und der besucht hoechstens 20000 Knoten.
  "\\ud800"               ein einzelnes Surrogat. Die Standardbibliothek liest
                         es als Text, der sich nicht als UTF-8 schreiben laesst:
                         der Fehler kaeme erst beim Schreiben in die Datenbank,
                         als 500 statt als 400.
  zu tiefe Verschachtelung
                         ueber 1024 Ebenen, wie orjson. Bis Python 3.13 bricht
                         json.loads selbst ab, aber mit RecursionError — kein
                         ValueError, und `get_json(silent=True)` faengt nur
                         ValueError: aus einem kaputten Koerper wuerde ein 500.
                         Ab Python 3.14 bricht es gar nicht mehr ab (die Grenze
                         haengt am C-Stack, nicht am Rekursionslimit): die
                         erste Fassung nahm 30000 Ebenen dort an, und der
                         Koerper erreichte die Route. Gefunden hat das die
                         CI unter 3.14, nicht der lokale Lauf unter 3.13.

Jede Ablehnung ist ein ValueError: `get_json(silent=True)` macht daraus None,
und der Koerper-Riegel antwortet 400 „kein_json".

`dumps()` schreibt wie orjson: Reihenfolge wie eingefuegt, Umlaute als UTF-8
statt als \\u-Folge, NaN und Infinity als null (`NaN` ist kein JSON, der
Browser bricht daran ab) und datetime als ISO 8601. Was es nicht kennt, wirft
es laut: ein pauschales `default=str` machte aus einer sqlite3.Row still den
Text "<sqlite3.Row object at 0x…>" — ein schneller Serializer, der Fehler
verschluckt, ist schlechter als ein langsamer, der sie zeigt (V37-PERF).
"""

import dataclasses
import datetime as _dt
import decimal
import enum
import json
import math
import re
import sqlite3
import uuid

# Ein Surrogat kann in JSON nur als \u-Folge stehen: UTF-8-Bytes eines
# Surrogats sind kein gueltiges UTF-8 und scheitern schon beim Dekodieren.
# Ein Treffer hier heisst nur „nachsehen" — ein richtiges Paar (Emoji) setzt
# json zu einem Zeichen zusammen, und dann steht im Ergebnis keins mehr.
_SURROGAT_FOLGE = re.compile(r"\\u[dD][89a-fA-F][0-9a-fA-F]{2}")
_SURROGAT = re.compile("[\ud800-\udfff]")

_UNBEKANNT = object()

# Wie orjson. Eine feste Zahl statt des Rekursionslimits: das wirkt ab 3.14
# nicht mehr auf den C-Parser (s. Modulkopf).
TIEFE_MAX = 1024
_BEHAELTER = (dict, list)        # json.loads baut genau diese, keine Unterklassen


def _kein_wert(name):
    """parse_constant: NaN, Infinity und -Infinity."""
    raise ValueError(f"{name} ist kein endlicher JSON-Wert")


def _endliche_zahl(text):
    """parse_float: 1e400 liest Python als inf, orjson lehnte es ab."""
    zahl = float(text)
    if math.isinf(zahl):
        raise ValueError(f"{text[:40]} ist kein endlicher JSON-Wert")
    return zahl


def _surrogate_pruefen(wert):
    """Steht irgendwo im Ergebnis ein einzelnes Surrogat? Dann ValueError.
       Ohne Rekursion: der Wert kann so tief sein, wie loads() erlaubt hat."""
    offen = [wert]
    while offen:
        w = offen.pop()
        if isinstance(w, str):
            if _SURROGAT.search(w):
                raise ValueError("einzelnes Surrogat im Text (kein gueltiges UTF-8)")
        elif isinstance(w, dict):
            offen.extend(w.keys())
            offen.extend(w.values())
        elif isinstance(w, list):
            offen.extend(w)


def _tiefe_pruefen(wert):
    """Mehr als TIEFE_MAX Ebenen? Dann ValueError. Ebenenweise und ohne
       Rekursion — genau die Tiefe, die hier geprueft wird, saehe sonst Python
       selbst. Gemessen an 360 KB mit 16000 Klammern: 3,2 ms (die erste
       Fassung mit einem Tupel je Knoten 8,3 ms, bei 4,1 ms fuers Parsen)."""
    ebene, tiefe = [wert], 1
    while ebene:
        if tiefe > TIEFE_MAX:
            raise ValueError(f"JSON zu tief verschachtelt (mehr als {TIEFE_MAX} Ebenen)")
        naechste = []
        for w in ebene:
            naechste.extend([k for k in (w.values() if type(w) is dict else w)
                             if type(k) in _BEHAELTER])
        ebene, tiefe = naechste, tiefe + 1


def loads(s):
    """Wie json.loads, aber so streng wie orjson (s. Modulkopf)."""
    if isinstance(s, (bytes, bytearray, memoryview)):
        # Selbst als UTF-8 dekodieren, wie orjson. json.loads erkennt an Bytes
        # auch UTF-16 und UTF-32 — und in UTF-16 stuende "\ud800" mit
        # Nullbytes dazwischen, die Surrogat-Suche unten saehe es nie. Ein BOM
        # bleibt als Zeichen stehen und wird von json.loads abgelehnt, wie
        # vorher von orjson. UnicodeDecodeError ist ein ValueError.
        s = bytes(s).decode("utf-8")
    try:
        wert = json.loads(s, parse_constant=_kein_wert, parse_float=_endliche_zahl)
    except RecursionError:
        raise ValueError("JSON zu tief verschachtelt") from None
    # Vorfilter in C: wer hoechstens TIEFE_MAX Klammern hat, kann nicht tiefer
    # sein — der Gang durch den Wert faellt fuer fast jeden Koerper weg.
    if s.count("[") + s.count("{") > TIEFE_MAX and isinstance(wert, (dict, list)):
        _tiefe_pruefen(wert)
    if _SURROGAT_FOLGE.search(s):
        _surrogate_pruefen(wert)
    return wert


def _umwandeln(o):
    """Typen, die json nicht kennt -> ein Wert, den es kennt; sonst _UNBEKANNT."""
    if isinstance(o, (set, frozenset)):
        return list(o)
    if isinstance(o, (bytes, bytearray, memoryview)):
        return bytes(o).decode("utf-8", "replace")
    if isinstance(o, decimal.Decimal):
        return float(o)
    # orjson schrieb datetime, date und time nativ als ISO 8601 — der
    # Standard-Encoder kennt sie gar nicht. Ohne diese Zeile waere jede Route,
    # die ein datetime zurueckgibt, nach dem Tausch ein 500.
    if isinstance(o, (_dt.datetime, _dt.date, _dt.time)):
        return o.isoformat()
    if isinstance(o, uuid.UUID):
        return str(o)
    if isinstance(o, enum.Enum):
        return o.value
    if dataclasses.is_dataclass(o) and not isinstance(o, type):
        return dataclasses.asdict(o)
    if isinstance(o, sqlite3.Row):
        return dict(o)
    if hasattr(o, "keys") and hasattr(o, "__getitem__"):
        return dict(o)                   # Row-Proxies aus nc.dbwrap
    return _UNBEKANNT


def standard(o):
    """`default=` fuer json.dumps. Am Ende TypeError — NICHT str(o)."""
    wert = _umwandeln(o)
    if wert is _UNBEKANNT:
        raise TypeError(f"nicht JSON-serialisierbar: {type(o).__name__}")
    return wert


def _schluessel(k):
    """Schluessel, die orjson mit OPT_NON_STR_KEYS schrieb und json nicht.
       int, float, bool und None wandelt json selbst in Text (v4.0-W46)."""
    if isinstance(k, float) and not math.isfinite(k):
        return "null"
    if isinstance(k, (_dt.datetime, _dt.date, _dt.time)):
        return k.isoformat()
    if isinstance(k, uuid.UUID):
        return str(k)
    if isinstance(k, enum.Enum):
        return k.value
    return k


def _glaetten(o):
    """Der Rueckweg, wenn json.dumps ablehnt: NaN/Infinity -> None (wie
       orjson), fremde Schluessel -> Text, und das auch in Werten, die erst
       standard() zu Listen oder dicts macht. Was danach noch nicht geht,
       wirft beim zweiten dumps laut."""
    if isinstance(o, float):
        return o if math.isfinite(o) else None
    if isinstance(o, dict):
        return {_schluessel(k): _glaetten(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_glaetten(v) for v in o]
    if o is None or isinstance(o, (str, int)):
        return o
    wert = _umwandeln(o)
    return o if wert is _UNBEKANNT else _glaetten(wert)


def dumps(obj, indent=None, sort_keys=False):
    """Wie orjson: kompakt, UTF-8, Reihenfolge wie eingefuegt, NaN -> null."""
    form = dict(default=standard, ensure_ascii=False, allow_nan=False,
                sort_keys=bool(sort_keys))
    if indent:
        form.update(indent=2, separators=(",", ": "))
    else:
        form.update(separators=(",", ":"))
    try:
        return json.dumps(obj, **form)
    except (ValueError, TypeError) as erst:
        # ValueError: NaN/Infinity (allow_nan=False). TypeError: ein
        # Schluessel, den orjson schrieb und json nicht. Beides glaetten und
        # noch einmal — ein Zirkelbezug endet im Glaetten als RecursionError,
        # und dann gilt die erste Meldung, nicht eine Folge daraus.
        try:
            geglaettet = _glaetten(obj)
        except RecursionError:
            raise erst from None
        return json.dumps(geglaettet, **form)


def flask_provider(app):
    """Der JSON-Provider des Decks: `app.json = flask_provider(app)`."""
    from flask.json.provider import JSONProvider

    class SichererJSONProvider(JSONProvider):
        """Flask-Optionen sort_keys/indent wie beim orjson-Provider vorher."""

        def dumps(self, obj, **kw):
            return dumps(obj, indent=kw.get("indent"), sort_keys=kw.get("sort_keys"))

        def loads(self, s, **kw):
            return loads(s)

    return SichererJSONProvider(app)


def _discord_dumps(obj):
    """Genau discord.pys eigener Weg ohne orjson (discord/utils.py)."""
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=True)


def discord_absichern(utils_modul):
    """discord.py auf die Standardbibliothek stellen, auch wenn orjson
       installiert ist. `utils_modul` ist `discord.utils`.

    discord.py entscheidet beim Import (`HAS_ORJSON`) und bindet dann
    `_from_json`/`_to_json` an orjson. Gateway und HTTP rufen beide ueber das
    Modul auf (`utils._from_json(msg)`), also wirkt das Umsetzen sofort und
    fuer jeden spaeteren Aufruf. Deinstallieren allein genuegt nicht: die
    Update-Funktion fuehrt kein pip aus, orjson bleibt auf dem Server liegen,
    und ein `pip install discord.py[speed]` holte es wieder.

    -> ob orjson vorher aktiv war (fuer die Startmeldung)."""
    war = bool(getattr(utils_modul, "HAS_ORJSON", False))
    utils_modul._from_json = json.loads
    utils_modul._to_json = _discord_dumps
    utils_modul.HAS_ORJSON = False
    return war
