"""nc.shield — SENTINEL-SHIELD: deterministische Anti-Doxxing/Anti-Hate-Schicht.

Extrahiert aus bot.py (V37-W-SHIELD). Reine Regex-Logik, greift VOR jeder
KI-Klassifikation auf Kick UND Discord, kostet 0 KI-Budget. Erkennt Leetspeak/
Punkt-Tarnung. bot.py importiert _sentinel_screen/_shield_normalize zurück.
"""

import os
import re
import unicodedata

# SENTINEL-SHIELD: deterministische Anti-Doxxing/Anti-Hate-Schicht VOR jeder
# KI-Klassifikation — greift auf Kick UND Discord, kostet 0 KI-Budget und
# funktioniert auch, wenn das LLM down ist. Erkennt Leetspeak/Punkt-Tarnung.
_SHIELD_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s",
                              "7": "t", "@": "a", "$": "s", "!": "i", "+": "t"})

# V37-SHIELD-HARDEN: Homoglyphen — Zeichen, die lateinisch AUSSEHEN, aber aus
# anderen Alphabeten stammen (kyrillisch/griechisch). Umgehungstrick: "ѕсhеiѕе"
# sieht aus wie "scheise", ist aber unsichtbar anders. Auf Latein zurueckbilden.
_SHIELD_HOMOGLYPH = str.maketrans({
    # kyrillisch → lateinisch
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c",
    "\u0443": "y", "\u0445": "x", "\u0456": "i", "\u0458": "j", "\u04bb": "h",
    "\u0455": "s", "\u0405": "s", "\u0491": "g",
    "\u0410": "a", "\u0415": "e", "\u041e": "o", "\u0420": "p", "\u0421": "c",
    "\u0422": "t", "\u0423": "y", "\u0425": "x", "\u041c": "m", "\u041d": "h",
    "\u041a": "k", "\u0412": "b",
    # griechisch → lateinisch
    "\u03b1": "a", "\u03bf": "o", "\u03c1": "p", "\u03c5": "u", "\u03bd": "v",
    "\u0391": "a", "\u0392": "b", "\u0395": "e", "\u0396": "z", "\u0397": "h",
    "\u0399": "i", "\u039a": "k", "\u039c": "m", "\u039d": "n", "\u039f": "o",
    "\u03a1": "p", "\u03a4": "t", "\u03a5": "y", "\u03a7": "x",
    # sonstige haeufige Lookalikes
    "\u0131": "i", "\u0261": "g",
})

# Zero-Width- und unsichtbare Trennzeichen, die zwischen Buchstaben gestreut
# werden ("s\u200bcheiße"), plus diverse Whitespace-Varianten.
_SHIELD_INVISIBLE = re.compile(
    r"[\u200b\u200c\u200d\u2060\ufeff\u00ad\u180e\u2000-\u200a\u202f\u205f\u3000]")


