"""nc.arbeiterdienst — v5.16-W4: ein dauerhafter Modell-Arbeiter als eigener Prozess (bot-frei).

Seit v5.3-W193 gilt: „Dauerhafte Arbeiter, nicht Bibliotheken im Bot" — was
haengt, muss abschiessbar bleiben, und einen Thread beendet man nicht.
nc/piperdienst.py und nc/ytdlpdienst.py tun das je fuer sich. W4 bringt zwei
weitere (Parakeet fuer das Transkript, Kokoro fuer die Stimme); statt die
Huelle ein drittes und viertes Mal abzuschreiben, steht sie hier EINMAL. Die
beiden bestehenden bleiben, wie sie sind: sie laufen, und ein Umbau ohne
Befund waere Risiko ohne Nutzen.

DIE REGEL (wie bei Piper)
  `anfrage()` liefert immer ein dict. `ok` sagt, ob der Arbeiter es geschafft
  hat; `ersatz` sagt, ob er gar nicht gefragt werden konnte (aus, startet,
  Startsperre, gestorben) — dann nimmt der Aufrufer den bisherigen Weg, und
  `grund` sagt warum. Eine Zeitueberschreitung beendet den Arbeiter.

ANDERS ALS BEI PIPER
  * Der Start laeuft im Hintergrund. Parakeet laedt beim ersten Mal rund
    600 MB von Hugging Face — wer darauf im Aufruf wartet, haelt das
    Transkript minutenlang an. Der erste Aufruf bekommt `ersatz` (der alte
    Weg arbeitet), und sobald der Arbeiter „bereit" meldet, nimmt ihn der
    naechste.
  * Gleichzeitige Anfragen WARTEN aufeinander, statt als „belegt" auf den
    alten Weg zu fallen. Bei Piper war das harmlos (Einzelaufruf); beim
    Transkript hiesse es, fuer zwei gleichzeitige Segmente Whisper zu LADEN —
    genau der Speicher, den der Tausch sparen soll.
"""

import asyncio
import contextlib
import json
import logging
import os
import shutil
import sys
import time

log = logging.getLogger("nc.arbeiterdienst")

PY_ARGS = ["-I"]                  # isoliert: kein Import aus dem Arbeitsverzeichnis


_ZAHL_GEMELDET = set()


def zahl_aus_env(name, vorgabe, minimum, maximum) -> float:
    """Eine Zahl aus der Umgebung, geklemmt. Unsinn ("vier", "nan") gilt als
    Vorgabe — und wird EINMAL je Wert laut gemeldet: still auf die Vorgabe zu
    fallen hiesse, dass der Betreiber seine Einstellung fuer wirksam haelt."""
    roh = os.getenv(name, "").strip()
    if not roh:
        return float(vorgabe)
    try:
        wert = float(roh)
        if wert != wert:
            raise ValueError("nan")
    except ValueError:
        if (name, roh) not in _ZAHL_GEMELDET:
            _ZAHL_GEMELDET.add((name, roh))
            log.warning("%s=%r ist keine Zahl — es gilt die Vorgabe %s.", name, roh, vorgabe)
        return float(vorgabe)
    return max(minimum, min(maximum, wert))


def ersatz(grund) -> dict:
    """Antwort „nicht gefragt, alter Weg" — mit Grund."""
    return {"ok": False, "ersatz": True, "grund": grund}


async def _abraeumen(proc):
    """Einen (halb) gestarteten Arbeiter beenden und einsammeln — kein Zombie."""
    if proc.returncode is None:
        proc.kill()
    await proc.wait()


