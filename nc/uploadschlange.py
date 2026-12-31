"""nc.uploadschlange — wann ein aufgeschobener Upload fertig ist (rein, bot-frei).

v4.2-W175. Die Warteschlange `pending_uploads.json` (bot.py,
`_upload_window_loop`) hat bis hier jeden Eintrag nach EINEM Versuch
entfernt: `split_and_send_video` wirft nie — jeder Fehlschlag (Netz, toter
Chat, Split gescheitert) endet ordentlich mit `return`, und der Aufrufer
hielt das fuer Erfolg. Ein Upload, der nachts im Fenster an einem Timeout
scheiterte, war damit still verloren; der `except`-Zweig mit „NICHT
entfernen → nächster Durchlauf versucht erneut" lief nie.

Entschieden wird jetzt am Ergebnis, das `split_and_send_video` seit W168 in
ein mitgegebenes `ergebnis`-Woerterbuch zaehlt: mindestens ein Teil
gesendet und kein Fehler. Sonst bleibt der Eintrag mit wachsender Pause
liegen und wird nach `MAX_VERSUCHE` laut aufgegeben — ein Chat, den es
nicht mehr gibt, darf die Schlange nicht fuer immer belegen.

v5.43-W31: bis hier kamen nur AUFGESCHOBENE Uploads in den Genuss davon. Der
Normalweg (bot._aufnahme_verteilen, gleich nach der Aufnahme) sah das Ergebnis
gar nicht an: war Telegram eine halbe Minute weg, fehlte Teil 2 fuer immer.
Jetzt landet jeder Rest hier, mit dem Stand je Teil (`fortschritt`).
"""

import logging as _logging

log = _logging.getLogger("TikTokBot")

MAX_VERSUCHE = 5
PAUSE_S = 600.0          # 10 min nach dem ersten Fehlschlag, dann verdoppelt
PAUSE_MAX_S = 6 * 3600.0
# v5.43: ein Ausfall des Netzes ist kein Fehlversuch. Mit fuenf Versuchen war nach
# zweieinhalb Stunden Schluss; eine Stoerung ueber Nacht kostete jede Aufnahme.
NETZ_MAX_S = 48 * 3600.0
PAUSE_NETZ_MAX_S = 3600.0
NETZ = ("netz", "drossel")


def angekommen(ergebnis) -> bool:
    """Hat der Versand die Datei vollstaendig gesendet?

    Mindestens ein Teil und kein Fehler. Ein leeres Ergebnis heisst, dass gar
    nichts gesendet wurde (toter Chat, Split gescheitert, Platte voll) — und
    das ist KEIN Erfolg, sonst verschwindet der Eintrag mit der einzigen
    Erinnerung daran, dass die Aufnahme noch raus muss.

    v5.43: ebenso wenig, solange etwas fehlt. Beim Neustart mitten im Senden
    steht dort „2 gesendet, 0 Fehler", und das sah aus wie fertig."""
    erg = ergebnis or {}
    return erg.get("gesendet", 0) > 0 and not (
        erg.get("fehler") or erg.get("fehlend") or erg.get("fehl_gilden")
        or _fehlt(erg.get("fortschritt")))


def faellig(eintrag, jetzt: float) -> bool:
    """Ist der Eintrag jetzt dran? Ohne Zeitstempel (Bestand vor W175) oder
    mit einem, der keine Zahl ist: ja — ein kaputtes Feld darf den Upload
    nicht fuer immer zurueckhalten."""
    wann = eintrag.get("naechster_versuch")
    if isinstance(wann, bool) or not isinstance(wann, (int, float)):
        return True
    return wann <= jetzt


def pause_s(versuche: int) -> float:
    """Pause nach dem n-ten Fehlschlag: 10, 20, 40 … Minuten, hoechstens 6 h."""
    return min(PAUSE_MAX_S, PAUSE_S * (2 ** max(0, int(versuche) - 1)))


