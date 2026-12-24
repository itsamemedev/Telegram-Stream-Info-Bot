"""nc.restream_targets — SYMMETRISCHE Multistream-Ziel-Auflösung + ffmpeg-Ausgabebau.

v4.0-W77: „Kein Haupt-Restream mehr." Kick, Twitch und YouTube sind GLEICH
berechtigt. Es gibt kein Primär-Ziel: jede Plattform sendet, sobald ihre
Ingest-URL + Stream-Key gesetzt sind (global via configure() aus der Env ODER
pro Restream via Override), und jedes tee-Ziel trägt onfail=ignore — fällt eine
Plattform weg, laufen die anderen unbeirrt weiter. Die B123-Verify-Loop erkennt
echtes Sterben je Ziel separat und startet gezielt neu.

Vorher war Kick das fest verdrahtete Basis-Ziel (immer ffmpeg-Ausgang) und
Twitch/YouTube opt-in-Extras (per Default AUS). Diese Asymmetrie ist entfernt.

Rein/ohne Bot-Abhängigkeit — konfiguriert via configure(), das bot.py mit
den Env-Werten füttert. Reihenfolge (kick, twitch, youtube) ist nur stabil, NICHT
privilegierend.
"""

_ORDER = ("kick", "twitch", "youtube")

_CFG = {
    "kick_ingest": "", "kick_key": "", "kick_enabled": True,
    "twitch_ingest": "", "twitch_key": "", "twitch_enabled": True,
    "youtube_ingest": "", "youtube_key": "", "youtube_enabled": True,
}


def configure(**kw):
    """bot.py reicht die Env-Konfiguration rein. Unbekannte Keys ignoriert.
       Legacy-Keys (kick_hard) werden stillschweigend geschluckt — es gibt kein
       hartes Primär-Ziel mehr, alle Ziele sind weich (onfail=ignore)."""
    for k, v in kw.items():
        if k in _CFG:
            _CFG[k] = v
    # Legacy: kick_hard existiert nicht mehr; bewusst ignoriert.


def _norm(ingest, key):
    return ingest.rstrip("/") + "/" + key


def _platform_target(name, overrides=None):
    """(name, url) für EINE Plattform, wenn aktiv+konfiguriert — sonst None.
       overrides: {name: (ingest, key)} pro Restream (schlägt die Env-Globals)."""
    if not _CFG.get(f"{name}_enabled", True):
        return None
    ing = key = ""
    if overrides and name in overrides:
        ing, key = (overrides[name] or ("", ""))
        ing, key = (ing or "").strip(), (key or "").strip()
    if not (ing and key):
        ing, key = _CFG.get(f"{name}_ingest", ""), _CFG.get(f"{name}_key", "")
    if ing and key:
        return (name, _norm(ing, key))
    return None


def active_targets(overrides=None):
    """Alle gleichberechtigten Ziele als [(name, url), …] — jede aktive,
       konfigurierte Plattform. Keine ist „primär". Leer = nichts konfiguriert."""
    out = []
    for name in _ORDER:
        t = _platform_target(name, overrides)
        if t:
            out.append(t)
    return out


# ── v5.35-W23: jedes Ziel hat seinen eigenen Faden ────────────────────────
# Der `tee`-Muxer schreibt seine Ziele der Reihe nach, im selben Faden wie der
# Encoder. Gemessen an zwei Zielen: faellt die Leitung zu Twitch aus, steht
# zehn Sekunden spaeter auch Kick, und dann stirbt der Sender. `onfail=ignore`
# hilft dagegen nicht — es greift bei einem FEHLER, nicht beim Warten.
#
# Der `fifo`-Muxer gibt jedem Ziel eine Schlange und einen Faden. Klemmt eines,
# laeuft nur seine Schlange voll und wird verworfen; reisst es ab, verbindet er
# es neu. Der Sender ueberlebt damit auch den Ausfall der ganzen Leitung.
#
#   Schlange   rund 77 Pakete je Sekunde (30 Bilder, 47 Tonstuecke) → 13 s.
#   Zeitlimit  8 s ohne Fortschritt am Socket. Ein kurzer Haenger heilt in der
#              Verbindung selbst (TCP wiederholt), ein laengerer nicht mehr: die
#              Abstaende der Wiederholung wachsen auf bis zu zwei Minuten.
#   Versuche   alle 5 s, 180-mal: eine Viertelstunde bei sofortiger Absage,
#              39 Minuten bei einer toten Leitung. Danach gibt der Muxer das
#              Ziel auf wie frueher, und der Waechter uebernimmt.
FIFO_SCHLANGE = 1000
FIFO_ZEITLIMIT_US = 8_000_000
FIFO_WARTEN_S = 5
FIFO_VERSUCHE = 180
_FIFO = (("queue_size", FIFO_SCHLANGE), ("drop_pkts_on_overflow", 1),
         ("attempt_recovery", 1), ("recover_any_error", 1),
         ("restart_with_keyframe", 1), ("recovery_wait_time", FIFO_WARTEN_S),
         ("max_recovery_attempts", FIFO_VERSUCHE))


