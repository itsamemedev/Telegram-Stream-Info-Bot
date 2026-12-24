"""nc.hausrecht — v5.36-W24: was im Chat ein Verstoss ist und was darauf folgt.

Bis v5.35 stand die Entscheidung dreimal: in `KickModerator._handle`, im
Twitch-Chat und im YouTube-Chat — und dreimal verschieden. Gemessen am echten
Prozess gegen nachgebaute Plattformen:

* Kick verhaengte fuer „heil hitler" sofort zehn Minuten, Twitch und YouTube
  verwarnten erst; Werbelinks sah nur Kick.
* Acht Zeilen Werbung in einer Sekunde: die erste brachte die Verwarnung, die
  zweite 0,12 s spaeter die Auszeit — niemand kann eine Verwarnung lesen, die
  noch unterwegs ist. YouTube bannte denselben Nutzer zweimal, je 200
  Kontingent-Einheiten.
* Scheiterte eine Auszeit (Kick 403), versuchte der Bot sie bei jeder weiteren
  Zeile wieder und sagte es niemandem.

Hier stehen jetzt drei Teile, alle ohne Netz und ohne Bot: `pruefen()` sagt,
was an einer Zeile falsch ist, `Buch` sagt, was daraus folgt, und `Echo` und
`Gesehen` erkennen eigene und doppelte Zeilen. Die Uhr kommt immer vom
Aufrufer.
"""

import collections
from typing import NamedTuple

from nc import admod, badwords, modheuristics, shield
from nc import i18n

VERJAEHRT_S = 3600.0      # danach beginnt die Leiter wieder bei der Verwarnung
FRIST_S = 8.0             # so lange gilt eine Zeile als „vor der Massnahme geschrieben"
PAUSE_S = 60.0            # nach einer gescheiterten Auszeit
ALTER_MAX_S = 30.0        # aelter ist eine Zeile nur bei falscher Uhr: dann zaehlt das Alter nicht
WARNUNGEN_JE_FENSTER = 4  # mehr oeffentliche Verwarnungen sind selbst Spam
WARN_FENSTER_S = 30.0


class Befund(NamedTuple):
    """Was an einer Zeile falsch ist. `hart`: ohne Verwarnung sofort die volle
    Auszeit. `loeschen`: die Zeile soll nicht stehen bleiben."""
    art: str
    was: str
    hart: bool
    loeschen: bool


class Entscheid(NamedTuple):
    """verwarnen | auszeit | schonfrist | laeuft | pause"""
    was: str
    minuten: int = 0


def pruefen(text, *, cfg, erlaubt=(), einladungen=(), verlauf=None, wer="",
            jetzt=0.0, klar=None):
    """-> Befund oder None. Reihenfolge: Doxxing/Hetze/Drohung, Sperrwoerter,
    Fremdwerbung, Heuristik (Grossschrift, Links, Erwaehnungen), Tempo.

    `klar`: der Text ohne Emotes, wenn die Plattform sie nennt (Twitch)."""
    c = (text or "").strip()
    if not c:
        return None
    hart = shield._sentinel_screen(c)
    if hart:
        return Befund(hart[0], hart[1], True, True)
    wort = badwords.treffer(c, cfg.get("banned_words") or ())
    if wort:
        return Befund("banned", wort, True, True)
    if not cfg.get("spam_filter"):
        return None
    if cfg.get("block_ads", True):
        werbung = admod.erkennen(c, erlaubt, einladungen)
        if werbung:
            return Befund("werbung", werbung, False, True)
    klar = modheuristics.ohne_emotes(c if klar is None else klar)
    grund = modheuristics.stateless_reason(
        klar, max_caps_ratio=float(cfg.get("max_caps_ratio", 0.7)),
        max_links=int(cfg.get("max_links", 2)),
        max_mentions=int(cfg.get("max_mentions", 8)))
    if grund:
        return Befund("spam", grund, False, False)
    if not wer or verlauf is None:
        return None
    fenster = float(cfg.get("flood_window_s", 7))
    zeilen = [(ts, z) for ts, z in verlauf.get(wer, ()) if jetzt - ts <= fenster]
    zeilen.append((jetzt, klar.lower()))
    verlauf[wer] = zeilen
    modheuristics.prune_history(verlauf, jetzt, fenster)
    grund = modheuristics.flood_reason([z for _ts, z in zeilen], klar.lower(),
                                       flood_max=int(cfg.get("flood_max", 5)))
    return Befund("spam", grund, False, False) if grund else None


