"""nc.mundpegel — v5.17: AZRAELs Mund folgt der Stimme, ohne Stimme dem Text.

Bis v5.16 kannte der Mund des gebrannten Avatars genau eine Regel: hat AZRAEL
in den letzten RESTREAM_REACT_HOLD Sekunden (Vorgabe 20) etwas gesagt, laeuft
die Sprechschleife — 1,6 s Kieferklappern, immer gleich, zwanzig Sekunden
lang. Ein „Danke!" (ein halber Atemzug) und ein Absatz von 200 Zeichen sahen
identisch aus, und mit Stimme (RESTREAM_TTS=1) lief der Mund weiter, lange
nachdem der Ton zu Ende war — oder schon, bevor Piper ihn fertig gerechnet
hatte. Ein Mund, der nicht zum Ton passt, faellt mehr auf als einer, der
stillsteht.

Zwei Quellen, eine Antwort (`entscheiden`):

  Stimme   Der TTS-Feeder schreibt AZRAELs Ton in 0,1-s-Stuecken in den Mix
           und meldet jedes Stueck hier (`Pegel.melden`). Der Avatar-Feeder
           fragt je Bild nach (`Pegel.lage`): spricht er gerade, und wie weit
           ist der Mund offen? Die Antwort haengt am Pegel, nicht an einer
           Frist — der Mund geht auf, wenn der Ton kommt, und zu, wenn er
           endet.
  Text     Ohne Stimme (RESTREAM_TTS ist ab Werk aus) gibt es keinen Ton. Die
           Sprechdauer folgt dann der Textlaenge (`text_takte`), und der Mund
           dem Text: Vokale oeffnen, m/b/p schliessen, Satzzeichen machen
           Pause. Das ist keine Lippensynchronitaet, aber ein „Danke!" dauert
           jetzt einen halben Atemzug und kein Zwanzigstel einer Minute.

`AVATAR_MUND=schleife` ist der Rueckweg auf das Verhalten vor v5.17.

WARUM HIER und nicht im Feeder: der TTS-Feeder und der Avatar-Feeder sind
Threads, deren Ausgabe eine FIFO ist (nc.avatarloop, W62). Was dort
entschieden wird, laesst sich nur mit ffmpeg pruefen. Hier steht es als
Rechnung — ohne Uhr, ohne Thread, ohne Import aus bot.py.
"""

import array
import functools
import logging
import math
import os
import sys

from nc.arbeiterdienst import zahl_aus_env

log = logging.getLogger("nc.mundpegel")

# So viele Mundstufen ueber „zu". Dieselbe Zahl traegt das Mundbild-Blatt
# (assets/azrael/mund.json) — der Avatar-Feeder prueft sie beim Laden.
STUFEN = 3

# Unterfenster der Huellkurve. 25 ms ist kuerzer als jede Silbe (rund
# 150–250 ms) und lang genug, dass eine einzelne Schwingung den Pegel nicht
# zappeln laesst.
FENSTER_S = 0.025

# So weit reicht das Gedaechtnis des Pegels zurueck: der groesste Versatz
# (AVATAR_MUND_VERSATZ_MS, hoechstens 1000) plus die Spitze, gegen die
# gemessen wird.
RING_S = 1.5

# Ohne Meldung so lange gilt der Pegel als weg (TTS-Feeder beendet, ffmpeg
# liest nicht). Dann entscheidet wieder der Text — sonst stuende der Mund
# nach einem Feeder-Ende fuer immer still.
FRISCH_S = 1.0

# Wortpausen: so lange nach dem letzten Laut gilt AZRAEL weiter als
# sprechend. Ohne Nachlauf fiele die Figur zwischen zwei Woertern zurueck in
# die Ruhe und das AFK-Mass begaenne jedes Mal neu.
NACHLAUF_S = 0.3

# Pegel werden RELATIV zur Spitze der letzten RING_S gemessen: Piper und
# Kokoro liefern verschieden laut, und eine feste Schwelle oeffnete den Mund
# bei der einen Stimme nie ganz und bei der anderen immer.
DYNAMIK_DB = 26.0
# Eine leise Stimme wird dabei nicht beliebig hochgezogen: gemessen wird
# mindestens gegen diese Spitze. Sonst oeffnete ein Knacken in einer sonst
# stillen Sekunde den Mund ganz — es waere ja die lauteste Stelle.
SPITZE_MIN_DB = -34.0
# Absolute Untergrenze: was darunter liegt, ist Stille, egal wie leise die
# Spitze war. Die Stimme kommt digital (Piper, Kokoro); zwischen den Woertern
# steht dort echte Stille weit unter dieser Grenze.
STILLE_DB = -45.0

