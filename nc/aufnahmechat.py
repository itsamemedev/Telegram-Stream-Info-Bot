"""nc.aufnahmechat — der TikTok-Chat gehoert auch in die Aufnahme (rein, bot-frei).

v4.2-W158. Gemeldet am 06.11.: „In den Aufnahmen fehlt der Chat. In den
Restreams ist alles korrekt. Nur in den Aufnahmen hast du das nie
beruecksichtigt."

Der Befund hatte zwei Haelften:

* Die Aufnahme ist eine Kopie des TikTok-Stroms (`-c copy` bzw. yt-dlp) — der
  Chat ist dort gar nicht enthalten. Im Restream steht er nur, weil der Sender
  ihn per drawtext ins Bild brennt. Fuer die Aufnahme gab es keinen Weg dorthin:
  `on_comment` schrieb in einen Puffer im Speicher, ohne Zeitstempel und ohne
  Bezug zu einer Datei.
* Ein Chat-Listener lief ueberhaupt nur fuer Nutzer mit Live-React-Worker (bis
  LIVE_REACT_MAX_USERS) oder mit Restream. Im Log vom 06.11. wurden @tbwpueppi
  und @tatjana335 aufgenommen, ohne dass ihr Chat je empfangen wurde.

Hier steht die reine Logik: der Mitschnitt je laufender Aufnahme (im Speicher,
nie auf der Platte im Event-Loop — CLAUDE.md, W97), die Untertitel im
ASS-Format und die beiden ffmpeg-Befehle. Wann was laeuft, entscheidet bot.py.

Zwei Arten, den Chat in die Datei zu bringen (AUFNAHME_CHAT):
  einbrennen   ins Bild, wie im Restream — sichtbar in jedem Player, auch in
               Telegram. Kostet einen Durchlauf mit libx264. Vorgabe.
  untertitel   als abschaltbare Untertitelspur — ohne Neukodieren, aber
               Telegram zeigt eingebettete Untertitel nicht an.
  aus          wie bisher.
"""

import collections
import re
import time

from nc.ffbuild import ff_cmd

MODI = ("einbrennen", "untertitel", "aus")
VORGABE = "einbrennen"
ANZEIGE_S = 8.0           # so lange steht eine Nachricht im Bild
ZEILEN = 6                # so viele Nachrichten gleichzeitig, die neueste unten
MAX_EINTRAEGE = 50000     # je Aufnahme — ein Deckel gegen Speicherwachstum
MAX_SITZUNGEN = 64
DOPPELT_S = 3.0           # zwei Listener auf demselben Chat: gleiche Zeile entfaellt
MAX_TEXT = 140

# video_pfad -> {"user", "t0", "eintraege": [(t_rel, wer, text)], "proc",
#                "ton": [(t_rel, "", text)], "ende": Wanduhr | None,
#                "rid": Aufnahme-Nummer | None}
SITZUNGEN = collections.OrderedDict()
_ZULETZT = {}             # user -> deque[(wer, text, t)] fuer die Doppel-Erkennung


def modus(wert) -> str:
    w = (wert or "").strip().lower()
    return w if w in MODI else VORGABE


def _schluessel(user):
    return (user or "").lstrip("@").lower()


def beginnen(user, video_pfad, t0, proc=None) -> None:
    """Eine Aufnahme hat begonnen. `t0` ist die Wanduhr beim Start des
    Aufnahmeprozesses — die Nullzeit der Datei."""
    SITZUNGEN[video_pfad] = {"user": _schluessel(user), "t0": float(t0),
                             "eintraege": [], "proc": proc,
                             "ton": [], "ende": None, "rid": None}
    while len(SITZUNGEN) > MAX_SITZUNGEN:
        SITZUNGEN.popitem(last=False)


def _lebt(s) -> bool:
    p = s.get("proc")
    return p is None or getattr(p, "returncode", None) is None


def laeuft(user) -> bool:
    """Laeuft fuer diesen Nutzer gerade eine Aufnahme mit Chat-Mitschnitt?"""
    k = _schluessel(user)
    return any(s["user"] == k and _lebt(s) for s in SITZUNGEN.values())