class Buch:
    """Wer hat wann verstossen, und was lief zuletzt gegen ihn.

    Schluessel ist (Plattform, Kennung) — nicht der Name: der laesst sich
    aendern, und auf Twitch ist der Anzeigename bei koreanischen oder
    japanischen Konten nicht einmal der Anmeldename."""

    def __init__(self):
        self._eintraege = {}
        self._warnungen = {}

    @staticmethod
    def schluessel(plattform, kennung, name=""):
        return "%s:%s" % (plattform, str(kennung or "") or (name or "?").strip().lower())

    def entscheiden(self, wer, hart, *, kappe, jetzt, alter=0.0, warnen=True, steigern=True):
        """Bucht den Verstoss und sagt, was folgt.

        `alter`: Sekunden seit dem Schreiben der Zeile. Was vor der Verwarnung
        geschrieben wurde, ist kein zweiter Verstoss; was nach der Frist
        kommt, obwohl eine Auszeit laeuft, beweist, dass sie nicht (mehr)
        gilt — ein Moderator hat sie aufgehoben."""
        modheuristics.prune_infractions(self._eintraege, jetzt, VERJAEHRT_S)
        e = self._eintraege.setdefault(wer, {"n": 0, "ts": jetzt, "marke": None, "lage": "", "pause": 0.0})
        if jetzt < e["pause"]:
            return Entscheid("pause")
        alter = float(alter or 0.0)
        geschrieben = jetzt - (alter if 0.0 < alter <= ALTER_MAX_S else 0.0)
        if e["marke"] is not None and geschrieben < e["marke"] + FRIST_S:
            if e["lage"] == "auszeit":
                return Entscheid("laeuft")
            if not hart:
                return Entscheid("schonfrist")
        e["n"] += 1
        e["ts"] = e["marke"] = jetzt
        kappe = max(1, int(kappe or 1))
        if hart:
            e["lage"] = "auszeit"
            return Entscheid("auszeit", kappe)
        if not steigern:
            e["lage"] = "auszeit"
            return Entscheid("auszeit", min(kappe, 5))
        stufe, minuten = modheuristics.escalation_step(e["n"], cap=kappe, warn_first=bool(warnen))
        if stufe == "warn":
            if self._warnung_frei(wer.split(":", 1)[0], jetzt):
                e["lage"] = "verwarnt"
                return Entscheid("verwarnen")
            # Ein Ansturm: dreissig Konten, dreissig Verwarnungen, und der Bot
            # flutet den Chat selbst, bis die Plattform ihn ausbremst.
            minuten = 1
        e["lage"] = "auszeit"
        return Entscheid("auszeit", minuten)

    def gescheitert(self, wer, jetzt):
        """Die Auszeit griff nicht: eine Minute Ruhe, dann der naechste
        Versuch. Auf YouTube kostet jeder 200 Einheiten."""
        e = self._eintraege.get(wer)
        if e:
            e.update(marke=None, lage="", pause=jetzt + PAUSE_S)

    def _warnung_frei(self, plattform, jetzt):
        z = self._warnungen.setdefault(plattform, collections.deque(maxlen=WARNUNGEN_JE_FENSTER))
        if len(z) == WARNUNGEN_JE_FENSTER and jetzt - z[0] < WARN_FENSTER_S:
            return False
        z.append(jetzt)
        return True


