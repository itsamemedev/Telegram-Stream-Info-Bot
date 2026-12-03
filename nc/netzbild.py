"""nc.netzbild — v5.15: das Netz der Übersicht, wer mit wem gerade verbunden ist.

Der Betreiber zeigte am 03.12. ein Video mit einem dichten Knotennetz neben
den Panels. Hier ist das Netz keine Dekoration: jeder Knoten ist ein Teil, der
wirklich existiert, jede Kante eine Verbindung, die gerade besteht —

    TikTok ── Nutzer (live)            die Quelle
    Nutzer ── Kern (Aufnahme)          wer aufgenommen wird
    Nutzer ── Sender (Restream)        wessen Bild gesendet wird
    Sender ── Kick/Twitch/YouTube      wohin ein Restream wirklich ausgibt
    Plattform ── AZRAEL                welche Chats AZRAEL gerade hört
    Station ── Kern, Wächter ── Station / Nutzer   wo die Wächter arbeiten

Welche Kante es gibt und welche Lage sie hat, entscheidet dieses Modul. Das
Deck legt die Knoten nur aus und zeichnet; bewegt wird nur eine Kante, die
hier als `fluss` markiert ist (Daten fließen gerade wirklich).

Wie überall in der Übersicht: **eine Quelle, die nicht gelesen wurde, macht
ihre Knoten „unbekannt" — nie „ok"** (W99). Ein abgeschalteter Wächter steht
im Netz, aber ohne Kante: im Hangar, nicht auf Patrouille (W112).

Rein: keine Datenbank, kein Netz, keine Uhr.
"""
from __future__ import annotations

MAX_NUTZER = 16

KERN = "kern"
SENDER = "sender"
AZRAEL = "azrael"
QUELLE = "tiktok"
ZIEL_PLATTFORMEN = ("kick", "twitch", "youtube")

# Wächter-Arbeitsort aus nc.lagebild.ORT -> Station im Netz. Dieselben Namen
# wie nc.lagebild.STATIONEN — eine Station ist ein Knoten am Kern.
STATIONEN = ("kern", "datenbank", "platte", "tunnel", "abwehr", "chat", "archiv",
             "beobachtung")

_RESTREAM_RANG = {"fehler": 0, "warn": 1, "aktiv": 2}


def _knoten(kid, art, name, lage, **mehr):
    k = {"id": kid, "art": art, "name": name, "lage": lage}
    k.update(mehr)
    return k


def _kante(von, nach, art, lage, fluss=False):
    return {"von": von, "nach": nach, "art": art, "lage": lage, "fluss": bool(fluss)}


def _restream_lage(lage_lagebild):
    """nc.lagebild kennt gesund/langsam/gestoert; das Netz spricht die Lagen
    der Übersicht."""
    return {"gestoert": "fehler", "langsam": "warn", "gesund": "aktiv"}.get(lage_lagebild, "unbekannt")


def _chats(lb, chats, chats_ok):
    """-> {plattform: lage} der drei Chats.

    Kick steht im Lagebild als Dienst `kick_chat` (eingerichtet, läuft,
    verbunden — nc.lagebild entscheidet). Twitch und YouTube kennen nur
    `connected` und den letzten Fehler: verbunden ist ok, ein Fehler ist eine
    Warnung, und weder noch heisst „nicht eingerichtet oder abgeschaltet" —
    das ist kein Befund (v5.14: was auf jeder Installation ohne Twitch rot
    stünde, erzieht zum Wegsehen)."""
    aus = {}
    kick = [d for d in (lb.get("dienste") or ()) if d.get("name") == "kick_chat"]
    aus["kick"] = kick[0].get("lage", "unbekannt") if kick else "unbekannt"
    for p in ("twitch", "youtube"):
        st = chats.get(p) or {}
        if not chats_ok:
            aus[p] = "unbekannt"
        elif st.get("verbunden"):
            aus[p] = "ok"
        else:
            aus[p] = "warn" if st.get("fehler") else "aus"
    return aus


