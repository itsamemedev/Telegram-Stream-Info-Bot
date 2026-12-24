"""nc.twitchirc — v5.36-W24: die Twitch-Chatleitung (IRC ueber TLS).

Bis v5.35 stand das Protokoll mitten in `bot._twitch_chat_loop`, und fuenf
Dinge davon stimmten nicht (gemessen gegen einen nachgebauten Twitch-Server):

* Gesendet hiess „in den Socket geschrieben". Twitch lehnt eine Zeile aber mit
  einem NOTICE ab (nur Follower, gesperrt, doppelt, zu schnell) — der Bot
  buchte sie als beantwortet. Eine angenommene Zeile bestaetigt Twitch mit
  USERSTATE; darauf wartet `senden()` jetzt.
* „verbunden" stand im Deck, sobald der Socket offen war. Eine abgelehnte
  Anmeldung („Login authentication failed") wurde ueberlesen, und die
  Neuverbindung lief im Fuenf-Sekunden-Takt gegen dasselbe kaputte Token.
  Verbunden ist jetzt, wer 001 bekommen hat.
* RECONNECT („dieser Server geht gleich weg") wurde ignoriert.
* „:) hallo" kam als „) hallo" an, `/me winkt` als Steuerzeichen mit ACTION,
  und Tags blieben maskiert („Anna\\sLena").
* Der Name fuer die Auszeit war der Anzeigename; bei koreanischen und
  japanischen Konten ist das nicht der Anmeldename, und Helix antwortete 400.

Bot-frei: Token, Kanal und Verarbeitung kommen vom Aufrufer.
"""

import asyncio
import re
import ssl
import time

from nc import modheuristics
from nc.envnum import ziffern

HOST, PORT = "irc.chat.twitch.tv", 6697
STILLE_S = 420.0            # Twitch pingt alle ~5 min
ANMELDUNG_S = 20.0
BESTAETIGUNG_S = 8.0
ZEILE_MAX = 450             # Twitch nimmt 500 Zeichen, „@name " kommt davor


class Umzug(ConnectionError):
    """Twitch bittet um eine neue Verbindung (RECONNECT) — keine Stoerung."""


class AnmeldungAbgelehnt(ConnectionError):
    """Das Token gilt nicht (mehr)."""


class Abgelehnt(RuntimeError):
    """Twitch hat die Zeile nicht angenommen."""


# ── Zerlegen ─────────────────────────────────────────────────────────────
_TAG_ZEICHEN = {"s": " ", ":": ";", "\\": "\\", "r": "\r", "n": "\n"}


def _tagwert(roh):
    return re.sub(r"\\(.?)", lambda m: _TAG_ZEICHEN.get(m.group(1), m.group(1)), roh)


def zerlegen(zeile):
    """-> {"tags", "quelle", "nick", "befehl", "parameter", "text"}.

    `text` ist der letzte Parameter hinter „ :" — genau EIN Doppelpunkt gehoert
    dem Protokoll, alles danach dem Zuschauer."""
    tags, quelle = {}, ""
    rest = zeile.rstrip("\r\n")
    if rest.startswith("@"):
        roh, _, rest = rest[1:].partition(" ")
        tags = {s: _tagwert(w) for s, _, w in (kv.partition("=") for kv in roh.split(";")) if s}
    if rest.startswith(":"):
        quelle, _, rest = rest[1:].partition(" ")
    kopf, trenner, text = rest.partition(" :")
    parameter = kopf.split()
    befehl = parameter.pop(0).upper() if parameter else ""
    return {"tags": tags, "quelle": quelle, "nick": quelle.split("!", 1)[0], "befehl": befehl,
            "parameter": parameter, "text": text if trenner else ""}