class Echo:
    """Erkennt eigene Zeilen, die ueber den Chat zurueckkommen.

    Kick schickt dem Bot jede Zeile zurueck, die er selbst schreibt — unter dem
    Namen des Kanals. AZRAEL las seine Antwort als neue Frage und antwortete
    sich selbst. Der Name taugt nicht zur Erkennung (der Betreiber darf AZRAEL
    ansprechen), die Kennung allein auch nicht: die Zeile kann vor der Antwort
    auf den Sendeaufruf eintreffen. Also beides, und jede gesendete Zeile gilt
    genau einmal."""

    DAUER_S = 120.0

    def __init__(self):
        self._zeilen = collections.OrderedDict()     # (plattform, text) -> [zeiten]
        self._kennungen = collections.OrderedDict()  # (plattform, id) -> zeit

    @staticmethod
    def _form(text):
        return " ".join(str(text or "").split()).casefold()[:150]

    def senden(self, plattform, text, jetzt):
        """VOR dem Sendeaufruf rufen."""
        self._zeilen.setdefault((plattform, self._form(text)), []).append(jetzt)
        while len(self._zeilen) > 200:
            self._zeilen.popitem(last=False)

    def kennung(self, plattform, kennung, jetzt):
        if kennung:
            self._kennungen[(plattform, str(kennung))] = jetzt
            while len(self._kennungen) > 200:
                self._kennungen.popitem(last=False)

    def ist_eigene(self, plattform, text, kennung, jetzt) -> bool:
        k = (plattform, self._form(text))
        zeiten = [z for z in self._zeilen.get(k, ()) if jetzt - z <= self.DAUER_S]
        treffer = bool(zeiten)
        if zeiten[1:]:
            self._zeilen[k] = zeiten[1:]
        else:
            self._zeilen.pop(k, None)
        z = self._kennungen.pop((plattform, str(kennung or "")), None)
        return treffer or (z is not None and jetzt - z <= self.DAUER_S)


class Gesehen:
    """Kennungen, die schon da waren. Nach einer Neuverbindung liefert YouTube
    den juengsten Verlauf noch einmal, und Twitch stellt Ereignisse „mindestens
    einmal" zu."""

    def __init__(self, hoechstens=3000):
        self._k = collections.OrderedDict()
        self._max = hoechstens

    def neu(self, bereich, kennung) -> bool:
        if not kennung:
            return True
        k = (bereich, str(kennung))
        if k in self._k:
            return False
        self._k[k] = True
        while len(self._k) > self._max:
            self._k.popitem(last=False)
        return True


# ── Was der Zuschauer liest ──────────────────────────────────────────────

def _t(text):
    """In den Chat geht die eingestellte Sprache, nicht die der Anfrage, aus der
    diese Aufgabe zufaellig stammt (eine ContextVar vererbt sich an Tasks)."""
    return i18n.t(text, i18n.standard())


def _bitte(befund):
    """Ein Satz, der sagt, was zu lassen ist. Bis v5.35 stand dort der interne
    Grund: „@max bitte beachten: Repeat-Spam."."""
    if befund.art == "werbung":
        return _t("bitte keine Werbung für fremde Kanäle oder Seiten.")
    if befund.was == "CAPS-Spam":
        return _t("bitte nicht alles in Großbuchstaben.")
    if befund.was == "Link-Spam":
        return _t("bitte nicht so viele Links auf einmal.")
    if befund.was == "Mention-Spam":
        return _t("bitte nicht so viele Leute auf einmal markieren.")
    if befund.was == "Repeat-Spam":
        return _t("bitte nicht immer dasselbe schreiben.")
    if befund.was == "Flood":
        return _t("bitte etwas langsamer schreiben.")
    return _t("bitte halte dich an die Chat-Regeln.")


def warntext(name, befund) -> str:
    """Die oeffentliche Verwarnung, in der eingestellten Sprache."""
    return ("@%s %s %s" % (str(name).lstrip("@"), _bitte(befund),
                           _t("Beim nächsten Mal gibt es eine Auszeit.")))[:400]


def grundtext(befund) -> str:
    """Der Grund, den die Plattform zur Auszeit speichert. Das Sperrwort selbst
    steht nur im Protokoll — Twitch zeigt den Grund dem Betroffenen."""
    return "Auto-Mod: %s" % ("Sperrwort" if befund.art == "banned" else befund.was)