def _slot(url, soft=True, heilung=False, verbinden=True):
    of = ":onfail=ignore" if soft else ""
    # Das Zeitlimit gehoert HIERHER und nicht in `fifo_options`: sobald ein
    # Ziel eigene Optionen traegt, ersetzt der tee-Muxer `format_opts` durch
    # sie (tee.c, open_slave). Dort eingetragen verschwand es ohne ein Wort,
    # und ein stummes Ziel hing, bis TCP aufgab.
    zl = f":rw_timeout={FIFO_ZEITLIMIT_US}" if heilung else ""
    if heilung and not verbinden:
        # Nur diese eine Option weicht ab, der Rest gilt weiter: eigener Faden,
        # eigene Schlange — aber ein Abriss ist endgueltig (gemessen: eine
        # Verbindung statt einer je Sekunde, das andere Ziel laeuft durch).
        zl += ":fifo_options=attempt_recovery=0"
    return f"[f=flv{of}:flvflags=no_duration_filesize{zl}]{url}"


def build_output_args(targets, heilung=False, ohne=()):
    """ffmpeg-Ausgabe für eine FLACHE Zielliste [(name, url), …] — alle gleich.

    - 0 Ziele → [] (Aufrufer muss vorher prüfen; ohne Ziel kein Sinn).
    - 1 Ziel  → `single_output_args`.
    - >1 Ziel → tee-Muxer, JEDES Ziel mit onfail=ignore (echte Gleichbehandlung:
      fällt eine Plattform, senden die anderen weiter; der geteilte TikTok-Input
      reißt nicht ab).

    `heilung` (v5.35): jedes Ziel über den `fifo`-Muxer, siehe oben. Ohne sie
    ist es der Bau von davor — ein Ziel, das abreißt, bleibt weg.
    `ohne`: Namen, die sich dabei NICHT selbst neu verbinden (sie werden
    angenommen und gleich wieder hinausgeworfen, nc/zielleitung.py).

    URLs bleiben ROH (kein Backslash-Escaping der ':' ) — der Bot startet ffmpeg
    über exec (keine Shell); der tee-Muxer parst rtmps://host:443/app/key korrekt.
    """
    urls = [u for _n, u in targets]
    if not urls:
        return []
    if len(urls) == 1:
        return single_output_args(urls[0], heilung and targets[0][0] not in ohne)
    outs = [_slot(u, soft=True, heilung=heilung, verbinden=n not in ohne) for n, u in targets]
    fifo = (["-use_fifo", "1", "-fifo_options",
             ":".join(f"{k}={v}" for k, v in _FIFO)] if heilung else [])
    return ["-flags", "+global_header", "-f", "tee"] + fifo + ["|".join(outs)]


def single_output_args(target, heilung=False):
    """Ausgabe-Argumente für GENAU EIN Ziel (Kick allein oder ein
    unabhängiger Relay-Prozess)."""
    if not heilung:
        return ["-f", "flv", "-flvflags", "no_duration_filesize", target]
    # `fifo` verlangt keinen globalen Kopf, FLV braucht ihn: ohne das Flag
    # stuenden SPS/PPS nur im Strom, und das Ziel bekaeme nie ein Bild.
    raus = ["-flags", "+global_header", "-f", "fifo", "-fifo_format", "flv"]
    for k, v in _FIFO:
        raus += ["-" + k, str(v)]
    return raus + ["-format_opts", "rw_timeout=%d:flvflags=no_duration_filesize"
                   % FIFO_ZEITLIMIT_US, target]


# ──────────────────────────────────────────────────────────────────────────
# Rückwärtskompatible Helfer — bestehende Aufrufer/Contracts weiter bedienen.
# ──────────────────────────────────────────────────────────────────────────
def multistream_targets(overrides=None):
    """Legacy: „Zusatz"-Ziele = alle aktiven AUSSER kick. Es gibt zwar kein
       Primär-Ziel mehr, aber ein paar Aufrufer (Status/Labels) fragen weiter
       nach den Nicht-Kick-Zielen. Liefert Twitch/YouTube, sobald konfiguriert."""
    return [(n, u) for n, u in active_targets(overrides) if n != "kick"]
