"""nc.lastzuordnung — v5.14: WER frisst die Kerne? (bot-frei, liest /proc)

DER ANLASS (Logs vom 02./03.12.)
  „Restream #76: startet mit Drossel Stufe 5 … frei 0.0 von 8 Kernen (Load
  49.1)". Neunzehnmal in zwei Tagen, und jede dieser Zeilen nahm AZRAEL aus
  dem Sendebild. Was die Last war, stand nirgends: Aufnahmen, Whisper, das
  lokale Sprachmodell, drei Sende-Encodes, Chromium fuer den Chat-Kasten — die
  Drossel sah nur die Summe (os.getloadavg) und drehte am Einzigen, was sie
  selbst in der Hand hat, dem eigenen Encode.

DIE MESSUNG
  /proc/<pid>/stat traegt je Prozess die verbrauchte CPU-Zeit (utime+stime in
  Takten). Zwei Messungen im Abstand von Minuten ergeben je Prozess die
  belegten Kerne; die Kommandozeile ordnet ihn einer ROLLE zu. Gezaehlt
  werden Kerne, nicht Prozent: „Whisper 3,1 Kerne" sagt auf einer 8-Kern-Box
  sofort, was es bedeutet.

  Kein psutil (nicht im Bestand, und tools/abhaengigkeiten.py sperrt neue
  Pakete): die drei Felder aus /proc reichen. Ohne /proc (kein Linux) ist das
  Ergebnis ehrlich „unbekannt", nie „alles ruhig".
"""

import os
from nc.envnum import ziffern as _ziffern   # v5.21: statt str.isdigit() ("²")

# Rolle -> Erkennungsmerkmale in der Kommandozeile (klein geschrieben). Die
# Reihenfolge entscheidet: ein ffmpeg mit „-f flv" ist ein Sende-Encode, auch
# wenn „recordings" im Pfad einer Overlay-Datei steht.
ROLLEN = (
    ("llm", ("llama-server", "llama.cpp", "llamacpp")),
    ("whisper", ("faster_whisper", "faster-whisper", "whisper")),
    ("restream", ("-f flv", "-f tee", "rtmp://", "rtmps://", "-f mpegts pipe:1")),
    ("aufnahme", ("yt-dlp", "streamlink", "recordings/tiktok_live", "-c copy")),
    ("kodieren", ("libx264", "-segment_time", "_dcpart", "_part_re_", ".chat.tmp.mp4")),
    ("browser", ("chromium", "chrome", "headless")),
    ("tts", ("piper",)),
    ("bot", ("bot.py", "nightcrawler")),
)

ABHILFE = {
    "llm": "lokales Sprachmodell entlasten: BRAIN_LLM_PLAETZE=1 oder ein kleineres Modell; "
           "AZRAEL_LLM=auto laesst die Cloud mitarbeiten",
    "whisper": "Transkription entlasten: WHISPER_MODEL kleiner (tiny/base) oder "
               "LIVE_REACT_MAX_USERS senken",
    "restream": "weniger Ziele je Restream oder RESTREAM_MAX_CONCURRENT senken — jeder "
                "Sende-Encode kostet einen bis zwei Kerne",
    "aufnahme": "weniger gleichzeitige Aufnahmen (Tracking pausieren) — Aufnahmen selbst "
                "kopieren nur, teuer ist, was danach kommt",
    "kodieren": "Upload-Neukodieren laeuft durch die Encode-Warteschlange — ENCODE_PARALLEL "
                "senken, dann wartet es statt zu bremsen",
    "browser": "Chat-Kasten aus Chromium abschalten (RESTREAM_CHAT_BILD=0) — der Text-Chat "
               "kostet fast nichts",
    "tts": "Piper laeuft nur beim Sprechen — ein Dauerwert hier ist ein haengender Prozess",
    "bot": "der Bot selbst — /api/debug/threads zeigt, welche Schleife rechnet",
    "sonstiges": "ein Prozess ausserhalb des Bots — `top -o %CPU` auf dem Server",
}


def rolle(cmdline) -> str:
    """Kommandozeile -> Rolle (siehe ROLLEN), sonst 'sonstiges'."""
    c = " ".join(str(cmdline or "").split()).lower()
    for name, merkmale in ROLLEN:
        if any(m in c for m in merkmale):
            return name
    return "sonstiges"


def _lesen(pfad):
    with open(pfad, "rb") as f:
        return f.read()


def schnappschuss(proc="/proc"):
    """-> {pid: (rolle, takte)} aller lesbaren Prozesse, oder None ohne /proc.

    Ein Prozess, der zwischen listdir und open endet, fehlt einfach — er
    belegt danach ohnehin keinen Kern mehr."""
    if not os.path.isdir(proc):
        return None
    aus = {}
    for name in os.listdir(proc):
        if not _ziffern(name):
            continue
        try:
            stat = _lesen(os.path.join(proc, name, "stat")).decode("ascii", "replace")
            cmd = _lesen(os.path.join(proc, name, "cmdline")).replace(b"\0", b" ")
        except OSError:
            continue        # Prozess endete gerade — kein Befund, keine Last mehr
        # Feld 2 (comm) steht in Klammern und darf Leerzeichen tragen: hinter
        # der LETZTEN Klammer weiterzaehlen. utime/stime sind dort Feld 12/13.
        rest = stat[stat.rfind(")") + 2:].split()
        if len(rest) < 13:
            continue
        takte = int(rest[11]) + int(rest[12])
        komm = stat[stat.find("(") + 1:stat.rfind(")")]
        aus[int(name)] = (rolle(cmd.decode("utf-8", "replace") or komm), takte)
    return aus