def _shield_normalize(t, umlaute=False):
    """Tarnung zuruecknehmen. `umlaute` behaelt ä/ö/ü: die Sperrwortliste
    braucht das (v5.36) — aus „vögeln" wuerde sonst „vogeln", und das steckt
    in „Vogelnest"."""
    t = (t or "").lower()
    # 1. Unicode-Kanonik: kombinierte Akzente zerlegen und Diakritika droppen
    #    (héllö → hello), faengt Akzent-Tarnung ab.
    t = unicodedata.normalize("NFKD", t)
    if umlaute:
        t = re.sub("([aou])\u0308", lambda m: "äöü"["aou".index(m.group(1))], t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    # 2. Homoglyphen auf Latein, dann Leetspeak
    t = t.translate(_SHIELD_HOMOGLYPH).translate(_SHIELD_LEET)
    # 3. unsichtbare Zeichen raus (die zwischen Buchstaben versteckt werden)
    t = _SHIELD_INVISIBLE.sub("", t)
    # 4a. Zeichen-Tarnung mit Satzzeichen (f.i.c.k, s-c-h-e-i-ß-e): Trenner
    #     ZWISCHEN Buchstaben entfernen. Kein Leerzeichen hier — das wuerde
    #     echte Wortgrenzen zerstoeren (und ungewollt Wörter verschmelzen).
    for _ in range(2):
        t = re.sub(r"(?<=[a-zäöüß])[.\-_*~|/\\]+(?=[a-zäöüß])", "", t)
    # 4b. Leerzeichen-Tarnung NUR wenn viele Einzelbuchstaben vereinzelt stehen
    #     ("s c h e i ß e") — an Sequenzen von >=4 einzelnen Buchstaben erkennbar.
    #     So bleiben normale Saetze ("gut gemacht leute") unangetastet.
    def _despace(m):
        return m.group(0).replace(" ", "")
    t = re.sub(r"(?:[a-zäöüß] ){3,}[a-zäöüß]\b", _despace, t)
    # 5. Wiederholungen kappen: fickkkk → fickk
    t = re.sub(r"(.)\1{2,}", r"\1\1", t)
    return t

# v5.36-W24: Zahlen, die etwas ZAEHLEN, sind keine Postleitzahl und kein Code.
# Gemessen an 82 harmlosen Zeilen: „startplatz 3 bei 12000 euro" galt als
# Wohnadresse, „geil 1488 zuschauer" als Volksverhetzung — beides sofort zehn
# Minuten Auszeit.
_MENGE = (r"(?:€|\$|%|euros?|eur|cent|dollar|usd|chf|k|zuschauer\w*|viewers?|views?|klicks?|"
          r"punkten?|likes?|follower\w*|abos?|abonnenten|subs?|xp|ep|coins?|gold|mal|leuten?|"
          r"menschen|mann|meter|km|m|kills?|dmg|schaden|leben|hp|stunden|minuten|tagen?|"
          r"nachrichten|spielern?|fans?)")
_STRASSE = r"[a-zäöüß]{3,}(?:straße|strasse|str\.|weg|allee|gasse|ring|platz)"
# Platz, Weg und Ring stecken auch in Woertern, die keine Strasse sind.
_KEINE_STRASSE = (r"(?!(?:start|sitz|steh|park|stell|spiel|arbeits|schlaf|tabellen|listen|medaillen|"
                  r"um|unter|rück|hin|heim|aus|flucht|kampf|box|ohr|schlüssel)(?:platz|weg|ring)\b)")
_PLZ = r"\b\d{5}\b(?!\s*" + _MENGE + r"(?![a-zäöüß]))"

# Doxxing: private Daten Dritter im Chat. Bewusst DE-fokussiert.
#
# v5.36-W24: gemeldet werden DATEN, nicht Woerter. „wohnt in", „adresse ist"
# und „klarname" allein trafen „wer wohnt in köln?" und „die ip adresse ist
# falsch"; jetzt gehoert eine Strasse oder ein Name dazu.
_SHIELD_DOXX = [
    (re.compile(r"(?:\+49|0049|(?<!\d)0)[\s\-/]?1\d{2}[\s\-/]?\d{6,8}(?!\d)"), "Mobilnummer"),
    (re.compile(r"\bDE\s?(?:\d\s?){20}\b", re.I), "IBAN"),
    (re.compile(r"\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b", re.I), "E-Mail-Adresse"),
    (re.compile(r"\b" + _KEINE_STRASSE + _STRASSE + r"\s*\d{1,4}\s?[a-z]?\b.{0,40}?" + _PLZ, re.I | re.S),
     "Wohnadresse"),
    (re.compile(_PLZ + r"\s+[a-zäöüß]{3,}.{0,30}?\b" + _KEINE_STRASSE + _STRASSE + r"\s*\d{1,4}\b", re.I | re.S),
     "Wohnadresse"),
    (re.compile(r"\b(?:wohnt|adresse ist|adresse lautet)\s*:?\s+(?:(?:in|im|an|auf|der|dem|am)\s+){0,2}"
                + _KEINE_STRASSE + _STRASSE + r"(?:\s*\d{1,4})?\b", re.I), "Wohnadresse"),
    (re.compile(r"\b\d{1,2}\.\d{4,6},?\s*\d{1,2}\.\d{4,6}\b"), "Geo-Koordinaten"),
    # Gross geschrieben, zwei Woerter: „sein richtiger name ist Max Muster".
    # „… ist doch bekannt" ist keiner. Nur am Rohtext pruefbar — die
    # Normalform kennt keine Grossbuchstaben.
    (re.compile(r"(?i:\b(?:heißt|heisst) in echt|\brichtiger name (?:ist|lautet)|\bklarname(?: ist)?)\s*:?\s+"
                r"[A-ZÄÖÜ][a-zäöüß]+[\s\-]+[A-ZÄÖÜ][a-zäöüß]+"), "Klarname"),
]
# Hate/Drohung: Volksverhetzung, Slurs (Kern — Rest via banned_words.json),
# Suizid-Aufforderung, Gewaltandrohung.
_GRUPPE = (r"(?:juden?|türken?|ausländer\w*|asylant\w*|flüchtling\w*|moslems?|muslime?|"
           r"schwulen?|zecken?|behinderte\w*|zigeuner\w*)")
_SHIELD_HATE = [
    (re.compile(r"\b(?:heil hitler|sieg heil|hh88|untermensch(?:en)?|judensau|vergas(?:en|t)|holocaust.{0,15}(?:geil|super|verdient))\b", re.I), "Volksverhetzung"),
    # „voll ins gas getreten" ist Autofahren: es braucht ein Ziel davor oder
    # dahinter, und getreten/gestiegen hebt es auf.
    (re.compile(r"\b(?:" + _GRUPPE + r"\s+(?:\w+\s+){0,2}|gehör\w*\s+(?:\w+\s+)?|"
                r"(?:euch|dich|alle|die|geh|geht)\s+)ins gas\b"
                r"(?!\s+(?:getreten|treten|gestiegen|steigen|gegangen))", re.I), "Volksverhetzung"),
    (re.compile(r"\bins gas mit\s+(?:(?:den|allen|euch|dir|denen|diesen)\b|" + _GRUPPE + r"\b)", re.I), "Volksverhetzung"),
    # 1488 nur als Code: allein in der Zeile oder neben seinesgleichen. Bis
    # v5.35 zaehlte jede 1488, die nicht vor „euro" stand.
    (re.compile(r"^\W*14[/\-]?88\W*$|\b(?:heil|sieg|white|kamerad\w*|bruder|brüder)\W{1,3}14[/\-]?88\b|"
                r"\b14[/\-]?88\W{1,3}(?:heil|sieg|white|kamerad\w*|bruder|brüder|88|ss)\b", re.I), "Volksverhetzung"),
    (re.compile(r"\b(?:kys|kill\s*yourself|bring dich um|geh sterben|häng dich auf|haeng dich auf)\b(?!\s*\d)", re.I), "Suizid-Aufforderung"),
    # „ich finde dich toll" ist ein Lob. Eine Drohung ist es am Satzende oder
    # mit „noch/schon/überall" — nicht vor einem Eigenschaftswort.
    (re.compile(r"\b(?:ich (?:weiß|weiss) wo du wohnst|ich finde (?:deine familie|dich"
                r"(?=\s*(?:(?:schon|noch|bald|überall|eh|sowieso)\s*)*(?:$|[.!,;]|und dann\b)))"
                r"|ich stech(?:e)? dich ab|ich bring(?:e)? dich um(?!\s*\d)|ich schlag(?:e)? dich krankenhausreif)", re.I), "Drohung"),
]


def _sentinel_screen(text):
    """→ (kategorie, detail) bei Hard-Verstoß, sonst None. Kategorien:
    'DOXXING' | 'HATE' | 'DROHUNG'. Wird VOR Banned-Words/KI geprüft."""
    if os.getenv("SENTINEL_SHIELD", "1") not in ("1", "true"):
        return None
    raw = (text or "").strip()
    if len(raw) < 3:
        return None
    norm = _shield_normalize(raw)
    for rx, what in _SHIELD_DOXX:
        if rx.search(raw) or rx.search(norm):
            return ("DOXXING", what)
    for rx, what in _SHIELD_HATE:
        if rx.search(raw) or rx.search(norm):
            return ("HATE" if what == "Volksverhetzung" else "DROHUNG", what)
    return None
