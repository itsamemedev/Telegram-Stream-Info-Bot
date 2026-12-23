"""nc.overlayeinst — AZRAELs Stimme und Overlay-Schalter, ueber den Neustart hinaus. (bot-frei)

v5.28. Bis dahin lag alles nur in `azraelstate.OVERLAY`, also im Speicher:
Stimme eingeschaltet, Piper-Modell gewaehlt, Tempo eingestellt — und nach dem
naechsten Neustart (jedes Update verlangt einen) sprach AZRAEL wieder mit der
Vorgabe aus der .env. Dasselbe hatte v4.2-W173 fuer das Spendenziel behoben;
die Felder daneben blieben stehen.

Dazu verlor das Deck die Stimme sogar OHNE Neustart: `/api/overlay/state`
lieferte `piper_model` und `piper_length` nicht, das Formular stand deshalb
leer, und der naechste Griff an einen anderen Regler speicherte genau diese
Leere. `zustand()` liefert beide.

Vorrang wie bei nc/einstellungen: Deck vor `.env` vor Vorgabe. Gespeichert
werden nur Felder, die jemand im Deck angefasst hat — alles andere folgt weiter
der .env.
"""

import logging

from nc import azraelstate as _azraelstate
from nc import cfgstore as _cfgstore
from nc import koerper as _koerper

log = logging.getLogger("TikTokBot")

SCHLUESSEL = "overlay_einst"

_SCHALTER = ("azrael_show", "voice_enabled", "voice_reactions", "voice_mod")
# Feld -> (Laenge, was ein leeres Feld bedeutet)
_TEXTE = {"title": (60, "Azrael Sentinel"), "voice_engine": (20, "browser"),
          "voice_lang": (20, "de-DE"), "voice_name": (80, ""), "piper_model": (300, "")}
_ZAHLEN = {"piper_length": (0.5, 2.0), "voice_rate": (0.5, 2.0),
           "voice_pitch": (0.0, 2.0), "voice_volume": (0.0, 1.0)}


def lesen(d) -> dict:
    """Die gueltigen Felder aus `d`, geklemmt und gekuerzt. Fehlendes fehlt auch
    im Ergebnis. Wirft koerper.FeldFalsch bei falschem Typ (-> 400)."""
    neu = {k: bool(d[k]) for k in _SCHALTER if k in d}
    for k, (laenge, leer) in _TEXTE.items():
        if k in d:
            neu[k] = (_koerper.text(d, k) or leer)[:laenge]
    if "voice_engine" in neu:
        neu["voice_engine"] = neu["voice_engine"].lower()
    for k, (lo, hi) in _ZAHLEN.items():
        if d.get(k) is not None:
            neu[k] = max(lo, min(hi, float(_koerper.zahl(d, k))))
    return neu


def setzen(d) -> dict:
    """Uebernimmt die Felder: sofort in den laufenden Zustand, dann in die
    Datenbank. Wirft bei einem Datenbankfehler — da gilt der Wert schon (wer
    AZRAEL gerade stumm schaltet, wartet nicht auf die Datenbank), aber der
    Aufrufer muss sagen, dass er den Neustart nicht uebersteht."""
    neu = lesen(d)
    if neu:
        _azraelstate.OVERLAY.update(neu)
        _cfgstore.aendern(SCHLUESSEL, lambda alt: {**alt, **neu}, fehlt={}, art=dict)
    return neu


def laden() -> int:
    """Beim Start, nach init_db(): das Gespeicherte ueber die .env legen.
    -> Zahl der uebernommenen Felder. Ein Fehler kostet nur die Stimme, nie den Start."""
    try:
        neu = lesen(_cfgstore.lesen(SCHLUESSEL, {}))
    except Exception as e:
        log.error("Overlay-Einstellungen nicht lesbar (%s: %s) — AZRAEL startet mit den "
                  "Werten aus der .env. Abhilfe: im Deck unter AZRAEL neu setzen.",
                  type(e).__name__, e)
        return 0
    _azraelstate.OVERLAY.update(neu)
    return len(neu)


def zustand() -> dict:
    """Der Stimmen-Block fuer /api/overlay/state — jedes Feld, das das Formular
    im Deck anzeigt. Fehlt hier eines, loescht der naechste Klick den Wert."""
    ov = _azraelstate.OVERLAY
    return {
        "enabled": bool(ov.get("voice_enabled")),
        "engine": ov.get("voice_engine", "browser"),
        "lang": ov.get("voice_lang", "de-DE"),
        "name": ov.get("voice_name", ""),
        "rate": ov.get("voice_rate", 1.0),
        "pitch": ov.get("voice_pitch", 1.0),
        "volume": ov.get("voice_volume", 1.0),
        "piper_model": ov.get("piper_model", ""),
        "piper_length": ov.get("piper_length", 1.0),
        "reactions": bool(ov.get("voice_reactions", True)),
        "mod": bool(ov.get("voice_mod", False)),
    }
