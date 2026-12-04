"""nc/avatarfigur.py — v5.18: welche AZRAEL-Figur der Restream zeigt.

Zwei Figuren, ein Feeder. Die 2D-Figur entsteht aus einer Bildvorlage
(`tools/azrael_frames.py`), die 3D-Figur aus einem selbst gebauten VRM-Modell
(`tools/azrael3d.py`, Datei `assets/azrael3d/azrael.vrm`). Beide Generatoren
schreiben **dieselben Dateinamen** — ruhe.webm, sprich.webm, afk.webm,
alpha.png, mund.json —, damit der Feeder, die Mundstufen aus v5.17 und der
Fueller aus v5.13.1 nicht wissen muessen, welche Figur gerade steht. Die Wahl
ist damit ein Verzeichnis, kein zweiter Codepfad.

Vorgabe bleibt 2D. Ein Update, das die Figur eines laufenden Senders ungefragt
austauscht, waere eine Programmaenderung, die der Betreiber erst im Sendebild
bemerkt — dieselbe Regel wie bei `DB_BACKEND` (CLAUDE.md, W143/W194).

Rangfolge, wie ueberall im Bestand: ein ausdruecklich gesetztes
`RESTREAM_AVATAR_*` gewinnt, danach die Figur, danach die Vorgabe. Ein leer
gesetzter Wert zaehlt als nicht gesetzt — leer hiess bei diesen Variablen
schon vor v5.18 „Vorgabe" (`.env.example` traegt sie leer).

Gelesen wird zur Aufrufzeit, nie als Modul-Konstante: `.env` und die
Deck-Einstellungen sind beim Import dieses Moduls noch nicht geladen
(CLAUDE.md, „Modul-Konstanten frieren .env ein").
"""
from __future__ import annotations

import os

VORGABE = "2d"

# Verzeichnis je Figur. Relativ zum Arbeitsverzeichnis des Bots — genau wie
# die bisherigen Vorgaben in bot.py, damit ein bestehender Bestand ohne
# AVATAR_FIGUR dieselben Pfade sieht wie vor v5.18.
FIGUREN = {
    "2d": "assets/azrael",
    "3d": "assets/azrael3d",
}

# Das Standbild ist der Rueckfall, wenn die Schleife fehlt. Die 2D-Figur hat
# es seit F-Zeiten im Wurzelverzeichnis; die 3D-Figur legt es zu ihren
# Schleifen.
STANDBILD = {
    "2d": "azrael_avatar.png",
    "3d": "assets/azrael3d/standbild.png",
}

# Was jeder Generator schreiben muss. Der Vertrag haelt beide Verzeichnisse
# dagegen — eine Figur, der eine Datei fehlt, faellt im Feeder still auf die
# Ruheschleife zurueck und sieht dann aus wie ein eingefrorener Restream.
DATEIEN = ("ruhe.webm", "alpha.png", "sprich.webm", "afk.webm", "mund.json")

# Der Befehl, der die Dateien einer Figur neu erzeugt. Jede Meldung des
# Feeders nennt ihn — mit 3D-Figur auf den 2D-Generator zu verweisen hiesse,
# eine Abhilfe zu drucken, die das Fehlende nicht erzeugt.
ERZEUGER = {
    "2d": "python3 tools/azrael_frames.py <vorlage.png>",
    "3d": "python3 tools/azrael3d.py",
}
MUND_ERZEUGER = {
    "2d": "python3 tools/azrael_frames.py --mund",
    "3d": "python3 tools/azrael3d.py",
}


def roh() -> str:
    """Der Wert von AVATAR_FIGUR, so wie er gesetzt ist (klein, ohne Rand)."""
    return (os.getenv("AVATAR_FIGUR") or "").strip().lower()


def gueltig() -> bool:
    """Ist AVATAR_FIGUR leer oder ein bekannter Name?

    Ein Tippfehler („3D " geht, „drei" nicht) faellt auf die Vorgabe zurueck,
    und der Aufrufer sagt das laut — sonst haette der Betreiber eine Zeile in
    der .env, die nichts tut, und keine Spur, warum."""
    return roh() in FIGUREN or not roh()


def figur() -> str:
    """Die wirksame Figur: "2d" oder "3d"."""
    w = roh()
    return w if w in FIGUREN else VORGABE


