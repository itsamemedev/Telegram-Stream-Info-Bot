#!/usr/bin/env python3
"""tools/livedetail_mess.py — v5.25: liefert /api/live/detail/ eine Adresse,
wenn der Hauptweg des Bots „live, aber keine URL" meldet?

Die Frage steht seit v4.2-W105 offen in CLAUDE.md. `bot.py` fuehrt als
Tatsache, `/api/live/detail/` sei „not a real public TikTok endpoint and never
returned anything useful". yt-dlp ruft genau diesen Endpunkt heute auf — mit
`aid=1988&roomID=…`, Schluessel `LiveRoomInfo`, Feld `liveUrl` — und zwar dann,
wenn der Hauptendpunkt keine mp4/HLS-Adresse traegt („If uploader is a guest on
another's livestream, primary endpoint will not have m3u8 URLs",
yt_dlp/extractor/tiktok.py, TikTokLiveIE). Unser gemessener 71-%-Fall.

„Erst gegen den Server messen, dann einbauen." Deshalb dieses Werkzeug und
noch kein Einbau: es fragt fuer jeden Nutzer zuerst DENSELBEN Hauptweg wie der
Bot (`api-live/user/room`, dieselben Kopfzeilen, dieselbe Cookie-Datei,
derselbe RECORD_PROXY, dieselbe Auswahl ueber nc.streamsel) und nur dort, wo
der „live, aber keine Adresse" meldet, zusaetzlich

  1. webcast/room/info (room_id)  — der Hauptweg von yt-dlp,
  2. /api/live/detail/ (roomID)   — der Nachschlag von yt-dlp,
  3. ffprobe auf die liveUrl       — kommt dort wirklich Bild und Ton?

Auf dem Server, mit dem Python des Dienstes:

    venv/bin/python tools/livedetail_mess.py --trackings
    venv/bin/python tools/livedetail_mess.py name1 name2
    venv/bin/python tools/livedetail_mess.py --trackings --json

Die Zusammenfassung am Ende ist die Zahl, auf die es ankommt: von den Nutzern,
die live sind und auf dem Hauptweg keine Adresse haben — bei wie vielen
liefert /api/live/detail/ eine, und antwortet sie ffprobe? Ist das null, stimmt
der Satz in bot.py fuer diese IP, und der Einbau lohnt nicht.

Gesendet, aufgenommen oder geschrieben wird nichts; die Datenbank wird nur
gelesen (SQLite schreibgeschuetzt, ohne Nebendateien anzulegen). Cookies und
Proxy-Zugangsdaten erscheinen nie in der Ausgabe, CDN-Adressen nur gekuerzt auf Host, Endung und
Restlaufzeit (nc.quellprobe.kurz).
"""
import argparse
import gzip
import json
import os
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, WURZEL)

from nc import quellprobe, streamsel, tiktokheaders  # noqa: E402

HAUPT_URL = "https://www.tiktok.com/api-live/user/room"
WEBCAST_URL = "https://webcast.tiktok.com/webcast/room/info/"
DETAIL_URL = "https://www.tiktok.com/api/live/detail/"
FRIST_S = 12
# statusCode, mit dem TikTok /api/live/detail/ seit spaetestens 12/2026
# ablehnt: „live detail API is deprecated" (HTTP 400, gemessen 13.12.2026).
ABGESCHALTET = 10201

# Die Einordnung je Nutzer. Die Reihenfolge ist die der Zusammenfassung.
OFFLINE, HAUPT, NUR_WEBCAST, NUR_DETAIL, KEINE, FEHLER = (
    "offline", "haupt", "nur_webcast", "nur_detail", "keine", "fehler")


# ── reine Auswertung (vom Vertrag direkt geprueft) ─────────────────────────
def _d(x):
    return x if isinstance(x, dict) else {}


def _status(wert):
    """2 = live, 4 = offline (streamlink-Plugin, yt-dlp); alles andere offen."""
    return wert if isinstance(wert, int) and not isinstance(wert, bool) else None


