"""v5.20 „Eingang“: was ein JSON-Körper sein muss, bevor eine Route ihn liest.

Befund aus W8 (ein Durchlauf über jede Route des Decks, schreibend mit
falschen Körpern): 74 Routen starben mit HTTP 500 und einer ERROR-Zeile im
Log, sobald der Körper zwar gültiges JSON, aber kein Objekt war — `[1]`,
`"x"`, `7`, `true`. Das Muster dahinter steht 93-mal im Bestand:

    d = request.get_json(silent=True) or {}

`or {}` hilft gegen None und den leeren Körper. Eine Liste ist wahr, sie
überlebt das `or` und stirbt eine Zeile später an `d.get(...)`. Rund 40
weitere Routen starben an einem FELD vom falschen Typ:

    name = (d.get("name") or "").strip()      # 123, true, [..], {..} -> 500

Beides ist ein Eingabefehler, kein Serverfehler. Ein 500 auf Eingabe ist
doppelt teuer: der Aufrufer erfährt nicht, was falsch war, und das ERROR-Log
füllt sich mit Zeilen, die niemand beheben muss — wer die 5xx-Zeile zehnmal
umsonst gelesen hat, liest die elfte nicht mehr (dieselbe Begründung wie W85
für Meldungen, die auf jeder Installation rot sind).

Zwei Riegel, beide hier:
  * `kein_objekt()` — der Körper als Ganzes. bot.py prüft das für JEDE
    schreibende Anfrage, nach Anmeldung, Herkunft und Ratenbremse. Keine
    Route des Decks nimmt eine Liste oder einen blanken Wert entgegen.
  * `text()`, `ganzzahl()` — ein Feld. Sie werfen `FeldFalsch`, und bot.py
    macht daraus 400 mit dem Feldnamen. Bewusst KEINE Abbildung von
    TypeError/AttributeError auf 400: die stehen auch für echte Fehler im
    Code, und die müssen ein 500 bleiben.

Bot-frei: nur stdlib, kein Flask-Import auf Modul-Ebene. Die Anfrage kommt
als Parameter. Werkzeug braucht allein `int_konverter()`, beim Aufruf — der
Konverter ist der Pfad-Zwilling von `ganzzahl()` und gehoert neben ihn.
"""

from datetime import datetime

from nc.envnum import SQL_GANZ_MAX, SQL_GANZ_MIN
from nc.envnum import ziffern as _envziffern

SCHREIBEND = frozenset(("POST", "PUT", "PATCH", "DELETE"))

# Die Antwort, wenn der Körper als Ganzes nicht passt.
OBJEKT = None          # Benannt: None heisst hier „in Ordnung", nicht „Fehler".


def _t(text):
    """Markiert Benutzertext fuer tools/i18n_extract.py (uebersetzt wird beim Gebrauch)."""
    return text


KEIN_OBJEKT = _t("Der Anfragekörper muss ein JSON-Objekt sein — eine Liste, ein Text "
                 "oder eine Zahl taugt hier nicht.")
KEIN_JSON = _t("Der Anfragekörper ist kein gültiges JSON — es wurde nichts geändert.")
NICHT_ENDLICH = _t("Der Anfragekörper enthält NaN oder Infinity — das sind keine "
                   "JSON-Zahlen, die das Deck schickt.")
FELD_TEXT = _t("Das Feld „{feld}“ muss Text sein.")
FELD_GANZZAHL = _t("Das Feld „{feld}“ muss eine ganze Zahl sein.")
FELD_ZAHL = _t("Das Feld „{feld}“ muss eine Zahl sein.")
FELD_TEXTLISTE = _t("Das Feld „{feld}“ muss eine Liste aus Texten sein.")
FELD_GANZZAHLLISTE = _t("Das Feld „{feld}“ muss eine Liste aus ganzen Zahlen sein.")
FELD_SCHALTER = _t("Das Feld „{feld}“ muss ja oder nein sein (true oder false).")
FELD_BEREICH = _t("Das Feld „{feld}“ muss zwischen {min} und {max} liegen.")
FELD_HOECHSTENS = _t("Das Feld „{feld}“ darf höchstens {max} sein.")
FELD_MINDESTENS = _t("Das Feld „{feld}“ muss mindestens {min} sein.")
FELD_DATUM = _t("Das Feld „{feld}“ muss ein Datum sein (z. B. 2026-12-31).")

_SAETZE = {"text": FELD_TEXT, "ganzzahl": FELD_GANZZAHL, "zahl": FELD_ZAHL,
           "textliste": FELD_TEXTLISTE, "ganzzahlliste": FELD_GANZZAHLLISTE,
           "bereich": FELD_BEREICH, "schalter": FELD_SCHALTER, "datum": FELD_DATUM}

