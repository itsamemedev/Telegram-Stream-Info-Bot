"""nc.chatweg — v5.36-W24: EIN Weg fuer jede Zeile aus den drei eigenen Chats.

Kick, Twitch und YouTube hatten bis v5.35 je eine eigene Fassung derselben
Kette, und sie wichen an acht Stellen voneinander ab (docs/CHANGELOG.md,
5.36.0). Hier steht sie einmal:

    schon gesehen? → eigene Zeile? → Moderation → Anzeige → Hype
      → Befehl | AZRAEL | KI-Einstufung

Zwei Regeln tragen den Rest.

**Der Leser wartet auf niemanden.** Entschieden wird sofort und ohne Netz,
ausgefuehrt wird in einer eigenen Aufgabe. Bis v5.35 wartete der Twitch-Leser
auf AZRAELs Antwort: 45 s Rechenzeit, kein PONG, Twitch trennte, der Chat war
50 s blind, und die fertige Antwort ging ins Leere.

**Moderiert wird vor der Anzeige.** Bis v5.35 lief jede Zeile zuerst ins
Sendebild und wurde danach geprueft — Hetze stand also im Stream, waehrend ihr
Verfasser schon in der Auszeit sass. Ebenso Befehle: „!ask <Beleidigung>"
bekam auf Twitch und YouTube eine Antwort statt einer Auszeit.

Bot-frei: was der Bot kann, kommt als Haken herein (`Haken`).
"""

import asyncio
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Optional

from nc import ausspruch, hausrecht

VORHER_S = 2.0       # so viel darf eine Zeile aelter sein als die Verbindung
# So lange nach dem Verbinden kann ueberhaupt Verlauf kommen. Ohne die Grenze
# machte eine vorgehende Serveruhr den Chat fuer genau diese Zeit blind.
VERLAUF_S = 60.0


def epoche(iso) -> float:
    """Zeitangabe einer Plattform („2026-12-24T18:03:11.123456Z") als
    Epochensekunden, 0.0 wenn sie fehlt oder unlesbar ist (= unbekannt).

    Auch „0001-01-01T00:00:00Z" ist unbekannt: so schreiben manche Dienste
    „kein Wert", und als Zahl gelesen waere jede Zeile uralt (`frisch`)."""
    try:
        return max(0.0, datetime.fromisoformat(str(iso or "")).timestamp())
    except (ValueError, OverflowError):
        return 0.0


@dataclass
class Nachricht:
    plattform: str
    name: str
    text: str
    uid: str = ""
    rollen: frozenset = frozenset()
    kennung: str = ""
    geschrieben: float = 0.0          # Epochensekunden, 0 = unbekannt
    klar: Optional[str] = None        # Text ohne Emotes, wenn bekannt


@dataclass
class Kanal:
    """Was auf dieser Plattform gerade geht. Alles async, alles -> (ok, grund);
    None heisst: hier nicht moeglich (nur lesend, nicht verbunden)."""
    senden: Optional[Callable] = None       # (text)
    auszeit: Optional[Callable] = None      # (nachricht, minuten, grund)
    loeschen: Optional[Callable] = None     # (nachricht)
    auszeit_raeumt: bool = False            # die Auszeit entfernt die Zeilen selbst
    nick: str = ""
    seit: float = 0.0                       # Verbindungsbeginn (Epochensekunden)


@dataclass
class Haken:
    moderator: Callable                     # -> Objekt mit cfg und stats, oder None
    ausgenommen: Callable                   # (rollen, cfg) -> bool
    eigenes: Callable                       # -> (erlaubte Domains/Namen, eigene Einladungen)
    warnen_zuerst: Callable                 # (cfg) -> bool
    anzeigen: Callable                      # async (plattform, name, text)
    protokoll: Callable                     # (art, akteur, text, meta)
    melden: Callable                        # (plattform, wer, grund, was)
    hype: Callable                          # (plattform, name, text)
    ist_befehl: Callable                    # (text) -> bool
    befehl: Callable                        # async (nachricht)
    azrael: Callable                        # (nachricht, kanal) -> 'antwortet'|'schweigt'|''
    einstufen: Callable                     # async (nachricht, kanal, fragen)
    starten: Callable                       # (coro, name)
    uhr: Callable = time.monotonic
    zeit: Callable = time.time