def _fehlt(stand):
    """Wie viele Teile stehen in `fortschritt` noch aus? None ohne Stand.

    Telegram: {"teile", "fehlend", …}; Discord dasselbe je Server darunter."""
    if not isinstance(stand, dict) or not stand:
        return None
    if "fehlend" in stand:
        return len(stand.get("fehlend") or ())
    return sum(len(x.get("fehlend") or ()) for x in stand.values() if isinstance(x, dict))


def ging_voran(eintrag, ergebnis) -> bool:
    """Fehlt jetzt weniger als vorher? Dann zaehlt der Fehlschlag neu.

    Verglichen wird, was fehlt, nicht, was gesendet wurde: faellt die Teilung
    jedesmal anders aus, geht jedesmal alles raus, und wer das Fortschritt
    nennt, schickt dieselbe Aufnahme ohne Ende."""
    neu = _fehlt((ergebnis or {}).get("fortschritt"))
    alt = _fehlt(eintrag.get("fortschritt"))
    return bool((ergebnis or {}).get("gesendet")) and neu is not None \
        and (alt is None or neu < alt)


def nach_versuch(eintrag, ergebnis, jetzt: float, max_versuche: int = MAX_VERSUCHE):
    """-> (lage, eintrag_neu) mit lage in "fertig", "wieder", "aufgeben".

    `eintrag_neu` ist eine Kopie mit hochgezaehltem `versuche`, dem Grund des
    letzten Fehlschlags, dem Zeitpunkt des naechsten Versuchs und dem Stand je
    Teil — der Aufrufer schreibt sie an die Stelle des alten Eintrags.

    v5.43: `ergebnis["art"]` in NETZ zaehlt nicht als Versuch, sondern bekommt
    NETZ_MAX_S Zeit; `fruehestens` (Telegrams retry_after) wird eingehalten."""
    if angekommen(ergebnis):
        return "fertig", dict(eintrag)
    erg = ergebnis or {}
    voran = ging_voran(eintrag, erg)
    neu = dict(eintrag)
    neu["letzter_fehler"] = str(erg.get("grund")
                                or ("nichts gesendet" if not erg.get("gesendet")
                                    else "%s Teil(e) gescheitert" % erg.get("fehler")))[:300]
    _stand_uebernehmen(neu, eintrag, erg)
    if erg.get("art") in NETZ:
        neu["netz"] = 1 if voran else int(eintrag.get("netz") or 0) + 1
        if voran or not eintrag.get("netz_seit"):
            neu["netz_seit"] = jetzt
        zu_ende = jetzt - neu["netz_seit"] >= NETZ_MAX_S
        pause = min(PAUSE_NETZ_MAX_S, pause_s(min(neu["netz"], 10)))
    else:
        neu.pop("netz", None)
        neu.pop("netz_seit", None)
        neu["versuche"] = 1 if voran else int(eintrag.get("versuche") or 0) + 1
        zu_ende = neu["versuche"] >= max_versuche
        pause = pause_s(neu["versuche"])
    if zu_ende:
        return "aufgeben", neu
    neu["naechster_versuch"] = max(jetzt + pause, float(erg.get("fruehestens") or 0.0))
    return "wieder", neu


def _stand_uebernehmen(neu, eintrag, ergebnis):
    """Was fehlt noch, und wo? Nur das geht beim naechsten Mal raus.

    v5.12 (Discord): nur die Server, auf denen es scheiterte; v5.12.1: dort nur
    die fehlenden Teile. Der alte Stand bleibt fuer ein Ziel stehen, an das
    diesmal gar nicht gesendet wurde (Teilung gescheitert) — sonst ginge sein
    Wissen verloren. v5.43: dasselbe fuer Telegram."""
    jetzt = ergebnis.get("fortschritt") or {}
    if ergebnis.get("fehl_gilden"):
        neu["gilden"] = list(ergebnis["fehl_gilden"])
        stand = dict(eintrag.get("fortschritt") or {})
        stand.update(jetzt)
        neu["fortschritt"] = {k: v for k, v in stand.items()
                              if str(k) in {str(g) for g in neu["gilden"]}}
    elif jetzt:
        neu["fortschritt"] = dict(jetzt)


