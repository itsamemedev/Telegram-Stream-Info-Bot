#!/usr/bin/env python3
"""tools/zugang_mess.py — v5.42: welche verfolgten Nutzer sind privat, und kommt der
Bot hinein?

Warum es das gibt: ein laufendes privates Live liess sich beim Bau nicht messen,
dazu braucht es ein Konto, das der Streamer zugelassen hat. Dieses Werkzeug fragt
auf dem Server dieselben Wege wie der Bot, mit seinen Cookies und seinem Proxy,
und zeigt je Nutzer, was TikTok sagt und was der Bot daraus macht.

    venv/bin/python tools/zugang_mess.py --trackings
    venv/bin/python tools/zugang_mess.py name1 name2

Am meisten sagt es, waehrend einer der privaten Nutzer sendet. Es schreibt nichts
und gibt keine Cookies aus.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import livedetail_mess as basis  # noqa: E402  (setzt auch den Pfad zu nc/)

from nc import cookies as nc_cookies  # noqa: E402
from nc import liveabfrage, quellprobe, raumsperre, tiktokkonto  # noqa: E402

FOLGT = {0: "folgt nicht", 1: "folgt", 2: "befreundet"}


def messen(nutzer, proxy, cookies):
    """Ein Nutzer: Einzelweg und Raum-Server, gedeutet mit dem Code des Bots."""
    antwort, fehler = basis.abruf(basis.HAUPT_URL, {
        "aid": "1988", "sourceType": "54", "uniqueId": nutzer}, nutzer, proxy, cookies)
    a = liveabfrage.deuten(json.dumps(antwort) if antwort is not None else "")
    nutzerdaten = basis._d(basis._d(basis._d(antwort).get("data")).get("user"))
    raum, raum_fehler = basis.abruf(raumsperre.URL_KONTO, {
        "aid": "1988", "unique_id": nutzer}, nutzer, proxy, cookies)
    sendet, lage, code, _ = raumsperre.konto_deuten(raum)
    return {"nutzer": nutzer, "art": a.art, "privat": a.privat,
            "folgt": FOLGT.get(nutzerdaten.get("followStatus"), "?"),
            "status_nutzer": nutzerdaten.get("status"),
            "raum_server": code, "sendet": sendet, "lage": lage,
            "fehler": fehler or raum_fehler or ""}


def zeile(b):
    if b["fehler"] and b["raum_server"] is None:
        return "@%-24s keine Auskunft: %s" % (b["nutzer"], b["fehler"])
    live = {True: "LIVE", False: "offline"}.get(b["sendet"], "unklar")
    if b["sendet"] is None and b["art"] in ("live", "offline"):
        live = b["art"].replace("live", "LIVE")
    elif b["sendet"] is None and b["art"] == "kein_raum":
        live = "kein Raum"
    return "@%-24s %-9s %-7s %-12s Raum-Server %s%s" % (
        b["nutzer"], live, "privat" if b["privat"] else "", b["folgt"],
        b["raum_server"], " (%s)" % b["lage"] if b["lage"] else "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("nutzer", nargs="*", help="TikTok-Namen (ohne @)")
    ap.add_argument("--trackings", action="store_true",
                    help="alle verfolgten Nutzer aus der Datenbank")
    ap.add_argument("--json", action="store_true", help="maschinenlesbar")
    a = ap.parse_args(argv)
    proxy, cookies = basis._env()
    if proxy and not proxy.startswith("http"):
        print("Proxy %s ist kein HTTP-Proxy, gemessen wird ohne." % quellprobe.maske(proxy),
              file=sys.stderr)
        proxy = ""
    namen = [n.lstrip("@").strip() for n in a.nutzer if n.strip()]
    if a.trackings:
        try:
            namen += basis.nutzer_aus_db()
        except Exception as e:
            print("Datenbank nicht lesbar (%s: %s) — Namen als Argumente angeben."
                  % (type(e).__name__, quellprobe.maske(str(e))[:160]), file=sys.stderr)
            return 2
    namen = list(dict.fromkeys(namen))
    if not namen:
        print("Keine Nutzer — Namen angeben oder --trackings.", file=sys.stderr)
        return 2
    if not nc_cookies.hat_login(cookies):
        konto = "keine"
    else:
        antwort, _ = basis.abruf(tiktokkonto.URL, {"aid": "1988"}, "tiktok", proxy, cookies)
        konto = tiktokkonto.deuten(json.dumps(antwort) if antwort is not None else "")[0]
    with ThreadPoolExecutor(max_workers=2) as pool:      # unter TikToks Drossel bleiben
        befunde = list(pool.map(lambda n: messen(n, proxy, cookies), namen))
    if a.json:
        print(json.dumps({"anmeldung": konto, "befunde": befunde}, ensure_ascii=False, indent=2))
        return 0
    print("TikTok-Konto des Bots: %s · Proxy: %s" % (
        {"da": "angemeldet", "abgelaufen": "Anmeldung abgelaufen", "keine": "nicht angemeldet"}
        .get(konto, "keine Auskunft"), quellprobe.maske(proxy) or "keiner"))
    for b in befunde:
        print(zeile(b))
    privat = [b for b in befunde if b["privat"]]
    drin = [b for b in privat if b["folgt"] in ("folgt", "befreundet")]
    print("\n%d Nutzer, davon %d privat; bei %d davon ist das Konto des Bots zugelassen."
          % (len(befunde), len(privat), len(drin)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