def notieren(user, wer, text, jetzt=None) -> int:
    """Eine Chatnachricht. -> Zahl der Aufnahmen, in die sie ging."""
    jetzt = time.time() if jetzt is None else float(jetzt)
    k = _schluessel(user)
    text = " ".join(str(text or "").split())[:MAX_TEXT]
    wer = " ".join(str(wer or "?").split())[:40]
    letzte = _ZULETZT.setdefault(k, collections.deque(maxlen=50))
    # Leer oder Doppel (zwei Listener auf demselben Chat): nichts zu notieren.
    neu = bool(text) and not any(w == wer and t == text and jetzt - z < DOPPELT_S
                                 for w, t, z in letzte)
    n = 0
    if neu:
        letzte.append((wer, text, jetzt))
        for s in SITZUNGEN.values():
            if s["user"] == k and _lebt(s) and jetzt >= s["t0"] \
                    and len(s["eintraege"]) < MAX_EINTRAEGE:
                s["eintraege"].append((jetzt - s["t0"], wer, text))
                n += 1
    return n


# v4.2-W159 (Review #204): beendete Sitzungen bleiben fuer Nachzuegler lesbar
# — ein Clip, der kurz vor dem Ende ausgeloest wurde, schneidet erst nach
# CLIP_POST_SECS und braucht seinen Chat dann noch.
BEENDET = collections.OrderedDict()


def beenden(video_pfad, jetzt=None) -> list:
    """Die Aufnahme ist fertig. -> [(t_rel, wer, text)], die Sitzung ist weg."""
    s = SITZUNGEN.pop(video_pfad, None)
    if s:
        s["ende"] = time.time() if jetzt is None else float(jetzt)
        BEENDET[video_pfad] = s
        while len(BEENDET) > MAX_SITZUNGEN:
            BEENDET.popitem(last=False)
    return list(s["eintraege"]) if s else []


# v5.31-W19: was gesprochen wurde. Das Live-Transkript entsteht ohnehin (fuer
# AZRAELs Reaktionen) und wurde nach 40 Zeilen verworfen; mit der Sekunde in
# der Datei wird es durchsuchbar (nc/volltext.py).

def gesprochen(user, text, bis_wand, dauer) -> list:
    """Ein transkribiertes Tonstueck: es endete zur Wanduhr `bis_wand` und ist
    `dauer` Sekunden lang. -> [(rid, video_pfad)] der Aufnahmen, deren Text
    schon gespeichert ist und durch dieses Stueck veraltet.

    Die Transkription haengt dem Ton nach. Deshalb entscheidet, wann das Stueck
    GESPROCHEN wurde, nicht wann der Text kam: nach einem Segmentwechsel (B58)
    gehoert es noch zur vorigen Datei, die inzwischen beendet ist — und deren
    letzte Saetze kaemen sonst nie in die Suche."""
    k = _schluessel(user)
    text = " ".join(str(text or "").split())
    von = float(bis_wand) - float(dauer)
    spaet = []
    for pfad, s in list(SITZUNGEN.items()) + list(BEENDET.items()):
        if text and s["user"] == k and bis_wand > s["t0"] \
                and (s["ende"] is None or von < s["ende"]) \
                and len(s["ton"]) < MAX_EINTRAEGE:
            s["ton"].append((max(0.0, von - s["t0"]), "", text))
            if s["rid"] is not None:
                spaet.append((s["rid"], pfad))
    return spaet


def mitschnitt(video_pfad, rid=None) -> tuple:
    """(chat, ton) einer Aufnahme. `rid` merkt sich, unter welcher Nummer der
    Text gespeichert wird — fuer Nachzuegler aus `gesprochen`."""
    s = BEENDET.get(video_pfad) or SITZUNGEN.get(video_pfad)
    if not s:
        return [], []
    s["rid"] = rid
    return list(s["eintraege"]), list(s["ton"])


# ── Untertitel ─────────────────────────────────────────────────────────────

def _ass_text(s):
    # Steuerzeichen von ASS entschaerfen: {…} waere ein Override-Block,
    # ein Backslash eine Steuersequenz. Nutzertext darf nie Formatierung sein.
    return (s.replace("\\", "⧵").replace("{", "(").replace("}", ")"))