def _ohne_emotes(text, angabe):
    """Der Text ohne Twitch-Emotes. Das Tag nennt Codepunkt-Bereiche:
    „25:0-4,12-16/1902:6-10"."""
    weg = set()
    for gruppe in (angabe or "").split("/"):
        for bereich in gruppe.partition(":")[2].split(","):
            a, _, b = bereich.partition("-")
            if ziffern(a, 5) and ziffern(b, 5):
                weg.update(range(int(a), min(int(b), len(text)) + 1))
    return " ".join("".join(" " if i in weg else z for i, z in enumerate(text)).split())


def nachricht(z):
    """PRIVMSG -> Felder einer Chatzeile (nc.chatweg.Nachricht)."""
    tags, text = z["tags"], z["text"]
    if text.startswith("\x01ACTION "):
        text = text[8:].rstrip("\x01")       # /me — die Emote-Bereiche zaehlen ab hier
    ms = tags.get("tmi-sent-ts") or ""
    return {"name": tags.get("display-name") or z["nick"] or "?", "text": text,
            "uid": tags.get("user-id") or "", "kennung": tags.get("id") or "",
            "rollen": frozenset(modheuristics.twitch_roles(tags)),
            "geschrieben": int(ms) / 1000.0 if ziffern(ms, 15) else 0.0,
            "klar": _ohne_emotes(text, tags.get("emotes"))}


# ── Was eine Ablehnung bedeutet ──────────────────────────────────────────
ABLEHNUNGEN = {
    "msg_banned": "das Bot-Konto ist in diesem Chat gesperrt",
    "msg_timedout": "das Bot-Konto hat in diesem Chat gerade eine Auszeit",
    "msg_followersonly": "der Chat ist im Nur-Follower-Modus",
    "msg_followersonly_followed": "der Chat ist im Nur-Follower-Modus, das Bot-Konto folgt noch nicht lange genug",
    "msg_followersonly_zero": "der Chat ist im Nur-Follower-Modus",
    "msg_subsonly": "der Chat ist im Nur-Abo-Modus",
    "msg_emoteonly": "der Chat ist im Nur-Emote-Modus",
    "msg_slowmode": "der Chat ist im langsamen Modus",
    "msg_r9k": "der Chat laesst nur einmalige Nachrichten zu",
    "msg_duplicate": "dieselbe Zeile kam binnen 30 s schon einmal",
    "msg_ratelimit": "zu viele Zeilen in kurzer Zeit",
    "msg_rejected": "AutoMod haelt die Zeile zur Pruefung zurueck",
    "msg_rejected_mandatory": "AutoMod hat die Zeile abgelehnt",
    "msg_verified_email": "das Bot-Konto braucht eine bestaetigte E-Mail-Adresse",
    "msg_requires_verified_phone_number": "das Bot-Konto braucht eine bestaetigte Telefonnummer",
    "msg_channel_suspended": "der Kanal ist gesperrt oder existiert nicht",
}


