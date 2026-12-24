"""nc.zielleitung — steht die Leitung zu JEDEM Ziel, und was kommt an?

v5.35-W23. Bis dahin hingen alle Ziele eines Restreams an einem Faden: der
`tee`-Muxer schreibt der Reihe nach, und klemmt eines, warten alle. Gemessen an
zwei Zielen: faellt die Leitung zu Twitch aus, steht zehn Sekunden spaeter auch
Kick, dann stirbt der Sender, und die Sendung kam 23 bis 25 s nach dem Ende des
Ausfalls zurueck — nach einem Ausfall von sieben Minuten erst, wenn die
Pruefschleife (120 s) das naechste Mal nachsah.

Seither haelt der `fifo`-Muxer jedes Ziel fuer sich und verbindet es selbst neu
(nc/restream_targets.py). Damit stirbt der Sender nicht mehr — und genau
deshalb braucht es dieses Modul: ein Prozess, der nicht stirbt, meldet auch
nichts mehr. Hier steht je Ziel, was los ist, aus zwei Quellen:

  - die Messung am Kernel (nc/tcpmessung.py): was ist bestaetigt, was staut
    sich, wann kam die letzte Bestaetigung. Sie sieht einen Ausfall nach
    Sekunden und eine zu enge Leitung sofort.
  - ffmpegs eigene Zeilen: WARUM es nicht geht („stream key rejected"). Ohne
    Messung sind sie die einzige Quelle.

Reine Buchfuehrung: kein Prozess, kein Netz, die Uhr kommt als Argument.
"""

import collections
import re

from nc.restream_util import url_host

VERBINDET, STEHT, ENG, WEG, AUS = "verbindet", "steht", "eng", "weg", "aus"

ANLAUF_S = 20.0          # so lange darf der erste Verbindungsaufbau dauern
STUMM_MS = 6000          # keine Bestaetigung so lange -> die Leitung ist weg
OHNE_S = 6.0             # kein Socket so lange -> weg (ein Neuaufbau dauert < 1 s)
LANG_S = 60.0            # ab hier ist es keine Stoerung mehr, sondern ein Ausfall
STAU_S = 4.0             # Rueckstand im Sendepuffer, ab dem die Leitung eng ist
STAU_FOLGE = 3           # … in so vielen Messungen hintereinander
ENG_RUHE_S = 180.0       # Abstand zwischen zwei Meldungen „zu eng"
FLATTERN_N, FLATTERN_S = 8, 90.0
MIN_SENDET = 100_000     # ab so vielen bestaetigten Bytes ist es ein Sendeweg

Ereignis = collections.namedtuple("Ereignis", "art ziel dauer_s grund versuche")

_STUFE = re.compile(r"^((?:\[[^\]\n]* @ 0x[0-9a-fA-F]+\] )*)"
                    r"\[(quiet|panic|fatal|error|warning|info|verbose|debug|trace)\] ")
_FIFO = re.compile(r"\[fifo @ (0x[0-9a-fA-F]+)\]")
_PORTS = {"rtmp": 1935, "rtmps": 443}


def url_port(url):
    schema, _, rest = str(url or "").partition("://")
    wirt = rest.split("/", 1)[0]
    nach = wirt.rsplit(":", 1)[1] if ":" in wirt else ""
    if re.fullmatch(r"[0-9]{1,5}", nach):
        return int(nach)
    return _PORTS.get(schema.lower(), 0)


class Zeilenfilter:
    """Der Sender laeuft auf `level+info`, weil der `fifo`-Muxer „wieder da" nur
    dort sagt. Alles andere auf dieser Stufe (x264-Bilanz, Strombeschreibung)
    draengte die eigentliche Fehlerzeile aus dem Auszug, an dem Diagnose und
    Ablauf-Erkennung haengen. Hier faellt es wieder heraus, und die Stufe
    verschwindet aus dem Text — der Auszug sieht aus wie vorher.

    `urls`: die Ziele dieses Senders. Der Redact-Pfad kennt einen Schluessel nur
    als Teil einer Adresse; eine Plattform, die ihn in ihrer ABSAGE wiederholt
    („key … is already in use"), haette ihn ungeschwaerzt ins Log geschrieben."""

    def __init__(self, urls=()):
        self._behalten = True
        namen = (str(u).rstrip("/").rsplit("/", 1)[-1] for u in urls)
        self._geheim = [k for k in namen if len(k) >= 8]

    def __call__(self, zeile):
        for k in self._geheim:
            zeile = zeile.replace(k, "<KEY>")
        m = _STUFE.match(zeile)
        if m is None:                        # Fortsetzung der Zeile davor
            return zeile if self._behalten else None
        info = m.group(2) in ("info", "verbose", "debug", "trace")
        self._behalten = not info or _FIFO.search(m.group(1)) is not None
        if not self._behalten:
            return None
        return m.group(1) + zeile[m.end():]


