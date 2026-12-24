"""nc.restreamcmd — die ffmpeg-Kommandozeile des Relays, aus bot.py heraus.

188 Zeilen, die nichts tun ausser eine Argumentliste zu bauen: Input-Haertung,
Filtergraph, Encoder-Profil, tee-Ausgaenge. Genau die Sorte Code, die sich
vollstaendig pruefen laesst, ohne dass ein einziges ffmpeg laeuft — geprueft
wird, WAS aufgerufen wird, nicht was das Werkzeug daraus macht. In dieser
Umgebung gibt es kein ffmpeg; im Monolithen war dieser Teil deshalb faktisch
ungetestet.

**Die Cookie-Zeile ist der Grund, warum das hier sauber getrennt gehoert.**
Der gebaute Befehl traegt in `-headers` einen vollstaendigen Cookie-Header der
TikTok-Session. Wer ihn ungefiltert loggt, schreibt die Session ins Klartext-
Log (F4). Der Redaktionspfad liegt in nc/logsafe.py und darf nicht umgangen
werden — auch nicht "nur zum Debuggen". Ein Vertrag haelt das fest.

Verhalten bitgenau wie im Monolithen. Der Rumpf ist ZEICHENGLEICH uebernommen;
die Werte, die vorher Modul-Globale von bot.py waren, sind hier Modul-Globale,
die configure() belegt. Ein Umschreiben auf _CFG["…"]-Zugriffe haette jede der
188 Zeilen zu einer moeglichen Regression gemacht, fuer einen Pfad, den hier
nichts ausfuehren kann.

Warum configure() unbekannte Schluessel ABLEHNT, anders als nc/restream_targets:
ein Tippfehler bliebe sonst still, und der Bauer liefe mit dem Default weiter —
also mit einer anderen Bitrate, einem anderen Preset oder ohne Overlay, ohne
dass irgendetwas rot wird. Genau diese Klasse Fehler hat die Restream-Vertraege
schon dreimal gekippt.
"""

import logging
import os

from nc import audio_cue as _nc_audio
from nc import durchreicher as _nc_durch  # v4.2-W148: Zubringer ohne eigene Adresse
from nc import audiocue as _nc_audiocue
from nc import ffbuild as _nc_ffbuild
from nc import ffmpeg_filters as _nc_ff
from nc import restream_targets as _nc_rst
from nc import restream_util as _nc_rutil
from nc import restreamstate as _nc_rsstate
from nc import tonspur as _nc_tonspur
from nc import zeitglaetter as _nc_zeitglaetter

log = logging.getLogger("TikTokBot")

# Aliase auf nc-Register: bot-frei, und der Bot bindet sie nie neu. Ein
# Kontextfeld waere hier nur eine zweite Signatur, an der etwas driften kann.
_audio_cfg = _nc_audiocue.config
_restream_layout_mode = _nc_rsstate.layout_mode


def _ff_cmd(cmd, threads=None, nice=None):
    return _nc_ffbuild.ff_cmd(cmd, threads=threads, nice=nice)


def _normalize_ingest(ingest_url: str) -> str:
    return _nc_rutil.normalize_ingest(ingest_url)


# ══════════════════════════════════════════════════════════════════════════
# Vom Bot belegt — siehe configure(). Vor dem Aufruf ist alles None bzw. 0;
# das ist Absicht: der Bauer soll krachen, nicht still mit Defaults senden.
# ══════════════════════════════════════════════════════════════════════════
_cookie_header = None            # liefert den Cookie-Header der TikTok-Session
_pick_pull_proxy = None          # RECORD_PROXY -> PROXY_LIST -> TikTok-Pool
_restream_overlay_files = None   # Overlay-Textdateien je Restream-ID

FFMPEG_THREADS_LIVE = None
FFMPEG_THREADS_RELAY = None
RESTREAM_AVATAR = None
RESTREAM_AVATAR_ALPHA = None
RESTREAM_AVATAR_H = None
RESTREAM_AVATAR_LOOP = None
RESTREAM_BITRATE_K = None
RESTREAM_CANVAS_H = None
RESTREAM_CANVAS_W = None
RESTREAM_FONT = None
RESTREAM_FPS = None
RESTREAM_LOW_LATENCY = None
RESTREAM_OVERLAY = None
RESTREAM_OVERLAY_HTML_FPS = None
RESTREAM_CHAT_BILD_FPS = 1.0        # v5.9-W205: Takt des Chat-Kastens (nc/chatbild.py)
RESTREAM_RELAY_BITRATE_K = None
RESTREAM_RELAY_PRESET = None
RESTREAM_X264_PRESET = None
_RESTREAM_UA = None
_TTS_CH = None
_TTS_SR = None
_TTS_VOICE_GAIN = None

_PFLICHT = (
    "cookie_header", "pick_pull_proxy", "restream_overlay_files",
    "FFMPEG_THREADS_LIVE", "FFMPEG_THREADS_RELAY", "RESTREAM_AVATAR",
    "RESTREAM_AVATAR_ALPHA", "RESTREAM_AVATAR_H", "RESTREAM_AVATAR_LOOP",
    "RESTREAM_BITRATE_K", "RESTREAM_CANVAS_H", "RESTREAM_CANVAS_W",
    "RESTREAM_FONT", "RESTREAM_FPS", "RESTREAM_LOW_LATENCY",
    "RESTREAM_OVERLAY", "RESTREAM_OVERLAY_HTML_FPS",
    "RESTREAM_RELAY_BITRATE_K", "RESTREAM_RELAY_PRESET",
    "RESTREAM_X264_PRESET", "RESTREAM_UA", "TTS_CH", "TTS_SR",
    "TTS_VOICE_GAIN",
)


def configure(**kw):
    """Der Bot reicht seine Werte einmal beim Start herein.

    Unbekannte UND fehlende Schluessel sind ein Fehler, kein Achselzucken:
    ein stiller Default hier bedeutet eine andere Bitrate oder ein fehlendes
    Overlay im Sendebild — sichtbar erst auf dem Stream, nicht im Log.
    """
    unbekannt = sorted(set(kw) - set(_PFLICHT))
    fehlt = sorted(set(_PFLICHT) - set(kw))
    if unbekannt or fehlt:
        raise ValueError(
            "restreamcmd.configure: unbekannt=%s fehlt=%s" % (unbekannt, fehlt))
    g = globals()
    for k, v in kw.items():
        # Die drei Aufrufbaren und _RESTREAM_UA/_TTS_* tragen im Bauer einen
        # Unterstrich vorweg; der Aufrufer soll ihn nicht mitschreiben muessen.
        g[k if k in g else "_" + k] = v


def avatar_setzen(standbild, schleife, maske):
    """v5.19: die Avatar-Pfade nach einem Figurwechsel aus der Uebersicht.

    configure() verlangt bewusst ALLE Schluessel — ein Teilaufruf dort waere
    der stille Default, gegen den es gebaut ist. Der Figurwechsel aendert aber
    nur diese drei: den Rueckfall ohne Feeder (feste Schleife, Maske) und das
    Standbild. Ohne diesen Weg bauten die naechsten Sendestarts den Rueckfall
    weiter mit der alten Figur, waehrend der Feeder schon die neue zeigt."""
    global RESTREAM_AVATAR, RESTREAM_AVATAR_LOOP, RESTREAM_AVATAR_ALPHA
    RESTREAM_AVATAR, RESTREAM_AVATAR_LOOP, RESTREAM_AVATAR_ALPHA = standbild, schleife, maske


# v4.2-W48: Wo eine Schrift liegen kann, wenn die konfigurierte fehlt.
# Reihenfolge = Vorliebe: erst fette DejaVu (das ist, was RESTREAM_FONT
# ueblicherweise meint), dann die ueblichen Ersatzfamilien der Distributionen.
FONT_KANDIDATEN = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
)