def unterbrochen(eintrag, ergebnis) -> dict:
    """Der Eintrag nach einem Abbruch mitten im Senden (Neustart): derselbe,
    nur mit dem Stand je Teil. Als Versuch zaehlt ein Neustart nicht."""
    neu = dict(eintrag)
    _stand_uebernehmen(neu, eintrag, ergebnis or {})
    return neu


def nur_fehlende(vorher, n, grenze_mb, groesse=None):
    """Welche Teile ein Wiederholungsversuch noch senden muss. -> set oder None

    v5.12.1: die Warteschlange schickte bei jedem Versuch ALLE Teile — am
    26./27.11. kamen 71 von 86 an, und Versuch 2, 3 und 4 schickten diese 71
    jedesmal noch einmal in denselben Kanal. Jetzt merkt sich der Eintrag je
    Server, welche Teile fehlen (`fortschritt`), und nur die gehen noch raus.
    v5.43: ebenso je Telegram-Gruppe.

    Nur wenn die Teilung GLEICH ausfaellt: dieselbe Teilezahl bei derselben
    Grenze. Die Zerlegung ist bei gleicher Datei und Grenze dieselbe (die
    Segmentlaenge folgt aus Groesse und Laufzeit, x264 ist deterministisch);
    hat der Server seine Boost-Stufe gewechselt oder faellt die Zahl anders
    aus, waeren „Teil 5" vorher und jetzt verschiedene Stuecke — dann None,
    also alle Teile, wie bisher. Lieber doppelt als eine Luecke. Dazu die
    Dateigroesse: das Chat-Einarbeiten ersetzt eine Aufnahme nachtraeglich,
    und dieselbe Teilezahl hiesse dann nicht dieselben Teile."""
    # Kein Stand (erster Versuch) ist ein leerer Stand: Teilezahl 0 passt nie.
    vorher = vorher if isinstance(vorher, dict) else {}
    try:
        gleich = int(vorher.get("teile") or 0) == int(n) and \
            int(vorher.get("grenze") or 0) == int(grenze_mb) and \
            int(vorher.get("bytes") or -1) == int(groesse if groesse is not None else -2)
        fehlend = {int(i) for i in vorher.get("fehlend") or () if 1 <= int(i) <= int(n)}
    except (TypeError, ValueError) as e:
        log.warning("Upload: Fortschritt unlesbar (%s: %s) — alle Teile neu.",
                    type(e).__name__, e)
        return None
    return fehlend if gleich and fehlend else None


def zeile(eintrag) -> dict:
    """Ein Eintrag, wie das Deck ihn zeigt. `teile` 0 heisst: noch nichts geteilt."""
    stand = eintrag.get("fortschritt") or {}
    if stand and "fehlend" not in stand:           # Discord: je Server einer
        stand = max(stand.values(), key=lambda x: len(x.get("fehlend") or ()))
    teile = int(stand.get("teile") or 0)
    wann = eintrag.get("naechster_versuch")
    return {"name": eintrag.get("username") or "?",
            "datei": _os.path.basename(eintrag.get("file") or ""),
            "ziel": "Discord" if eintrag.get("ziel") == "discord" else "Telegram",
            "chat": eintrag.get("chat_id"),
            "teile": teile, "da": teile - len(stand.get("fehlend") or ()),
            "netz": bool(eintrag.get("netz_seit")), "versuche": int(eintrag.get("versuche") or 0),
            "grund": str(eintrag.get("letzter_fehler") or "")[:160],
            "seit": eintrag.get("queued_at"), "sofort": bool(eintrag.get("sofort")),
            "naechster": _datetime.fromtimestamp(wann, _timezone.utc).isoformat()
            if isinstance(wann, (int, float)) and not isinstance(wann, bool) else None}


