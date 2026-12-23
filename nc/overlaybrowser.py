"""nc.overlaybrowser — v4.2-W170: EIN Chromium je Restream statt einer je Bild.

Gemeldet am 07.11.: „durch die hohe CPU-Last bricht der ganze Stream
zusammen." Der HTML-Overlay-Modus (Vorgabe seit W160) startete fuer JEDES
Overlay-Bild einen frischen Chromium — `--headless=new --screenshot=…`, also
Kaltstart, Seitenaufbau, `--virtual-time-budget=2500`, Ende. Bei 1 Bild/s je
Restream. Nachgemessen (Chrome 14x, 1080x1920):

    Kaltstart je Bild          0,86 CPU-s   (0,76 s Wanduhr)
    dauerhafter Browser        0,08 CPU-s   (inkl. der laufenden Seite)

Ein Kaltstart je Sekunde ist damit fast ein ganzer Kern je Restream, und er
kommt in Spitzen: ein Dutzend Prozesse (Zygote, Renderer, Netz) auf nice 0,
gleichrangig mit dem Transcode. Der faellt dabei unter Echtzeit, liest die
Quelle zu langsam, das CDN verwirft Pakete — die Kette aus W108
(nc/lastvorsorge.py), nur mit einer Ursache, die keine Drosselstufe trifft:
die Drossel senkt die Encoder-Last, der Chromium bleibt.

Hier bleibt der Browser offen und wird ueber `--remote-debugging-pipe`
gesteuert (fd 3/4, NUL-getrennte JSON-Nachrichten, das DevTools-Protokoll).
Das braucht kein Fremdpaket und keinen offenen Port — ein Debug-Port auf
localhost waere fuer jeden lokalen Prozess eine Fernsteuerung des Browsers.

Nebenbei zeigt das Overlay jetzt, was es zeigen soll: `templates/overlay.html`
pollt selbst alle 2,5 s und blendet Sprechblasen und Alerts mit Timern ein.
Eine je Bild frisch geladene Seite hat davon nie etwas erlebt.

Bot-frei und stdlib-only. Synchron gebaut, der Bot ruft `schuss()` per
`asyncio.to_thread` — ein Lesen auf der Pipe darf den Event-Loop nicht halten.
"""

import base64
import fcntl
import json
import logging
import os
import select
import signal
import shutil
import subprocess
import threading
import time
from nc.envnum import ziffern as _ziffern   # v5.21: statt str.isdigit() ("²")

log = logging.getLogger("nc.overlaybrowser")


class OverlayBrowserFehler(RuntimeError):
    """Browser nicht startbar, gestorben oder ohne Antwort."""


class SeiteNichtErreichbar(OverlayBrowserFehler):
    """Der Browser laeuft, aber die Seite kam nicht: Netzfehler (net::ERR_…)
    oder HTTP-Status >= 400.

    v5.11.2. Bis hierher wurde das Ergebnis von Page.navigate verworfen. Eine
    Navigation, die an net::ERR_CONNECTION_RESET scheitert, zeigt aber trotzdem
    eine Seite — Chromiums eigene Fehlerseite —, und `schuss()` fotografierte
    sie. Beim Betreiber stand so „This site can't be reached" mitten im
    Sendebild, wo der Chat stehen sollte (Screenshot vom 19.11.). Ein Bild
    davon ist schlimmer als gar keins: der Aufrufer faellt bei einem Fehler
    auf den Text-Chat bzw. drawtext zurueck, bei einem Bild nicht.
    Eigene Klasse, damit der Aufrufer „Seite tot" von „Browser tot"
    unterscheiden kann — ein Einzelschuss-Rueckweg wuerde dieselbe
    Fehlerseite nur teurer fotografieren."""


# Nach einem Absturz nicht in jedem Takt neu starten: ein Chromium, der beim
# Start stirbt, waere sonst genau der Kaltstart je Bild, den dieses Modul
# abschafft — nur mit Fehlermeldung.
NEUSTART_RUHE_S = 30.0