def haupt_auswerten(antwort, prefer_h264=True):
    """Antwort von api-live/user/room -> {status, raum, url, form}.

    Dieselbe Strecke wie `_resolve_via_webcast_api_v2`: liveRoom.status,
    streamData.pull_data.stream_data (JSON-Text oder Objekt), dann
    nc.streamsel.select_stream_from_data_section — H.264 vor HEVC wie im Bot.
    """
    daten = _d(_d(antwort).get("data"))
    raum_info = _d(daten.get("liveRoom"))
    raum = _d(daten.get("user")).get("roomId")
    aus = {"status": _status(raum_info.get("status")),
           "raum": str(raum) if raum else "", "url": None, "form": ""}
    roh = _d(_d(raum_info.get("streamData")).get("pull_data")).get("stream_data")
    if isinstance(roh, str):
        try:
            roh = json.loads(roh)
        except ValueError:
            roh = None
    if isinstance(roh, dict):
        sel = streamsel.select_stream_from_data_section(
            _d(roh.get("data")), prefer_h264=prefer_h264) or {}
        # other_url (CMAF/DASH) zaehlt mit: seit W141 nimmt der Bot sie als
        # letzte Quelle, und ohne sie stuende ein solcher Nutzer hier
        # faelschlich unter „live ohne Adresse".
        url = sel.get("hls_url") or sel.get("flv_url") or sel.get("other_url")
        if streamsel._als_url(url):
            aus["url"] = url
            aus["form"] = ("hls" if sel.get("hls_url") else "flv" if sel.get("flv_url")
                           else sel.get("other_kind") or "andere")
    return aus


def webcast_auswerten(antwort, prefer_h264=True):
    """Antwort von webcast/room/info -> {status, url, form, code}.

    yt-dlp liest dort `data.status` und `data.stream_url`; dieselbe Suche wie
    der Bot (nc.streamsel.find_stream_urls). `code` ist status_code der
    Antwort — ungleich 0 heisst meist „verschlossen" (nc.raumsperre)."""
    a = _d(antwort)
    daten = _d(a.get("data"))
    treffer = streamsel.find_stream_urls(daten, prefer_h264=prefer_h264) or {}
    url = treffer.get("hls_url") or treffer.get("flv_url") or treffer.get("other_url")
    form = ("hls" if treffer.get("hls_url") else
            "flv" if treffer.get("flv_url") else "andere" if url else "")
    return {"status": _status(daten.get("status")),
            "url": url if streamsel._als_url(url) else None,
            "form": form if streamsel._als_url(url) else "",
            "code": a.get("status_code")}


def detail_auswerten(antwort):
    """Antwort von /api/live/detail/ -> {status, url, code}.

    Wie yt-dlp: `LiveRoomInfo.status == 2` heisst live, `liveUrl` ist eine
    HLS-Adresse. Was keine Adresse mit erlaubtem Schema ist, zaehlt nicht —
    derselbe Riegel wie im Bot (`streamsel._als_url`), sonst wuerde ein
    Woerterbuch oder ein leerer Text als Treffer gezaehlt (W105)."""
    a = _d(antwort)
    info = _d(a.get("LiveRoomInfo"))
    url = streamsel._als_url(info.get("liveUrl"))
    code, text = meldung(a)
    return {"status": _status(info.get("status")), "url": url,
            "code": code, "meldung": text}


def meldung(antwort):
    """(statusCode, statusMsg) einer TikTok-Antwort — beide Schreibweisen,
    die TikTok mischt (statusCode/status_code, statusMsg/status_msg)."""
    a = _d(antwort)
    code = a.get("statusCode", a.get("status_code"))
    text = a.get("statusMsg") or a.get("status_msg") or ""
    return code, str(text)[:120]


def _webcast_satz(zahl, ohne, ffprobe_ok=None):
    """Der zweite Kandidat: webcast/room/info. Der Bot fragt ihn schon (einmal
    je Raum, nc.raumsperre), liest aber nur die Sperre, nicht die Adresse."""
    if not ohne:
        return ""
    if zahl[NUR_WEBCAST]:
        return (" webcast/room/info lieferte in %d von %d Fällen ohne Adresse eine%s "
                "— das ist der Kandidat für den Einbau." % (
                    zahl[NUR_WEBCAST], ohne,
                    "" if ffprobe_ok is None else
                    " (%d davon antworten ffprobe)" % ffprobe_ok))
    return " webcast/room/info half in keinem der %d Fälle." % ohne


