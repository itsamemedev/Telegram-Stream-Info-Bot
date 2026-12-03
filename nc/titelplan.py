"""nc.titelplan — v5.14: der Living-Title auf Kick, Twitch UND YouTube.

DER ANLASS
  Der Betreiber am 03.12.: „Twitch und YouTube haben noch nicht die selben
  Funktionen wie Kick." Der Living-Title (F89) und der Pausentitel der
  24/7-Sendung (v5.13) setzten nur den Kick-Titel, obwohl `_channel_set_all`
  alle drei Plattformen kann. Wer auf Twitch oder YouTube zusah, las den
  Titel vom Sendestart — stundenlang.

WARUM EIN PLAN UND NICHT EINFACH DREI AUFRUFE
  Die Plattformen kosten verschieden. Kick und Twitch nehmen eine Titel-
  aenderung je Minute klaglos; YouTube zieht fuer `videos.update` 50 Einheiten
  vom Tageskontingent (10 000) ab, dazu je eine fuer die beiden Leseaufrufe.
  Ein Living-Title alle fuenf Minuten waeren 288 Aenderungen am Tag, 15 000
  Einheiten — das Kontingent waere am Nachmittag leer, und mit ihm die
  Chat-Abfrage und der Restream-Schluessel. Deshalb je Plattform ein
  Mindestabstand; YouTube bekommt standardmaessig 30 Minuten (48 Aenderungen,
  rund 2 500 Einheiten am Tag).

  Auch ein FEHLSCHLAG kostet: ohne aktiven YouTube-Broadcast fragt jeder
  Versuch trotzdem liveBroadcasts.list ab. Deshalb wartet ein gescheiterter
  Versuch `WIEDERHOLEN_S`, auf YouTube zehn Minuten.

Bot-frei und ohne Uhr: `jetzt` kommt vom Aufrufer.
"""

import logging
import os

log = logging.getLogger("TikTokBot")

PLATTFORMEN = ("kick", "twitch", "youtube")
# (Plattform, env-Name, Mindestabstand in s, Wartezeit nach Fehlschlag in s).
# Als Literal-Tupel auf Modul-Ebene: tools/gen_env_example.py loest die
# env-Namen nur aus einer solchen Liste auf (W99) — ein zusammengesetzter
# Name fiele aus der Vorlage.
TAKTE = (("kick", "LIVING_TITLE_KICK_ABSTAND_S", 60.0, 120.0),
         ("twitch", "LIVING_TITLE_TWITCH_ABSTAND_S", 60.0, 120.0),
         ("youtube", "LIVING_TITLE_YOUTUBE_ABSTAND_S", 1800.0, 600.0))

_GEMELDET = set()


def _unlesbar_melden(name, roh, vorgabe):
    """Ein Tippfehler in der .env („30min") faellt auf die Vorgabe zurueck —
    das sagt der Bot, einmal je Wert. Still haette der Betreiber einen Takt
    gesetzt, der nie galt (dieselbe Klasse wie W99)."""
    if (name, roh) not in _GEMELDET:
        _GEMELDET.add((name, roh))
        log.warning("%s=%r ist keine Zahl in Sekunden — es gilt die Vorgabe %.0f s.",
                    name, roh, vorgabe)


def gewaehlt() -> tuple:
    """LIVING_TITLE_PLATTFORMEN (Vorgabe: alle drei) — als Funktion gelesen,
    nie als Modul-Konstante (.env kommt spaeter, CLAUDE.md)."""
    roh = (os.getenv("LIVING_TITLE_PLATTFORMEN", "kick,twitch,youtube") or "").lower()
    teile = [t.strip() for t in roh.replace(";", ",").split(",")]
    return tuple(p for p in PLATTFORMEN if p in teile)


def abstand(plattform) -> float:
    """Mindestabstand zweier Titelaenderungen; ein unlesbarer Wert faellt auf
    die Vorgabe, nie auf null (null hiesse: jede Minute, auch auf YouTube)."""
    for p, name, vorgabe, _w in TAKTE:
        if p != plattform:
            continue
        roh = (os.getenv(name, "") or "").strip()
        try:
            return max(30.0, float(roh)) if roh else vorgabe
        except ValueError:
            _unlesbar_melden(name, roh, vorgabe)
            return vorgabe
    return 60.0


def wiederholen(plattform) -> float:
    for p, _n, _a, warten in TAKTE:
        if p == plattform:
            return warten
    return 120.0


class Plan:
    """Merkt je Plattform den gesetzten Titel und wann. -> wer jetzt dran ist."""

    def __init__(self):
        self.gesetzt = {}       # plattform -> (titel, zeit)
        self.versuch = {}       # plattform -> Zeit des letzten Fehlschlags

    def faellig(self, titel, jetzt, plattformen) -> list:
        """Plattformen, deren Titel abweicht und deren Abstand um ist."""
        aus = []
        for p in plattformen:
            alt = self.gesetzt.get(p)
            if alt and alt[0] == titel:
                continue
            if alt and jetzt - alt[1] < abstand(p):
                continue
            v = self.versuch.get(p)
            if v is not None and jetzt - v < wiederholen(p):
                continue
            aus.append(p)
        return aus

    def gemerkt(self, plattform, titel, jetzt):
        self.gesetzt[plattform] = (titel, float(jetzt))
        self.versuch.pop(plattform, None)

    def gescheitert(self, plattform, jetzt):
        self.versuch[plattform] = float(jetzt)

    def vergessen(self):
        """Neue Sendung: alles wieder faellig."""
        self.gesetzt.clear()
        self.versuch.clear()