def _groesse(text):
    """`B,H` wie von nc.restream_util.fenstergroesse geliefert. Kein stiller
    Rueckfall auf eine Vorgabe: ein Overlay in falscher Groesse liegt verzerrt
    oder abgeschnitten im Sendebild — lieber ein Fehler, der den Einzelschuss
    waehlt und das im Log sagt."""
    teile = str(text).split(",")
    if len(teile) != 2 or not all(_ziffern(t.strip(), 6) for t in teile):
        raise OverlayBrowserFehler("Fenstergroesse %r ist nicht B,H" % (text,))
    return int(teile[0]), int(teile[1])


def browser_cmd(binpath, nice=None):
    """Kommandozeile des dauerhaften Browsers. Seite und Groesse kommen erst
    ueber das Protokoll — auf der Kommandozeile steht nichts aus der .env."""
    cmd = [binpath, "--headless=new", "--disable-gpu", "--no-sandbox",
           "--hide-scrollbars", "--mute-audio", "--no-first-run",
           "--disable-background-networking", "--disable-extensions",
           # v5.11.2: bei TLS am Deck ruft der Bot https://127.0.0.1 auf, das
           # Zertifikat lautet auf die Domain. Ohne den Schalter:
           # net::ERR_CERT_AUTHORITY_INVALID (gemessen, Chrome headless=new).
           # Er wirkt NUR auf Loopback — eine fremde Overlay-Seite bleibt
           # voll geprueft.
           "--allow-insecure-localhost",
           # v5.15: kein Schluesselbund. Ein neues Profil verschluesselt seine
           # Cookies; ohne den Schalter fragt Chromium dafuer den Schluesselbund
           # ueber D-Bus, und ein Dienst, der nicht antwortet, haelt den
           # Browser-Thread bis zum D-Bus-Zeitlimit (25 s) an — in der Zeit
           # beantwortet er kein einziges Protokollkommando. Puppeteer und
           # Playwright setzen ihn aus diesem Grund. NICHT nachgemessen: der
           # W170-Vertrag fiel in der CI zweimal an „Target.createTarget:
           # keine Antwort", ohne dass sich der Grund zeigen liess; seither
           # nennt die Meldung den Prozesszustand (gruppe_befund).
           "--password-store=basic",
           "--remote-debugging-pipe", "about:blank"]
    # Das Overlay ist Teil des Sendebilds, aber ein verspaetetes Overlay-Bild
    # wiederholt nur das letzte — ein verspaeteter Transcode verliert die
    # Quelle. Deshalb tritt der Browser zurueck.
    if nice and int(nice) > 0 and shutil.which("nice"):
        cmd[0:0] = ["nice", "-n", str(int(nice))]
    return cmd


def teilen() -> bool:
    """OVERLAY_BROWSER_TEILEN (Vorgabe 1): ein Chromium fuer alle Restreams.

    v5.2-W193. Gemessen (Chromium 14x, headless): ein Dauerbrowser belegt rund
    400 MB PSS in 14 Prozessen — je Restream. Ein weiterer Tab im selben
    Browser braucht nur einen weiteren Renderer. 0 = ein Browser je Restream
    wie bis W192 (Rueckweg, falls ein Tab den anderen stoert). Als Funktion
    gelesen, nicht als Konstante."""
    return os.getenv("OVERLAY_BROWSER_TEILEN", "1").strip().lower() not in (
        "0", "false", "nein", "no", "aus", "off")


def _gruppe(pgid):
    """(pid, Felder aus /proc/<pid>/stat ab dem Zustand) je Prozess der Gruppe."""
    for d in (e for e in os.listdir("/proc") if _ziffern(e)):
        try:
            with open("/proc/%s/stat" % d, "rb") as f:
                felder = f.read().rsplit(b")", 1)[1].split()
        except (OSError, IndexError):
            continue   # Prozess zwischen listdir und open beendet: genau das Ziel
        if int(felder[3]) == pgid:
            yield d, felder