@dataclass
class Chatweg:
    h: Haken
    buch: Any = field(default_factory=hausrecht.Buch)
    echo: Any = field(default_factory=hausrecht.Echo)
    gesehen: Any = field(default_factory=hausrecht.Gesehen)
    verlauf: dict = field(default_factory=dict)

    def frisch(self, bereich, kennung, geschrieben, seit) -> str:
        """"" oder warum diese Zeile nicht (mehr) zaehlt."""
        if not self.gesehen.neu(bereich, kennung):
            return "doppelt"
        if geschrieben and seit and geschrieben < seit - VORHER_S \
                and self.h.zeit() - seit < VERLAUF_S:
            return "verlauf"           # stand vor unserer Verbindung schon da
        return ""

    async def annehmen(self, n, k):
        """Eine Zeile verarbeiten. -> was daraus wurde (fuer Verträge und Log)."""
        alt = self.frisch(n.plattform, n.kennung, n.geschrieben, k.seit)
        if alt:
            return alt
        jetzt = self.h.uhr()
        if self.echo.ist_eigene(n.plattform, n.text, n.kennung, jetzt):
            await self.h.anzeigen(n.plattform, n.name, n.text)
            return "eigene"
        mod = self.h.moderator()
        if mod is not None:
            mod.stats["seen"] = mod.stats.get("seen", 0) + 1
        befund = self.pruefen(n, mod)
        if befund:
            entscheid = self.entscheiden(n, k, befund, mod.cfg)
            self.h.starten(self.durchsetzen(n, k, befund, entscheid),
                           name="mod-%s" % n.plattform)
            return entscheid.was
        await self.h.anzeigen(n.plattform, n.name, n.text)
        if self.h.ist_befehl(n.text):
            self.h.starten(self.h.befehl(n), name="befehl-%s" % n.plattform)
            return "befehl"
        self.h.hype(n.plattform, n.name, n.text)
        angesprochen = self.h.azrael(n, k)
        if angesprochen != "antwortet":
            # In der Bremse („schweigt") nur noch auf Toxisches sehen: eine
            # Auto-Antwort auf die Frage umginge sie.
            self.h.starten(self.h.einstufen(n, k, not angesprochen),
                           name="ki-einstufen-%s" % n.plattform)
        return angesprochen or "gelesen"

    # ── Moderation ───────────────────────────────────────────────────────

    def geschuetzt(self, n, mod) -> bool:
        return mod is None or not mod.cfg.get("auto_moderate") \
            or self.h.ausgenommen(n.rollen, mod.cfg)

    def pruefen(self, n, mod):
        if self.geschuetzt(n, mod):
            return None
        erlaubt, einladungen = self.h.eigenes()
        return hausrecht.pruefen(
            n.text, cfg=mod.cfg, erlaubt=erlaubt, einladungen=einladungen,
            verlauf=self.verlauf, wer=self.wer(n), jetzt=self.h.uhr(), klar=n.klar)

    @staticmethod
    def wer(n):
        return hausrecht.Buch.schluessel(n.plattform, n.uid, n.name)

    def entscheiden(self, n, k, befund, cfg):
        return self.buch.entscheiden(
            self.wer(n), befund.hart, kappe=cfg.get("auto_timeout_max_min") or 10,
            jetzt=self.h.uhr(), steigern=bool(cfg.get("escalate", True)),
            alter=(self.h.zeit() - n.geschrieben) if n.geschrieben else 0.0,
            warnen=k.senden is not None and self.h.warnen_zuerst(cfg))

    async def ki_verstoss(self, n, k, wert):
        """Die KI haelt die Zeile fuer toxisch. -> True, wenn durchgegriffen."""
        mod = self.h.moderator()
        if self.geschuetzt(n, mod):
            return False
        befund = hausrecht.Befund("toxisch", "KI-Einstufung %.2f" % wert, True, True)
        return await self.durchsetzen(n, k, befund, self.entscheiden(n, k, befund, mod.cfg))

    async def durchsetzen(self, n, k, befund, entscheid):
        """Fuehrt den Entscheid aus und bucht, was WIRKLICH geschah."""
        mod = self.h.moderator()
        weg = befund.loeschen and k.loeschen is not None and bool(mod.cfg.get("loeschen", True))
        if entscheid.was in ("schonfrist", "laeuft", "pause"):
            # Kein neuer Verstoss — stehen bleiben soll die Zeile trotzdem nicht,
            # gerade wenn die Auszeit nicht greift.
            if weg and not (entscheid.was == "laeuft" and k.auszeit_raeumt) \
                    and await self._loeschen(n, k):
                self._buchen("delete", n, befund, {"geloescht": True})
            return False
        if entscheid.was == "verwarnen":
            (ok, grund), geloescht = await asyncio.gather(
                k.senden(hausrecht.warntext(ausspruch.anzeigename(n.name), befund)), self._loeschen(n, k, weg))
            self._buchen("warn", n, befund, {"geloescht": geloescht},
                         note="" if ok else "Verwarnung nicht zugestellt: %s" % grund)
            return True
        if k.auszeit is None:
            self.buch.gescheitert(self.wer(n), self.h.uhr())
            self._buchen("flag", n, befund, {"geloescht": await self._loeschen(n, k, weg)},
                         note="erkannt, kein Durchgreifen (nur lesend verbunden)")
            return False
        (ok, grund), geloescht = await asyncio.gather(
            k.auszeit(n, entscheid.minuten, hausrecht.grundtext(befund)),
            self._loeschen(n, k, weg and not k.auszeit_raeumt))
        if not ok:
            self.buch.gescheitert(self.wer(n), self.h.uhr())
            self.h.melden(n.plattform, n.name, grund, "auszeit")
        self._buchen("timeout" if ok else "flag", n, befund,
                     {"min": entscheid.minuten, "geloescht": geloescht or (ok and k.auszeit_raeumt)},
                     note="" if ok else "Auszeit greift nicht: %s" % grund)
        return ok

    async def _loeschen(self, n, k, soll=True):
        # Ohne Kennung nie: Twitch versteht einen Loeschaufruf ohne message_id
        # als „den ganzen Chat leeren".
        if not soll or not n.kennung:
            return False
        ok, grund = await k.loeschen(n)
        if not ok:
            self.h.melden(n.plattform, n.name, grund, "loeschen")
        return ok

    AKTEUR = {"DOXXING": "sentinel-shield", "HATE": "sentinel-shield",
              "DROHUNG": "sentinel-shield", "banned": "filter", "toxisch": "ai"}

    def _buchen(self, art, n, befund, extra, note=""):
        """`actor` und `platform` liest nc/modstats.py, `cat`/`what` das
        Shield-Panel."""
        meta = {"user": n.name, "cat": befund.art, "what": befund.was, "reason": befund.was,
                "platform": n.plattform}
        if n.uid:
            meta["uid"] = str(n.uid)
        meta.update({s: w for s, w in extra.items() if w})
        if note:
            meta["note"] = str(note)[:200]
        if art in ("warn", "timeout", "delete"):
            mod = self.h.moderator()
            mod.stats["moderated"] = mod.stats.get("moderated", 0) + 1
        self.h.protokoll(art, self.AKTEUR.get(befund.art, "auto-mod-%s" % n.plattform), n.text, meta)