# Typnamen fuer die Antwort (`art`). Deutsch wie die Satzschluessel, damit ein
# Aufrufer, der darauf verzweigt, nicht Pythons Klassennamen lernen muss.
_ARTEN = ((bool, "wahrheitswert"), (int, "zahl"), (float, "zahl"),
          (str, "text"), (list, "liste"))


def art_von(wert):
    """-> kurzer deutscher Typname fuer die Antwort."""
    for typ, name in _ARTEN:
        if isinstance(wert, typ):
            return name
    return type(wert).__name__


def kein_objekt(methode, ist_json, lesen, roh=None):
    """Taugt der Körper dieser Anfrage? -> OBJEKT (None) oder die Art des
    Körpers ("liste", "text", "zahl", "wahrheitswert") — oder
    "nicht_endlich", wenn irgendwo NaN/Infinity steht, oder "kein_json",
    wenn ein Körper da ist, der sich nicht lesen lässt.

    `lesen` ist `lambda: request.get_json(silent=True)` — ein Aufruf, kein
    Wert, damit GET und Formulare nie geparst werden. Flask merkt sich das
    Ergebnis; die Route liest danach dasselbe Objekt ohne zweites Parsen.

    None ist in Ordnung, wenn kein Körper da ist oder er wörtlich `null`
    heisst: `or {}` in der Route behandelt das richtig, und eine Route, die
    etwas verlangt, sagt selbst, was fehlt.

    Kaputtes JSON ist NICHT in Ordnung, obwohl `get_json(silent=True)` es
    ebenfalls als None meldet. Mit `or {}` wird daraus „leeres Update", und
    eine Route wie /api/notifications/quiet-hours schreibt dann ihre
    Vorgaben — ein abgeschnittener Körper schaltete die Ruhezeit still ab.
    Dieselbe Klasse wie W199: „nicht lesbar" darf nie „Vorgabe speichern"
    heissen. `roh` ist `lambda: request.get_data(cache=True)`; das Deck
    liest JSON ueber nc.jsonsicher (bis v5.24 orjson), und das verwirft auch
    NaN, Infinity und einzelne Surrogate — die landen also hier und nicht bei
    "nicht_endlich". Der Zweig darunter bleibt die zweite Linie fuer jeden
    anderen Leser."""
    if methode not in SCHREIBEND or not ist_json:
        return OBJEKT
    wert = lesen()
    if wert is None:
        daten = (roh() if roh is not None else b"") or b""
        if daten.strip() and daten.strip() != b"null":
            return "kein_json"
        return OBJEKT
    if not isinstance(wert, dict):
        return art_von(wert)
    if not _endlich(wert):
        return "nicht_endlich"
    return OBJEKT


def _endlich(wert, grenze=20000):
    """Steht irgendwo im Koerper NaN oder ±Infinity?

    Pythons json liest `NaN`, `Infinity` und `1e400` — die beiden letzten als
    float('inf'). Rund dreissig Routen lesen Zahlen mit
    `try: int(d["x"]) except (TypeError, ValueError)`, und int(inf) wirft
    OverflowError: der Fang greift nicht, es wird ein 500. JSON.stringify im
    Browser macht aus NaN und Infinity `null`; das Deck schickt so etwas nie.
    Einmal hier statt dreissig Fänge zu erweitern.

    `grenze` deckelt die Zahl der besuchten Knoten — ein Koerper mit einer
    Million Eintraegen soll den Riegel nicht zum Zeitfresser machen; was
    darueber liegt, prueft die Route wie bisher selbst."""
    offen, gesehen = [wert], 0
    while offen and gesehen < grenze:
        w = offen.pop()
        gesehen += 1
        if isinstance(w, float):
            if w != w or w in (float("inf"), float("-inf")):
                return False
        elif isinstance(w, dict):
            offen.extend(w.values())
        elif isinstance(w, list):
            offen.extend(w)
    return True


class FeldFalsch(ValueError):
    """Ein Feld im JSON-Körper hat den falschen Typ oder liegt ausserhalb des
    Bereichs. `art` waehlt den Satz (text, ganzzahl, bereich), `feld` nennt
    das Feld. bot.py beantwortet das mit 400 — siehe `antwort()`."""

    def __init__(self, feld, art, **mehr):
        self.feld, self.art, self.mehr = feld, art, mehr
        super().__init__("%s: %s" % (feld, art))