def _gruppe_lebend(pgid):
    """PIDs der Prozessgruppe, die noch leben (Zombies zaehlen nicht — eine
    verwaiste Leiche raeumt init ab, sie belegt weder CPU noch Speicher).
    Ohne /proc (kein Linux): [] — dann gibt es nichts nachzusehen."""
    if not os.path.isdir("/proc"):
        return []
    return [d for d, felder in _gruppe(pgid) if felder[0] != b"Z"]


def gruppe_befund(pgid) -> str:
    """v5.15: was ein Chromium tat, der nicht antwortete — als Text fuer die Meldung.

    Bis hierher hiess es nur „Target.createTarget: keine Antwort", und zwei
    Faelle sahen gleich aus: ein Browser, der SCHLAEFT (Zustand S, kaum CPU),
    wartet auf etwas ausserhalb — Platte, D-Bus, Netz; einer, der RECHNET
    (R, CPU-Sekunden nahe an der Wartezeit), ist ueberlastet. Die Abhilfe ist
    verschieden. Gefunden am W170-Vertrag, der in der CI zweimal an genau
    dieser Zeile fiel, ohne dass sich entscheiden liess, welcher Fall vorlag."""
    if not os.path.isdir("/proc"):
        return "ohne /proc kein Befund"
    tick = float(os.sysconf("SC_CLK_TCK"))
    haupt, zustaende, cpu = "?", {}, 0.0
    for d, felder in _gruppe(pgid):
        z = felder[0].decode("ascii", "replace")
        zustaende[z] = zustaende.get(z, 0) + 1
        cpu += (int(felder[11]) + int(felder[12])) / tick     # utime + stime
        if int(d) == pgid:
            haupt = z
    verteilung = " ".join("%sx%d" % kv for kv in sorted(zustaende.items()))
    return "Zustand %s, %d Prozesse (%s), %.1f CPU-s" % (
        haupt, sum(zustaende.values()), verteilung or "-", cpu)