class _Ziel:
    __slots__ = ("name", "host", "port", "adressen", "inode", "bytes", "zeit",
                 "kbit", "rtt", "stau_s", "stau_folge", "eng_gemeldet", "gesehen",
                 "ohne_seit", "weg_seit", "lang", "aus", "wechsel", "abrisse",
                 "versuche", "grund", "dns", "summe", "abgelehnt", "eng_folge", "unklar")

    def __init__(self, name, url):
        self.name, self.host, self.port = name, url_host(url), url_port(url)
        self.adressen = frozenset()
        self.inode = self.kbit = self.rtt = None
        self.bytes, self.zeit, self.summe = 0, None, 0
        self.stau_s, self.stau_folge, self.eng_gemeldet = 0.0, 0, None
        self.gesehen = self.lang = self.aus = self.unklar = False
        self.ohne_seit = self.weg_seit = None
        self.wechsel = collections.deque(maxlen=64)
        self.abrisse = self.versuche = self.eng_folge = 0
        self.grund, self.dns, self.abgelehnt = "", "", False

    def warum(self):
        """Der Grund fuer den Menschen: die Absage der Plattform, sonst ein
        DNS-Fehler (ffmpeg macht daraus „Input/output error"), sonst ffmpeg."""
        return self.grund if self.abgelehnt or not self.dns else self.dns