def antwort(e, uebersetzen):
    """-> (dict, 400) fuer eine FeldFalsch. `uebersetzen` ist nc.i18n.t; die
    Platzhalter setzt es NACH der Uebersetzung ein."""
    satz = _SAETZE.get(e.art, FELD_TEXT)
    # Eine Grenze, die nicht gesetzt ist, steht nicht im Satz — „zwischen None
    # und 100" ist keine Auskunft. 1e9 heisst 1000000000, nicht „1000000000.0".
    werte = {k: (int(v) if isinstance(v, float) and v.is_integer() else v)
             for k, v in e.mehr.items()}
    if e.art == "bereich" and werte.get("min") is None:
        satz = FELD_HOECHSTENS
    elif e.art == "bereich" and werte.get("max") is None:
        satz = FELD_MINDESTENS
    werte["feld"] = e.feld
    return ({"ok": False, "error": uebersetzen(satz, **werte),
             "feld": e.feld, "art": e.art}, 400)


def zeitpunkt(wert, feld):
    """„2026-12-31", mit oder ohne Uhrzeit, als Zeitpunkt. Ohne Zone gilt die
    Uhr des Servers, denn so tippt es der Betreiber (v5.38)."""
    try:
        return datetime.fromisoformat(str(wert).strip()).astimezone()
    except (ValueError, OverflowError) as e:
        raise FeldFalsch(feld, "datum") from e


def text(d, feld, vorgabe=""):
    """Ein Textfeld, getrimmt. Fehlt es (oder ist null): `vorgabe`.

    Eine Zahl wird zu ihrem Text — eine Kanal-ID als 12345 statt "12345" ist
    ein harmloser Unterschied, keine Absicht. Wahrheitswert, Liste und Objekt
    sind keine Texte; `str([1])` wäre "[1]" und landete als Name in der
    Datenbank. Die werden abgelehnt.

    Leerer Text bleibt leer (nicht `vorgabe`): ob "" erlaubt ist, entscheidet
    die Route, wie bisher bei `(d.get(k) or "").strip()`."""
    wert = d.get(feld) if isinstance(d, dict) else None
    if wert is None:
        return vorgabe
    if isinstance(wert, str):
        return wert.strip()
    if isinstance(wert, (int, float)) and not isinstance(wert, bool):
        return str(wert)
    raise FeldFalsch(feld, "text")


def ganzzahl(d, feld, vorgabe=None, unten=None, oben=None):
    """Eine ganze Zahl. Fehlt das Feld (oder ist null/""): `vorgabe`.

    Angenommen: int und ein Text aus Ziffern ("12", "-3"). Abgelehnt:
    Wahrheitswerte (in Python ein int — `true` als Prioritaet waere 1),
    Kommazahlen (12.7 still auf 12 zu kuerzen ist eine Aussage, die niemand
    gemacht hat) und alles andere. Ausserhalb [unten, oben] -> "bereich".
    Der Bereich ist auch der Riegel gegen 10**400: int() kann das, timedelta
    und SQLite koennen es nicht (OverflowError -> 500, gemessen in W8)."""
    wert = d.get(feld) if isinstance(d, dict) else None
    if wert is None or (isinstance(wert, str) and not wert.strip()):
        return vorgabe
    if isinstance(wert, bool):
        raise FeldFalsch(feld, "ganzzahl")
    if isinstance(wert, int):
        zahl = wert
    elif isinstance(wert, str) and _ziffern(wert.strip()):
        zahl = int(wert.strip())
    else:
        raise FeldFalsch(feld, "ganzzahl")
    if (unten is not None and zahl < unten) or (oben is not None and zahl > oben):
        raise FeldFalsch(feld, "bereich", min=unten, max=oben)
    # v5.21: ohne eigene Grenze steht dieselbe, die SQLite hat. 2**64 als id
    # lief sonst bis in die Abfrage und starb dort mit OverflowError (500);
    # die Standardbibliothek liest so eine Zahl im Koerper als int (orjson
    # machte ab 2**64 eine Kommazahl daraus).
    if not SQL_GANZ_MIN <= zahl <= SQL_GANZ_MAX:
        raise FeldFalsch(feld, "bereich",
                         min=SQL_GANZ_MIN if unten is None else unten,
                         max=SQL_GANZ_MAX if oben is None else oben)
    return zahl