class _Verbindung:
    """Ein Chromium-Prozess und seine Steuer-Pipe. Mehrere Tabs teilen sie;
    jeder Aufruf laeuft unter `sperre` (RLock), Antworten kommen nach id."""

    def __init__(self, binpath, nice=None):
        self.binpath = binpath
        self.nice = nice
        self._proc = None
        self._w = self._r = None
        self._puffer = b""
        self._id = 0
        self.sperre = threading.RLock()
        self.generation = 0          # zaehlt Starts: ein Tab erkennt daran den Neustart
        self.letzter_start = 0.0
        self.tabs = set()

    def lebt(self):
        return self._proc is not None and self._proc.poll() is None

    def starten(self):
        self.beenden()
        self.letzter_start = time.monotonic()
        r_zu, w_zu = os.pipe()     # wir -> Chromium (dort fd 3)
        r_von, w_von = os.pipe()   # Chromium -> wir (dort fd 4)

        def _fds():
            # Nach dem fork, vor dem exec: die Pipe-Enden auf 3 und 4 legen.
            # Erst wegkopieren — liegt r_zu zufaellig schon auf 4, wuerde das
            # zweite dup2 es ueberschreiben.
            a = fcntl.fcntl(r_zu, fcntl.F_DUPFD, 10)
            b = fcntl.fcntl(w_von, fcntl.F_DUPFD, 10)
            os.dup2(a, 3)
            os.dup2(b, 4)

        try:
            # Eigene Prozessgruppe: beenden() trifft mit killpg auch Zygote
            # und Renderer, die sonst als Waisen weiterliefen.
            self._proc = subprocess.Popen(
                browser_cmd(self.binpath, self.nice), pass_fds=(r_zu, w_von, 3, 4),
                preexec_fn=_fds, start_new_session=True,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL)
        except OSError as e:
            for fd in (r_zu, w_zu, r_von, w_von):
                os.close(fd)
            raise OverlayBrowserFehler("Chromium nicht startbar: %s" % e) from e
        os.close(r_zu)
        os.close(w_von)
        self._w, self._r = w_zu, r_von
        self._puffer = b""
        self.generation += 1

    def beenden(self):
        p, self._proc = self._proc, None
        for fd in (self._w, self._r):
            if fd is not None:
                try:
                    os.close(fd)
                except OSError:
                    pass   # Aufraeumen: schon zu ist so gut wie zu
        self._w = self._r = None
        if p is None:
            return
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass       # Aufraeumen: Gruppe schon weg
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()
            try:
                p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                log.warning("Overlay-Browser: pid %s nach SIGKILL nicht beendet "
                            "— bleibt als Zombie, bis er endet.", p.pid)
        # v5.3.1: SIGKILL an die Gruppe ist zugestellt, nicht vollzogen. Zygote
        # und Renderer sind nicht unsere Kinder, p.wait() wartet nur auf den
        # Hauptprozess — in der CI stand ein Helfer danach noch in /proc
        # (W170-Vertrag, 1 von 4 Laeufen). Kurz warten, bis die Gruppe leer ist.
        frist = time.monotonic() + 2.0
        rest = _gruppe_lebend(p.pid)
        while rest and time.monotonic() < frist:
            time.sleep(0.01)
            rest = _gruppe_lebend(p.pid)
        if rest:
            log.warning("Overlay-Browser: %d Prozess(e) der Gruppe %s leben 2 s nach "
                        "SIGKILL noch (%s) — haengen vermutlich im Kernel (Platte/NFS).",
                        len(rest), p.pid, ",".join(rest[:5]))

    def _befund(self):
        """Zustand des Browsers fuer eine Meldung „keine Antwort" (v5.15)."""
        p = self._proc
        if p is None:
            return "kein Chromium-Prozess"
        if p.poll() is not None:
            return "Chromium beendet, rc %s" % p.returncode
        return "Chromium pid %d, %.0f s seit Start: %s" % (
            p.pid, time.monotonic() - self.letzter_start, gruppe_befund(p.pid))

    def aufruf(self, methode, params, frist, sitzung=None):
        if self._w is None:
            raise OverlayBrowserFehler("Browser nicht gestartet")
        self._id += 1
        nachricht = {"id": self._id, "method": methode, "params": params}
        # Target.* geht an den Browser selbst, alles andere an die Seite.
        if sitzung and not methode.startswith("Target."):
            nachricht["sessionId"] = sitzung
        try:
            os.write(self._w, json.dumps(nachricht).encode() + b"\0")
        except OSError as e:
            raise OverlayBrowserFehler("%s: Pipe zu (%s)" % (methode, e)) from e
        while True:
            while b"\0" not in self._puffer:
                rest = frist - time.monotonic()
                if rest <= 0:
                    raise OverlayBrowserFehler("%s: keine Antwort (%s)" % (
                        methode, self._befund()))
                bereit, _, _ = select.select([self._r], [], [], rest)
                if not bereit:
                    continue
                stueck = os.read(self._r, 1 << 20)
                if not stueck:
                    raise OverlayBrowserFehler("%s: Chromium beendet" % methode)
                self._puffer += stueck
            roh, self._puffer = self._puffer.split(b"\0", 1)
            antwort = json.loads(roh)
            if antwort.get("id") != self._id:
                continue            # Ereignis oder Antwort eines anderen Tabs
            if "error" in antwort:
                raise OverlayBrowserFehler("%s: %s" % (
                    methode, antwort["error"].get("message", antwort["error"])))
            return antwort.get("result") or {}


VERSUCH_S = 3.0                   # je Ladeversuch (v5.6-W197), nicht je Start
_GETEILT = {}                     # (binpath, nice) -> _Verbindung
_GETEILT_SPERRE = threading.Lock()


def _verbindung_fuer(binpath, nice):
    """Die geteilte Verbindung fuer diesen Browser — oder eine eigene."""
    if not teilen():
        return _Verbindung(binpath, nice)
    with _GETEILT_SPERRE:
        v = _GETEILT.get((binpath, nice))
        if v is None:
            v = _GETEILT[(binpath, nice)] = _Verbindung(binpath, nice)
        return v