class Leitungen:
    """Die Ziele EINES Senderprozesses."""

    def __init__(self, ziele, jetzt, heilung=True, ohne=()):
        self._z = collections.OrderedDict((n, _Ziel(n, u)) for n, u in ziele)
        self._seit = jetzt
        self.heilung = bool(heilung)
        self._ohne = frozenset(ohne)     # diese verbinden sich nicht selbst neu
        self.gemessen = False            # lief die Messung je? Dann fuehrt sie.
        self._kennung = {}               # fifo-Adresse -> Zielname
        self._erfolge = {}               # fifo-Adresse -> Zeiten von „wieder da"
        self._server = (None, "")        # letzte „Server error"-Zeile
        self._geflattert = False
        self._neu = []

    # ── Eingabe ───────────────────────────────────────────────────────────
    def adressen(self, name, menge):
        """Dazu, nicht statt: DNS dreht sich, und die Verbindung von vorhin
        haengt noch an der Adresse von vorhin."""
        if name in self._z and menge:
            z = self._z[name]
            z.dns = ""
            z.adressen = frozenset(list(z.adressen | frozenset(menge))[:64])

    def ohne_dns(self, name, warum):
        if name in self._z:
            self._z[name].dns = str(warum)[:120]

    def offen(self):
        """[(name, host, port)] der Ziele, die gerade keinem Socket zuzuordnen
        sind — dort lohnt ein (weiterer) Blick ins DNS."""
        return [(z.name, z.host, z.port) for z in self._z.values()
                if not z.adressen or z.unklar or z.ohne_seit is not None]

    def messung(self, verbindungen, jetzt):
        """Ein Schnappschuss der Sockets dieses Senders."""
        self.gemessen = True
        zu, unklar = self._zuordnen(verbindungen)
        for z in self._z.values():
            z.unklar = z.name in unklar
            if z.unklar:
                # Es sendet etwas auf diesem Port, nur nicht zuzuordnen: keine
                # Zahl, aber erst recht kein „weg".
                z.kbit = z.rtt = z.ohne_seit = None
                z.stau_s, z.stau_folge = 0.0, 0
                if unklar[z.name]:           # so viele Sockets wie Ziele: alle da
                    z.gesehen = True
                    if z.weg_seit is not None:
                        z.inode = None       # sonst zaehlte die Zuordnung als Abriss
                        self._wieder(z, jetzt)
            elif not z.aus:
                self._messen(z, zu.get(z.name), jetzt)
        self._flattern_pruefen(jetzt)

    def zeile(self, text, jetzt):
        """Eine (bereinigte) stderr-Zeile des Senders."""
        if "Server error:" in text:
            self._server = (jetzt, text.split("Server error:", 1)[1].strip()[:120])
            return
        if "Slave muxer #" in text and "failed" in text:
            m = re.search(r"Slave muxer #(\d+)", text)
            namen = list(self._z)
            if m and int(m.group(1)) < len(namen):
                self._aus(self._z[namen[int(m.group(1))]], jetzt)
            return
        m = _FIFO.search(text)
        if m is None:
            return
        kennung, rest = m.group(1), text[m.end():].strip()
        if rest.startswith("Error opening "):
            self._gescheitert(kennung, rest, jetzt)
        elif rest.startswith("Recovery successful"):
            self._gelungen(kennung, jetzt)
        elif rest.startswith("Maximal number of "):
            z = self._ziel(kennung)
            if z is not None:
                self._aus(z, jetzt)

    # ── Ausgabe ───────────────────────────────────────────────────────────
    def ereignisse(self):
        raus, self._neu = self._neu, []
        return raus

    def lage(self, jetzt):
        raus = collections.OrderedDict()
        for z in self._z.values():
            if z.aus:
                wie = AUS
            elif z.weg_seit is not None:
                wie = WEG
            elif self.gemessen and not z.gesehen and not z.unklar:
                wie = VERBINDET
            elif not self.gemessen and jetzt - self._seit < ANLAUF_S:
                wie = VERBINDET
            else:
                wie = ENG if z.stau_folge >= STAU_FOLGE else STEHT
            steht = wie in (STEHT, ENG)      # sonst waeren die Werte von vorhin
            raus[z.name] = {
                "lage": wie,
                "seit_s": (None if z.weg_seit is None else int(jetzt - z.weg_seit)),
                "kbit": z.kbit if steht else (0 if self.gemessen else None),
                "rtt_ms": z.rtt if steht else None,
                "stau_s": round(z.stau_s, 1) if steht else None,
                "abrisse": z.abrisse, "versuche": z.versuche,
                # Steht die Leitung, ist ein DNS-Aussetzer keine Nachricht.
                "grund": z.grund if steht else z.warum()}
        return raus

    def namen(self):
        return list(self._z)

    def verbindet(self, name):
        """Baut der Sender dieses Ziel nach einem Abriss von selbst wieder auf?"""
        return self.heilung and name not in self._ohne

    def heilt(self, name):
        """Der Sender verbindet dieses Ziel gerade selbst neu — ein Neuaufbau
        des ganzen Senders taete dasselbe und risse die anderen mit."""
        z = self._z.get(name)
        return bool(self.verbindet(name) and z is not None and z.weg_seit is not None
                    and not z.aus)

    def abgelehnt(self, name):
        """Die Plattform hat NEIN gesagt (Schluessel, Doppel-Live) — das ist
        keine Stoerung, die Warten behebt."""
        z = self._z.get(name)
        return bool(z is not None and z.abgelehnt)

    def summen(self):
        """(kbit des staerksten Ziels, bestaetigte Bytes des staerksten Ziels)."""
        k = [z.kbit for z in self._z.values() if z.kbit is not None]
        return (max(k) if k else None,
                max([z.summe for z in self._z.values()] or [0]))

    def allein(self):
        """Sendet ausser diesem Ziel noch eines? -> "einzig" (es gibt nur eins),
        "alle" (keines sendet) oder "andere"."""
        if len(self._z) < 2:
            return "einzig"
        return ("andere" if any(z.weg_seit is None and not z.aus
                                for z in self._z.values()) else "alle")

    def alle_eng(self):
        offen = [z for z in self._z.values() if not z.aus and z.weg_seit is None]
        return bool(offen) and all(z.stau_folge >= STAU_FOLGE for z in offen)

    # ── Messung ───────────────────────────────────────────────────────────
    def _zuordnen(self, verbindungen):
        """Socket -> Ziel, ueber Adresse und Port.

        Kick und Twitch koennen hinter denselben Adressen liegen (beide AWS
        IVS). Ein schon zugeordneter Socket behaelt deshalb sein Ziel; ein
        neuer geht an das erste passende Ziel, dem einer fehlt."""
        frei = list(verbindungen)
        zu = {}
        for z in self._z.values():
            alt = next((v for v in frei if v.inode == z.inode), None)
            if alt is not None:
                zu[z.name] = alt
                frei.remove(alt)
        for z in self._z.values():
            if z.name in zu:
                continue
            neu = next((v for v in frei if v.port == z.port and v.ip in z.adressen), None)
            if neu is not None:
                zu[z.name] = neu
                frei.remove(neu)
        # DNS dreht sich: die Adresse, die ffmpeg bekam, muss nicht die sein,
        # die wir bekamen. Fehlt auf einem Port genau EIN Ziel und sendet dort
        # genau EIN Socket, gehoeren sie zusammen. Sind es mehrere, bleibt es
        # offen — geraten waere hier ein Fehlalarm bei laufender Sendung. Ob ALLE
        # senden, sagt trotzdem die Anzahl: nach einem Netzausfall kommen zwei
        # Ziele mit neuen Adressen zurueck, und beide hiessen sonst fuer immer
        # „weg", waehrend sie laengst senden.
        unklar = {}
        ohne = [z for z in self._z.values() if z.name not in zu and not z.aus]
        for port in {z.port for z in ohne}:
            hier = [z for z in ohne if z.port == port]
            passt = [v for v in frei if v.port == port and v.zustand == 1
                     and v.bestaetigt >= MIN_SENDET and v.bestaetigt > v.empfangen]
            if len(hier) == 1 and len(passt) == 1:
                zu[hier[0].name] = passt[0]
            elif passt:
                unklar.update((z.name, len(passt) >= len(hier)) for z in hier)
        return zu, unklar

    def _messen(self, z, v, jetzt):
        if v is not None and v.zustand != 1:
            v = None                         # im Auf- oder Abbau: steht nicht
        if v is None:
            z.kbit = 0
            z.stau_s, z.stau_folge = 0.0, 0
            if z.gesehen or jetzt - self._seit >= ANLAUF_S:
                z.ohne_seit = jetzt if z.ohne_seit is None else z.ohne_seit
                if jetzt - z.ohne_seit >= OHNE_S:
                    self._weg(z, z.ohne_seit, jetzt)
            return
        z.ohne_seit = None
        if v.inode != z.inode:
            if z.inode is not None:
                z.wechsel.append(jetzt)
                if z.weg_seit is None:
                    z.abrisse += 1           # kurz weg, schon wieder da
            z.inode, z.bytes, z.zeit, z.kbit = v.inode, 0, None, None
            z.stau_folge = 0
        neu = max(0, v.bestaetigt - z.bytes)
        z.summe += neu
        if z.zeit is not None and jetzt > z.zeit:
            jetzt_kbit = int(neu * 8 / 1000.0 / (jetzt - z.zeit))
            # Leicht geglaettet: ein Schluesselbild macht aus zwei Sekunden das
            # Doppelte der naechsten zwei, und eine springende Zahl liest niemand.
            z.kbit = (jetzt_kbit + z.kbit) // 2 if z.kbit else jetzt_kbit
        z.bytes, z.zeit, z.rtt = v.bestaetigt, jetzt, v.rtt_ms
        if v.ohne_ack_ms > STUMM_MS and v.stau > 0:
            z.kbit = 0
            self._weg(z, jetzt - v.ohne_ack_ms / 1000.0, jetzt)
            return
        z.gesehen = True
        if z.weg_seit is not None:
            self._wieder(z, jetzt)
        self._stau(z, v, jetzt)

    def _stau(self, z, v, jetzt):
        z.stau_s = (v.stau * 8 / 1000.0 / z.kbit) if z.kbit else 0.0
        z.stau_folge = z.stau_folge + 1 if z.stau_s >= STAU_S else 0
        if not z.stau_folge:
            z.eng_folge = 0
        if (z.stau_folge >= STAU_FOLGE
                and (z.eng_gemeldet is None or jetzt - z.eng_gemeldet >= ENG_RUHE_S)):
            z.eng_gemeldet = jetzt
            z.eng_folge += 1
            self._neu.append(Ereignis("eng", z.name, z.stau_s, "", z.eng_folge))

    # ── Uebergaenge ───────────────────────────────────────────────────────
    def _weg(self, z, seit, jetzt):
        if z.weg_seit is None:
            z.weg_seit, z.lang = seit, False
            z.abrisse += 1
            z.stau_s, z.stau_folge = 0.0, 0
            self._neu.append(Ereignis("weg", z.name, jetzt - seit, z.warum(), 0))
        elif not z.lang and jetzt - z.weg_seit >= LANG_S:
            z.lang = True
            self._neu.append(Ereignis("weg_lang", z.name, jetzt - z.weg_seit,
                                      z.warum(), z.versuche))

    def _wieder(self, z, jetzt):
        self._neu.append(Ereignis("wieder", z.name, jetzt - z.weg_seit, z.warum(),
                                  z.versuche))
        z.weg_seit, z.lang, z.grund, z.dns, z.versuche = None, False, "", "", 0
        z.abgelehnt = False

    def _aus(self, z, jetzt):
        if not z.aus:
            z.aus = True
            if self.verbindet(z.name):       # sonst sagt es der tee-Muxer
                self._neu.append(Ereignis(
                    "aus", z.name, 0.0 if z.weg_seit is None else jetzt - z.weg_seit,
                    z.warum(), z.versuche))

    def _flattern_pruefen(self, jetzt):
        """Das Ziel nimmt an und wirft gleich wieder raus (falscher Schluessel,
        Doppel-Live). Der `fifo`-Muxer zaehlt das jedes Mal als Erfolg und
        verbindet ohne Pause neu — gemessen eine Verbindung je Sekunde, ohne
        Ende. Das darf kein Bot mit einer fremden Plattform machen."""
        if self._geflattert or not self.heilung:
            return
        name = next((z.name for z in self._z.values()
                     if _juengst(z.wechsel, jetzt) >= FLATTERN_N), None)
        if name is None:
            kennung = next((k for k, zeiten in self._erfolge.items()
                            if _juengst(zeiten, jetzt) >= FLATTERN_N), None)
            if kennung is None:
                return
            # ffmpeg nennt das Ziel hier nicht; die Messung sieht nur jeden
            # zweiten Wechsel, aber sie weiss, WO er war.
            z = self._ziel(kennung) or max(
                self._z.values(), key=lambda y: _juengst(y.wechsel, jetzt))
            name = z.name if z.name in self._kennung.values() or z.wechsel else ""
        self._geflattert = True
        self._neu.append(Ereignis("flattert", name, FLATTERN_S,
                                  self._z[name].grund if name else "", FLATTERN_N))

    # ── ffmpegs Zeilen ────────────────────────────────────────────────────
    def _ziel(self, kennung):
        """Der `fifo`-Muxer nennt sein Ziel nur beim gescheiterten Oeffnen.
        Bekannt ist es dann, oder es bleibt nur eines uebrig."""
        name = self._kennung.get(kennung)
        if name is None:
            rest = [n for n in self._z if n not in self._kennung.values()]
            name = rest[0] if len(rest) == 1 else None
        return self._z.get(name)

    def _gescheitert(self, kennung, rest, jetzt):
        # „Error opening rtmp://wirt/app/<key>: Grund" — die Adresse ist schon
        # redigiert, Wirt und Port stehen noch da.
        wohin = rest.split(None, 2)[2]
        for z in self._z.values():
            if (z.host, z.port) == (url_host(wohin), url_port(wohin)):
                self._kennung[kennung] = z.name
                break
        z = self._ziel(kennung)
        if z is None:
            return
        # Der Redact-Pfad nimmt den Doppelpunkt hinter dem Schluessel mit.
        grund = re.split(r": |> ", rest)[-1].strip()[:120]
        wann, server = self._server
        z.abgelehnt = wann is not None and jetzt - wann < 2.0
        if z.abgelehnt:
            grund = server                   # was die Plattform selbst sagt
        z.grund = grund
        z.versuche += 1
        # Eine Absage beim Anlauf braucht keine 20 s Bedenkzeit; ein einzelner
        # Fehlversuch dagegen ist noch keine Nachricht.
        if not self.gemessen or (not z.gesehen and z.versuche >= 2):
            self._weg(z, self._seit if not z.gesehen else jetzt, jetzt)

    def _gelungen(self, kennung, jetzt):
        self._erfolge.setdefault(kennung, collections.deque(maxlen=64)).append(jetzt)
        z = self._ziel(kennung)
        if z is not None and not self.gemessen:
            z.gesehen = True
            if z.weg_seit is not None:
                self._wieder(z, jetzt)
            else:
                z.abrisse += 1
        self._flattern_pruefen(jetzt)


def _juengst(zeiten, jetzt):
    return sum(1 for t in zeiten if jetzt - t < FLATTERN_S)