def bauen(roh, gelesen) -> dict:
    """roh: {"lagebild": nc.lagebild.bauen(…), "chats": {"twitch"/"youtube":
    {"verbunden", "fehler"}}, "community": {…}}; gelesen: {quelle: bool}.

    -> {"knoten": […], "kanten": […], "weitere": n}"""
    roh, gelesen = roh or {}, gelesen or {}
    lb_ok = gelesen.get("lagebild") is True
    lb = (roh.get("lagebild") or {}) if lb_ok else {}
    lb_quellen = lb.get("quellen") or {}
    chats_ok = gelesen.get("chats") is True
    chats = (roh.get("chats") or {}) if chats_ok else {}

    knoten, kanten = [], []
    knoten.append(_knoten(KERN, "kern", "NIGHTCRAWLER", "ok" if lb_ok else "unbekannt"))
    knoten.append(_knoten(QUELLE, "quelle", "TikTok",
                          "ok" if lb_quellen.get("trackings") else "unbekannt"))

    # ── Nutzer: nur wer gerade etwas tut (dieselbe Auswahl wie das Lagebild)
    ziele = list(lb.get("ziele") or ())
    weitere = max(0, len(ziele) - MAX_NUTZER) + int(lb.get("weitere") or 0)
    sendet = False
    for z in ziele[:MAX_NUTZER]:
        nid = "u:" + z["name"]
        rs = _restream_lage(z.get("restream")) if z.get("restream") else None
        lage = rs if rs in ("fehler", "warn") else ("aktiv" if z.get("aufnahme") or rs else "ok")
        knoten.append(_knoten(nid, "nutzer", "@" + z["name"], lage))
        if z.get("live"):
            kanten.append(_kante(QUELLE, nid, "live", "ok", fluss=True))
        if z.get("aufnahme"):
            kanten.append(_kante(nid, KERN, "aufnahme", "aktiv", fluss=True))
        if rs:
            sendet = sendet or rs != "fehler"
            kanten.append(_kante(nid, SENDER, "restream", rs, fluss=rs != "fehler"))

    # ── Sender und Zielplattformen
    knoten.append(_knoten(SENDER, "sender", "Sendebrücke",
                          ("aktiv" if sendet else "ok") if lb_quellen.get("restream") else "unbekannt"))
    kanten.append(_kante(SENDER, KERN, "intern", "ok"))
    chat_lage = _chats(lb, chats, chats_ok)
    # Eine Sendungskante nur zu einer Plattform, an die ein Restream wirklich
    # ausgibt (nc.lagebild.sendeziele) — ueber ALLE Ziele, nicht nur die
    # gezeigten 16. Fluss nur, wo einer dorthin sendet; ein totes Ziel ist eine
    # Kante ohne Fluss. Bis v5.15-Review flossen alle drei, sobald irgendein
    # Restream gesund war: ein Kick-Restream sah aus wie drei.
    ziel_lage = {}
    for z in ziele:
        for p, zl in (z.get("sendeziele") or {}).items():
            if zl == "sendet":
                ziel_lage[p] = "aktiv"
            else:
                ziel_lage.setdefault(p, "fehler")
    for p in ZIEL_PLATTFORMEN:
        knoten.append(_knoten("p:" + p, "plattform", p.capitalize(), chat_lage[p]))
        if p in ziel_lage:
            kanten.append(_kante(SENDER, "p:" + p, "sendung", ziel_lage[p],
                                 fluss=ziel_lage[p] == "aktiv"))

    # ── AZRAEL hört die Chats, die verbunden sind
    knoten.append(_knoten(AZRAEL, "azrael", "AZRAEL",
                          "ok" if (chats_ok or lb_ok) else "unbekannt"))
    kanten.append(_kante(AZRAEL, KERN, "intern", "ok"))
    for p in ZIEL_PLATTFORMEN:
        if chat_lage[p] == "ok":
            kanten.append(_kante("p:" + p, AZRAEL, "chat", "ok", fluss=True))
    com = roh.get("community") or {}
    if gelesen.get("community") is True and com.get("discord_konfiguriert"):
        lage = "ok" if com.get("discord_verbunden") else "warn"
        knoten.append(_knoten("p:discord", "plattform", "Discord", lage))
        if com.get("discord_verbunden"):
            kanten.append(_kante("p:discord", AZRAEL, "chat", "ok"))

    # ── Stationen und Wächter
    for s in STATIONEN:
        if s == KERN:
            continue
        knoten.append(_knoten("s:" + s, "station", s, "ok" if lb_ok else "unbekannt"))
        kanten.append(_kante("s:" + s, KERN, "intern", "ok"))
    ids = {k["id"] for k in knoten}
    for a in lb.get("agenten") or ():
        wid = "w:" + str(a.get("name"))
        lage = {"fehler": "fehler", "taetig": "aktiv", "ruht": "ok", "aus": "aus"}.get(a.get("lage"), "unbekannt")
        if a.get("ueberfaellig"):
            lage = "warn"
        knoten.append(_knoten(wid, "waechter", str(a.get("name")), lage))
        if lage == "aus":
            continue
        ort = a.get("ort") or "kern"
        if ort == "ziel" and ("u:" + str(a.get("ziel"))) in ids:
            ziel = "u:" + str(a.get("ziel"))
        elif ort == KERN or ("s:" + ort) not in ids:
            ziel = KERN
        else:
            ziel = "s:" + ort
        kanten.append(_kante(wid, ziel, "wache", lage, fluss=lage == "aktiv"))
    return {"knoten": knoten, "kanten": kanten, "weitere": weitere}