def int_konverter():
    """-> Werkzeug-Konverter fuer `<int:…>` mit der Obergrenze von SQLite.

    Werkzeugs `int` nimmt jede Ziffernfolge. /download/100000000000000000000
    passte also auf die Regel, und die Route starb an `WHERE id=?` mit
    OverflowError — 33 Routen, je ein 500 mit ERROR-Zeile (v5.21). Mit `max`
    passt die Regel nicht, und es ist 404: eine Aufnahme mit dieser Nummer
    gibt es nicht, und das ist die ehrliche Antwort.

    bot.py setzt ihn als `int` in die url_map, BEVOR die erste Route steht —
    der Konverter wird beim Anlegen einer Regel gebunden, nicht beim Aufruf."""
    from werkzeug.routing import IntegerConverter

    class SqlGanzzahl(IntegerConverter):
        # Die Namen min/max sind Werkzeugs: <int(max=99):x> reicht sie so durch.
        def __init__(self, map, fixed_digits=0, min=None, max=None, signed=False):
            if max is None or max > SQL_GANZ_MAX:
                max = SQL_GANZ_MAX
            if min is None or min < SQL_GANZ_MIN:
                min = SQL_GANZ_MIN
            super().__init__(map, fixed_digits, min, max, signed)

    return SqlGanzzahl


def zahl(d, feld, vorgabe=None, unten=None, oben=None):
    """Eine Zahl (float). Fehlt das Feld (oder ist null/""): `vorgabe`.

    Angenommen: int, float und ein Text, den float() liest. Abgelehnt:
    Wahrheitswerte und alles andere. NaN und Infinity sind keine Zahlen im
    Sinn einer Eingabe — als Text ("nan", "inf") liest float() sie, also
    stehen sie hier ausdruecklich draussen (als JSON-Wert faengt sie schon
    der Koerper-Riegel)."""
    wert = d.get(feld) if isinstance(d, dict) else None
    if wert is None or (isinstance(wert, str) and not wert.strip()):
        return vorgabe
    if isinstance(wert, bool) or not isinstance(wert, (int, float, str)):
        raise FeldFalsch(feld, "zahl")
    try:
        x = float(wert)
    except (ValueError, OverflowError):
        raise FeldFalsch(feld, "zahl") from None
    if x != x or x in (float("inf"), float("-inf")):
        raise FeldFalsch(feld, "zahl")
    if (unten is not None and x < unten) or (oben is not None and x > oben):
        raise FeldFalsch(feld, "bereich", min=unten, max=oben)
    return x


def textliste(d, feld):
    """Eine Liste aus Texten, jeder getrimmt. Fehlt das Feld: [].

    Zahlen werden zu Text wie bei `text()`. Steht ein Wahrheitswert, eine
    Liste oder ein Objekt darin, wird die ganze Liste abgelehnt — ein still
    uebersprungener Eintrag ist ein Name, nach dem dann niemand gesucht hat."""
    wert = d.get(feld) if isinstance(d, dict) else None
    if wert is None:
        return []
    if not isinstance(wert, list):
        raise FeldFalsch(feld, "textliste")
    aus = []
    for w in wert:
        if isinstance(w, str):
            aus.append(w.strip())
        elif isinstance(w, (int, float)) and not isinstance(w, bool):
            aus.append(str(w))
        else:
            raise FeldFalsch(feld, "textliste")
    return aus


def ganzzahlliste(d, feld):
    """Eine Liste aus ganzen Zahlen, je gelesen wie `ganzzahl()` (also auch mit
    der Grenze von SQLite). Fehlt das Feld (oder ist null): None.

    None und nicht [] wie bei `textliste()`: hier heisst „fehlt" etwas. Die
    Loesch-Routen (v5.21) nehmen damit die ids, die die Vorschau gezeigt hat —
    „keine Bestaetigung geschickt" ist ein 400, „nichts bestaetigt" eine leere
    Liste und loescht nichts. Ein einziger falscher Eintrag lehnt die ganze
    Liste ab: eine still uebersprungene id ist eine Aufnahme, die dann bleibt,
    obwohl der Betreiber sie loeschen wollte — und niemand sagt es ihm."""
    wert = d.get(feld) if isinstance(d, dict) else None
    if wert is None:
        return None
    if not isinstance(wert, list):
        raise FeldFalsch(feld, "ganzzahlliste")
    aus = []
    for w in wert:
        if isinstance(w, bool) or w is None:
            raise FeldFalsch(feld, "ganzzahlliste")
        try:
            zahl = ganzzahl({feld: w}, feld)
        except FeldFalsch:
            raise FeldFalsch(feld, "ganzzahlliste") from None
        if zahl is None:                # "" oder "  " — ganzzahl() nimmt das als fehlend
            raise FeldFalsch(feld, "ganzzahlliste")
        aus.append(zahl)
    return aus


def _ziffern(s):
    """Nur ASCII-Ziffern, optional mit Minus. Nicht str.isdigit(): "²" ist
    dort eine Ziffer, int("²") wirft. Seit v5.21 ueber nc.envnum.ziffern —
    eine Pruefung fuer den ganzen Bestand, mit Laengen- und Wertgrenze."""
    return _envziffern(s[1:] if s[:1] == "-" else s)