def _zeit(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return "%d:%02d:%05.2f" % (h, m, s)


def ass(eintraege, breite=720, hoehe=1280, anzeige_s=ANZEIGE_S, zeilen=ZEILEN) -> str:
    """Die Chat-Untertitel als ASS-Datei (Text).

    Jede Nachricht startet ein Ereignis, das die letzten `zeilen` noch
    sichtbaren Nachrichten zeigt — die neueste unten, wie im Chat. Ein
    Ereignis endet mit der naechsten Nachricht oder nach `anzeige_s`.
    Das Panel sitzt unten links auf einem halbdurchsichtigen Kasten, wie
    das Chat-Panel im Restream."""
    b, h = max(160, int(breite)), max(160, int(hoehe))
    groesse = max(12, round(min(b, h) * 0.034))
    rand = max(8, round(b * 0.03))
    kopf = ("[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\n"
            "WrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
            "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, "
            "Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
            "MarginV, Encoding\n"
            "Style: Chat,DejaVu Sans,%d,&H00F0F6EA,&H00FFFFFF,&H90000000,&H90000000,"
            "0,0,0,0,100,100,0,0,3,%d,0,1,%d,%d,%d,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, "
            "Effect, Text\n") % (b, h, groesse, max(2, groesse // 4), rand,
                                 round(b * 0.25), round(h * 0.12))
    zeilen_out = []
    e = sorted(eintraege, key=lambda x: x[0])
    for i, (t, _w, _x) in enumerate(e):
        ende = t + anzeige_s
        if i + 1 < len(e):
            ende = min(ende, e[i + 1][0])
        if ende <= t:
            continue
        sicht = [x for x in e[max(0, i - zeilen + 1):i + 1] if t - x[0] < anzeige_s]
        text = "\\N".join("{\\c&H9CFF00&}%s{\\c&HEAF6F0&}: %s" % (_ass_text(w), _ass_text(x))
                          for _t, w, x in sicht)
        zeilen_out.append("Dialogue: 0,%s,%s,Chat,,0,0,0,,%s" % (_zeit(t), _zeit(ende), text))
    return kopf + "\n".join(zeilen_out) + ("\n" if zeilen_out else "")


# ── ffmpeg ─────────────────────────────────────────────────────────────────

def _filterpfad(p):
    # Im Filtergraph sind ':' und '\'' Trenner bzw. Quotes; Windows-Pfade
    # bringen Backslashes mit. Der Pfad stammt vom Bot, nicht vom Nutzer.
    return p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


# Nachbearbeitung laeuft mit der niedrigsten Prioritaet: Aufnahmen und
# Restreams gehen vor, und die Box war am 06.11. ohnehin am CPU-Limit.
NICE = 19


# v5.12.1: die Masse aus der Eingangsbeschreibung von `ffmpeg -i`. ffprobe
# oeffnet jeden Decoder und gibt bei einer kaputten Tonspur rc=1 OHNE Ausgabe
# — dann war die Dauer 0, das Zeitlimit des Einbrennens fest 900 s, und eine
# Aufnahme von zwei Stunden wurde nach einer Viertelstunde Kodieren
# abgeschossen. `ffmpeg -i` oeffnet keinen Decoder.
_KOPF_STREAM = re.compile(r"^\s*Stream #\d+:\d+\S*: (Video|Audio|Subtitle|Data): (.*)$", re.M)
_KOPF_MASS = re.compile(r"(?:^|[ ,])(\d{2,5})x(\d{2,5})(?=[ ,\[]|$)")
_KOPF_DAUER = re.compile(r"Duration:\s*(\d+):(\d{2}):(\d{2}(?:\.\d+)?)")


def kopf_cmd(pfad) -> list:
    """`ffmpeg -i pfad` ohne Ausgabe — nur die Eingangsbeschreibung (stderr)."""
    return ff_cmd(["ffmpeg", "-hide_banner", "-nostdin", "-i", pfad], threads=1, nice=NICE)


def kopf_masse(text):
    """-> (breite, hoehe, dauer_s, bild) aus dem stderr von `ffmpeg -i`.

    bild: True = Videospur da, False = Streams da, aber kein Bild (TikTok
    sendet manchmal nur Ton, 26.11.: „Stream map '0:v:0' matches no
    streams"), None = gar keine Streams, also nicht lesbar."""
    text = text or ""
    arten = _KOPF_STREAM.findall(text)
    if not arten:
        return 0, 0, 0.0, None
    bilder = [rest for art, rest in arten if art == "Video" and "attached pic" not in rest]
    breite = hoehe = 0
    if bilder:
        m = _KOPF_MASS.search(bilder[0])
        if m:
            breite, hoehe = int(m.group(1)), int(m.group(2))
    d = _KOPF_DAUER.search(text)
    dauer = (int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3))) if d else 0.0
    return breite, hoehe, dauer, bool(bilder)


def einbrennen_cmd(video, ass_pfad, ziel, preset="veryfast", crf=23, threads=2) -> list:
    """Chat ins Bild brennen. Ton bleibt eine Kopie, das Bild wird neu kodiert."""
    return ff_cmd(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostats", "-y",
                   "-i", video, "-map", "0:v:0", "-map", "0:a?",
                   "-vf", "subtitles='%s'" % _filterpfad(ass_pfad),
                   "-c:v", "libx264", "-preset", preset, "-crf", str(int(crf)),
                   "-pix_fmt", "yuv420p",
                   "-c:a", "copy", "-movflags", "+faststart", ziel],
                  threads=max(1, int(threads)), nice=NICE)