class Dienst:
    """Ein Arbeiter-Prozess mit Zeilenprotokoll (eine JSON-Zeile je Richtung).

    Start:    -> {"bereit": true, ...} | {"bereit": false, "grund": "..."}
    Anfrage:  <- {...}
    Antwort:  -> {"ok": true, ...} | {"ok": false, "fehler": "..."}
    """

    def __init__(self, name, skript, an, argumente=None, start_frist_s=900.0,
                 start_ruhe_s=600.0, nice=None):
        self.name = name
        self.skript = skript
        self._an = an                       # Funktion: env wird je Aufruf gelesen
        self.argumente = argumente or (lambda: [])
        self.start_frist_s = start_frist_s
        self.start_ruhe_s = start_ruhe_s
        self.nice = nice or (lambda: 0)
        self._proc = None
        self._sperre = None                 # asyncio.Lock, im Loop angelegt
        self._start_task = None
        self._sperre_bis = 0.0
        self.kopf = {}
        self.zahlen = {"anfragen": 0, "ersatz": 0, "zeitlimit": 0,
                       "gestartet": 0, "fehlstarts": 0}
        self.grund = ""
        self._gemeldet = set()

    # ── Zustand ────────────────────────────────────────────────────────────
    def an(self) -> bool:
        return bool(self._an())

    def laeuft(self) -> bool:
        p = self._proc
        return p is not None and p.returncode is None

    def startet(self) -> bool:
        return self._start_task is not None and not self._start_task.done()

    def _grund_melden(self, text, laut=False):
        """Warum der alte Weg lief: in lage() und EINMAL je neuem Grund ins
        Log — WARNING, wenn der Betreiber es beheben kann, sonst INFO."""
        self.grund = text
        if text in self._gemeldet:
            return
        self._gemeldet.add(text)
        if laut:
            log.warning("%s: %s — der bisherige Weg arbeitet.", self.name, text)
        else:
            log.info("%s: %s — der bisherige Weg arbeitet.", self.name, text)

    def lage(self) -> dict:
        return dict(self.zahlen, an=self.an(), laeuft=self.laeuft(),
                    startet=self.startet(), grund=self.grund,
                    kopf={k: v for k, v in self.kopf.items() if k != "bereit"},
                    sperre_s=max(0.0, round(self._sperre_bis - time.monotonic(), 1)))

    # ── Start ──────────────────────────────────────────────────────────────
    def befehl(self) -> list:
        cmd = [sys.executable, *PY_ARGS, self.skript, *self.argumente()]
        n = int(self.nice() or 0)
        if n > 0 and shutil.which("nice"):
            cmd[0:0] = ["nice", "-n", str(n)]
        return cmd

    async def _starten(self):
        proc = await asyncio.create_subprocess_exec(
            *self.befehl(), stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
        try:
            zeile = await asyncio.wait_for(proc.stdout.readline(), self.start_frist_s)
            kopf = json.loads(zeile or b"{}")
        except (asyncio.TimeoutError, ValueError) as e:
            await _abraeumen(proc)
            self._fehlstart_melden("startet nicht: keine lesbare Antwort beim Start (%s)"
                                   % type(e).__name__)
            return
        except asyncio.CancelledError:
            # Herunterfahren mitten im Laden: den halb gestarteten Prozess
            # nicht als Waise zuruecklassen (er laedt sonst weiter 600 MB).
            await _abraeumen(proc)
            raise
        if not isinstance(kopf, dict) or not kopf.get("bereit"):
            await _abraeumen(proc)
            grund = (kopf.get("grund") if isinstance(kopf, dict) else "") or "keine Antwort"
            self._fehlstart_melden("startet nicht: %s" % grund)
            return
        self.kopf = kopf
        self._proc = proc
        self._sperre_bis = 0.0
        self.zahlen["gestartet"] += 1
        log.info("%s: Arbeiter bereit (%s).", self.name,
                 ", ".join("%s=%s" % kv for kv in sorted(kopf.items()) if kv[0] != "bereit"))

    def _fehlstart_melden(self, grund):
        self.zahlen["fehlstarts"] += 1
        self._sperre_bis = time.monotonic() + self.start_ruhe_s
        self._grund_melden("%s (naechster Versuch in %.0f min)" % (grund, self.start_ruhe_s / 60),
                    laut=True)

    async def _start_sicher(self):
        try:
            await self._starten()
        except OSError as e:
            self._fehlstart_melden("nicht startbar: %s" % e)

    def _start_anstossen(self):
        if self.startet() or time.monotonic() < self._sperre_bis:
            return
        self._start_task = asyncio.ensure_future(self._start_sicher())

    def vorwaermen(self):
        """Beim Bot-Start: den Arbeiter laden, bevor ihn jemand braucht."""
        if self.an() and not self.laeuft():
            self._start_anstossen()

    async def bereit_machen(self) -> bool:
        """Starten und WARTEN — fuer tools/modellmessung.py und die Vertraege.
        Im Bot nie: dort laeuft der Start im Hintergrund (s. Modulkopf)."""
        if self.laeuft():
            return True
        self._sperre_bis = 0.0
        self._start_anstossen()
        if self._start_task is not None:
            await self._start_task
        return self.laeuft()

    # ── Anfrage ────────────────────────────────────────────────────────────
    async def _beenden(self):
        p, self._proc = self._proc, None
        if p is not None and p.returncode is None:
            p.kill()
            await p.wait()

    def _nicht_bereit(self) -> dict:
        self.zahlen["ersatz"] += 1
        if self._proc is not None:             # lief, ist aber gestorben
            self._proc = None
            self._grund_melden("Arbeiter hat sich beendet", laut=True)
        self._start_anstossen()
        if self.startet():
            return ersatz("Arbeiter startet")
        if time.monotonic() < self._sperre_bis:
            return ersatz(self.grund or "Startsperre")
        return ersatz("Arbeiter laeuft nicht")

    async def anfrage(self, daten: dict, zeitlimit: float) -> dict:
        if not self.an():
            return ersatz("abgeschaltet")
        if not self.laeuft():
            return self._nicht_bereit()
        if self._sperre is None:
            self._sperre = asyncio.Lock()
        async with self._sperre:
            if not self.laeuft():               # waehrend des Wartens gestorben
                return self._nicht_bereit()
            try:
                return await self._senden(daten, zeitlimit)
            except asyncio.CancelledError:
                await self._beenden()          # nicht halb in einer Anfrage liegen lassen
                raise

    async def _senden(self, daten, zeitlimit):
        proc = self._proc
        try:
            proc.stdin.write((json.dumps(daten) + "\n").encode())
            await proc.stdin.drain()
            zeile = await asyncio.wait_for(proc.stdout.readline(), zeitlimit)
        except asyncio.TimeoutError:
            self.zahlen["zeitlimit"] += 1
            await self._beenden()
            self._grund_melden("Antwort ueber %.0f s — Arbeiter beendet" % zeitlimit, laut=True)
            return {"ok": False, "ersatz": False, "grund": "Zeitlimit %.0f s" % zeitlimit}
        except OSError as e:
            await self._beenden()
            self._grund_melden("Arbeiter ausgefallen: %s" % e, laut=True)
            return ersatz("Arbeiter ausgefallen: %s" % e)
        if not zeile:
            await self._beenden()
            self._grund_melden("Arbeiter endete mitten in einer Anfrage", laut=True)
            return ersatz("Arbeiter endete mitten in einer Anfrage")
        try:
            antwort = json.loads(zeile)
        except ValueError as e:
            # Eine Bibliothek, die auf stdout schreibt, bringt das Protokoll
            # aus dem Takt (Befund v5.6-W197 bei Piper) — neu starten.
            await self._beenden()
            self._grund_melden("Antwort unlesbar: %s" % e, laut=True)
            return ersatz("Antwort unlesbar")
        self.zahlen["anfragen"] += 1
        if not isinstance(antwort, dict):
            return {"ok": False, "ersatz": False, "grund": "Antwort ist kein Objekt"}
        antwort.setdefault("ersatz", False)
        if not antwort.get("ok"):
            antwort.setdefault("grund", str(antwort.get("fehler") or "?")[:200])
        return antwort

    async def beenden(self):
        """Beim Herunterfahren. Ein laufender Start wird abgebrochen UND
        abgewartet: erst dann ist sein halb geladener Prozess sicher beendet."""
        t = self._start_task
        if t is not None and not t.done():
            t.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await t
        await self._beenden()