def schriftart(vorgabe, kandidaten=None, pruefer=None):
    """Die erste Schrift, die wirklich auf der Platte liegt — oder None.

    Am 11.09. stand im Log zweimal "RESTREAM_OVERLAY=1, aber Font fehlt
    (/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf) — Overlay
    uebersprungen". Der Betreiber hatte das Overlay eingeschaltet und bekam
    es nicht, weil ein Paket fehlte (fonts-dejavu-core), das auf einer
    Server-Installation ueblicherweise gar nicht dabei ist. Eine Schrift
    ist aber austauschbar: fuer eine Bauchbinde zaehlt, DASS Text erscheint.

    Die konfigurierte Vorgabe hat Vorrang — wer sie setzt, will sie. Erst
    wenn sie fehlt, wird gesucht. `pruefer` ist nur fuer den Test da; ohne
    ihn entscheidet das Dateisystem.
    """
    pruef = pruefer or os.path.isfile
    if vorgabe and pruef(vorgabe):
        return vorgabe
    for pfad in (kandidaten if kandidaten is not None else FONT_KANDIDATEN):
        if pfad != vorgabe and pruef(pfad):
            return pfad
    return None


def _drawtext_chain(rid=None):
    # v4.0-W27: verbatim nach nc/ffmpeg_filters.py extrahiert (bitgenau geprüft).
    return _nc_ff.drawtext_chain(_restream_overlay_files(rid),
                                 schriftart(RESTREAM_FONT))


def _studio_chain(avatar_idx=None, rid=None, avatar_alpha_idx=None, drossel=0, chat_idx=None,
                  avatar_fps=None):
    # v4.0-W27: verbatim nach nc/ffmpeg_filters.py extrahiert (bitgenau geprüft).
    # v4.2-W60: die Leinwand kommt gedrosselt herein. Sie muss dieselbe sein,
    # die der Encoder bekommt — sonst skaliert ffmpeg das fertige Sendebild
    # noch einmal, und der Chat wird unscharf statt kleiner.
    _cw, _ch = drossel_canvas(RESTREAM_CANVAS_W, RESTREAM_CANVAS_H, drossel)
    return _nc_ff.studio_chain(_restream_overlay_files(rid),
                               schriftart(RESTREAM_FONT),
                               _cw, _ch, drossel_fps(RESTREAM_FPS, drossel),
                               avatar_idx=avatar_idx, avatar_fps=avatar_fps,
                               avatar_alpha_idx=avatar_alpha_idx,
                               avatar_h=RESTREAM_AVATAR_H, chat_idx=chat_idx)


def chat_kasten(drossel=0):
    """v5.9-W205: Lage und Groesse des Chat-Kastens auf der Leinwand, die
    der Encoder bekommt (gedrosselt wie _studio_chain) -> (x, y, b, h)."""
    _cw, _ch = drossel_canvas(RESTREAM_CANVAS_W, RESTREAM_CANVAS_H, drossel)
    return _nc_ff.chat_kasten(_cw, _ch)


# v4.2-W43: Drossel-Stufen gegen den Encode-Rueckstand.
#
# WARUM ueberhaupt: drei Ziele erzwingen den Transcode (_multi_forces_tc in
# bot.py), der Transcode laeuft mit FFMPEG_THREADS_LIVE Kernen, und faellt er
# unter Echtzeit, laufen die RTMP-Puffer leer. Dann meldet tee "Slave muxer
# failed: Broken pipe" und reisst ALLE Ziele mit, weil sie in einem Prozess
# haengen. Bis W43 hat der Bot das erkannt, einmal gewarnt und zugesehen.
#
# Die Reihenfolge ist nach Sichtbarkeit fuer den Zuschauer sortiert: ein
# schnelleres Preset kostet Bildqualitaet, die kaum jemand bemerkt; die
# Bitrate merkt man; den fehlenden Avatar sieht jeder. Deshalb faellt er
# zuletzt.
# v4.2-W49: die x264-Presets in ihrer ECHTEN Reihenfolge, schnell -> langsam.
#
# Bis hierher stand hier ("veryfast", "faster", "superfast", "ultrafast") und
# wurde vorwaerts durchlaufen. In x264 ist "faster" aber LANGSAMER als
# "veryfast" — die Notbremse trat also auf Stufe 1 aufs Gas. Im Log des
# Betreibers vom 11.09. steht genau das:
#
#     Drossel Stufe 1 von 3 (Preset faster, Bitrate 6000k)
#
# Danach wuchs der Rueckstand weiter, Stufe 2 und 3 folgten — und auf Stufe 3
# faellt der Overlay. Der Weg zum schwarzen Sendebild fuehrte durch den
# Versuch, ihn zu verhindern.
_X264_TEMPO = ("ultrafast", "superfast", "veryfast", "faster", "fast",
               "medium", "slow", "slower", "veryslow")


def drossel_preset(preset, stufe):
    """Preset um `stufe` Schritte in Richtung SCHNELLER ruecken.

    Schneller heisst in dieser Liste: kleinerer Index. Es sind genau `stufe`
    Schritte, nicht "bis ans Ende" — wer `medium` konfiguriert hat, landet auf
    der hoechsten Drossel bei `veryfast`, nicht bei `ultrafast`. Das ist
    Absicht: die Drossel ist eine Notbremse gegen einen Rueckstand, kein
    Urteil ueber die Einstellung des Betreibers.
    """
    if stufe <= 0:
        return preset
    try:
        i = _X264_TEMPO.index((preset or "").strip().lower())
    except ValueError:
        # Unbekanntes Preset: bei veryfast einsteigen. Nicht bei ultrafast —
        # sonst springt ein Tippfehler in der .env sofort auf die schlechteste
        # Qualitaetsstufe, ohne dass je ein Rueckstand vorlag.
        i = _X264_TEMPO.index("veryfast")
    return _X264_TEMPO[max(0, i - stufe)]


# v5.30-W18 — DER ENCODER KANN DASSELBE BILD BILLIGER.
#
# Gemessen am fertigen Sendebild (1920x1080@30, 3 Threads, ffmpeg 6.1), dazu
# drei fremde Clips bei 5500k und 2500k gegen die Quelle (SSIM):
#
#     veryfast wie bisher                    0,88 Kerne   Bezug
#     veryfast,  sliced-threads=0            0,76 Kerne   gleich
#     superfast, sliced-threads=0, subme=2   0,58 Kerne   hoechstens -0,13 dB
#     superfast, sliced-threads=0            0,48 Kerne   hoechstens -0,28 dB
#
# `-tune zerolatency` schaltet Slice-Threads ein: jedes Bild wird in Streifen
# zerlegt, die einzeln kodiert werden. Das spart zwei Bilder Verzoegerung
# (rund 70 ms bei einem Strom, der ohnehin Sekunden hinterherlaeuft) und
# kostet dafuer dauerhaft Rechenzeit. Bild-Threads tun dieselbe Arbeit
# billiger. subme=2 gibt superfast die feinere Bewegungssuche von veryfast
# zurueck — der Teil, den man sieht; unter Drossel faellt er weg.
RESTREAM_X264_SLICES = False     # bot.py setzt den Wert aus der .env


def x264_feinheit(preset, stufe):
    """-> Argumente hinter `-preset`: billigere Threads, feinere Suche."""
    teile = [] if RESTREAM_X264_SLICES else ["sliced-threads=0"]
    if (preset or "").strip().lower() == "superfast" and stufe <= 0:
        teile.append("subme=2")
    return ["-x264-params", ":".join(teile)] if teile else []


def drossel_bitrate(bitrate_k, stufe):
    """Ab Stufe 2 die Bitrate senken, aber nie unter 1500k."""
    if stufe < 2:
        return bitrate_k
    return max(1500, int(bitrate_k * (0.75 if stufe == 2 else 0.55)))


