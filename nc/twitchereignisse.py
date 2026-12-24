"""nc.twitchereignisse — v5.36-W24: Follows ueber Twitchs EventSub-WebSocket.

Bis v5.35 endete der Horcher fuer immer, sobald etwas nicht stimmte: Token
abgelehnt, Abo fehlgeschlagen, Abo widerrufen — und auch, wenn Twitch beim
Start des Bots noch gar nicht verbunden war. Danach half nur ein Neustart.
Jetzt wartet er und versucht es wieder.

Dazu zwei Zusagen von Twitch, die der Bot nicht kannte:

* `session_reconnect`: die neue Adresse gilt 30 s, die Abos ziehen mit um, und
  die alte Verbindung bleibt offen, bis die neue begruesst. Der Bot legte auf,
  wartete 30 s, verband sich neu und abonnierte noch einmal — ein Follow
  dazwischen war weg.
* Ereignisse kommen „mindestens einmal": derselbe Follow stand zweimal im
  Sendebild. `metadata.message_id` ist die Kennung dagegen.

Bot-frei: Sitzung, Zugang und Anzeige kommen vom Aufrufer.
"""

import asyncio
import json
import time

from nc import fremdantwort
from nc.hausrecht import Gesehen

URL = "wss://eventsub.wss.twitch.tv/ws"
HELIX = "https://api.twitch.tv/helix"
OHNE_ZUGANG_S = 300.0      # so oft nachsehen, ob Twitch inzwischen verbunden ist
ABGELEHNT_S = 900.0        # nach einer Ablehnung, an der nur der Betreiber etwas aendert


class Abgelehnt(RuntimeError):
    """Twitch will so nicht — ein sofortiger neuer Versuch aendert nichts."""


async def _antwort(r, wobei):
    if r.status in (200, 202):
        return await fremdantwort.lesen(r)
    grund = "%s: HTTP %s %s" % (wobei, r.status, fremdantwort.grund(await fremdantwort.lesen(r)) or "")
    if r.status in (400, 401, 403, 404):
        raise Abgelehnt(grund.strip())
    raise ConnectionError(grund.strip())


async def abonnieren(sess, zugang, bid, sitzung_id):
    koerper = {"type": "channel.follow", "version": "2",
               "condition": {"broadcaster_user_id": bid, "moderator_user_id": bid},
               "transport": {"method": "websocket", "session_id": sitzung_id}}
    async with sess.post(HELIX + "/eventsub/subscriptions", json=koerper, headers=zugang["kopf"]) as r:
        await _antwort(r, "Abo channel.follow")


async def kanal_id(sess, zugang):
    async with sess.get(HELIX + "/users", params={"login": zugang["kanal"]}, headers=zugang["kopf"]) as r:
        d = (await _antwort(r, "Kanal nachschlagen")).get("data") or []
    if not d:
        raise Abgelehnt("den Kanal #%s gibt es nicht" % zugang["kanal"])
    return d[0]["id"]


async def _pumpen(ws, schlange):
    """Eine Verbindung in die gemeinsame Schlange lesen; das Ende auch."""
    try:
        async for msg in ws:
            if msg.type.name == "TEXT":
                await schlange.put((ws, msg.data))
    finally:
        await schlange.put((ws, None))


async def sitzung(sess, zugang, *, folgt, aktiv, gesehen, url=URL):
    """Eine Sitzung samt Umzuegen, bis sie abreisst (Ausnahme)."""
    bid = await kanal_id(sess, zugang)
    schlange, pumpen, offen = asyncio.Queue(), [], []

    async def verbinden(adresse):
        ws = await sess.ws_connect(adresse, heartbeat=30)
        offen.append(ws)
        pumpen.append(asyncio.ensure_future(_pumpen(ws, schlange)))
        return ws

    stille = 60.0
    try:
        haupt = await verbinden(url)
        while True:
            try:
                ws, roh = await asyncio.wait_for(schlange.get(), stille)
            except asyncio.TimeoutError:
                raise ConnectionError("seit %.0f s kein Lebenszeichen von EventSub" % stille) from None
            if roh is None:
                if ws not in offen:
                    continue           # die alte, nach dem Umzug
                offen.remove(ws)
                if ws is haupt and offen:
                    continue           # die neue meldet sich gleich
                raise ConnectionError("Twitch hat die EventSub-Verbindung geschlossen")
            m = json.loads(roh)
            kopf, inhalt = m.get("metadata") or {}, m.get("payload") or {}
            if not gesehen.neu("eventsub", kopf.get("message_id")):
                continue
            art = kopf.get("message_type")
            if art == "session_welcome":
                s = inhalt.get("session") or {}
                stille = float(s.get("keepalive_timeout_seconds") or 30) * 2 + 10
                if ws is haupt:
                    await abonnieren(sess, zugang, bid, s.get("id") or "")
                else:
                    alt, haupt = haupt, ws      # umgezogen: die Abos sind mitgekommen
                    if alt in offen:
                        offen.remove(alt)
                    await alt.close()
                aktiv()
            elif art == "session_reconnect":
                adresse = (inhalt.get("session") or {}).get("reconnect_url")
                if adresse:
                    await verbinden(adresse)
            elif art == "revocation":
                raise Abgelehnt("Abo widerrufen (%s)" % (
                    (inhalt.get("subscription") or {}).get("status") or "ohne Grund"))
            elif art == "notification":
                e = inhalt.get("event") or {}
                await folgt(e.get("user_name") or e.get("user_login") or "?")
    finally:
        for p in pumpen:
            p.cancel()
        for ws in offen:
            await ws.close()


async def laufen(*, zugang, sitzung_holen, folgt, aktiv, abgelehnt, verloren, ohne_zugang,
                 schlafen=asyncio.sleep, uhr=time.time):
    """Dauerlauf. `zugang` (async) -> {"kanal", "kopf"} oder None."""
    pause, gesehen = 30.0, Gesehen(500)
    while True:
        seit = 0.0

        def steht():
            nonlocal seit, pause
            seit, pause = uhr(), 30.0
            aktiv()
        try:
            z = await zugang()
            if z is None:
                ohne_zugang()
                await schlafen(OHNE_ZUGANG_S)
                continue
            async with sitzung_holen() as sess:
                await sitzung(sess, z, folgt=folgt, aktiv=steht, gesehen=gesehen)
        except Abgelehnt as e:
            abgelehnt(str(e))
            await schlafen(ABGELEHNT_S)
        except Exception as e:                 # Netz: der Aufrufer meldet es gedrosselt
            verloren(e, pause, seit)
            await schlafen(pause)
            pause = min(300.0, pause * 1.6)
