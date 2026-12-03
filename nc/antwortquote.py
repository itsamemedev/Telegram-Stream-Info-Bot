"""nc.antwortquote — v5.14: wie oft antwortet AZRAEL, wenn man ihn anspricht?

DER ANLASS (03.12.)
  „reagiert nicht mehr auf die Chats von Twitch, Kick und YouTube". Im Log
  stand der Grund — „LLM-Stundenbudget verbraucht (30/30)" —, aber nur als
  gedrosselte Warnung zwischen tausend anderen Zeilen, und NICHTS sagte, dass
  in drei Stunden niemand eine Antwort bekommen hatte. Eine Bevorzugung, die
  nicht gezaehlt wird, ist eine Behauptung (CLAUDE.md, W196); eine Antwort,
  deren Ausbleiben nicht gezaehlt wird, auch.

DIE ZAEHLUNG
  Je Ansprache ein Eintrag (Plattform, Zeit, Ausgang): beantwortet, oder
  verworfen mit Grund (Budget, Absage, Fehler, Shield). Der Waechter (brain,
  AzraelAgent) liest `lage()` und schlaegt an, wenn im Fenster mehrfach
  gefragt und nie geantwortet wurde. Die Bremse (Cooldown je Plattform) ist
  KEIN Ausgang: wer im Cooldown fragt, wurde nie „angesprochen" gezaehlt.

Bot-frei, ohne Uhr: die Zeit kommt vom Aufrufer.
"""

import collections
import threading

FENSTER_S = 1800.0
_EINTRAEGE = collections.deque(maxlen=500)     # (t, plattform, ausgang, grund)
_SPERRE = threading.Lock()
AUSGAENGE = ("beantwortet", "verworfen")


def kurz(fehler) -> str:
    """Fehlertext -> Grundklasse fuer die Zaehlung. Der volle Text steht im
    Log; der Waechter braucht die KLASSE, sonst zaehlt „Budget (30/30)" und
    „Budget (31/30)" als zwei verschiedene Gruende."""
    f = str(fehler or "").lower()
    if not f:
        return "leer"
    for schluessel, klasse in (("budget", "budget"), ("deckel", "budget"),
                               ("bremse", "bremse"), ("shield", "shield"),
                               ("lesend", "nur lesend"), ("absage", "absage"),
                               ("cannot assist", "absage"), ("offline", "offline"),
                               ("timeout", "zeitueberschreitung"),
                               ("zeit", "zeitueberschreitung")):
        if schluessel in f:
            return klasse
    return "fehler"


def zaehlen(plattform, ausgang, jetzt, grund=""):
    """Eine Ansprache und ihr Ausgang."""
    if ausgang not in AUSGAENGE:
        raise ValueError(ausgang)
    with _SPERRE:
        _EINTRAEGE.append((float(jetzt), str(plattform or "?"), ausgang,
                           kurz(grund) if ausgang == "verworfen" else ""))


def lage(jetzt, fenster_s=FENSTER_S) -> dict:
    """-> {"gefragt", "beantwortet", "verworfen", "gruende": {grund: n},
    "je_plattform": {p: {"gefragt", "beantwortet"}}} im Fenster."""
    grenze = float(jetzt) - float(fenster_s)
    with _SPERRE:
        im = [e for e in _EINTRAEGE if e[0] >= grenze]
    aus = {"gefragt": len(im), "beantwortet": 0, "verworfen": 0, "gruende": {},
           "je_plattform": {}}
    for _t, p, ausgang, grund in im:
        aus[ausgang] += 1
        jp = aus["je_plattform"].setdefault(p, {"gefragt": 0, "beantwortet": 0})
        jp["gefragt"] += 1
        if ausgang == "beantwortet":
            jp["beantwortet"] += 1
        else:
            k = grund or "unbekannt"
            aus["gruende"][k] = aus["gruende"].get(k, 0) + 1
    return aus


def stumme(l, mindestens=3) -> list:
    """-> [(plattform, gefragt)] — dort angesprochen, nie geantwortet.

    v5.15: herausgeloest, weil das Panel „Sendung · live" der Übersicht
    dieselbe Frage stellt wie der Waechter. Zwei Zaehlungen derselben Sache
    zaehlen frueher oder spaeter verschieden."""
    return [(p, jp["gefragt"]) for p, jp in sorted((l.get("je_plattform") or {}).items())
            if jp.get("gefragt", 0) >= mindestens and not jp.get("beantwortet")]


def befund(l, mindestens=3):
    """-> None oder (schwere, text) — auf einer Plattform gefragt, nie geantwortet.

    Je Plattform, nicht gesamt: antwortet AZRAEL auf Kick und auf Twitch nie,
    waere eine Gesamtquote von 60 % ein gruenes Licht ueber einem toten Chat."""
    tot = ["%s (%d-mal)" % pg for pg in stumme(l, mindestens)]
    erg = None
    if tot:
        haupt = sorted((l.get("gruende") or {}).items(), key=lambda kv: -kv[1])[:2]
        warum = ", ".join("%s (%d)" % kv for kv in haupt) or "Grund unbekannt"
        erg = ("warn", "AZRAEL wurde angesprochen und hat nicht geantwortet: %s — %s"
               % (", ".join(tot), warum))
    return erg


def leeren():
    with _SPERRE:
        _EINTRAEGE.clear()