# v4.2-W60 — DIE DROSSEL FASST DEN BILDINHALT NICHT MEHR AN.
#
# Bis hierher gab es `drossel_text_aus(stufe)`: ab Stufe 3 fiel `overlay_on`,
# und weil `studio_on = overlay_on and layout == "studio"` daran haengt, fiel
# damit das GANZE Panel — Chat, Titel, Quelle, Follower, AZRAEL-Zeile. Uebrig
# blieben Quellvideo und Avatar. Der Betreiber hat das zweimal als „der Chat
# bricht weg" gemeldet, beim zweiten Mal mit der Ansage: es hat gar nichts
# auszufallen, es soll nicht einmal die Moeglichkeit dazu geben.
#
# Die alte Begruendung war ausserdem gemessen falsch. 12 s Quelle, 1280x720,
# superfast, vier Threads:
#
#     nackt, ohne alles              1.1 s
#     + Leinwand und Deko            1.9 s   (Leinwand  0.8 s)
#     + alle neun Textfelder         2.9 s   (Text      1.0 s)
#     + Avatar                       4.1 s   (Avatar    1.2 s)
#
# Der Avatar allein kostet mehr als saemtliche Texte zusammen. Stufe 3 warf
# also das Panel weg und behielt das Teuerste.
#
# Die Leiter regelt jetzt ausschliesslich, WIE kodiert wird — nie, WAS im Bild
# steht. Ein Drossel-Schritt baut das Kommando ohnehin neu (stop + start),
# Bildrate und Leinwandgroesse sind damit genauso regelbar wie Preset und
# Bitrate:
#
#     Stufe 1   Preset einen Schritt schneller
#     Stufe 2   + Bitrate runter
#     Stufe 3   + Bildrate runter
#     Stufe 4   + Leinwand kleiner
#
# Eine kleinere Leinwand kostet quadratisch weniger und laesst jedes Element
# sichtbar. Das ist der Unterschied zwischen „kleiner“ und „weg“.
#
# v4.2-W61 — WENN DOCH ETWAS WEICHEN MUSS, DANN DER AVATAR.
#
# Die Ansage des Betreibers auf W60: „wenn dann sollte doch der Avatar
# abgeschalten werden und nicht das ganze panel. Somit kann der Zuschauer
# immer noch live den chat verfolgen.“ Das ist die richtige Rangfolge, und
# W60 hatte sie nicht — dort gab es ueberhaupt keinen Hebel mehr am
# Bildinhalt, also blieb am Anschlag nur noch „die Box schafft es nicht“.
#
# Nachgemessen wurde die ganze Leiter, drei Laeufe je Fall, Median, 12 s
# Quelle, 1280x720, superfast, vier Threads, Avatar als bewegte VP9-Schleife
# mit getrennter Alphamaske (dieselbe Bauart wie im Betrieb):
#
#     Stufe 0   Referenz                             3.23 s
#     Stufe 3   fps 24 -> 18                         2.59 s    -19.9 %
#     Stufe 4   + Leinwand 960x540                   2.63 s    -18.7 %
#     Stufe 5   + Avatar aus                         2.13 s    -33.9 %
#
# Die Leinwand bringt nach der Bildrate NICHTS — 18,7 gegen 19,9 Prozent ist
# innerhalb des Rauschens sogar schlechter. Der Grund: die Last steckt nicht
# im Encoder (superfast ist billig), sondern in der Filterkette, und die
# arbeitet pro Bild, nicht pro Pixel — neun drawtext mit reload=1 lesen ihre
# Dateien einmal je Bild, unabhaengig von der Aufloesung. Der Avatar dagegen
# bringt 14 Punkte, weil mit ihm zwei Inputs, ein alphamerge und ein overlay
# je Bild wegfallen.
#
# Damit ist die Reihenfolge auf beiden Achsen eindeutig, und der Avatar
# rueckt VOR die Leinwand:
#
#     Stufe 4   Avatar aus     -14 Punkte, Chat bleibt in voller Groesse
#     Stufe 5   Leinwand       ~0 Punkte hier, und der Chat wird kleiner
#
# Die Leinwand bleibt als letzte Sprosse stehen: auf einer Box mit teurerem
# Preset oder hoeherer Bitrate waechst der Encoder-Anteil, und dann greift
# sie. Sie ist nur nicht mehr der Hebel, auf den man zuerst tritt.
#
# Was der Avatar-Schritt NICHT abschaltet: AZRAELs Reaktion. Sie erreicht den
# Zuschauer weiter auf zwei Wegen, die beide nichts mit dem Avatarbild zu tun
# haben — die react-Zeile im Panel (ein drawtext wie jeder andere, seit W60
# fuer die Drossel unerreichbar) und die Stimme (use_tts haengt allein an der
# TTS-FIFO). Sichtbar bleibt also, DASS AZRAEL antwortet und WAS er sagt; weg
# ist nur das Gesicht dazu.


def drossel_fps(fps, stufe):
    """Ab Stufe 3 die Bildrate senken, aber nie unter 15.

    Linear in der Encode-Last und fuer den Zuschauer die unauffaelligste
    Stufe: 24 auf 18 sieht man bei einem Talking-Head-Stream kaum, ein
    fehlendes Chat-Panel dagegen sofort.
    """
    if stufe < 3:
        return fps
    return max(15, int(round(fps * 0.75)))


def drossel_avatar_aus(stufe):
    """Ab Stufe 4 faellt der Avatar aus dem Sendebild. -> bool

    v4.2-W61. Die einzige Sprosse, die etwas aus dem Bild nimmt, und sie
    nimmt bewusst das Gesicht statt des Panels: der Chat laeuft weiter, die
    react-Zeile nennt AZRAELs Antwort im Wortlaut, die Stimme bleibt. Gemessen
    bringt der Schritt 14 Prozentpunkte — zwei Inputs, ein alphamerge und ein
    overlay je Bild fallen weg.

    Wer das aufruft, muss ausserdem den Frame-Feeder unterlassen: sein Writer
    haengt in open(fifo, "wb"), bis ein Leser kommt. Faellt der Avatar-Input
    aus dem Kommando, kommt nie einer, und der Thread steht bis zum
    Prozessende. Siehe _restream_avatar_feeder_start in bot.py.
    """
    return stufe >= 4


def drossel_canvas(w, h, stufe):
    """Ab Stufe 5 die Leinwand verkleinern, aber nie unter 960x540.

    Die letzte Sprosse. Sie stand bis v4.2-W61 auf Stufe 4 und vor dem
    Avatar — gemessen bringt sie nach der Bildrate aber nichts (18,7 gegen
    19,9 Prozent, also null), weil die Last in der Filterkette steckt und die
    pro Bild arbeitet, nicht pro Pixel. Sie bleibt trotzdem stehen: auf einer
    Box mit teurerem Preset waechst der Encoder-Anteil und dann greift sie.

    Die Untergrenze ist bewusst 960x540 und nicht weniger: darunter ist der
    eingebrannte Chat nicht mehr lesbar, und ein unlesbares Panel waere
    dasselbe wie ein fehlendes.
    """
    if stufe < 5:
        return w, h
    return max(960, int(w * 0.75)) & ~1, max(540, int(h * 0.75)) & ~1


def drossel_zusatz(fps, w, h, stufe):
    """Was diese Stufe ZUSAETZLICH zu Preset und Bitrate tut. Fuer das Log.

    v4.2-W60. Vorher stand hier ", Text aus" — die Drossel kann seit dieser
    Welle nichts mehr aus dem Bild nehmen, also nennt die Zeile jetzt, was
    sie stattdessen regelt.

    v4.2-W61: der Avatar steht mit dabei, und zwar mit dem Zusatz, was
    trotzdem bleibt. Ohne ihn liest sich die Zeile wie „AZRAEL ist weg“, und
    genau das ist sie nicht.
    """
    teile = []
    if drossel_fps(fps, stufe) != fps:
        teile.append("%d fps" % drossel_fps(fps, stufe))
    if drossel_avatar_aus(stufe):
        teile.append("Avatar aus (Chat, react-Zeile und Stimme bleiben)")
    if drossel_canvas(w, h, stufe) != (w, h):
        teile.append("%dx%d" % drossel_canvas(w, h, stufe))
    return (", " + ", ".join(teile)) if teile else ""


DROSSEL_MAX = 5


# v4.2-W130: der Ton-Vorfilter des Senders hinter der Sendebruecke.
BRUECKE_TON = "aresample=async=1:first_pts=0"

# Der Fueller muss dasselbe Format liefern wie ein Zubringer. Gemessen: ein
# Mono-Zubringer neben einem Stereo-Fueller liess den Sender an JEDER
# Umschaltung seinen Tonfilter neu aufbauen — aresample begann wieder bei 0,
# und der Encoder meldete „Queue input is backward in time".
BRUECKE_GOP_S = 0.5      # Fueller-Keyframe: so lange wartet die Weiche hoechstens