def lage() -> dict:
    """Fuer /healthz: wie viele Browser fuer wie viele Tabs laufen."""
    with _GETEILT_SPERRE:
        vs = list(_GETEILT.values())
    return {"teilen": teilen(), "browser": sum(1 for v in vs if v.lebt()),
            "tabs": sum(len(v.tabs) for v in vs)}


# v5.30-W18 — DIE SEITE BEWEGT SICH NUR NOCH FUER DAS BILD, DAS MAN HOLT.
#
# Eine Overlay-Seite animiert mit 60 Bildern je Sekunde, geholt wird eines je
# Sekunde (RESTREAM_OVERLAY_HTML_FPS). Chromium malte die uebrigen 59 fuer
# niemanden: gemessen 1,1 bis 1,3 Kerne fuer das eigene Overlay (720x1280,
# ohne Grafikkarte), so viel wie der ganze Sender. Mit dem Schrittbetrieb sind
# es 0,12.
#
# requestAnimationFrame sammelt die Rueckrufe nur noch ein, und laufende CSS-
# Animationen werden angehalten. Vor jedem Bild geht beides um die Zeit
# weiter, die seit dem letzten vergangen ist: endliche Animationen enden dabei
# regulaer (animationend feuert), endlose stehen da, wo sie ohnehin staenden.
# requestAnimationFrame laeuft in bis zu acht Teilschritten, weil Seiten
# Bewegungen je Aufruf glaetten — ein einziger je Sekunde liesse sie kriechen.
#
# `bekannt` haelt die Animationen fest: das Objekt aus getAnimations() darf
# der Speicherbereiniger sonst ersetzen, und eine vergessene Animation bliebe
# fuer immer angehalten. Was die Seite selbst angehalten hat, bleibt es.
_SCHRITT_JS = """(()=>{ if(window.__ncSchritt) return;
const warten=new Map(); let nr=0, letzt=performance.now(), bekannt=new Set();
window.requestAnimationFrame=f=>{ warten.set(++nr,f); return nr; };
window.cancelAnimationFrame=i=>{ warten.delete(i); };
window.__ncSchritt=()=>{
  const jetzt=performance.now(), d=Math.max(0,jetzt-letzt), n=Math.min(8,Math.max(1,Math.ceil(d/125)));
  for(let k=1;k<=n&&warten.size;k++){
    const rufe=[...warten.values()]; warten.clear();
    for(const f of rufe){ try{ f(letzt+d*k/n); }catch(e){ console.error(e); } }
  }
  letzt=jetzt;
  const da=new Set();
  for(const a of document.getAnimations()){
    try{
      if(a.playState==='running'){ a.pause(); if(!bekannt.has(a)){ da.add(a); continue; } }
      else if(a.playState!=='paused'||!bekannt.has(a)) continue;
      da.add(a);
      const ende=a.effect?a.effect.getComputedTiming().endTime:0, t=Number(a.currentTime||0)+d;
      if(Number.isFinite(ende)&&t>=ende) a.finish(); else a.currentTime=t;
    }catch(e){ console.error(e); }
  }
  bekannt=da; return n; };
})();"""


def schrittbetrieb() -> bool:
    """RESTREAM_OVERLAY_SCHRITT=0 schaltet ihn ab — fuer eine fremde Overlay-
    Seite, die eigene Zeitrechnung macht und darunter stockt."""
    return os.getenv("RESTREAM_OVERLAY_SCHRITT", "1").strip().lower() not in ("0", "false", "no", "off", "n")


