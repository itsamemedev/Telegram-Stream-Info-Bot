"""nc/meldedienst.py — Meldungen an ntfy, Pushover, Discord und eigene Webhooks (v5.37-W25).

Vier Wege nach draussen hatten je ihre Abschrift, und alle vier lasen die
Antwort nicht: `await r.read()`, fertig. Ein geloeschter Discord-Webhook (404),
ein vertipptes ntfy-Thema (403) und ein abgelaufener Pushover-Schluessel (400)
sahen damit aus wie zugestellt — und ein Titel mit Zeilenumbruch ging gar nicht
hinaus, weil aiohttp ihn als Kopfzeile ablehnt. Beides stand auf `debug`.
Betroffen sind die Alarme, also genau die Meldungen, die jemanden wecken sollen.

Die Adresse selbst steht nie im Log: wer den Webhook kennt, kann dort posten.
"""
import logging
import time

from nc import meldetakt

log = logging.getLogger("TikTokBot")

ABHILFE = {
    "Discord-Webhook": "DISCORD_WEBHOOK_URL prüfen — ein gelöschter Webhook antwortet 404",
    "ntfy": "NTFY_URL samt Thema prüfen — ein geschütztes Thema antwortet 403",
    "Pushover": "PUSHOVER_TOKEN und PUSHOVER_USER prüfen",
    "Webhook": "WEBHOOK_OUT_URL und den Dienst dahinter prüfen",
}


def discord_koerper(text) -> dict:
    """Ohne Erwähnungen: in diesen Meldungen stehen Zuschauernamen und KI-Text."""
    return {"content": str(text), "allowed_mentions": {"parse": []}}


def titel(text) -> str:
    """Als Kopfzeile brauchbar: eine Zeile, begrenzt."""
    return " ".join(str(text or "").split())[:120]


def melden(ziel, grund, detail=""):
    """Gedrosselt je Ziel und Grund; der Erfolg setzt zurück."""
    laut, weg = meldetakt.melden("meldedienst:" + ziel, grund, time.monotonic())
    if laut:
        log.error("%s hat eine Meldung nicht angenommen (%s%s). Abhilfe: %s.%s", ziel, grund,
                  ": " + detail if detail else "", ABHILFE.get(ziel, "Adresse prüfen"),
                  meldetakt.zusatz(weg))


async def senden(ziel, url, **kw) -> bool:
    """POST. True heißt: der Dienst hat angenommen — nicht nur: abgeschickt."""
    import aiohttp
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as sitzung:
            async with sitzung.post(url, **kw) as r:
                ok = r.status < 300
                antwort = "" if ok else " ".join((await r.text()).split())[:160]
    except Exception as e:
        # Nur die Klasse: aiohttp nennt im Text teils die ganze Adresse.
        melden(ziel, type(e).__name__)
        return False
    if ok:
        meldetakt.zuruecksetzen("meldedienst:" + ziel)
    else:
        melden(ziel, "HTTP %d" % r.status, antwort)
    return ok