def zubringer(source_url, tonlos=False, neukodieren=False):
    """v4.2-W130: TikTok → MPEG-TS auf stdout, fuer die Sendebruecke.

    -re haelt die Ausgabe im Takt der Quelle. Ohne das liest ffmpeg den
    HLS-Vorlauf im Schwall, und die Bruecke schriebe Sekunden an Material in
    Bruchteilen einer Sekunde in den Sender.

    Das Bild bleibt in der Regel eine Kopie — der Sender kodiert ohnehin neu.
    Neu kodiert wird nur, wenn die Quelle kein H.264 ist (TikTok liefert teils
    HEVC); der Ton immer, damit jeder Zubringer und der Fueller dasselbe
    Format tragen (BRUECKE_TON)."""
    durch = _nc_durch.ist(source_url)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "warning", "-nostats"]
    if durch:
        # v4.2-W148: der Durchreicher (nc/durchreicher.py) — yt-dlp zieht den
        # Stream selbst und reicht ihn ueber stdin herein. Kein -re: der
        # Zieher liefert ohnehin im Takt der Quelle, und -re auf einer Pipe
        # bremst nur den Anlauf. Keine Netz-Optionen: es gibt kein Netz hier.
        cmd += ["-fflags", "+genpts+igndts", "-analyzeduration", "10000000",
                "-probesize", "15000000", "-i", "pipe:0"]
    else:
        cmd += ["-re"] + quell_eingang(source_url)
    if tonlos:
        # -shortest bleibt: das Ende kommt mit dem Quell-EOF, wie im Zweig mit
        # Ton (dort endet der einzige Eingang). Ein Abriss mit gelungenem
        # -reconnect ist kein EOF. Ohne -shortest gemessen: nach dem Quell-EOF
        # lief die endlose Stille ungebremst weiter (anullsrc steht nicht
        # unter -re) — 90 s bis zum Abschuss, 189 MB TS an die Bruecke (BH-5).
        cmd += _nc_tonspur.stille_eingabe()
        cmd += ["-map", "0:v:0", "-map", "1:a:0", "-shortest"]
    else:
        cmd += ["-map", "0:v:0", "-map", "0:a:0"]
    if neukodieren:
        fps = max(15, min(60, RESTREAM_FPS))
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency",
                "-pix_fmt", "yuv420p", "-g", str(fps * 2), "-bf", "0"]
    else:
        cmd += ["-c:v", "copy"]
    cmd += list(_nc_tonspur.AAC_ARGS)
    # v4.2-W179: Spruenge der Quell-Zeitstempel (CDN-Reconnect, ±12 s) glaetten,
    # bevor die Bruecke sie sieht. Der Umschreiber legt seinen Versatz EINMAL
    # je Abschnitt fest; ein Sprung mitten im Abschnitt ging bis hierher
    # unveraendert an den Sender (Messung in nc/zeitglaetter.py).
    cmd += _nc_zeitglaetter.bsf_args()
    cmd += ["-muxdelay", "0", "-muxpreload", "0", "-f", "mpegts", "pipe:1"]
    cmd = _ff_cmd(cmd, threads=FFMPEG_THREADS_RELAY)
    if durch:
        return _nc_durch.zubringer_cmd(_nc_durch.nutzer_aus(source_url), cmd,
                                       cookies=_cookie_datei())
    return cmd


def _cookie_datei():
    """Die Netscape-Cookie-Datei fuer yt-dlp, wenn es sie gibt — als Funktion
    gelesen, nicht als Modul-Konstante (CLAUDE.md: .env wird spaet geladen)."""
    p = os.path.abspath(os.getenv("COOKIE_FILE", "tiktok_cookies.txt") or "tiktok_cookies.txt")
    return p if os.path.isfile(p) else None


FUELLER_GRUND = "0x0b0f17"
FUELLER_FPS = 10         # v5.30: ohne Figur bewegt sich dort nichts
FUELLER_MASSE = (720, 1280)


def fueller(breite=FUELLER_MASSE[0], hoehe=FUELLER_MASSE[1], bild=None, avatar=None):
    """v4.2-W130: das Pausenbild der Sendebruecke — laeuft durchgehend.

    Hochformat 720x1280 wie eine TikTok-Quelle: der Sender skaliert ohnehin
    auf seine Leinwand, und eine gleiche Groesse erspart ihm beim Umschalten
    meist den Neuaufbau des Filtergraphen. Eine Flaeche ohne Text, weil
    jeder Text im Sendebild Benutzertext ist und durch die Uebersetzung
    muesste; was die Pause bedeutet, steht im Deck. Kostet gemessen kaum
    Rechenzeit: eine einfarbige Flaeche kodiert x264 zu fast nichts.

    v5.13: `bild` (PNG/JPG, nc/pausenbild) statt der Flaeche — fuer die
    24/7-Sendung, in der das Pausenbild Stunden steht. Eingepasst ohne
    Verzerrung, Rand in der Farbe der Flaeche. Gemessen je 30 s Ausgabe
    (ffmpeg 6.1): Flaeche 2,8 s CPU, `-loop 1` 10,2 s (dekodiert das Bild je
    Einzelbild neu), `loop`-Filter mit Skalieren DAVOR 3,1 s — skaliert wird
    einmal, danach wiederholt der Filter das fertige Bild aus dem Speicher.
    Der Takt kommt aus `realtime`: `-re` bremst nur das Einlesen, und ein
    Einzelbild ist nach einem Lesevorgang fertig — ohne Bremse liefe die
    Schleife so schnell, wie die CPU kann.

    v5.13.1 `avatar`: (fifo, breite, hoehe, fps) eines Avatar-Feeders. Der
    Betreiber am 03.12.: „der Avatar von AZRAEL bewegt sich in der Pause
    nicht und reagiert nicht mehr auf die Chats". Das Pausenbild war das
    STANDBILD von AZRAEL, und die bewegte Figur liegt im Sender — dort nimmt
    sie die Drossel ab Stufe 4 heraus, und bei einer ausgelasteten Box
    startete jede Sendung auf Stufe 5. In der Pause ist die Figur aber der
    Inhalt, nicht die Verzierung: der Fueller zeichnet sie deshalb selbst,
    aus demselben Feeder wie der Sender (Ruhe, Sprechen, AFK), also bewegt
    sie sich und spricht, wenn AZRAEL antwortet. Ohne eigenes Bild steht sie
    gross in der Mitte, mit eigenem Bild klein unten davor. Die Bitrate
    steigt dafuer auf 900k: eine bewegte Figur in 300k zerfaellt in Bloecke,
    und der Sender kodiert ohnehin neu.

    v5.30-W18: im Takt der Figur statt im Sendetakt. AZRAEL kommt mit 10
    Bildern je Sekunde aus dem Feeder; mit 30 kodiert stand jedes davon
    dreimal im Strom, und der Sender dekodierte und skalierte es dreimal. Der
    Sender macht ohnehin feste 30 daraus. Zusammen mit `format=yuva420p` (siehe
    avatar_kette) gemessen: Figur 0,37 -> 0,10 Kerne, Flaeche 0,15 -> 0,07.
    Und `realtime` in JEDER Kette statt `-re`: seit die Bruecke das Pausenbild
    ruhen laesst (nc/sendebruecke, _fueller_ruhen), steht dieser Prozess
    stundenlang still. `-re` holte die Zeit danach in einem Schwall nach,
    `realtime` erkennt den Sprung und zaehlt ab da weiter."""
    fps = max(1, min(RESTREAM_FPS, int(avatar[3]) if avatar else FUELLER_FPS))
    if bild:
        eingang = ["-i", bild]
        grund = ("scale=%d:%d:force_original_aspect_ratio=decrease,"
                 "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:color=%s,format=yuv420p,"
                 "loop=loop=-1:size=1:start=0,fps=%d"
                 % (breite, hoehe, breite, hoehe, FUELLER_GRUND, fps))
    else:
        eingang = ["-f", "lavfi", "-i",
                   "color=c=%s:s=%dx%d:r=%d" % (FUELLER_GRUND, breite, hoehe, fps)]
        grund = "format=yuv420p"
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "warning", "-nostats",
           *eingang,
           *_nc_tonspur.stille_eingabe()]
    if avatar:
        fifo, aw, ah, afps = avatar
        # Wie im Sender (build): roher RGBA-Strom, die Transparenz steckt drin.
        cmd += ["-thread_queue_size", "512", "-f", "rawvideo", "-pix_fmt", "rgba",
                "-s", "%dx%d" % (aw, ah), "-framerate", str(afps), "-i", fifo]
        # Gross ohne eigenes Bild, klein vor dem eigenen Bild — und nie
        # breiter als 92 % der Leinwand: die Schleifen sind fast quadratisch
        # (350x360), 62 % der Hoehe waeren 770 px Breite bei 720 px Leinwand,
        # und overlay schnitte die Schultern ab. -2 und //2*2 halten die Masse
        # gerade (yuv420p verlangt es).
        fig_h = min(hoehe * (0.40 if bild else 0.62), breite * 0.92 * ah / max(1, aw))
        fig_h = int(fig_h) // 2 * 2
        unten = "H-h-H*0.06" if bild else "(H-h)/2+H*0.04"
        kette = ("[0:v]%s[g];[2:v]scale=-2:%d,format=yuva420p[f];"
                 "[g][f]overlay=(W-w)/2:%s:eof_action=repeat:shortest=0,"
                 "format=yuv420p,realtime[v]"
                 % (grund, fig_h, unten))
        cmd += ["-filter_complex", kette, "-map", "[v]", "-map", "1:a:0"]
        rate = "900k"
    else:
        cmd += ["-map", "0:v:0", "-map", "1:a:0"]
        cmd += ["-vf", grund + ",realtime"]
        rate = "300k"
    cmd += ["-c:v", "libx264", "-preset", "ultrafast", "-tune", "zerolatency",
            "-pix_fmt", "yuv420p", "-g", str(max(1, int(fps * BRUECKE_GOP_S))),
            "-b:v", rate]
    cmd += list(_nc_tonspur.AAC_ARGS)
    cmd += ["-muxdelay", "0", "-muxpreload", "0", "-f", "mpegts", "pipe:1"]
    return _ff_cmd(cmd, threads=1)