class Leitung:
    """Eine Verbindung: anmelden, lesen, senden mit Bestaetigung."""

    def __init__(self, reader, writer, kanal):
        self._r, self._w = reader, writer
        self.kanal = kanal
        self._quittung = None
        self._sperre = asyncio.Lock()

    @classmethod
    async def oeffnen(cls, kanal, host=HOST, port=PORT):
        r, w = await asyncio.wait_for(
            asyncio.open_connection(host, port, ssl=ssl.create_default_context()), 20)
        return cls(r, w, kanal)

    async def _schreiben(self, zeile):
        # Ein Zeilenumbruch im Text waere ein zweiter IRC-Befehl.
        self._w.write((" ".join(zeile.splitlines()) + "\r\n").encode("utf-8"))
        await self._w.drain()

    async def anmelden(self, token, nick):
        """Meldet an und wartet auf 001. Ohne Token anonym (nur lesend)."""
        await self._schreiben("CAP REQ :twitch.tv/tags twitch.tv/commands")
        if token:
            await self._schreiben("PASS " + (token if token.startswith("oauth:") else "oauth:" + token))
        await self._schreiben("NICK " + nick)

        async def warten():
            while True:
                z = await self._lesen()
                if z["befehl"] == "001":
                    return
        try:
            await asyncio.wait_for(warten(), ANMELDUNG_S)
        except asyncio.TimeoutError:
            raise ConnectionError("Twitch bestaetigt die Anmeldung nicht") from None
        await self._schreiben("JOIN #" + self.kanal)

    async def _lesen(self):
        while True:
            try:
                roh = await asyncio.wait_for(self._r.readline(), STILLE_S)
            except asyncio.TimeoutError:
                raise ConnectionError("seit %.0f s kein Lebenszeichen von Twitch" % STILLE_S) from None
            if not roh:
                raise ConnectionError("Twitch hat die Verbindung geschlossen")
            z = zerlegen(roh.decode("utf-8", "replace"))
            b = z["befehl"]
            if b == "PING":
                await self._schreiben("PONG :" + (z["text"] or " ".join(z["parameter"])))
            elif b == "RECONNECT":
                raise Umzug("Twitch bittet um eine neue Verbindung")
            elif b == "NOTICE":
                self._notiz(z)
                return z
            elif b == "USERSTATE":
                self._quittieren(None)
            elif b:
                return z

    def _notiz(self, z):
        kennung, text = z["tags"].get("msg-id") or "", z["text"]
        if not kennung and re.search(r"authentication failed|improperly formatted auth|login unsuccessful",
                                     text, re.I):
            raise AnmeldungAbgelehnt(text)
        if kennung.startswith("msg_"):
            self._quittieren(Abgelehnt(ABLEHNUNGEN.get(kennung) or text or kennung))

    def _quittieren(self, fehler):
        q = self._quittung
        if q is not None and not q.done():
            q.set_result(fehler)

    async def zeilen(self):
        """Alles, was den Bot angeht: PRIVMSG, USERNOTICE, NOTICE."""
        while True:
            z = await self._lesen()
            if z["befehl"] in ("PRIVMSG", "USERNOTICE", "NOTICE"):
                yield z

    async def senden(self, text):
        """Schreibt eine Zeile und wartet auf Twitchs Antwort. Eine Zeile zur
        Zeit: NOTICE und USERSTATE nennen nicht, welche sie meinen. Nur aus
        einer eigenen Aufgabe rufen — die Quittung liest der Leser."""
        async with self._sperre:
            if self._w.is_closing():
                raise ConnectionError("Twitch-Verbindung ist zu")
            self._quittung = asyncio.get_running_loop().create_future()
            try:
                await self._schreiben("PRIVMSG #%s :%s" % (self.kanal, str(text)[:ZEILE_MAX]))
                fehler = await asyncio.wait_for(self._quittung, BESTAETIGUNG_S)
            except asyncio.TimeoutError:
                raise Abgelehnt("Twitch hat die Zeile nicht bestaetigt") from None
            finally:
                self._quittung = None
            if fehler is not None:
                raise fehler

    def schliessen(self):
        self._quittieren(ConnectionError("Twitch-Verbindung getrennt"))
        self._w.close()


class Anmeldewacht:
    """Wie oft das Token hintereinander abgelehnt wurde — und was daraus folgt.

    Beim ersten Mal ist es meist abgelaufen: frisch holen, sofort noch einmal.
    Danach eine Viertelstunde nur lesend: der Chat bleibt im Sendebild und
    unter Aufsicht, statt alle fuenf Sekunden an derselben Tuer zu klopfen."""

    RUHE_S = 900.0

    def __init__(self, uhr=time.monotonic):
        self._uhr, self.folge, self._bis = uhr, 0, 0.0

    def abgelehnt(self) -> str:
        """-> 'nochmal' oder 'lesend'."""
        self.folge += 1
        if self.folge < 2:
            return "nochmal"
        self._bis = self._uhr() + self.RUHE_S
        return "lesend"

    def nur_lesend(self) -> bool:
        return self._uhr() < self._bis

    def angenommen(self):
        self.folge, self._bis = 0, 0.0