def pfad(datei: str, wahl: str | None = None) -> str:
    """Pfad einer Figurendatei, z. B. pfad("ruhe.webm") -> assets/azrael3d/ruhe.webm.

    `datei="standbild"` liefert das Standbild der Figur."""
    f = wahl if wahl in FIGUREN else figur()
    if datei == "standbild":
        return STANDBILD[f]
    return FIGUREN[f] + "/" + datei


def befehl(mund: bool = False) -> str:
    """Der Erzeuger-Befehl der wirksamen Figur (fuer Schleifen oder Mundblatt)."""
    return (MUND_ERZEUGER if mund else ERZEUGER)[figur()]


# v5.19: welche Variable welche Datei der Figur ersetzt. Dieselben Namen
# stehen in bot._avatar_pfade() noch einmal als Literal — dort muessen sie
# stehen, sonst faende tools/gen_env_example.py sie nicht. Ein Vertrag haelt
# beide Listen gleich.
UEBERSTIMMER = (
    ("RESTREAM_AVATAR", "standbild"),
    ("RESTREAM_AVATAR_LOOP", "ruhe.webm"),
    ("RESTREAM_AVATAR_ALPHA", "alpha.png"),
    ("RESTREAM_AVATAR_TALK", "sprich.webm"),
    ("RESTREAM_AVATAR_AFK", "afk.webm"),
    ("RESTREAM_AVATAR_MUND", "mund.json"),
)


# v5.19: ohne diese steht AZRAEL nicht bewegt im Bild. Die uebrigen DATEIEN
# haben im Feeder einen Rueckfall (Sprechen und AFK -> Ruhe, Mundblatt ->
# Sprechschleife) — und die ausgelieferte 2D-Figur hat KEINE AFK-Schleife (sie
# entsteht erst beim naechsten Generatorlauf, W62). Die erste Fassung des
# Knopfs verlangte alle fuenf und sperrte damit den Rueckweg von 3D nach 2D.
PFLICHT = ("ruhe.webm", "alpha.png")


def fehlend(wahl: str) -> list:
    """Die PFLICHT-Dateien der Figur `wahl` samt Standbild, die nicht da sind
    (Pfade, leer = einsetzbar).

    Der Knopf in der Uebersicht fragt das VOR dem Wechsel. Eine Figur ohne
    Ruheschleife umzuschalten hiesse: AZRAEL faellt im Sendebild aufs
    Standbild oder verschwindet — und das Deck haette „umgestellt" gemeldet."""
    pfade = [pfad(d, wahl) for d in PFLICHT] + [pfad("standbild", wahl)]
    return [p for p in pfade if not os.path.isfile(p)]


def luecken(wahl: str) -> list:
    """Die uebrigen Dateien der Figur `wahl`, die fehlen (Pfade). Sie sperren
    keinen Wechsel — der Feeder faellt zurueck und sagt es —, aber das Deck
    nennt sie, sonst wirkte eine Figur ohne Sprechschleife wie ein Defekt."""
    return [pfad(d, wahl) for d in DATEIEN
            if d not in PFLICHT and not os.path.isfile(pfad(d, wahl))]


def ueberstimmt(env=None) -> list:
    """Die RESTREAM_AVATAR_*-Namen, die ausdruecklich gesetzt sind und die
    Figur deshalb ueberstimmen.

    Ohne diese Auskunft schaltet der Knopf um, und im Sendebild aendert sich
    nichts, weil eine alte Zeile in der .env den Pfad festhaelt. RESTREAM_AVATAR
    zaehlt auch leer: dort heisst leer „kein Standbild"."""
    env = os.environ if env is None else env
    namen = []
    for name, _datei in UEBERSTIMMER:
        wert = env.get(name)
        if wert is not None and (name == "RESTREAM_AVATAR" or wert.strip()):
            namen.append(name)
    return namen


def lage() -> dict:
    """Was die Uebersicht zum Knopf braucht: wirksame Figur, Rohwert, je Figur
    die fehlenden Pflicht-Dateien und die Luecken mit Rueckfall (nur
    Dateinamen, keine Pfade nach aussen) und den Erzeuger, dazu, was die Figur
    ueberstimmt."""
    return {
        "figur": figur(),
        "roh": roh(),
        "gueltig": gueltig(),
        "vorgabe": VORGABE,
        "figuren": {f: {"fehlend": [os.path.basename(p) for p in fehlend(f)],
                        "luecken": [os.path.basename(p) for p in luecken(f)],
                        "erzeuger": ERZEUGER[f]} for f in FIGUREN},
        "ueberstimmt": ueberstimmt(),
    }