class Dauerbrowser:
    """Ein Overlay-Tab in einem headless Chromium, aus dem Bilder geholt werden.

    v5.2-W193: der Chromium dahinter ist geteilt (teilen()); dieser Tab hat
    seine eigene Seite, Groesse und Sitzung. Die oeffentliche Schnittstelle ist
    dieselbe wie bis W192 — starten(), schuss(), beenden(), lebt(), starts."""

    def __init__(self, binpath, url, groesse, nice=None):
        self.binpath = binpath
        self.url = url
        self.groesse = groesse
        self.nice = nice
        self._v = None
        self._ziel = None
        self._sitzung = None
        self._gen = -1
        self.starts = 0
        self._seite_fehler_t = 0.0   # monotonic des letzten gescheiterten Ladens
        self._schritt = False        # v5.30-W18: Schrittbetrieb dieses Tabs

    @property
    def _proc(self):
        """Der Chromium-Prozess hinter diesem Tab (fuer Diagnose und Vertrag)."""
        return self._v._proc if self._v is not None else None

    def _verbindung(self):
        if self._v is None:
            self._v = _verbindung_fuer(self.binpath, self.nice)
        return self._v

    def lebt(self):
        v = self._v
        return (v is not None and v.lebt() and self._sitzung is not None
                and self._gen == v.generation)

    def starten(self, timeout=20.0):
        v = self._verbindung()
        with v.sperre:
            self._starten(timeout)

    def _starten(self, timeout):
        v = self._verbindung()
        breite, hoehe = _groesse(self.groesse)
        frist = time.monotonic() + timeout
        if not v.lebt():
            v.starten()
        v.tabs.add(self)
        self._sitzung = None
        self.starts += 1
        ziel = v.aufruf("Target.createTarget", {"url": "about:blank"},
                        frist=frist)["targetId"]
        self._ziel = ziel
        try:
            sitzung = v.aufruf("Target.attachToTarget", {"targetId": ziel, "flatten": True},
                               frist=frist)["sessionId"]
            # Transparenter Hintergrund: ohne das deckt das Overlay-Bild das
            # Quellbild weiss ab.
            v.aufruf("Emulation.setDefaultBackgroundColorOverride",
                     {"color": {"r": 0, "g": 0, "b": 0, "a": 0}}, frist=frist, sitzung=sitzung)
            v.aufruf("Emulation.setDeviceMetricsOverride",
                     {"width": breite, "height": hoehe,
                      "deviceScaleFactor": 1, "mobile": False}, frist=frist, sitzung=sitzung)
            self._schritt = schrittbetrieb()
            if self._schritt:
                # VOR der Navigation: danach liefe die Seite schon mit dem
                # echten requestAnimationFrame.
                v.aufruf("Page.enable", {}, frist=frist, sitzung=sitzung)
                v.aufruf("Page.addScriptToEvaluateOnNewDocument", {"source": _SCHRITT_JS},
                         frist=frist, sitzung=sitzung)
            nav = v.aufruf("Page.navigate", {"url": self.url}, frist=frist, sitzung=sitzung)
            if nav.get("errorText"):
                raise SeiteNichtErreichbar("%s bei %s" % (nav["errorText"], self.url))
            self._warten_bis_geladen(v, sitzung, frist)
            self._http_status_pruefen(v, sitzung, frist)
        except OverlayBrowserFehler:
            # v5.11.2: den Tab schliessen. Er blieb bis hierher offen, und
            # schuss() legte beim naechsten Takt einen WEITEREN an — bei einer
            # toten Seite einen je Sekunde, bis der Speicher voll ist.
            self._seite_fehler_t = time.monotonic()
            self._tab_schliessen(v)
            raise
        self._seite_fehler_t = 0.0
        self._sitzung = sitzung
        self._gen = v.generation

    def _warten_bis_geladen(self, v, sitzung, frist):
        letzter = None
        while time.monotonic() < frist:
            try:
                # v5.6-W197: jeder Versuch mit EIGENER kurzer Frist. Bis hierher
                # bekam er die ganze Startfrist — antwortete Chromium auf einen
                # Versuch nicht (Ausfuehrungskontext waehrend der Navigation
                # neu, Maschine unter Last bei nice 12), frass dieser eine die
                # 30 s, und ein zweiter Versuch fand nie statt: „Seite nicht
                # geladen: Runtime.evaluate: keine Antwort" (W170-Vertrag in
                # der CI, 3.14). Eine verspaetete Antwort auf den alten Versuch
                # verwirft aufruf() an der id.
                erg = v.aufruf("Runtime.evaluate",
                               {"expression": "document.readyState",
                                "returnByValue": True},
                               frist=min(frist, time.monotonic() + VERSUCH_S),
                               sitzung=sitzung)
                if (erg.get("result") or {}).get("value") == "complete":
                    return
            except OverlayBrowserFehler as e:
                if not v.lebt():
                    raise
                letzter = e
            time.sleep(0.1)
        raise OverlayBrowserFehler("Seite nicht geladen: %s" % (letzter or self.url))

    def _tab_schliessen(self, v):
        """Den eigenen Tab schliessen, den Browser (und die anderen Tabs) lassen."""
        if self._ziel and v.lebt():
            try:
                v.aufruf("Target.closeTarget", {"targetId": self._ziel},
                         frist=time.monotonic() + 5)
            except OverlayBrowserFehler as e:
                log.warning("Overlay-Browser: Tab nach Ladefehler nicht schliessbar (%s) "
                            "— er belegt Speicher bis zum naechsten Neustart.", e)
        self._ziel = self._sitzung = None

    def _http_status_pruefen(self, v, sitzung, frist):
        """Ein 401/404 laedt ohne errorText — und zeigt dann die Anmeldeseite
        oder „Chat-Kasten fehlt" im Sendebild. Der Status kommt aus der
        Navigation Timing API (Chrome >= 109); fehlt er (0/None), gilt die
        Seite als geladen — ein aelterer Chromium soll nicht am Pruefen
        scheitern, sondern weiter Bilder liefern."""
        erg = v.aufruf("Runtime.evaluate",
                       {"expression": "(performance.getEntriesByType('navigation')[0]"
                                      "||{}).responseStatus||0",
                        "returnByValue": True},
                       frist=min(frist, time.monotonic() + VERSUCH_S), sitzung=sitzung)
        status = (erg.get("result") or {}).get("value") or 0
        if isinstance(status, (int, float)) and int(status) >= 400:
            raise SeiteNichtErreichbar("HTTP %d bei %s" % (int(status), self.url))

    def beenden(self):
        """Den Tab schliessen; war er der letzte, den ganzen Browser."""
        v = self._v
        if v is None:
            return
        with v.sperre:
            v.tabs.discard(self)
            if self._ziel and v.lebt() and v.tabs and self._gen == v.generation:
                try:
                    v.aufruf("Target.closeTarget", {"targetId": self._ziel},
                             frist=time.monotonic() + 5)
                except OverlayBrowserFehler as e:
                    log.warning("Overlay-Browser: Tab liess sich nicht schliessen (%s) "
                                "— er belegt Speicher bis zum naechsten Neustart.", e)
            self._ziel = self._sitzung = None
            if not v.tabs:
                v.beenden()

    def schuss(self, timeout=15.0):
        """PNG-Bytes des aktuellen Overlays. Startet einen gestorbenen Browser
        neu, aber hoechstens alle NEUSTART_RUHE_S. Wirft OverlayBrowserFehler."""
        v = self._verbindung()
        with v.sperre:
            if not self.lebt():
                if not v.lebt():
                    rest = NEUSTART_RUHE_S - (time.monotonic() - v.letzter_start)
                    if self.starts and rest > 0:
                        raise OverlayBrowserFehler(
                            "Chromium gestorben (rc %s), Neustart in %.0f s"
                            % (v._proc.returncode if v._proc else "?", rest))
                elif self._seite_fehler_t:
                    # Dieselbe Ruhe fuer eine tote SEITE: sonst laedt jeder
                    # Takt sie neu (Tab auf, Navigation, Tab zu — je Sekunde).
                    rest = NEUSTART_RUHE_S - (time.monotonic() - self._seite_fehler_t)
                    if rest > 0:
                        raise SeiteNichtErreichbar(
                            "Seite nicht erreichbar, neuer Versuch in %.0f s: %s"
                            % (rest, self.url))
                self._starten(timeout)
            try:
                frist = time.monotonic() + timeout
                if self._schritt:
                    v.aufruf("Runtime.evaluate",
                             {"expression": "window.__ncSchritt&&window.__ncSchritt()"},
                             frist=frist, sitzung=self._sitzung)
                erg = v.aufruf("Page.captureScreenshot", {"format": "png"},
                               frist=frist, sitzung=self._sitzung)
            except OverlayBrowserFehler:
                # Ein haengender Browser haengt fuer alle Tabs — beenden, sonst
                # wartet jeder Takt jedes Restreams wieder 15 s auf nichts.
                v.beenden()
                raise
            return base64.b64decode(erg.get("data") or "")