def einordnen(befund):
    """Ein Nutzer -> eine der sechs Lagen. Fehler schlagen nur durch, wo sie
    die Antwort verhindern — ein 403 auf dem Nachschlag ist keine Aussage
    ueber den Nachschlag, sondern eine ueber den Abruf."""
    h = befund.get("haupt") or {}
    if befund.get("haupt_fehler"):
        return FEHLER
    if h.get("status") == 4 or (h.get("status") is None and not h.get("raum")):
        return OFFLINE
    if h.get("url"):
        return HAUPT
    d = befund.get("detail") or {}
    w = befund.get("webcast") or {}
    if d.get("url"):
        return NUR_DETAIL
    if w.get("url"):
        return NUR_WEBCAST
    if befund.get("detail_fehler") and befund.get("webcast_fehler"):
        return FEHLER
    return KEINE


def zusammenfassen(befunde):
    """Zaehlung und Empfehlung — aus den Ergebnissen, nicht geraten."""
    lagen = [einordnen(b) for b in befunde]
    zahl = {k: lagen.count(k) for k in (OFFLINE, HAUPT, NUR_WEBCAST, NUR_DETAIL,
                                        KEINE, FEHLER)}
    ohne = zahl[NUR_WEBCAST] + zahl[NUR_DETAIL] + zahl[KEINE]
    detail_ok = sum(1 for b, lage in zip(befunde, lagen)
                    if lage == NUR_DETAIL and b.get("ffprobe_ok"))
    detail_geprueft = sum(1 for b, lage in zip(befunde, lagen)
                          if lage == NUR_DETAIL and b.get("ffprobe_ok") is not None)
    web_ok = [b.get("webcast_ffprobe_ok") for b, lage in zip(befunde, lagen)
              if lage == NUR_WEBCAST and b.get("webcast_ffprobe_ok") is not None]
    web_ok = sum(1 for x in web_ok if x) if web_ok else None
    gefragt = [b for b in befunde if "detail" in b]
    abgeschaltet = [b for b in gefragt
                    if (b.get("detail") or {}).get("code") == ABGESCHALTET]
    if not befunde:
        satz = "Keine Nutzer gemessen."
    elif gefragt and len(abgeschaltet) == len(gefragt):
        satz = ("/api/live/detail/ ist abgeschaltet: TikTok antwortet %s mit %d „live "
                "detail API is deprecated“. Der Einbau entfällt — auch yt-dlps "
                "Nachschlag läuft dort ins Leere.%s"
                % ("auf die eine Abfrage" if len(gefragt) == 1 else
                   "auf alle %d Abfragen" % len(gefragt), ABGESCHALTET,
                   _webcast_satz(zahl, ohne, web_ok)))
    elif ohne == 0:
        satz = ("Kein Nutzer war im Fall „live, aber keine Adresse“ — die Messung "
                "sagt nichts über /api/live/detail/. Erneut laufen lassen, wenn im "
                "Log 'live-ohne-URL' steht.")
    elif zahl[NUR_DETAIL] == 0:
        satz = ("/api/live/detail/ lieferte in keinem der %d Fälle eine Adresse. "
                "Der Satz in bot.py stimmt für diese IP; der Einbau lohnt nicht.%s"
                % (ohne, _webcast_satz(zahl, ohne, web_ok)))
    elif detail_geprueft and detail_ok == 0:
        satz = ("/api/live/detail/ lieferte %d von %d Adressen, aber keine antwortet "
                "ffprobe (meist 403 für die Server-IP) — ohne Proxy/Tunnel nutzt "
                "der Einbau nichts." % (zahl[NUR_DETAIL], ohne))
    else:
        satz = ("/api/live/detail/ lieferte %d von %d fehlenden Adressen%s. Der "
                "Einbau als Nachschlag vor yt-dlp lohnt — Ergebnis bitte mitschicken."
                % (zahl[NUR_DETAIL], ohne,
                   "" if not detail_geprueft else
                   ", %d davon antworten ffprobe" % detail_ok))
    return {"zahl": zahl, "ohne_adresse": ohne, "detail_ffprobe_ok": detail_ok,
            "detail_gefragt": len(gefragt), "detail_abgeschaltet": len(abgeschaltet),
            "empfehlung": satz}