def untertitel_cmd(video, ass_pfad, ziel) -> list:
    """Chat als Untertitelspur — ohne Neukodieren."""
    return ff_cmd(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostats", "-y",
                   "-i", video, "-i", ass_pfad, "-map", "0:v:0", "-map", "0:a?", "-map", "1:0",
                   "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text",
                   "-metadata:s:s:0", "language=deu", "-metadata:s:s:0", "title=Chat",
                   "-movflags", "+faststart", ziel], threads=1, nice=NICE)


# ══════════════════════════════════════════════════════════════════════════
# v4.2-W159: Chat im Clip, Clips einer Aufnahme, der Zusammenschnitt
# ══════════════════════════════════════════════════════════════════════════
#
# Gemeldet: „der Hype-Director schneidet gar keine Memes zusammen … die
# Dateien muss er vor dem Upload in Discord oder Telegram wieder
# zusammensetzen, dass er Video mit Chat uploaded." Einen Zusammenschnitt gab
# es im Code nicht, und die Clips trugen keinen Chat.

CLIPS = collections.OrderedDict()     # video_pfad -> [(clip_pfad, grund)]
MAX_CLIPS = 40


def ausschnitt(video_pfad, von, bis) -> list:
    """Der Chat der laufenden Aufnahme zwischen `von` und `bis` (Sekunden der
    Datei), auf den Clip verschoben: t=0 ist der Clipanfang."""
    s = SITZUNGEN.get(video_pfad) or BEENDET.get(video_pfad) or {"eintraege": ()}
    return [(t - von, w, x) for t, w, x in s["eintraege"] if von <= t <= bis]


OFFEN = collections.Counter()        # video_pfad -> Clips, die gerade geschnitten werden


def clip_beginnt(video_pfad) -> None:
    OFFEN[video_pfad] += 1


def clip_fertig(video_pfad) -> None:
    OFFEN[video_pfad] -= 1
    if OFFEN[video_pfad] <= 0:
        del OFFEN[video_pfad]


def clips_offen(video_pfad) -> int:
    """Wie viele Clips dieser Aufnahme noch geschnitten werden (Review #204)."""
    return OFFEN.get(video_pfad, 0)


# v5.13.1 (Review #236): wann eine Aufnahme zuletzt einen Clip vorgemerkt
# hat. Vorgemerkte Clips schuetzt geschuetzt() vor der Retention — aber nur,
# solange ein Zusammenschnitt noch kommen kann. Endet eine Aufnahme, ohne dass
# jemand ihre Clips nimmt (Recorder-Fehler vor dem Fertigmachen), stuende der
# Schutz sonst, bis die Sitzung aus CLIPS faellt, und die Clip-Retention
# griffe bei bis zu 64 x 40 Clips nicht.
ZULETZT = {}                          # video_pfad -> monotonic des letzten Clips
SCHUTZ_MAX_S = 12 * 3600.0


def clip_merken(video_pfad, clip_pfad, grund="", jetzt=None) -> None:
    liste = CLIPS.setdefault(video_pfad, [])
    if len(liste) < MAX_CLIPS:
        liste.append((clip_pfad, grund or ""))
    ZULETZT[video_pfad] = time.monotonic() if jetzt is None else jetzt
    while len(CLIPS) > MAX_SITZUNGEN:
        ZULETZT.pop(CLIPS.popitem(last=False)[0], None)


def clips_nehmen(video_pfad) -> list:
    """Die Clips einer fertigen Aufnahme, in Entstehungsreihenfolge. Danach
    schuetzt sie nichts mehr — ausser ein Zusammenschnitt haelt sie."""
    ZULETZT.pop(video_pfad, None)
    return list(CLIPS.pop(video_pfad, []))


# v5.13.1: Clips, die ein Zusammenschnitt gerade verarbeitet. Am 02./03.12.
# scheiterte er zweimal an „Impossible to open '…/clips/clip_….mp4'": die
# Liste stand fest, dann wartete der Zusammenschnitt in der Encode-
# Warteschlange (bis zu 40 min), und die Clip-Retention (hoechstens 50 Clips,
# im Log alle paar Minuten „1 alte Clips geloescht") nahm sich die aeltesten
# — genau die dieser Aufnahme.
IN_ARBEIT = collections.Counter()    # abspath -> Zahl der Zusammenschnitte