# Sprechtempo fuer den Textmund. Gemessen an Piper (thorsten, medium): rund
# 14 Zeichen je Sekunde mit Leerzeichen. Ohne Stimme ist das ohnehin eine
# Schaetzung — sie soll die GROESSENORDNUNG treffen, nicht die Silbe.
ZEICHEN_JE_S = 14.0
_KOMMA_S = 0.25           # , ; : – kurze Pause
_SATZENDE_S = 0.45        # . ! ? und Zeilenumbruch

MODI = ("auto", "text", "schleife")
_MODUS_GEMELDET = set()


class Signalton(bytes):
    """PCM, das kein Sprechen ist — der Signalton vor AZRAELs Stimme und der
    Testton aus dem Deck. Der TTS-Feeder mischt es wie jedes andere Stueck in
    den Ton, meldet es dem Pegel aber als Stille: sonst oeffnete AZRAEL vor
    jedem Satz den Mund fuer einen Piepton, den er gar nicht „sagt".

    Eine Unterklasse von bytes und kein Merkmal daneben: die Schlange nimmt
    weiter Bytes, jeder Erzeuger, der davon nichts weiss, bleibt gueltig."""


def modus() -> str:
    """AVATAR_MUND: auto (Stimme, sonst Text) | text | schleife (bis v5.16).

    Als Funktion gelesen (.env kommt spaeter als der Import). Ein unbekannter
    Wert gilt als auto und wird EINMAL je Wert laut gemeldet — still auf die
    Vorgabe zu fallen hiesse, dass der Betreiber seine Einstellung fuer
    wirksam haelt."""
    roh = (os.getenv("AVATAR_MUND", "") or "").strip().lower()
    if not roh:
        return "auto"
    if roh in MODI:
        return roh
    if roh not in _MODUS_GEMELDET:
        _MODUS_GEMELDET.add(roh)
        log.warning("AVATAR_MUND=%r ist unbekannt — es gilt auto. Erlaubt: %s",
                    roh, ", ".join(MODI))
    return "auto"


def versatz_s() -> float:
    """AVATAR_MUND_VERSATZ_MS (0–1000, Vorgabe 0): so viel spaeter folgt der
    Mund dem Ton.

    Bild und Ton laufen durch zwei FIFOs in denselben ffmpeg, und wer zuerst
    gelesen wird, haengt am Start ab. Laeuft der Mund dem Ton voraus, schiebt
    diese Zahl ihn zurueck. Nur in diese Richtung: einen Ton, der noch nicht
    geschrieben ist, kennt der Pegel nicht."""
    return zahl_aus_env("AVATAR_MUND_VERSATZ_MS", 0, 0, 1000) / 1000.0


def _quadratsumme(werte) -> float:
    # math.sumprod (3.12+) rechnet in C, rund zwanzigmal schneller als die
    # Python-Schleife. Der Feeder ruft das zehnmal je Sekunde.
    sp = getattr(math, "sumprod", None)
    if sp is not None:
        return float(sp(werte, werte))
    return float(sum(v * v for v in werte))