# ── Abruf ───────────────────────────────────────────────────────────────────
def _kopfzeilen(nutzer, cookies):
    """Die Kopfzeilen des Bots (nc.tiktokheaders) mit den XHR-Zusaetzen aus
    `_fetch_tiktok_room_id`. Accept-Encoding fest auf gzip: urllib packt
    nichts selbst aus, und ein 'br' ohne Brotli waere unlesbar."""
    k = dict(tiktokheaders.HEADERS)
    k.update({"Referer": "https://www.tiktok.com/@%s/live" % nutzer,
              "sec-fetch-dest": "empty", "sec-fetch-mode": "cors",
              "sec-fetch-site": "same-origin",
              "Accept": "application/json, text/plain, */*",
              "Accept-Encoding": "gzip"})
    for weg in ("sec-fetch-user", "upgrade-insecure-requests", "Connection"):
        k.pop(weg, None)
    if cookies:
        k["Cookie"] = "; ".join("%s=%s" % (n, v) for n, v in cookies.items())
    return k


def _lesen(r):
    roh = r.read()
    if (r.headers.get("Content-Encoding") or "").lower() == "gzip":
        roh = gzip.decompress(roh)
    return roh


def abruf(url, params, nutzer, proxy, cookies):
    """GET -> (json, None), (json, Grund) oder (None, Grund).

    Bei einem HTTP-Fehler wird der KOERPER gelesen: dort steht, was TikTok
    meint. Gemessen beim Bau dieses Werkzeugs — /api/live/detail/ antwortet
    mit HTTP 400 und `{"statusCode":10201,"statusMsg":"live detail API is
    deprecated"}`. Die erste Fassung meldete nur „HTTP 400“ und warf genau
    diesen Satz weg; ein blankes „HTTP 403“ hat in diesem Bestand schon
    einmal wochenlang niemandem geholfen (W81). Der Grund nennt nie Cookies
    oder Proxy-Zugang (quellprobe.maske)."""
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params),
                                 headers=_kopfzeilen(nutzer, cookies))
    # Ohne Proxy wirklich direkt: urllib nimmt sonst HTTPS_PROXY aus der
    # Umgebung, der Bot (aiohttp, trust_env aus) nicht — und dann maesse das
    # Werkzeug einen anderen Weg als der, den es beurteilen soll.
    handler = urllib.request.ProxyHandler(
        {"http": proxy, "https": proxy} if proxy else {})
    try:
        with urllib.request.build_opener(handler).open(req, timeout=FRIST_S) as r:
            roh = _lesen(r)
    except urllib.error.HTTPError as e:
        try:
            koerper = json.loads(_lesen(e).decode("utf-8", "replace"))
        except (OSError, ValueError, EOFError):
            koerper = None
        code, text = meldung(koerper)
        grund = "HTTP %s" % e.code + ("" if code is None else " · %s %s" % (code, text))
        return (koerper if isinstance(koerper, dict) else None), grund.strip()
    except Exception as e:
        return None, "%s: %s" % (type(e).__name__, quellprobe.maske(str(e))[:120])
    try:
        return json.loads(roh.decode("utf-8", "replace")), None
    except ValueError:
        return None, "keine JSON-Antwort (%d Bytes, Anfang %r)" % (
            len(roh), roh[:40].decode("utf-8", "replace"))


def messen(nutzer, proxy, cookies, prefer_h264=True, ffprobe=True, immer=False):
    """Ein Nutzer, bis zu drei Abrufe und ein ffprobe. Nichts Signiertes im
    Ergebnis: Adressen werden vor der Rueckgabe gekuerzt.

    `immer`: den Nachschlag auch fragen, wenn der Hauptweg eine Adresse hat —
    dann zeigt die Messung, ob /api/live/detail/ dieser IP UEBERHAUPT etwas
    gibt, auch wenn gerade niemand im Fall „live ohne Adresse" ist."""
    b = {"nutzer": nutzer}
    antwort, b["haupt_fehler"] = abruf(
        HAUPT_URL, {"aid": "1988", "sourceType": "54", "uniqueId": nutzer},
        nutzer, proxy, cookies)
    b["haupt"] = haupt_auswerten(antwort, prefer_h264) if antwort is not None else {}
    raum = b["haupt"].get("raum")
    if (not b["haupt_fehler"] and raum and b["haupt"].get("status") != 4
            and (immer or not b["haupt"].get("url"))):
        antwort, b["webcast_fehler"] = abruf(
            WEBCAST_URL, {"aid": "1988", "room_id": raum}, nutzer, proxy, cookies)
        b["webcast"] = webcast_auswerten(antwort, prefer_h264) if antwort is not None else {}
        antwort, b["detail_fehler"] = abruf(
            DETAIL_URL, {"aid": "1988", "roomID": raum}, nutzer, proxy, cookies)
        b["detail"] = detail_auswerten(antwort) if antwort is not None else {}
        if ffprobe and b["detail"].get("url"):
            b["ffprobe_ok"], b["ffprobe"] = quellprobe.probe_ffprobe(
                b["detail"]["url"], proxy)
        if ffprobe and b["webcast"].get("url") and not b["haupt"].get("url"):
            b["webcast_ffprobe_ok"], b["webcast_ffprobe"] = quellprobe.probe_ffprobe(
                b["webcast"]["url"], proxy)
    for teil in ("haupt", "webcast", "detail"):
        if (b.get(teil) or {}).get("url"):
            b[teil]["url"] = quellprobe.kurz(b[teil]["url"])
    b["lage"] = einordnen(b)
    return b