def verbrauch(vorher, nachher, sekunden, hz=None):
    """Zwei Schnappschuesse -> {rolle: belegte Kerne}, absteigend sortiert.

    Nur Prozesse, die in BEIDEN stehen, zaehlen — ein neuer Prozess haette
    sonst seine ganze bisherige Laufzeit in diesem Fenster."""
    hz = hz or os.sysconf("SC_CLK_TCK")
    sek = max(1e-6, float(sekunden))
    summe = {}
    for pid, (rl, t1) in (nachher or {}).items():
        alt = (vorher or {}).get(pid)
        if alt is None or alt[0] != rl or t1 < alt[1]:
            continue
        summe[rl] = summe.get(rl, 0.0) + (t1 - alt[1]) / hz / sek
    return dict(sorted(((k, round(v, 2)) for k, v in summe.items() if v >= 0.05),
                       key=lambda kv: -kv[1]))


def befund(load1, kerne, kerne_je_rolle, grenze=1.25):
    """-> None oder (schwere, text, abhilfe) fuer eine ueberlastete Box.

    Ueberlast heisst: Load ueber `grenze` je Kern. Die Rolle mit den meisten
    Kernen bekommt die Abhilfe — sie zu entlasten bringt am meisten."""
    kerne = max(1, int(kerne or 1))
    verh = float(load1 or 0.0) / kerne
    erg = None
    if verh >= grenze:
        oben = list((kerne_je_rolle or {}).items())[:4]
        teile = ", ".join("%s %.1f" % (r, k) for r, k in oben)
        schwere = "fehler" if verh >= 2.0 else "warn"
        erst = oben[0][0] if oben else "sonstiges"
        erg = (schwere,
               "Box ueberlastet: Load %.1f auf %d Kernen — %s" % (
                   load1, kerne, ("belegt: %s Kerne" % teile) if teile
                   else "Verbrauch je Rolle unbekannt"),
               ABHILFE.get(erst, ABHILFE["sonstiges"]))
    return erg


# ── Fortlaufende Messung (der Last-Waechter ruft sie, brain/agents.py) ─────
# Der vorige Schnappschuss und das letzte Ergebnis liegen hier, damit die
# Drossel-Meldung der Sendung sie lesen kann, ohne selbst /proc zu lesen:
# sie steht im Event-Loop, und dreihundert Dateien sind dort kein Messwert,
# sondern eine Stockung.
_STAND = {"vorher": None, "t": None, "lage": None, "lage_t": None}
MINDEST_FENSTER_S = 20.0


def messen(jetzt, proc="/proc", load1=None, kerne=None) -> dict:
    """-> {"gemessen", "rollen", "load1", "kerne", "befund"}.

    Die erste Messung hat nichts zum Vergleichen: gemessen=False, kein Befund
    — „unbekannt", nie „alles ruhig"."""
    nachher = schnappschuss(proc)
    if load1 is None and hasattr(os, "getloadavg"):     # Windows kennt es nicht
        try:
            load1 = os.getloadavg()[0]
        except OSError:
            load1 = None    # „nicht ermittelbar" — der Befund sagt dann „unbekannt"
    kerne = kerne or os.cpu_count() or 1
    vorher, t0 = _STAND["vorher"], _STAND["t"]
    aus = {"gemessen": False, "rollen": {}, "load1": load1, "kerne": kerne, "befund": None}
    if nachher is not None and vorher is not None and t0 is not None \
            and float(jetzt) - t0 >= MINDEST_FENSTER_S:
        rollen = verbrauch(vorher, nachher, float(jetzt) - t0)
        aus.update(gemessen=True, rollen=rollen,
                   befund=befund(load1, kerne, rollen) if load1 is not None else None)
        _STAND["lage"], _STAND["lage_t"] = aus, float(jetzt)
    if nachher is not None and (t0 is None or float(jetzt) - t0 >= MINDEST_FENSTER_S):
        _STAND["vorher"], _STAND["t"] = nachher, float(jetzt)
    return aus


def zuletzt(jetzt, max_alter_s=900.0):
    """Die letzte Messung, wenn sie hoechstens `max_alter_s` alt ist, sonst None."""
    t = _STAND["lage_t"]
    if t is None or float(jetzt) - t > max_alter_s:
        return None
    return _STAND["lage"]


def zusatz(jetzt) -> str:
    """Satz fuer eine Ueberlast-Meldung: wer belegt die Kerne, und was hilft.
    Ohne frische Messung leer — eine alte Zuordnung waere eine Behauptung."""
    lage = zuletzt(jetzt)
    if not lage or not lage.get("rollen"):
        return ""
    oben = list(lage["rollen"].items())[:3]
    teile = ", ".join("%s %.1f" % (r, k) for r, k in oben)
    return " Belegt: %s Kerne — %s." % (teile, ABHILFE.get(oben[0][0], ABHILFE["sonstiges"]))


def leeren() -> None:
    _STAND.update(vorher=None, t=None, lage=None, lage_t=None)