def gleicher(a, b) -> bool:
    """Derselbe Eintrag? Datei, Ziel und Zeitpunkt des Einreihens — dieselben
    drei Felder, an denen `_upload_queue_remove` ihn seit jeher erkennt."""
    return (a.get("file") == b.get("file") and a.get("chat_id") == b.get("chat_id")
            and a.get("ziel") == b.get("ziel") and a.get("queued_at") == b.get("queued_at"))


# ── ARC-5: die Datei streng lesen ───────────────────────────────────────────
# Bis v5.11.3 gab `_upload_queue_load` bei JEDEM Lesefehler `[]` zurueck. Der
# naechste Schreibvorgang (Einreihen, Entfernen, Fortschreiben) schrieb diese
# leere Liste dann zurueck — alle aufgeschobenen Uploads waren weg, und
# `_clip_prune` loeschte mit derselben leeren Schutzmenge die aufgeschobenen
# Meme-Zusammenschnitte. Dieselbe Klasse wie W198/W199 („Lesen mit Vorgabe,
# dann zurueckschreiben"), nur in einer JSON-Datei statt in app_config.

import json as _json
import os as _os
import time as _time
from datetime import datetime as _datetime
from datetime import timezone as _timezone


class SchlangeUnlesbar(RuntimeError):
    """Die Warteschlange war nicht zu lesen.

    `inhalt` trennt die beiden Lagen: True heisst „die Datei ist da, aber kein
    JSON / keine Liste" — sie wird nie wieder lesbar und darf beiseitegelegt
    werden. False heisst „das Lesen selbst scheiterte" (Rechte, E/A) — das
    kann voruebergehend sein, also nichts anfassen und nichts schreiben."""

    def __init__(self, text, *, inhalt):
        super().__init__(text)
        self.inhalt = inhalt


def lesen(pfad) -> list:
    """Die Eintraege der Schlange. Fehlende Datei = leere Schlange (Normalfall).

    Alles andere wirft SchlangeUnlesbar statt `[]` — wer danach schreibt,
    wuerde sonst den ganzen Bestand ueberschreiben."""
    roh = b"[]"                      # fehlende Datei = leere Schlange
    if _os.path.exists(pfad):
        try:
            with open(pfad, "rb") as f:
                roh = f.read()
        except OSError as e:
            # Auch ein FileNotFoundError zwischen exists und open landet hier:
            # dann wird in diesem Durchgang nicht geschrieben — harmlos, der
            # naechste sieht die fehlende Datei als leere Schlange.
            raise SchlangeUnlesbar("%s nicht lesbar (%s: %s)"
                                   % (pfad, type(e).__name__, e), inhalt=False) from e
    try:
        data = _json.loads(roh.decode("utf-8"))
    except ValueError as e:          # auch UnicodeDecodeError
        raise SchlangeUnlesbar("%s ist kein gueltiges JSON (%s)" % (pfad, e),
                               inhalt=True) from e
    if not isinstance(data, list):
        raise SchlangeUnlesbar("%s enthaelt keine Liste, sondern %s"
                               % (pfad, type(data).__name__), inhalt=True)
    return data


def beiseite(pfad, jetzt=None) -> str:
    """Die kaputte Datei unter `<pfad>.kaputt-<stempel>` wegstellen. -> neuer Pfad

    Umbenennen statt loeschen: in ihr stehen die aufgeschobenen Uploads, und
    die lassen sich von Hand oft noch retten (abgeschnittenes JSON). Ein
    vorhandener Name wird nie ueberschrieben — zwei Ausfaelle in derselben
    Sekunde bekommen einen Zaehler."""
    stempel = _time.strftime("%Y%m%d-%H%M%S", _time.localtime(jetzt))
    ziel = "%s.kaputt-%s" % (pfad, stempel)
    n = 1
    while _os.path.exists(ziel):
        ziel = "%s.kaputt-%s-%d" % (pfad, stempel, n)
        n += 1
    _os.rename(pfad, ziel)
    return ziel