def zeile(b):
    """Eine Ausgabezeile je Nutzer."""
    h, w, d = b.get("haupt") or {}, b.get("webcast") or {}, b.get("detail") or {}
    teile = ["@%-24s %-11s" % (b["nutzer"], b["lage"])]
    if b.get("haupt_fehler"):
        teile.append("Hauptweg: " + b["haupt_fehler"])
    else:
        # Den Status immer zeigen: ein offline gemeldeter Raum kann noch eine
        # (alte) Adresse tragen — gemessen an @tiktok, status=4 mit HLS. Der Bot
        # wertet ihn als offline, also muss die Zeile das auch sagen.
        teile.append("Hauptweg: status=%s raum=%s%s" % (
            h.get("status"), h.get("raum") or "—",
            " %s %s" % (h["form"], h["url"]) if h.get("url") else ""))
    if "webcast" in b:
        teile.append("webcast: %s" % (b.get("webcast_fehler") or
                                      ("%s %s" % (w["form"], w["url"]) if w.get("url")
                                       else "status=%s code=%s" % (w.get("status"),
                                                                    w.get("code")))))
    if "detail" in b:
        teile.append("detail: %s" % (b.get("detail_fehler") or
                                     (d["url"] if d.get("url")
                                      else "status=%s code=%s" % (d.get("status"),
                                                                   d.get("code")))))
    for feld, name in (("webcast_ffprobe", "ffprobe webcast"), ("ffprobe", "ffprobe detail")):
        if feld in b:
            teile.append("%s: %s %s" % (name, "OK" if b[feld + "_ok"] else "FEHLER",
                                        b[feld]))
    return " · ".join(teile)


# ── Eingaben ────────────────────────────────────────────────────────────────
def nutzer_aus_db():
    """Die verfolgten Nutzer — gelesen, nie geschrieben.

    `mode=ro` allein genuegt dafuer NICHT, gemessen beim Bau: auf einer
    Datenbank im WAL-Modus legt auch ein schreibgeschuetzter Leser `-wal` und
    `-shm` an, wenn sie fehlen, und laesst sie liegen. Fehlt das `-wal`, laeuft
    kein Bot, und es gibt kein Journal, das gelesen werden muesste — dann
    `immutable=1`, das gar keine Nebendatei anlegt. Steht es da, laeuft der
    Bot, die Dateien gehoeren ihm, und `mode=ro` liest sie mit."""
    backend = (os.getenv("DB_BACKEND") or "sqlite").strip().lower()
    sql = "SELECT DISTINCT username FROM trackings ORDER BY username"
    if backend == "mariadb":
        from nc import dbwrap
        port = (os.getenv("MARIADB_PORT") or "3306").strip()
        dbwrap.configure_db(backend="mariadb", mariadb={
            "host": os.getenv("MARIADB_HOST", "localhost"),
            "port": int(port) if quellprobe._ziffern(port) else 3306,
            "user": os.getenv("MARIADB_USER", "tiktok_bot"),
            "password": os.getenv("MARIADB_PASSWORD", ""),
            "db": os.getenv("MARIADB_DB", "tiktok_bot"), "pool_size": 1})
        with dbwrap.db_conn() as conn:
            zeilen = conn.execute(sql).fetchall()
    else:
        pfad = os.path.join(WURZEL, "tiktok_bot.db")
        if not os.path.isfile(pfad):
            raise FileNotFoundError("keine Datenbank unter %s" % pfad)
        art = "mode=ro" if os.path.exists(pfad + "-wal") else "mode=ro&immutable=1"
        conn = sqlite3.connect("file:%s?%s" % (urllib.parse.quote(pfad), art), uri=True)
        try:
            zeilen = conn.execute(sql).fetchall()
        finally:
            conn.close()
    return [str(z[0]) for z in zeilen if z and z[0]]


