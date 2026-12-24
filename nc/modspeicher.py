"""nc.modspeicher — v5.36-W24: die Schalter der Moderation, geprueft und dauerhaft.

Bis v5.35 schrieb `/api/kickmod/config` nur in den Speicher des laufenden
Bots; gesichert wurde allein die Sperrwortliste. „Auto-Moderation" stand damit
nach JEDEM Neustart wieder aus — und nach jedem Update, denn das wirkt erst
mit einem Neustart. Gesagt hat es niemand: das Panel zeigte nur einen leeren
Haken.

Jeder Wert geht durch `pruefen()`, aus dem Deck wie aus der Datenbank: eine
wiederhergestellte Konfiguration darf den Moderator nicht mit
`sensitivity: "hoch"` stehen lassen.

Die Sperrwoerter bleiben in `banned_words.json` (nc/badwords.py).
"""

from nc import cfgstore, koerper

SCHLUESSEL = "kickmod.cfg"

SCHALTER = ("auto_reply", "auto_moderate", "learn_badwords", "learn_autoadd",
            "spam_filter", "block_ads", "escalate", "loeschen")
# Feld -> (lesen, unten, oben). Was darueber liegt, wird gekappt, nicht abgelehnt:
# so hielt es die Route schon immer, und das Deck begrenzt nur die Pfeiltasten.
ZAHLEN = {
    "sensitivity": (koerper.zahl, 0.0, 1.0),
    "max_caps_ratio": (koerper.zahl, 0.3, 1.0),
    "engage_min": (koerper.ganzzahl, 0, 120),
    "intensity": (koerper.ganzzahl, 0, 2),
    "flood_max": (koerper.ganzzahl, 2, 50),
    "max_links": (koerper.ganzzahl, 0, 20),
    "max_mentions": (koerper.ganzzahl, 1, 50),
    "auto_timeout_max_min": (koerper.ganzzahl, 1, 1440),
}
TEXTE = {"persona": 200, "persona_full": 4000, "reaction_prompt": 4000, "greeting": 300}


def pruefen(d) -> dict:
    """Die bekannten Felder aus `d`, geprueft und gekappt. Fehlende und leere
    Zahlenfelder bleiben, wie sie sind. Wirft koerper.FeldFalsch."""
    neu = {}
    for feld in SCHALTER:
        wert = d.get(feld)
        if wert is None:
            continue
        # Ein Text waere als „wahr" durchgegangen: "false" schaltete ein.
        if not isinstance(wert, (bool, int)):
            raise koerper.FeldFalsch(feld, "schalter")
        neu[feld] = bool(wert)
    for feld, (lesen, unten, oben) in ZAHLEN.items():
        wert = lesen(d, feld)
        if wert is not None:
            neu[feld] = max(unten, min(oben, wert))
    for feld, laenge in TEXTE.items():
        if d.get(feld) is not None:
            neu[feld] = koerper.text(d, feld)[:laenge]
    return neu


def sichern(neu):
    """Merkt sich die geaenderten Felder. Wirft, wenn die Datenbank nicht will —
    dann bleibt der gespeicherte Stand, wie er war (W199)."""
    if neu:
        cfgstore.aendern(SCHLUESSEL, lambda alt: {**alt, **neu}, fehlt={}, art=dict)


def laden(cfg):
    """Gespeicherte Werte nach `cfg`. -> (uebernommen, verworfen), je Feldnamen.
    Ein einzelner unbrauchbarer Wert kostet nur sich selbst. Wirft bei einer
    nicht lesbaren Datenbank."""
    gespeichert = cfgstore.lesen(SCHLUESSEL, {})
    if not isinstance(gespeichert, dict):
        raise cfgstore.FalscheForm("app_config[%s] ist kein Objekt" % SCHLUESSEL)
    gut, schlecht = [], []
    for feld in gespeichert:
        if feld not in cfg:
            continue
        try:
            cfg.update(pruefen({feld: gespeichert[feld]}))
            gut.append(feld)
        except koerper.FeldFalsch:
            schlecht.append(feld)
    return gut, schlecht