def _ist_hls(source_url):
    return ".m3u8" in (source_url or "").lower()      # FLV/sonstiges → else-Zweig


def _ist_segmentiert(source_url):
    """HLS, DASH oder fragmentiertes MP4 — Quellen aus Segmenten.

    v4.2-W141: die dritte Form (nc.streamsel.ANDERE_FORMEN) traegt dieselben
    Zeitstempel-Luecken wie TikToks HLS; ohne +genpts+igndts bricht der
    FLV-Muxer mit 'End of file' ab (rc=187, B60) — nur eben bei einer Quelle,
    die bis hierher gar nicht ankam. `_ist_hls` bleibt fuer die Stellen, an
    denen es wirklich um HLS geht (aac_adtstoasc)."""
    u = (source_url or "").lower()
    return _ist_hls(u) or ".mpd" in u or ".mp4" in u or "cmaf" in u


def quell_eingang(source_url):
    """Die Eingangs-Argumente fuer eine TikTok-Quelle, bis einschliesslich -i.

    v4.2-W130: herausgeloest, weil sie jetzt ZWEI Abnehmer haben — den
    Sender alter Bauart und den Zubringer der Sendebruecke. Zwei Kopien der
    Eingangshaertung liefen ueber die Monate auseinander (die 404/403-Lehre
    aus B124 stand schon einmal nur an einer von zwei Stellen)."""
    cookie_hdr = _cookie_header()
    headers_list = []
    if cookie_hdr:
        headers_list.append(f"Cookie: {cookie_hdr}")
    headers_list.append("Referer: https://www.tiktok.com/")
    headers_blob = "\r\n".join(headers_list) + "\r\n"

    # --- Input-Härtung: identisch zum stabilen Recorder (F45/B56/B60) ---
    cmd = ["-reconnect", "1", "-reconnect_streamed", "1",
           "-reconnect_delay_max", "30",                 # 30s reconnect-window (wie Recorder)
           # B124-Analog (bisher fehlte der Fix HIER): NICHT "4xx,5xx". Das schloss
           # 404 und 403 ein — beide sind bei TikTok TERMINAL, nicht vorübergehend
           # (404 = CDN-Pull-URL mit expire=<ts> abgelaufen/Edge-Wechsel; 403 =
           # blockiert). Auf "4xx,5xx" hämmerte der Restream-ffmpeg die tote
           # Quell-URL 30s lang, bevor der ganze tee kollabierte ("All tee outputs
           # failed") und der Prozess starb → TikTok-Input weg → Neuaufbau alle
           # paar Minuten. Jetzt nur die WIRKLICH vorübergehenden Codes; bei 404/403
           # gibt ffmpeg sofort auf, der Manager löst eine FRISCHE Quell-URL auf.
           "-reconnect_on_http_error", "408,429,500,502,503,504",
           "-reconnect_on_network_error", "1",
           "-rw_timeout", "30000000",                    # 30s I/O-timeout (gilt für HTTP Connect+Read, versionsübergreifend)
           "-analyzeduration", "10000000", "-probesize", "15000000"]
    if _ist_segmentiert(source_url):
        # B60-Analog: HLS ohne PTS + non-monotonic DTS → +genpts erzeugt PTS,
        # +igndts ignoriert kaputte DTS, +flush_packets schreibt sofort raus.
        # -timeout komplett entfernt: älteres ffmpeg kennt die Option für HTTP/HLS
        # nicht ("Option timeout not found"). rw_timeout (oben) deckt Connect+Read ab.
        cmd += ["-multiple_requests", "1", "-fflags", "+genpts+igndts+flush_packets"]
    else:
        cmd += ["-fflags", "+flush_packets"]             # FLV: sofort flushen, kein Buffern
    cmd += ["-user_agent", _RESTREAM_UA, "-headers", headers_blob]
    _rp = _pick_pull_proxy()                             # RECORD_PROXY → PROXY_LIST → TikTok-Pool
    if _rp:
        cmd += ["-http_proxy", _rp]
    cmd += ["-i", source_url]
    return cmd