# ---- BH-9 (Bughunt v5.11): der FIFO-Schreiber des HTML-Overlays -------------
_PNG_KOPF = b"\x89PNG\r\n\x1a\n"
_PNG_ENDE = b"IEND\xaeB`\x82"     # Typ + CRC des IEND-Blocks: die letzten 8 Bytes


def png_vollstaendig(daten) -> bool:
    """Kopf UND Schlussblock da? Ein abgeschnittenes PNG — ein Einzelschuss-
    Chromium, der mitten im Schreiben geerntet wurde, kommt mit „> 100 Bytes"
    durch — zerlegt ffmpegs image2pipe Bild fuer Bild, und das Sendebild
    friert ohne jede Zeile im Log."""
    return bool(daten) and daten.startswith(_PNG_KOPF) and daten.endswith(_PNG_ENDE)


def fifo_schreiben(fifo, png, stop, takt, melden, name="html-overlay-fifo"):
    """Fester Takt: jede Periode das aktuelle PNG in die FIFO, die ffmpeg liest.

    Das Design gegen den gefaehrlichsten Fehlerfall bleibt (ein stallender
    Overlay-Eingang stallt den GANZEN ffmpeg): es wird IMMER geschrieben,
    notfalls das letzte gute Bild. open() blockiert, bis ffmpeg liest —
    deshalb laeuft das in einem eigenen Faden.

    BH-9: bis hierher stand in bot.py `except Exception: pass` um das Lesen
    und noch einmal um alles. Schlimmer: ein OSError beim LESEN des PNG fiel
    in denselben Zweig wie „ffmpeg weg" und beendete den Schreiber still —
    der Overlay-Eingang stand, ffmpeg wiederholte das letzte Bild (eof_action
    =repeat), und das Log blieb leer. Jetzt getrennt:

      PNG fehlt / unlesbar / abgeschnitten  -> melden(name, e) (_loop_fehler
                                               des Bots: erste Meldung sofort),
                                               das letzte gute Bild weiter
      Schreiben scheitert (BrokenPipe)       -> ffmpeg ist weg: INFO, Ende
      FIFO nicht zu oeffnen                  -> gestoppt: INFO; sonst melden
    """
    try:
        f = open(fifo, "wb")
    except OSError as e:
        if stop.is_set():
            log.info("%s: %s beim Stopp nicht mehr zu oeffnen (%s) — Schreiber endet.",
                     name, fifo, e)
        else:
            melden(name, e)
        return
    letztes = b""
    try:
        while not stop.is_set():
            daten = b""
            try:
                with open(png, "rb") as im:
                    daten = im.read()
                if not png_vollstaendig(daten):
                    raise OverlayBrowserFehler(
                        "%s ist kein vollstaendiges PNG (%d Bytes) — das letzte gute "
                        "Bild bleibt stehen" % (png, len(daten)))
                letztes = daten
            except Exception as e:
                melden(name, e)
                # Noch gar kein gutes Bild: dann eben dieses, wie bis BH-9 jedes.
                # Ohne jedes Bild wartet ffmpegs overlay-Filter auf den ersten
                # Frame — und haelt damit den ganzen Sender an.
                letztes = letztes or daten
            if letztes:
                try:
                    f.write(letztes)
                    f.flush()
                except OSError as e:          # BrokenPipeError gehoert dazu
                    log.info("%s: ffmpeg liest %s nicht mehr (%s) — Schreiber endet.",
                             name, fifo, e)
                    return
            stop.wait(takt)
    finally:
        try:
            f.close()
        except OSError:
            pass   # Aufraeumen: Pipe schon zu — der Rest im Puffer will niemand mehr