def _env():
    """.env laden wie die Quellprobe; Cookies ueber nc.cookies (derselbe Leser
    wie im Bot, normalisiert auch krumme Exporte)."""
    proxy, datei = quellprobe._env()
    cookies = {}
    if datei:
        from nc import cookies as nc_cookies
        nc_cookies.configure(datei=datei)
        cookies = nc_cookies.load_dict()
    return proxy, cookies


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("nutzer", nargs="*", help="TikTok-Namen (ohne @)")
    ap.add_argument("--trackings", action="store_true",
                    help="alle verfolgten Nutzer aus der Datenbank")
    ap.add_argument("--ohne-proxy", action="store_true", help="RECORD_PROXY ignorieren")
    ap.add_argument("--proxy", help="anderer Proxy (z. B. der Tunnel), nur HTTP")
    ap.add_argument("--ohne-ffprobe", action="store_true",
                    help="die gefundene liveUrl nicht mit ffprobe pruefen")
    ap.add_argument("--immer", action="store_true",
                    help="webcast/detail auch fragen, wenn der Hauptweg eine Adresse hat")
    ap.add_argument("--json", action="store_true", help="maschinenlesbar")
    a = ap.parse_args(argv)
    proxy, cookies = _env()
    if a.proxy:
        proxy = a.proxy.strip()
    if a.ohne_proxy:
        proxy = ""
    if proxy and not proxy.startswith("http"):
        print("Proxy %s ist kein HTTP-Proxy — dieses Werkzeug kann nur HTTP, wie der "
              "Resolver des Bots. Mit --proxy http://… oder --ohne-proxy erneut starten."
              % quellprobe.maske(proxy), file=sys.stderr)
        return 2
    namen = [n.lstrip("@").strip() for n in a.nutzer if n.strip()]
    if a.trackings:
        try:
            namen += nutzer_aus_db()
        except Exception as e:
            print("Datenbank nicht lesbar (%s: %s) — Namen als Argumente angeben."
                  % (type(e).__name__, quellprobe.maske(str(e))[:160]), file=sys.stderr)
            return 2
    namen = list(dict.fromkeys(namen))
    if not namen:
        print("Keine Nutzer — Namen angeben oder --trackings.", file=sys.stderr)
        return 2
    prefer = (os.getenv("PREFER_H264", "1").lower() in ("1", "true", "yes", "y"))
    if not a.json:
        print("live/detail-Messung · %d Nutzer · Proxy: %s · Cookies: %d"
              % (len(namen), quellprobe.maske(proxy) or "keiner", len(cookies)))
    start = time.time()
    # Drei gleichzeitig: genug, dass 40 Trackings nicht Minuten brauchen, und
    # wenig genug, dass die Messung selbst kein 429 ausloest.
    with ThreadPoolExecutor(max_workers=3) as pool:
        befunde = list(pool.map(lambda n: messen(n, proxy, cookies, prefer,
                                                 not a.ohne_ffprobe, a.immer), namen))
    summe = zusammenfassen(befunde)
    if a.json:
        print(json.dumps({"befunde": befunde, **summe}, ensure_ascii=False, indent=2))
        return 0
    for b in befunde:
        print(zeile(b))
    z = summe["zahl"]
    print()
    print("Gemessen in %.0f s: %d Nutzer · live mit Adresse: %d · live ohne Adresse: %d "
          "· offline: %d · Fehler: %d" % (time.time() - start, len(befunde), z[HAUPT],
                                          summe["ohne_adresse"], z[OFFLINE], z[FEHLER]))
    print("Von den %d ohne Adresse: /api/live/detail/ liefert eine: %d · nur "
          "webcast/room/info: %d · keiner: %d" % (summe["ohne_adresse"], z[NUR_DETAIL],
                                                   z[NUR_WEBCAST], z[KEINE]))
    print("EMPFEHLUNG: " + summe["empfehlung"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