def build(source_url, ingest_url, stream_key, transcode=False, tts_fifo=None, rid=None, only_target=None, relay_profile=False, html_ov_fifo=None, targets=None, avatar_feed=None, drossel=0, tonlos=False, bruecke=False, chat_fifo=None, leinwand=None, heilung=False, ohne=()):
    """ffmpeg-Relay: zieht die TikTok-Quelle und pusht per RTMP(S)/FLV an Kick/AWS-IVS.
       Input-Flags spiegeln den BEWÄHRTEN Aufnahme-Pfad (_build_native_cmd): FLV =
       eine saubere Dauerverbindung (bevorzugt); HLS braucht +genpts+igndts, weil
       TikTok HLS-Pakete OHNE PTS / mit non-monotonic DTS liefert — sonst bricht
       der FLV-Muxer mit 'Error submitting a packet to the muxer: End of file'
       ab (rc=187). copy = kein Re-Encoding; transcode = IVS-konformes H.264/AAC
       (CFR, 2s-Keyframes) + optionales gebranntes Overlay.
       -progress pipe:1 → maschinenlesbare Health-Daten auf stdout.
       leinwand: (Breite, Hoehe) fuer HTML-/Text-Layout hinter der Bruecke,
       siehe nc.ffmpeg_filters.leinwand; das Studio hat seine eigene.
       heilung: jedes Ziel ueber den fifo-Muxer (nc/restream_targets.py),
       ohne: die Ziele, die sich dabei nicht selbst neu verbinden."""
    # V37-INDEP: only_target erzwingt EIN konkretes Ausgabeziel (unabhängiger
    # Modus, ein Prozess pro Plattform). Sonst Standard: Kick-Ingest + tee.
    target = only_target or (_normalize_ingest(ingest_url) + "/" + stream_key)
    is_hls = (not bruecke) and _ist_hls(source_url)
    if bruecke:
        # Die Bruecke kodiert den Ton im Zubringer immer (AAC_ARGS) und legt
        # bei tonloser Quelle selbst Stille an — der Sender sieht nie eine
        # Quelle ohne Ton, und eine zweite Stille hier verschoebe die Indizes.
        tonlos = False
    # v4.2-W60: ab Stufe 3 senkt die Drossel die Bildrate, ab Stufe 4 die
    # Leinwand. Beides kostet Last, ohne dass etwas aus dem Bild faellt.
    fps = max(15, min(60, drossel_fps(RESTREAM_FPS, drossel)))
    gop = fps * 2                                   # IVS/Kick: Keyframe-Intervall ≤ 2s
    # v5.35-W23: `level+info`, weil der fifo-Muxer „wieder da" nur auf dieser
    # Stufe sagt. nc.zielleitung.Zeilenfilter wirft den Rest wieder heraus.
    cmd = ["ffmpeg", "-hide_banner", "-loglevel",
           "level+info" if heilung else "warning", "-nostats",
           "-progress", "pipe:1"]
    if bruecke:
        # v4.2-W130: der Sender liest die Sendebruecke (nc/sendebruecke.py)
        # von stdin. Keine Netz-Optionen: die Zubringer tragen die
        # Eingangshaertung, der Sender sieht nur einen lokalen TS-Strom mit
        # fortlaufenden Zeitstempeln. Der grosse Puffer faengt das kurze
        # Stocken beim Umschalten ab, ohne dass der Demuxer Pakete verwirft.
        # v5.34-W22: ohne -analyzeduration probt ffmpeg 5 s, und der Strom kommt
        # im Takt — also 5 s Dunkelheit bei JEDEM Senderstart (gemessen: Probe
        # 5 s → erstes Byte nach 4,9 s, 2 s → 1,95 s). Zwei Sekunden reichen:
        # die Bruecke beginnt auf einem Keyframe, und beide Spuren stehen in
        # der PMT.
        cmd += ["-reinit_filter", "0", "-thread_queue_size", "4096", "-f", "mpegts",
                "-analyzeduration", "2000000",
                "-fflags", "+genpts+igndts+discardcorrupt", "-i", "pipe:0"]
    else:
        cmd += quell_eingang(source_url)
    # Optionale Zusatz-Inputs — Reihenfolge bestimmt den Index! 1) AZRAEL-Stimme (FIFO),
    # 2) Avatar-PNG. Beides nur im Transcode-Modus (Overlay/amix brauchen Re-Encoding).
    use_tts = bool(tts_fifo)            # Stimme auch im Copy-Modus mischen (Audio wird eh re-enkodiert)
    # v4.2-W48: nicht mehr nur die konfigurierte Schrift, sondern die erste,
    # die es gibt. Vorher entschied os.path.isfile(RESTREAM_FONT) allein —
    # und ein fehlendes Schrift-Paket kostete das komplette Overlay.
    _font = schriftart(RESTREAM_FONT)
    # v4.2-W49: ZWEI Schalter statt einem.
    #
    # `sendebild_on` sagt, ob ueberhaupt etwas ins Bild gebrannt wird.
    # `overlay_on` sagt zusaetzlich, ob TEXT gebrannt wird — dafuer braucht es
    # eine Schrift. Der Avatar braucht keine.
    #
    # Vorher war das eins: eine fehlende Schriftdatei nahm den Avatar mit, und
    # die Drossel auf Stufe 3 ebenso. Gemeldet als "im Text-Modus brechen Chat
    # UND Avatar weg" — zwei Ursachen, ein Symptom.
    # v4.2-W50: die Drossel gehoert an `overlay_on`, NICHT an `sendebild_on`.
    #
    # W49 hat sie hier oben gelassen und damit nur die halbe Entkopplung
    # geliefert: der Avatar war frei von der SCHRIFT, hing aber weiter an der
    # Drossel, weil er ueber sendebild_on ableitet. Changelog und PR
    # behaupteten beides. Im Betrieb erreichte die Drossel Stufe 3 und der
    # Avatar verschwand erneut — genau das gemeldete Bild.
    sendebild_on = bool(transcode and RESTREAM_OVERLAY)
    overlay_on = bool(sendebild_on and _font)
    if transcode and RESTREAM_OVERLAY and _font and _font != RESTREAM_FONT:
        log.warning("RESTREAM_FONT (%s) fehlt — Overlay laeuft mit Ersatzschrift %s.",
                    RESTREAM_FONT, _font)
    # v4.2-W32: bewegter Avatar, wenn Schleife UND Alphamaske dastehen —
    # sonst wie bisher das Standbild. Beides fehlt: kein Avatar.
    # Ab hier haengt der Avatar an `sendebild_on`, nicht mehr an `overlay_on`:
    # ohne Schrift kein Text, aber sehr wohl ein Avatar.
    # v4.2-W61: ab Stufe 4 nimmt die Drossel den Avatar aus dem Bild — die
    # EINZIGE Sprosse, die den Bildinhalt anfasst, und sie nimmt bewusst das
    # Gesicht statt des Panels. Sie steht hier bei den Avatar-Schaltern und
    # NICHT oben bei `sendebild_on`/`overlay_on`: dort haette sie wieder das
    # ganze Panel mitgenommen, und genau das war der Fehler, den W60 behoben
    # hat.
    _av_gedrosselt = drossel_avatar_aus(drossel)
    anim_on = bool(sendebild_on and not _av_gedrosselt
                   and RESTREAM_AVATAR_LOOP and RESTREAM_AVATAR_ALPHA
                   and os.path.isfile(RESTREAM_AVATAR_LOOP)
                   and os.path.isfile(RESTREAM_AVATAR_ALPHA))
    # v4.2-W34: laeuft ein Feeder, hat er Vorrang — nur er kann auf eine
    # AZRAEL-Reaktion umschalten. Ohne ihn die feste Schleife (W32), ohne die
    # das Standbild (W31).
    feed_on = bool(sendebild_on and not _av_gedrosselt and avatar_feed)
    avatar_on = bool(feed_on or anim_on
                     or (sendebild_on and not _av_gedrosselt and RESTREAM_AVATAR
                         and os.path.isfile(RESTREAM_AVATAR)))
    # v4.2-W50: EINE Zeile, die sagt, warum das Sendebild so aussieht, wie es
    # aussieht.
    #
    # Bis hierher waren `overlay_on` und `avatar_on` stille Boolesche aus fuenf
    # Bedingungen (transcode, Schalter, Drossel, Schrift, Avatar-Datei). Fiel
    # eine davon um, stand NICHTS im Log — der Betreiber sah ein leeres
    # Sendebild und musste raten. Genau das hat in W47 bis W49 drei Runden
    # gekostet, und es ist dieselbe Luecke wie beim Audio-Tap vor W46: eine
    # Bedingung, die stumm False wird, ist so schlimm wie ein except, das den
    # Grund frisst (CLAUDE.md).
    #
    # Auf `warning` nur, wenn etwas FEHLT, das der Betreiber eingeschaltet hat
    # — sonst auf `info`. Eine Warnung, die bei jedem gesunden Start kommt,
    # erzieht dazu, sie zu ueberlesen.
    if transcode and RESTREAM_OVERLAY:
        _gruende = []
        # v4.2-W60: die Drossel steht hier NICHT mehr als Grund. Sie kann
        # seit dieser Welle nichts mehr aus dem Bild nehmen — was sie regelt
        # (Preset, Bitrate, Bildrate, Leinwand) steht in der Drossel-Meldung
        # des Waechters, nicht in der Sendebild-Zeile.
        if not _font:
            _gruende.append("keine Schrift gefunden (weder %s noch eine der %d "
                            "Ersatzschriften; apt install fonts-dejavu-core)"
                            % (RESTREAM_FONT, len(FONT_KANDIDATEN)))
        if not avatar_on and not _av_gedrosselt:
            _gruende.append("kein Avatar (RESTREAM_AVATAR=%r liegt nicht im "
                            "Arbeitsverzeichnis des Dienstes)" % (RESTREAM_AVATAR,))
        # v4.2-W61: ein gedrosselter Avatar ist kein Defekt, sondern eine
        # Entscheidung — er gehoert deshalb nicht unter die Gruende, die auf
        # `warning` gehen. Er bekommt eine eigene Zeile, die dazusagt, was
        # bleibt: sonst liest der Betreiber „Avatar AUS" und sucht den Fehler,
        # den es nicht gibt.
        if _av_gedrosselt:
            log.info("Sendebild #%s: Avatar wegen Drossel Stufe %d aus. Chat, "
                     "react-Zeile und AZRAELs Stimme laufen weiter — nur das "
                     "Gesicht fehlt.", rid, drossel)
        if _gruende:
            log.warning("Sendebild #%s: Text=%s Avatar=%s — %s",
                        rid, "an" if overlay_on else "AUS",
                        "an" if avatar_on else "AUS", "; ".join(_gruende))
        else:
            log.info("Sendebild #%s: Text an, Avatar an (Schrift %s)", rid, _font)
    elif RESTREAM_OVERLAY and not transcode:
        log.warning("Sendebild #%s: RESTREAM_OVERLAY=1, aber copy-Modus — im "
                    "Copy-Modus gibt es keine Filter und damit kein Overlay.", rid)

    _idx = 1
    tts_idx = avatar_idx = avatar_alpha_idx = None
    if use_tts:
        cmd += ["-thread_queue_size", "1024", "-f", "s16le",
                "-ar", str(_TTS_SR), "-ac", str(_TTS_CH), "-i", tts_fifo]
        tts_idx = _idx; _idx += 1
    if feed_on:
        # Roher RGBA-Strom aus der FIFO: die Transparenz steckt schon drin
        # (der Feeder hat sie beim Dekodieren untergemischt), also bleibt
        # avatar_alpha_idx None und die Kette braucht kein alphamerge.
        # thread_queue grosszuegig — der Writer taktet fest, ffmpeg hungert nie.
        _ffifo, _fw, _fh, _ffps = avatar_feed
        cmd += ["-thread_queue_size", "512", "-f", "rawvideo", "-pix_fmt", "rgba",
                "-s", f"{_fw}x{_fh}", "-framerate", str(_ffps), "-i", _ffifo]
        avatar_idx = _idx; _idx += 1
    elif anim_on:
        # -stream_loop -1: die Schleife laeuft endlos weiter, das Sendebild
        # bestimmt die Laenge. -loop 1 auf der Maske aus demselben Grund.
        cmd += ["-stream_loop", "-1", "-i", RESTREAM_AVATAR_LOOP]
        avatar_idx = _idx; _idx += 1
        cmd += ["-loop", "1", "-i", RESTREAM_AVATAR_ALPHA]
        avatar_alpha_idx = _idx; _idx += 1
    elif avatar_on:
        cmd += ["-i", RESTREAM_AVATAR]
        avatar_idx = _idx; _idx += 1
    htmlov_idx = None
    if html_ov_fifo and transcode:
        # V37-HTMLOV: PNG-Frames aus der Feeder-FIFO. thread_queue großzügig,
        # der Writer taktet fest — ffmpeg hungert nie.
        # v4.2-W160: ohne Abtastpause oeffnen. Mit den Vorgaben las ffmpeg bis
        # zu analyzeduration (5 s) PNG-Bilder bei 1 Bild/s, bevor es irgendeinen
        # anderen Eingang las — die Sendebruecke hing so lange im Schreiben.
        # Das Format steht fest (PNG), es gibt nichts zu erraten.
        cmd += ["-thread_queue_size", "512", "-f", "image2pipe", "-c:v", "png",
                "-probesize", "32", "-analyzeduration", "0",
                "-framerate", str(RESTREAM_OVERLAY_HTML_FPS), "-i", html_ov_fifo]
        htmlov_idx = _idx; _idx += 1
    # v5.9-W205: der Chat-Kasten aus Chromium (nc/chatbild.py) — nur im
    # Studio-Layout, und nur ohne HTML-Overlay (das ersetzt die Studio-Kette).
    chat_idx = None
    if (chat_fifo and transcode and htmlov_idx is None and overlay_on
            and _restream_layout_mode() == "studio"):
        cmd += ["-thread_queue_size", "64", "-f", "image2pipe", "-c:v", "png",
                "-probesize", "32", "-analyzeduration", "0",
                "-framerate", str(RESTREAM_CHAT_BILD_FPS), "-i", chat_fifo]
        chat_idx = _idx; _idx += 1
    # v4.2-W106: Stille als LETZTER Eingang, damit sie keinen der Indizes
    # oben verschiebt. Gesetzt nur, wenn der Manager die Quelle als tonlos
    # erkannt hat (nc/tonspur.ist_tonlos_fehler) — sonst bliebe ffmpeg an
    # „Stream map '0:a' matches no streams" haengen und der Manager verbrennt
    # sein Reconnect-Budget an einem Fehler, der bei jedem Versuch gleich ist.
    # Ohne den Schalter wird Ton HART gemappt: lieber ein lauter Abbruch, den
    # der Manager in Stille uebersetzt, als ein stiller Strom ohne Ton.
    _asrc = "0:a"
    if tonlos:
        cmd += _nc_tonspur.stille_eingabe()
        _asrc = "%d:a" % _idx; _idx += 1
    _amap = _asrc + ":0"
    # v4.2-W130: hinter der Bruecke hat der Ton Luecken, wo die Quelle
    # gehangen hat (bis luecke_s). aresample fuellt sie mit Stille, sonst
    # fehlen der Plattform dort die Tonpakete (gemessen: 2,3 s Loch je Haenger).
    # async=1 und NICHT async=1000: die weiche Angleichung erzeugte an jeder
    # Umschaltung hunderte Tonpakete in einer Sekunde (629 statt 43 je s).
    _a_vor = None
    if bruecke:
        _a_vor = "[%s]%s[aq]" % (_asrc, BRUECKE_TON)
        _asrc, _amap = "aq", "[aq]"
    if transcode:
        br = f"{RESTREAM_BITRATE_K}k"
        studio_on = bool(overlay_on and _restream_layout_mode() == "studio")
        _quadrat = _nc_ff.leinwand(leinwand if bruecke else None)
        if htmlov_idx is not None:
            # HTML-Overlay. Normalfall: das PNG wird bereits in der echten
            # Quellauflösung gerendert (_overlay_render_size) → scale2ref ist
            # ein No-Op und das Overlay sitzt pixelgenau.
            # Sicherheitsnetz: weicht die Größe doch ab (feste Größe erzwungen
            # oder Probe fehlgeschlagen), skaliert force_original_aspect_ratio
            # =decrease SEITENVERHÄLTNIS-TREU und zentriert. Vorher zerrte ein
            # nacktes w=iw:h=ih ein 9:16-Overlay auf eine 16:9-Quelle breit.
            # eof_action=repeat hält das letzte Bild, shortest=0 → das Overlay
            # beendet den Stream nie.
            # v4.2-W114: erst quadratische Pixel, dann das Overlay — scale2ref
            # rechnet in Speicherpixeln (nc/ffmpeg_filters.QUADRAT).
            fc = ([_a_vor] if _a_vor else []) + [
                  f"[0:v]{_quadrat}[src]",
                  f"[{htmlov_idx}:v][src]scale2ref=w=iw:h=ih:"
                  f"force_original_aspect_ratio=decrease[ovs][base]",
                  "[base][ovs]overlay=(W-w)/2:(H-h)/2:eof_action=repeat:shortest=0[vh]"]
            vlabel = "vh"
            if avatar_on:
                _t, _l = _nc_ff.avatar_kette(avatar_idx, avatar_alpha_idx,
                                             RESTREAM_AVATAR_H, "av")
                fc.extend(_t)
                # v4.2-W30: bottom-right statt vertikal mittig, mit sanftem
                # Schweben (Amplitude 8px, Periode 6s) — dieselbe Bewegung wie
                # die azFloat-Animation des HTML-Avatars in overlay.html, nur
                # hier als ffmpeg-Ausdruck (eval=frame ist overlay()s Default,
                # t laeuft also live mit statt einmalig beim Filter-Init).
                fc.append(f"[{vlabel}][av]overlay=W-w-W*0.06:H-h-40-8*sin(2*PI*t/6):eof_action=repeat:shortest=0[v]"); vlabel = "v"
            if use_tts:
                fc.extend(_nc_audio.mix_chain(tts_idx, _TTS_VOICE_GAIN, _audio_cfg()["duck"],
                                             src=_asrc))
            cmd += ["-filter_complex", ";".join(fc)]
            cmd += ["-map", f"[{vlabel}]"]
            cmd += ["-map", "[a]" if use_tts else _amap]
        elif use_tts or avatar_on or studio_on:
            # filter_complex: Studio-Leinwand ODER drawtext-Kette → optional
            # Avatar-Overlay → amix Quelle+Stimme.
            fc = [_a_vor] if _a_vor else []
            vlabel = "0:v"
            if studio_on:
                sparts, vlabel = _studio_chain(avatar_idx if avatar_on else None, rid=rid,
                                               drossel=drossel,
                                               avatar_alpha_idx=avatar_alpha_idx,
                                               chat_idx=chat_idx,
                                               avatar_fps=avatar_feed[3] if feed_on else None)
                fc.extend(sparts)
            else:
                # v4.2-W114: quadratische Pixel vor Text und Avatar.
                fc.append(f"[0:v]{_quadrat}[src]"); vlabel = "src"
                if overlay_on:
                    fc.append(f"[src]{_drawtext_chain(rid)}[vt]"); vlabel = "vt"
                if avatar_on:
                    _t, _l = _nc_ff.avatar_kette(avatar_idx, avatar_alpha_idx,
                                                 RESTREAM_AVATAR_H, "av")
                    fc.extend(_t)
                    # v4.2-W30: bottom-right + Schweben, siehe Kommentar oben am
                    # htmlov-Zweig — derselbe Ausdruck, hier fuer Text-/Studio-Modus.
                    fc.append(f"[{vlabel}][av]overlay=W-w-W*0.06:H-h-40-8*sin(2*PI*t/6):eof_action=repeat:shortest=0[v]"); vlabel = "v"
            if use_tts:
                # normalize=0 → Quell-Ton bleibt VOLL (amix halbiert sonst beide Inputs);
                # Stimme angehoben damit klar hörbar, alimiter fängt Clipping ab.
                fc.extend(_nc_audio.mix_chain(tts_idx, _TTS_VOICE_GAIN, _audio_cfg()["duck"],
                                             src=_asrc))
            cmd += ["-filter_complex", ";".join(fc)]
            cmd += ["-map", (f"[{vlabel}]" if vlabel != "0:v" else "0:v")]
            cmd += ["-map", "[a]" if use_tts else _amap]
        else:
            # v4.2-W106: auch ohne Filtergraph ausdruecklich mappen. Vorher
            # stand hier kein -map, und ffmpegs Vorgabeauswahl schickte bei
            # tonloser Quelle still nur das Bild raus.
            # v4.2-W114: auch ohne Overlay quadratische Pixel (QUADRAT).
            cmd += ["-vf", ",".join([_quadrat]
                                    + ([_drawtext_chain(rid)] if overlay_on else []))]
            if _a_vor:
                # Ohne Filtergraph: -af auf den Ton, gemappt wird der Eingang.
                cmd += ["-af", BRUECKE_TON, "-map", "0:v:0", "-map", "0:a:0"]
            else:
                cmd += ["-map", "0:v:0", "-map", _amap]
        _preset = RESTREAM_RELAY_PRESET if relay_profile else RESTREAM_X264_PRESET
        _preset = drossel_preset(_preset, drossel)
        if relay_profile:
            br = f"{RESTREAM_RELAY_BITRATE_K}k"
        # B137: VBV-Puffer bestimmt maßgeblich die Encoder-Latenz. 2×Bitrate ≈ 2s
        # Puffer (robust, aber träge); im Low-Latency-Modus 1×Bitrate ≈ 1s.
        _bufmult = 1 if RESTREAM_LOW_LATENCY else 2
        _brk = drossel_bitrate(
            RESTREAM_RELAY_BITRATE_K if relay_profile else RESTREAM_BITRATE_K,
            drossel)
        if drossel >= 2:
            br = f"{_brk}k"          # -b:v/-maxrate ziehen mit
        _bufk = _brk * _bufmult
        cmd += ["-c:v", "libx264", "-preset", _preset, "-profile:v", "main",
                "-level", "4.1", "-pix_fmt", "yuv420p"]
        if RESTREAM_LOW_LATENCY:
            # -tune zerolatency: x264 ohne B-Frames, ohne rc-/sync-lookahead →
            # der Encoder gibt Frames sofort raus statt sie für bessere Kompression
            # zurückzuhalten. DAS ist der große Latenz-Hebel. Fixe Keyframes (unten,
            # -g/-keyint_min/-sc_threshold 0) bleiben plattformkonform.
            cmd += ["-tune", "zerolatency", "-bf", "0"]
        cmd += x264_feinheit(_preset, drossel)
        cmd += ["-b:v", br, "-maxrate", br, "-bufsize", f"{_bufk}k",
                "-r", str(fps), "-fps_mode", "cfr",
                "-g", str(gop), "-keyint_min", str(gop), "-sc_threshold", "0",
                # V37-STAB: großer Muxing-Queue gegen "Too many packets buffered"
                # bei kurzem Encode-Rückstand → kein harter Abbruch.
                "-max_muxing_queue_size", "1024",
                *_nc_tonspur.AAC_ARGS]
    else:
        # copy-Modus: Video bleibt Copy. Audio → AAC (FLV/RTMP mag kein HE-AAC/Opus).
        cmd += ["-c:v", "copy"]
        if use_tts:
            # Stimme reinmischen — dadurch wird NUR der Ton re-enkodiert, Video bleibt copy.
            cmd += ["-filter_complex",
                    ";".join(_nc_audio.mix_chain(tts_idx, _TTS_VOICE_GAIN, _audio_cfg()["duck"],
                                                 src=_asrc))]
            cmd += ["-map", "0:v", "-map", "[a]"]
        else:
            # v4.2-W106: siehe Transcode-Zweig — ohne -map ging bei tonloser
            # Quelle still ein Strom ohne Ton an alle Ziele.
            cmd += ["-map", "0:v:0", "-map", _amap]
        # Dasselbe Tonformat wie im Transcode (stereo erzwungen): ein Mono-Ton
        # aus TikTok wird sonst als Mono an Ziele gereicht, die Stereo erwarten.
        cmd += list(_nc_tonspur.AAC_ARGS)
        if is_hls and not use_tts and not tonlos:
            cmd += ["-bsf:a", "aac_adtstoasc"]           # nur bei reinem Copy-Audio nötig (kein Re-Mix)
    # no_duration_filesize: unterdrückt 'Failed to update header with correct duration'.
    # F103: MULTISTREAM — sind Zusatzplattformen aktiv (YT/Twitch), über den
    # tee-Muxer parallel an alle Ziele fan-outen. Aktuell KEINE aktiv (YT/Twitch
    # per Default deaktiviert) → identisches Single-Target-Verhalten wie bisher.
    if RESTREAM_LOW_LATENCY:
        # B137: Muxer-Vorlauf auf 0 → keine anfängliche Mux-Pufferung. Gilt für
        # tee, Single- und Copy-Pfad.
        cmd += ["-muxdelay", "0", "-muxpreload", "0"]
    if only_target:
        # Unabhängiger Modus: genau EIN Ziel, eigener Prozess, kein tee.
        cmd += _nc_rst.single_output_args(target, heilung)
    else:
        # v4.0-W77: GLEICHSTELLUNG — alle konfigurierten Plattformen als flache,
        # gleichberechtigte Zielliste (kein Primär mehr). `targets` reicht der
        # Aufrufer (inkl. Pro-Restream-Overrides) durch; fehlt es, wird es aus
        # der Kick-Basis + globalen Env-Zielen abgeleitet (Kick-only = identisch
        # zum bisherigen Single-Pfad).
        _tgts = targets if targets is not None else _nc_rst.active_targets(
            overrides={"kick": (ingest_url, stream_key)})
        if not _tgts:
            _tgts = [("kick", target)]      # Notausgang: nie ohne Ziel senden
        cmd += _nc_rst.build_output_args(_tgts, heilung, ohne)
        if len(_tgts) > 1:
            log.info("Restream MULTISTREAM (tee) aktiv — gleichberechtigt: %s "
                     "(alle onfail=ignore)", ", ".join(n for n, _ in _tgts))
    # V37-CPU: Thread-Deckel. Ohne -threads greift sich x264 ~1.5x alle Kerne —
    # bei parallelem Transcode+Relay+Nachbearbeitung war das die Ursache fuer
    # Load 113 auf 8 Kernen. Kein nice: das Sendebild hat Vorrang.
    return _ff_cmd(cmd, threads=(FFMPEG_THREADS_RELAY if relay_profile
                                 else FFMPEG_THREADS_LIVE))