def halten(pfade) -> None:
    import os
    for p in pfade:
        IN_ARBEIT[os.path.abspath(p)] += 1


def freigeben(pfade) -> None:
    import os
    for p in pfade:
        k = os.path.abspath(p)
        IN_ARBEIT[k] -= 1
        if IN_ARBEIT[k] <= 0:
            del IN_ARBEIT[k]


def geschuetzt(jetzt=None) -> set:
    """Clips, die die Retention nicht loeschen darf: vorgemerkt fuer den
    Zusammenschnitt einer Aufnahme ODER gerade darin. -> abspath-Menge.

    Vorgemerkt zaehlt nur, solange die Aufnahme in den letzten SCHUTZ_MAX_S
    einen Clip gemerkt hat — eine, deren Ende nie ankam, gibt ihre Clips
    danach frei. Was ein Zusammenschnitt haelt, bleibt immer geschuetzt."""
    import os
    jetzt = time.monotonic() if jetzt is None else jetzt
    vorgemerkt = {os.path.abspath(c) for v, liste in list(CLIPS.items())
                  if jetzt - ZULETZT.get(v, jetzt) < SCHUTZ_MAX_S for c, _g in liste}
    return vorgemerkt | set(IN_ARBEIT)


def concat_liste(pfade) -> str:
    """Inhalt einer concat-Liste mit ABSOLUTEN Pfaden.

    Ein relativer Eintrag wird gegen das Verzeichnis der LISTE aufgeloest,
    nicht gegen das Arbeitsverzeichnis — genau daran ist das Zusammenfuegen
    der Sitzungen gescheitert („recordings/recordings/…", CLAUDE.md W44)."""
    import os
    return "".join("file '%s'\n" % os.path.abspath(p).replace("'", "'\\''") for p in pfade)


def clip_cmd(video, start, dauer, ziel, vf=None, threads=None, nice=None) -> list:
    """Ein Highlight-Clip aus der LAUFENDEN Aufnahme (BH-3, aus bot.py
    `_clip_schneiden` herausgeloest, damit er pruefbar ist).

    Bis hierher stand der Befehl ohne `-map` im Monolithen. Die Aufnahme mappt
    Ton optional (`nc/reccmd`: `0:a:0?`), und `tonspur.sichern()` ruestet die
    Stille erst nach dem Stream-Ende nach — ein Clip schneidet aber WAEHREND der
    Aufnahme. Gemessen (ffmpeg 6.1) an einer tonlosen Aufnahme: rc=0, der Clip
    traegt nur Bild, `-c:a aac` greift ins Leere, keine Zeile im Log. Im
    Zusammenschnitt nahm ein stummer ERSTER Clip allen folgenden den Ton (die
    concat-Liste uebernimmt die Spuren der ersten Datei), ein stummer spaeterer
    hinterliess 6 s Ton auf 12 s Bild.

    Ton deshalb ausdruecklich, aber optional gemappt — vorab ist nicht sicher
    zu wissen, ob die wachsende Datei Ton traegt —, und der Aufrufer prueft den
    FERTIGEN Clip mit `tonspur.sichern()`, genau wie der Recorder seine
    Aufnahme. Das Tonformat ist AAC_ARGS (44,1 kHz Stereo) und damit dasselbe
    wie das der nachgeruesteten Stille: sonst trueben ein Clip mit Quellton
    (z. B. 48 kHz Mono) und ein nachgeruesteter im Zusammenschnitt per
    `-c copy` verschiedene Tonparameter in eine Spur."""
    from nc.tonspur import AAC_ARGS
    cmd = ["ffmpeg", "-y", "-ss", "%.2f" % float(start), "-i", video,
           "-t", "%.2f" % float(dauer), "-map", "0:v:0", "-map", "0:a:0?"]
    if vf:
        cmd += ["-vf", ",".join(vf)]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            *AAC_ARGS, "-movflags", "+faststart", ziel]
    return ff_cmd(cmd, threads=threads, nice=nice)


def zusammenschnitt_cmd(liste_pfad, ziel, neu=False, threads=1) -> list:
    """Clips hintereinander. Erst als Kopie — die Clips einer Aufnahme tragen
    dasselbe Format —, bei `neu` neu kodiert, falls die Kopie scheitert."""
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostats", "-y",
           "-f", "concat", "-safe", "0", "-i", liste_pfad]
    if neu:
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k"]
    else:
        cmd += ["-c", "copy"]
    cmd += ["-movflags", "+faststart", ziel]
    return ff_cmd(cmd, threads=max(1, int(threads)), nice=NICE)
