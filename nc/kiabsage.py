"""nc.kiabsage — v5.13.1: eine Absage des Modells ist keine Antwort.

DAS FEHLERBILD (Log vom 03.12., 08:40)
  📺 Living-Title gesetzt: 🔴 @tettli7772 LIVE · I'm sorry, but I cannot
  assist with that request · 24/7 NIGHTCRAWLER

  Das Transkript enthielt „Vorwuerfe, Beleidigungen und Drohungen", ein
  Cloud-Modell lehnte die Zusammenfassung ab — und die Ablehnung stand als
  Kanaltitel auf Kick. Dieselbe Zeile haette AZRAEL als Live-Reaktion
  vorgelesen. Daneben zwei Titel, die keine sind: „Unverstaendlicher
  Gespraechsmitschnitt, kein klares Thema" und ein Thema mit sieben Woertern,
  wo der Auftrag fuenf verlangte.

DIE REGEL
  `ist_absage` erkennt die Floskeln, mit denen Modelle ablehnen (deutsch und
  englisch, am Anfang der Antwort — eine echte Antwort, die „leider" sagt,
  ist keine Absage). `thema` macht aus einer Modellantwort einen Titel oder
  sagt, warum nicht: leer, Absage, kein Thema. Wer etwas ablehnt, bekommt
  den alten Titel stehen gelassen, nicht den neuen Unsinn.

Bot-frei und ohne Netz: reine Textpruefung.
"""

import re

# Absagen beginnen mit der Floskel. Gemessen wird deshalb am ANFANG der
# Antwort (die ersten 80 Zeichen) — „Leider hat der Streamer recht" ist eine
# Reaktion, keine Absage.
_ABSAGE = re.compile(
    r"^\W*(?:"
    r"i(?:'| a)?m sorry|i am sorry|sorry,? (?:but )?i|i apologi[sz]e|"
    r"i (?:can(?:'|no)t|can not|am unable to|'m unable to|am not able to|won'?t)\b|"
    r"(?:unfortunately,? )?i (?:can(?:'|no)t|am unable)|"
    r"as an ai\b|as a language model|"
    r"tut mir leid|es tut mir leid|entschuldigung,|"
    r"(?:leider )?(?:kann|darf) ich (?:(?:dabei|hier|das|dir|ihnen|bei)\s+)*(?:nicht|keine)|"
    r"ich kann (?:(?:dabei|hier|das|dir|ihnen|bei)\s+)*(?:nicht|keine)|"
    r"als (?:ki|sprachmodell|ki-modell)\b"
    r")",
    re.IGNORECASE)

# Antworten, die sagen, dass es kein Thema gibt — als Titel wertlos.
_KEIN_THEMA = re.compile(
    r"\b(?:unverst(?:ae|ä)ndlich\w*|kein(?:e|en)? (?:klares |erkennbares )?thema|"
    r"nicht erkennbar|unklar(?:es)? thema|keine angabe|no (?:clear )?topic|"
    r"unclear|unintelligible)\b",
    re.IGNORECASE)

MAX_WOERTER = 6
MAX_ZEICHEN = 60


def ist_absage(text) -> bool:
    """Lehnt das Modell ab? (Floskel am Anfang der Antwort)"""
    return bool(_ABSAGE.search(" ".join(str(text or "").split())[:80]))


def thema(text, max_woerter=MAX_WOERTER):
    """Modellantwort -> (titelthema, grund). grund ist None oder 'leer',
    'absage', 'kein_thema'; bei einem Grund ist das Thema leer."""
    t = " ".join(str(text or "").split()).strip(" \"'.„“”«»")
    grund = None
    if not t:
        grund = "leer"
    elif ist_absage(t):
        grund = "absage"
    elif _KEIN_THEMA.search(t):
        grund = "kein_thema"
    if grund:
        # Der Grund geht an den Aufrufer, der ihn meldet (Living-Title:
        # gedrosselt mit Wortlaut) und den alten Titel stehen laesst.
        t = ""
    else:
        woerter = t.split()
        if len(woerter) > max_woerter:
            t = " ".join(woerter[:max_woerter])
        t = t[:MAX_ZEICHEN].rstrip(",;:-–— ")
    return t, grund