def huellkurve(pcm, kanaele=2, rate=44100, fenster_s=FENSTER_S) -> tuple:
    """Pegel je Unterfenster in dBFS. -> tuple, leer bei leerem `pcm`.

    `pcm` ist s16le, verschraenkt. Die Fenster teilen das Stueck GLEICHMAESSIG
    (Anzahl gerundet, nicht abgeschnitten): 0,1 s bei 44,1 kHz sind 4410
    Bilder, also 4 Fenster zu 1102,5 — ein fester Zuschnitt liesse ein
    fuenftes Fenster aus zwei Bildern uebrig, und dessen Pegel waere Zufall.
    Ein unvollstaendiges letztes Sample (ungerade Bytezahl) faellt weg."""
    if not pcm:
        return ()
    a = array.array("h")
    a.frombytes(bytes(pcm[:len(pcm) - (len(pcm) % 2)]))
    if sys.byteorder == "big":
        a.byteswap()
    bilder = len(a) // max(1, kanaele)
    if bilder <= 0:
        return ()
    n = max(1, int(round(bilder / (rate * fenster_s))))
    kurve = []
    for i in range(n):
        von = (i * bilder // n) * kanaele
        bis = ((i + 1) * bilder // n) * kanaele
        stueck = a[von:bis]
        if not stueck:
            continue
        mittel = _quadratsumme(stueck) / len(stueck)
        kurve.append(10.0 * math.log10(mittel / (32768.0 * 32768.0)) if mittel > 0 else -120.0)
    return tuple(kurve)


def stufe(db, spitze_db, stufen=STUFEN) -> int:
    """Wie weit offen? -> 0 (zu) .. `stufen`.

    Gemessen gegen die Spitze der letzten Sekunde (siehe DYNAMIK_DB). Knapp
    ueber der Stille ist Stufe 1, nie 0: ein Laut, der gerade noch zaehlt,
    soll den Mund oeffnen, nicht nur das Sprechen anschalten."""
    spitze = max(float(spitze_db), SPITZE_MIN_DB)
    still = max(STILLE_DB, spitze - DYNAMIK_DB)
    if db <= still:
        return 0
    anteil = (float(db) - still) / max(1e-9, spitze - still)
    return max(1, min(int(stufen), int(math.ceil(anteil * stufen))))


def glaetten(vorher, ziel) -> int:
    """Oeffnen sofort, Schliessen eine Stufe je Bild.

    Ein Mund, der in einem Bild von ganz offen auf zu springt, flackert —
    bei 10 Bildern je Sekunde sieht das aus wie ein Bildfehler. Das Oeffnen
    darf dagegen nicht nachhinken: der Laut ist DA, und ein Mund, der ihm
    hinterherlaeuft, wirkt nachsynchronisiert."""
    vorher, ziel = int(vorher or 0), int(ziel or 0)
    return ziel if ziel >= vorher else vorher - 1


class Pegel:
    """Was AZRAELs Stimme gerade tut — geschrieben vom TTS-Feeder, gelesen
    vom Avatar-Feeder (zwei Threads, ein Schreiber).

    Der Zustand ist EIN Tupel, das bei jeder Meldung ersetzt wird, nie
    veraendert: der Leser greift es einmal und rechnet auf seiner Kopie. Ein
    Ring, an den der Schreiber anhaengt, waehrend der Leser darueber laeuft,
    wirft „deque mutated during iteration" — im Bildtakt, also gedrosselt
    unsichtbar und trotzdem jedes Mal ein verlorenes Bild."""

    def __init__(self, rate=44100, kanaele=2):
        self.rate = int(rate)
        self.kanaele = int(kanaele)
        self._ring = ()            # ((t0, fenster_s, kurve), …)
        self._gemeldet = None

    def melden(self, t0, pcm=None):
        """Ein Stueck ist ab `t0` (monotonic) im Mix. `pcm=None` heisst
        Stille oder Signalton — gemeldet wird trotzdem, sonst gilt der Pegel
        nach FRISCH_S als weg, und der Mund fiele auf den Text zurueck,
        waehrend die Stimme nur Luft holt."""
        kurve = huellkurve(pcm, self.kanaele, self.rate) if pcm else ()
        dauer = len(pcm) / float(2 * self.kanaele * self.rate) if pcm else 0.0
        fenster = dauer / len(kurve) if kurve else 0.0
        t0 = float(t0)
        self._ring = tuple(e for e in self._ring if e[0] >= t0 - RING_S) \
            + ((t0, fenster, kurve),)
        self._gemeldet = t0

    def lage(self, jetzt, versatz=0.0, breite=0.1):
        """-> None (kein frischer Pegel) oder (spricht, stufe).

        `breite` ist die Dauer eines Avatar-Bilds: die Stufe ist das Maximum
        der Fenster, die in dieses Bild fallen. Ein Bild je 100 ms tastet
        sonst ein einziges 25-ms-Fenster ab und verfehlt jede zweite Silbe."""
        ring, gemeldet = self._ring, self._gemeldet
        if gemeldet is None or float(jetzt) - gemeldet > FRISCH_S:
            return None
        t = float(jetzt) - float(versatz)
        fenster = [(t0 + i * f, t0 + (i + 1) * f, db)
                   for t0, f, kurve in ring for i, db in enumerate(kurve)]
        if not fenster:
            return False, 0
        spitze = max(db for _, _, db in fenster)
        laut = [(a, e, db) for a, e, db in fenster
                if a <= t and stufe(db, spitze) > 0]
        spricht = any(t - e < NACHLAUF_S for _, e, _ in laut)
        jetzt_db = [db for a, e, db in fenster if a < t and e > t - breite]
        st = stufe(max(jetzt_db), spitze) if (spricht and jetzt_db) else 0
        return spricht, st


def _takt(zeichen) -> tuple:
    """(Dauer, Stufe) fuer ein Zeichen, None fuer Zeichen ohne Laut."""
    z = 1.0 / ZEICHEN_JE_S
    if zeichen in "aäoá":
        return z, 3
    if zeichen in "eöiuüyéè":
        return z, 2
    if zeichen in "mbp":
        return z, 0              # Lippen zu — daran erkennt man Lippen
    if zeichen.isalnum():
        return z, 1
    if zeichen.isspace() and zeichen != "\n":
        return z, 0
    if zeichen in ",;:–-":
        return _KOMMA_S, 0
    if zeichen in ".!?…\n":
        return _SATZENDE_S, 0
    return None                  # Emoji, Anfuehrung, Klammer: kein Laut


@functools.lru_cache(maxsize=16)
def text_takte(text) -> tuple:
    """Der Text als Folge (dauer_s, stufe). -> tuple, Pausen am Ende entfernt.

    Gecacht: der Avatar-Feeder fragt je Bild nach derselben Aeusserung, und
    eine Reaktion steht zwanzig Sekunden."""
    takte = [t for t in (_takt(c) for c in str(text or "").lower()) if t]
    while takte and takte[-1][1] == 0:
        takte.pop()
    return tuple(takte)


def text_lage(takte, seit_s, breite=0.1, hoechstens_s=None):
    """-> (spricht, stufe) fuer den Textmund, `seit_s` Sekunden nach Beginn.

    `hoechstens_s` ist die Haltezeit des gebrannten Texts: steht die Zeile
    nicht mehr im Bild, redet auch der Mund nicht mehr. Ein sehr langer Text
    endet damit nicht mitten im Satz, aber spaetestens mit seiner Zeile."""
    if not takte or seit_s is None or seit_s < 0:
        return False, 0
    gesamt = sum(d for d, _ in takte)
    if hoechstens_s is not None:
        gesamt = min(gesamt, float(hoechstens_s))
    if seit_s >= gesamt:
        return False, 0
    st, t = 0, 0.0
    for dauer, s in takte:
        if t >= seit_s + breite:
            break
        if t + dauer > seit_s:
            st = max(st, s)
        t += dauer
    return True, st


def juengste(reaktion, gesprochen, wand, mono):
    """AZRAELs juengste Aeusserung. -> (text, sekunden_seit), ("", None) ohne.

    ZWEI UHREN wie in bot._azrael_spricht: die Reaktion stempelt mit time(),
    last_spoken (Kick-Chat) mit monotonic(). Verglichen wird deshalb das
    ALTER, nicht der Stempel — wer die Stempel vergleicht, vergleicht die
    Bootzeit mit 1970."""
    kand = []
    r = reaktion or {}
    if r.get("text"):
        kand.append((float(wand) - float(r.get("ts") or 0.0), str(r["text"])))
    g = gesprochen or {}
    if g.get("text"):
        kand.append((float(mono) - float(g.get("ts") or 0.0), str(g["text"])))
    if not kand:
        return "", None
    seit, text = min(kand, key=lambda k: k[0])
    return text, seit


def entscheiden(modus_wert, pegel_lage, text, seit_s, breite, halt_s, schleife_spricht):
    """Wer bewegt den Mund? -> (quelle, spricht, stufe)

    quelle ist 'stimme', 'text' oder 'schleife'. Bei 'schleife' ist stufe
    None: dann laeuft die Sprechschleife wie bis v5.16, und
    `schleife_spricht` (die Haltezeit-Antwort) entscheidet.

    auto nimmt die Stimme, sobald ein frischer Pegel da ist, auch wenn sie
    gerade schweigt: laeuft der TTS-Feeder, ist ein stiller Mund die richtige
    Antwort auf einen Text, der nicht gesprochen wird."""
    if modus_wert == "schleife":
        return "schleife", bool(schleife_spricht), None
    if modus_wert == "auto" and pegel_lage is not None:
        return ("stimme",) + tuple(pegel_lage)
    sp, st = text_lage(text_takte(text or ""), seit_s, breite, halt_s)
    return "text", sp, st
