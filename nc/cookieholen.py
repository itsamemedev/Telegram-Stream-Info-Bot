"""nc.cookieholen — v4.2-W10: Cookies selbst beschaffen statt von Hand einfügen.

Zwei Wege, beide bot-frei und ohne Fremdpaket auf der Modul-Ebene:

  1. **Gast-Abruf** (`hole_gastcookies`). Ein normaler HTTPS-Aufruf auf
     tiktok.com mit dem Browser-Fingerabdruck aus `nc/tiktokheaders.py`.
     TikTok setzt dabei die Anti-Bot-Tokens per Set-Cookie: `ttwid`,
     `tt_chain_token`, `tt_csrf_token`, `msToken`, `store-idc`, …
     Das ist genau der Teil, der still rotiert und den Recorder nach ein
     paar Tagen in ein 403 laufen lässt — er lässt sich ohne Login holen
     und braucht keinen Menschen.

  2. **Browser-Import** (`aus_browser`). Liest das Cookie-Profil eines lokal
     installierten Browsers — über `browser_cookie3`, falls vorhanden, sonst
     über `yt-dlp --cookies-from-browser`. Nur so kommt ein echter
     `sessionid_ss` in die Datei, ohne dass jemand eine Extension bedient.
     Auf dem Server (kein Browser, kein Profil) scheitert das absichtlich
     mit einer klaren Meldung statt still.

**Was der Gast-Abruf NICHT kann:** einen Login ersetzen. `sessionid_ss`
entsteht nur beim Anmelden im Browser. Deshalb fasst der Gast-Weg
Auth-Cookies grundsätzlich nicht an — er ergänzt und erneuert ausschließlich
die rotierenden Anti-Bot-Tokens. Ein Gast-`odin_tt` über einen
eingeloggten zu schreiben wäre ein stiller Logout, und der Fehlerbild wäre
wieder „403, aber die Cookies sind doch frisch".

**Warum nach Domain gefiltert wird:** ein Browser-Profil enthält die Cookies
*aller* Seiten — Bank, Mail, alles. Was hier nicht nach TikTok gehört, wird
verworfen, bevor es in die Datei kommt. `tiktok_cookies.txt` liegt im Bestand
und in jedem Backup; sie ist kein Abladeplatz für fremde Sitzungen.
"""

import hashlib
import os
import shutil
import subprocess
import json
import time as _time
import urllib.request
from http.cookiejar import CookieJar, MozillaCookieJar

from nc import cookies as _nc_cookies
from nc import fehlertext as _nc_fehlertext
from nc.cookies import (DATEI_SPERRE, LOGIN_NAMEN, _KOPF, _cookies_input_to_netscape,
                        _dedupe_cookie_text, _feld_zeile, abgelaufen, auswahl,
                        hat_login)
from nc.tiktokheaders import HEADERS as _TT_HEADERS


def _t(text):
    """Nur Markierung fuer i18n_extract: uebersetzt wird bei der Anzeige."""
    return text

# Die Seiten, die beim ersten Aufruf die Anti-Bot-Tokens setzen. Zwei, weil
# msToken oft erst beim zweiten Aufruf (mit ttwid im Gepäck) mitkommt.
GAST_URLS = ("https://www.tiktok.com/", "https://www.tiktok.com/explore")

# Was ein Gast-Abruf überschreiben darf: rotierende Anti-Bot-Tokens.
# Alles andere wird nur ERGÄNZT, wenn es fehlt.
ANTIBOT = {
    "ttwid", "tt_csrf_token", "tt_chain_token", "msToken", "msToken_KR",
    "s_v_web_id", "store-idc", "store-country-code", "store-country-sign",
    "tt-target-idc", "tt-target-idc-sign", "delay_guest_mode_vid",
    "tiktok_webapp_theme", "tt_ticket_guard_client_web_domain",
}

# Was einen eingeloggten Zustand ausmacht. Ein Gast-Abruf fasst davon nichts
# an — auch nicht ergänzend: ein Gast-odin_tt neben einem echten sessionid
# ist genau die Mischung, die TikTok mit 403 quittiert.
AUTH = {
    "sessionid", "sessionid_ss", "sid_tt", "sid_guard", "sid_ucp_v1",
    "ssid_ucp_v1", "uid_tt", "uid_tt_ss", "odin_tt", "cmpl_token",
    "passport_csrf_token", "passport_csrf_token_default", "multi_sids",
    "passport_auth_status", "passport_auth_status_ss",
}

# Nur diese Domains dürfen aus einem Browser-Profil in die Datei. Siehe
# Modul-Kopf: ein Profil enthält alles, was der Mensch je besucht hat.
TIKTOK_DOMAINS = ("tiktok.com", "tiktokv.com", "byteoversea.com",
                  "ttwstatic.com", "musical.ly")


# configure()-Injection statt Modul-Konstanten: der Weg nach draussen (Proxy)
# wird pro Aufruf gewaehlt — ueber die Server-IP antwortet TikTok gern mit 403,
# und ein beim Import eingefrorener Wert waere entweder leer oder veraltet.
# CLAUDE.md, "Modul-Konstanten frieren .env ein".
_KONF = {"proxy_waehler": None, "log": None}


def configure(proxy_waehler=None, log=None):
    """Vom Bot einmal beim Start gerufen. proxy_waehler ist ein Callable ohne
       Argumente, das denselben Proxy liefert wie Resolve und Pull."""
    if proxy_waehler is not None:
        _KONF["proxy_waehler"] = proxy_waehler
    if log is not None:
        _KONF["log"] = log


def _proxy(vorgabe=None):
    if vorgabe:
        return vorgabe
    waehler = _KONF["proxy_waehler"]
    if not callable(waehler):
        return None
    try:
        return waehler()
    except Exception:
        return None


def _gehoert_zu_tiktok(domain: str, domains=None) -> bool:
    d = (domain or "").lstrip(".").lower()
    return any(d == t or d.endswith("." + t) for t in (domains or TIKTOK_DOMAINS))


def hole_gastcookies(urls=None, timeout=15, proxy=None, domains=None) -> dict:
    """Holt die Anti-Bot-Cookies per HTTPS-Aufruf. Returns
       {name: (wert, domain, ablauf_unix)}. Wirft nur bei totalem Fehlschlag —
       ein einzelner nicht erreichbarer Aufruf wird geschluckt, solange der
       andere etwas liefert.

       `urls` und `domains` sind Parameter und keine Konstanten, damit der
       Vertrag den Weg gegen einen lokalen Stub fahren kann, ohne TikTok zu
       brauchen — und damit ein Spiegel-Endpunkt nachrüstbar bleibt.

       Kein aiohttp, keine Session: das hier läuft einmal alle paar Stunden
       aus einem Thread, urllib reicht und hält das Modul stdlib-only."""
    jar = CookieJar()
    handler = [urllib.request.HTTPCookieProcessor(jar)]
    if proxy:
        handler.append(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    opener = urllib.request.build_opener(*handler)

    kopf = dict(_TT_HEADERS)
    # Kein gzip/br: wir wollen nur die Kopfzeilen. Eine Antwort, die niemand
    # auspackt, ist der schnellste Weg zu einem Fehler ohne Erkenntnis.
    kopf["Accept-Encoding"] = "identity"
    kopf["sec-fetch-site"] = "none"

    letzter_fehler = None
    for url in (urls or GAST_URLS):
        req = urllib.request.Request(url, headers=kopf)
        try:
            with opener.open(req, timeout=timeout) as r:
                r.read(2048)          # Verbindung sauber zu Ende, Rest egal
        except Exception as e:
            letzter_fehler = e
            continue
        kopf["sec-fetch-site"] = "same-origin"

    gefunden = {}
    for c in jar:
        if not _gehoert_zu_tiktok(c.domain, domains):
            continue
        if not c.value:
            continue
        gefunden[c.name] = (c.value, c.domain or ".tiktok.com",
                            int(c.expires or 0))
    if not gefunden and letzter_fehler is not None:
        raise letzter_fehler
    return gefunden


class KeinDesktop(RuntimeError):
    """v5.1-W187: der Browser-Weg ist auf dieser Maschine nicht gangbar.

    Kein Fehler im Bezug, sondern eine Lage: es gibt keine Desktop-Sitzung,
    also auch keinen Schluesselbund, mit dem Chromium seine Cookies
    verschluesselt. Die Route antwortet darauf 409 statt 502 — ein 502 sagt
    „TikTok antwortet nicht", und genau das war es nicht."""


# Chromium-Familie: Cookies liegen verschluesselt, der Schluessel im
# Schluesselbund der Desktop-Sitzung (Secret Service ueber D-Bus). Firefox
# braucht das nicht und bleibt deshalb erlaubt.
_SCHLUESSELBUND = ("chrome", "chromium", "edge", "brave", "opera", "vivaldi")


def desktop_pruefen(browser, env=None, plattform=None):
    """Wirft KeinDesktop, wenn der Browser-Weg hier nicht gehen KANN.

    Gemessen am 11.11.: POST /api/cookies/fetch mit Quelle „browser" endete
    auf dem Server mit HTTP 502 und `KeyError: 'DBUS_SESSION_BUS_ADDRESS'`
    — browser_cookie3 greift ueber jeepney direkt in os.environ, und ohne
    Desktop-Sitzung gibt es diese Variable nicht. Die Abhilfe stand zwar
    daneben, aber als Folge eines Tracebacks im Fehlerlog. Gefragt wird
    jetzt VORHER, ohne den Versuch: ohne D-Bus-Sitzung kein Schluesselbund,
    ohne Schluesselbund keine lesbaren Chromium-Cookies."""
    import sys as _sys
    env = os.environ if env is None else env
    plattform = _sys.platform if plattform is None else plattform
    name = (browser or "").strip().lower()
    if plattform.startswith("linux") and name in _SCHLUESSELBUND \
            and not env.get("DBUS_SESSION_BUS_ADDRESS"):
        raise KeinDesktop(
            "Browser-Import aus '%s' ist auf dieser Maschine nicht moeglich: "
            "keine Desktop-Sitzung (DBUS_SESSION_BUS_ADDRESS fehlt), also kein "
            "Schluesselbund, mit dem %s seine Cookies entschluesselt — auf einem "
            "Server der Normalfall." % (name, name))


def aus_browser(browser: str, timeout=120) -> dict:
    """Liest die TikTok-Cookies aus einem lokal installierten Browser.
       Returns dasselbe Format wie hole_gastcookies(). Wirft mit klarem Text,
       wenn weder browser_cookie3 noch yt-dlp den Weg gehen können.

       browser: chrome | chromium | firefox | edge | brave | opera | vivaldi | safari

       Der Import wird bewusst NICHT auf dem Server erwartet — dort gibt es
       kein Profil. Er ist für den Rechner gedacht, an dem der Mensch sitzt."""
    name = (browser or "").strip().lower()
    if not name:
        raise ValueError("Kein Browser angegeben")
    desktop_pruefen(name)

    # Weg A: browser_cookie3, falls installiert. Kein Unterprozess, filtert
    # selbst nach Domain. Bewusst ein Import IN der Funktion — auf dem Server
    # ist das Paket nicht da, und die Modul-Ebene soll darüber nicht stolpern.
    try:
        import browser_cookie3          # noqa: PLC0415
    except ImportError:
        browser_cookie3 = None
    if browser_cookie3 is not None:
        holen = getattr(browser_cookie3, name, None)
        if holen is None:
            raise ValueError(f"browser_cookie3 kennt '{name}' nicht")
        try:
            jar = holen(domain_name="tiktok.com")
        except KeyError as e:
            # Eine fehlende Umgebungsvariable (D-Bus, XDG_RUNTIME_DIR, …) ist
            # die Lage „kein Desktop", kein Programmfehler — auch dann, wenn
            # die Vorabpruefung sie nicht kannte (anderer Browser, andere
            # Fassung von browser_cookie3).
            raise KeinDesktop("Browser-Import aus '%s' braucht die Umgebungsvariable %s "
                              "einer Desktop-Sitzung — hier nicht gesetzt." % (name, e)) from e
        gefunden = {c.name: (c.value, c.domain or ".tiktok.com", int(c.expires or 0))
                    for c in jar if c.value and _gehoert_zu_tiktok(c.domain)}
        if gefunden:
            return gefunden
        raise RuntimeError(f"{name}: keine TikTok-Cookies im Profil "
                           "(im Browser eingeloggt?)")

    # Weg B: yt-dlp. Liegt auf dem Bestand ohnehin oft als Recorder-Alternative.
    ytdlp = shutil.which("yt-dlp")
    if not ytdlp:
        raise RuntimeError(
            "Browser-Import nicht möglich: weder das Python-Paket "
            "'browser_cookie3' noch 'yt-dlp' ist installiert. "
            "pip install browser_cookie3 — oder Cookies über das Deck einfügen.")

    ziel = None
    try:
        import tempfile
        fd, ziel = tempfile.mkstemp(prefix="ncck", suffix=".txt")
        os.close(fd)
        os.chmod(ziel, 0o600)          # Zugangsdaten, auch für zwei Sekunden
        # --simulate: yt-dlp lädt nichts, schreibt den Cookie-Jar aber beim
        # Beenden trotzdem. Der Rückgabewert ist deshalb NICHT das Kriterium —
        # die Extraktion darf scheitern, die Cookies stehen dann trotzdem da.
        subprocess.run(
            [ytdlp, "--cookies-from-browser", name, "--cookies", ziel,
             "--simulate", "--skip-download", "--ignore-errors",
             "--no-warnings", "--ignore-config", "https://www.tiktok.com/"],
            capture_output=True, timeout=timeout, check=False)
        with open(ziel, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except subprocess.TimeoutExpired as e:
        raise RuntimeError(f"yt-dlp hat nach {timeout}s nicht geantwortet "
                           "(Browser offen? Profil gesperrt?)") from e
    finally:
        if ziel:
            try:
                os.remove(ziel)
            except OSError:
                pass

    netscape, anzahl = _cookies_input_to_netscape(text)
    if anzahl <= 0:
        raise RuntimeError(f"yt-dlp lieferte keine Cookies aus '{name}' "
                           "(falsches Profil, oder der Browser läuft noch)")
    gefunden = {}
    for zeile in netscape.splitlines():
        if not zeile or zeile.startswith("#"):
            continue
        f = zeile.split("\t")
        if len(f) < 7 or not _gehoert_zu_tiktok(f[0]):
            continue
        gefunden[f[5]] = (f[6], f[0], int(f[4] or 0))
    if not gefunden:
        raise RuntimeError(f"{name}: Cookies gelesen, aber keine für TikTok")
    return gefunden


def zusammenfuehren(alt_text: str, neue: dict, gast=True):
    """Mischt frisch geholte Cookies in den vorhandenen Bestand.
       Returns (netscape_text, ergaenzt: list, ersetzt: list).

       Regel — und die ist der ganze Punkt der Funktion:
         * Gast-Abruf fasst nichts aus AUTH an, weder ersetzend noch ergänzend.
         * Ein Wert wird nur ersetzt, wenn er sich wirklich unterscheidet.
         * Alles, was schon da ist und nicht neu kommt, bleibt unverändert —
           auch Cookies, die wir nicht kennen."""
    text, _ = _cookies_input_to_netscape(alt_text or "")
    zeilen = text.splitlines()

    ergaenzt, ersetzt = [], []
    vorhanden = {}                     # name -> index in zeilen
    for i, z in enumerate(zeilen):
        if not z or z.startswith("#"):
            continue
        f = z.split("\t")
        if len(f) >= 7:
            vorhanden.setdefault(f[5], i)

    for name, (wert, domain, ablauf) in sorted(neue.items()):
        if gast and name in AUTH:
            continue
        i = vorhanden.get(name)
        if i is None:
            zeile = "\t".join([domain, "TRUE" if domain.startswith(".") else "FALSE",
                               "/", "TRUE", str(int(ablauf or 0)), name, wert])
            zeilen.append(zeile)
            ergaenzt.append(name)
            continue
        f = zeilen[i].split("\t")
        if f[6] == wert:
            continue
        f[6] = wert
        if ablauf and int(ablauf) > int(f[4] or 0):
            f[4] = str(int(ablauf))    # Ablauf mitziehen, sonst altert der Wert
        zeilen[i] = "\t".join(f)
        ersetzt.append(name)

    fertig, _ = _dedupe_cookie_text("\n".join(zeilen) + "\n")
    return fertig, ergaenzt, ersetzt


class DateiGeaendert(RuntimeError):
    """Die Datei ist nicht mehr die, auf der der Aufrufer seine Aenderung
    berechnet hat — ein anderer Schreiber war dazwischen."""


def _unveraendert(datei: str, erwartet: bytes) -> bool:
    """Steht in der Datei noch genau `erwartet`? Fehlt sie, nein."""
    if os.path.exists(datei):
        with open(datei, "rb") as f:
            return f.read() == erwartet
    return False


def schreibe(datei: str, netscape_text: str, auth_pflicht=False, nur_wenn=None):
    """Schreibt die cookies.txt — validiert, mit Backup, atomar.
       Returns (anzahl, backup_angelegt). Wirft, wenn das Ergebnis nicht
       ladbar wäre oder ein verlangtes Auth-Cookie fehlt.

       Reihenfolge ist Absicht: erst .tmp schreiben und LADEN, dann sichern,
       dann tauschen. Wer zuerst tauscht und danach prüft, hat im Fehlerfall
       schon den funktionierenden Bestand überschrieben.

       nur_wenn (v5.6-W197): die Bytes, aus denen der Aufrufer seinen Text
       berechnet hat. Steht unter der Sperre etwas anderes in der Datei, wird
       NICHT getauscht (DateiGeaendert). Ohne das schreibt eine Bereinigung,
       die vor dem Auto-Bezug gelesen und nach ihm geschrieben hat, die frisch
       bezogenen Tokens wortlos wieder heraus — mit „ok" im Deck."""
    tmp = datei + ".neu.tmp"
    fd = os.open(tmp, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(netscape_text)
        cj = MozillaCookieJar(tmp)
        cj.load(ignore_discard=True, ignore_expires=True)
        namen = {c.name for c in cj}
        if auth_pflicht and not (namen & {"sessionid_ss", "sessionid"}):
            raise RuntimeError("kein Auth-Cookie (sessionid_ss/sessionid) dabei")
        with DATEI_SPERRE:
            # Die Pruefung steht UNTER der Sperre: davor waere zwischen
            # Vergleich und Tausch wieder ein Fenster fuer genau den Schreiber,
            # gegen den sie gebaut ist.
            if nur_wenn is not None and not _unveraendert(datei, nur_wenn):
                raise DateiGeaendert("die Cookie-Datei hat sich seit dem Lesen "
                                     "geaendert — nichts geschrieben")
            backup = False
            if os.path.exists(datei):
                try:
                    shutil.copy2(datei, datei + ".bak")
                    backup = True
                except OSError:
                    pass
            os.replace(tmp, datei)
            tmp = None
        return len(namen), backup
    finally:
        if tmp:
            try:
                os.remove(tmp)
            except OSError:
                pass


EINGABE_MAX = 2_000_000


def uebernehmen(roh: str, datei: str) -> dict:
    """v5.4-W195: EIN Weg fuer eingefuegte und hochgeladene Cookies — Deck,
    Telegram-Dokument, egal welches Format.

    Bis dahin hatte die Deck-Route eine eigene Fassung von schreibe(): ohne
    DATEI_SPERRE (die beiden anderen Schreiber halten sie) und mit einer
    .new-Datei in den Rechten der umask — Login-Cookies fuer einen Moment
    fuer alle lesbar. Zwei Wege fuer dieselbe Datei sind einer zu viel.

    -> {"ok": True, "anzahl", "doppelt", "backup", "auth_cookie"}
     | {"ok": False, "art": leer|zu_gross|json|format|keine|kein_login|schreiben,
        "detail": str, "gefunden": [Namen]}
    Bei jedem Fehlschlag bleibt die alte Datei, wie sie war."""
    roh = (roh or "").strip()
    if not roh:
        return {"ok": False, "art": "leer", "detail": "", "gefunden": []}
    if len(roh) > EINGABE_MAX:
        return {"ok": False, "art": "zu_gross", "detail": str(len(roh)), "gefunden": []}
    try:
        text, anzahl = _cookies_input_to_netscape(roh)
    except json.JSONDecodeError as e:
        return {"ok": False, "art": "json", "detail": _nc_fehlertext.nach_aussen(e, "cookieholen.uebernehmen"), "gefunden": []}
    except (ValueError, TypeError, AttributeError) as e:
        return {"ok": False, "art": "format", "detail": _nc_fehlertext.nach_aussen(e, "cookieholen.uebernehmen"), "gefunden": []}
    if anzahl == 0:
        return {"ok": False, "art": "keine", "detail": "", "gefunden": []}
    text, doppelt = _dedupe_cookie_text(text)
    namen = sorted({z.split("\t")[5] for z in text.splitlines()
                    if z and not z.startswith("#") and z.count("\t") >= 6})
    if not hat_login(namen):
        # Vor dem Schreiben pruefen, nicht erst in schreibe(): sonst steht im
        # Fehler nur „kein Auth-Cookie", und der Betreiber sieht nicht, WAS er
        # da exportiert hat — meist die Gast-Tokens eines abgemeldeten Browsers.
        return {"ok": False, "art": "kein_login", "detail": "", "gefunden": namen[:20]}
    try:
        # Ohne auth_pflicht: die Pruefung steht oben, an denselben normierten
        # Zeilen, die MozillaCookieJar liest. Ein zweiter Riegel dahinter
        # koennte nie greifen — die Mutationsprobe hat ihn entwischen lassen,
        # und zwei Riegel, von denen einer wirkt, sind eine falsche Gewissheit.
        n, backup = schreibe(datei, text)
    except Exception as e:
        return {"ok": False, "art": "schreiben", "detail": _nc_fehlertext.nach_aussen(e, "cookieholen.uebernehmen"),
                "gefunden": namen[:20]}
    return {"ok": True, "anzahl": n, "doppelt": doppelt, "backup": backup,
            "auth_cookie": "sessionid_ss" if "sessionid_ss" in namen else "sessionid"}


# ══════════════════════════════════════════════════════════════════════════
# v5.6-W197: der Bereinigungs-Knopf im System-Tab.
#
# Das Deck schrieb seit dem Tiefenbughunt „mehrfach unter verschiedenen
# Domains — cookies.txt bereinigen" unter die Domain-Duplikate, und es gab
# keinen Knopf und keine Route dafuer (v4.5 bis v5.5 nachgesehen). Der
# Betreiber sollte eine Datei mit Zugangsdaten von Hand editieren — auf dem
# Server, ohne zu wissen, welche Zeile der Bot eigentlich sendet.
# ══════════════════════════════════════════════════════════════════════════

def _ort(c) -> str:
    """Wo eine Variante liegt: Domain, der Pfad nur, wenn er nicht '/' ist.
    Damit sieht der Betreiber, WELCHE bleibt — ohne je einen Wert zu sehen."""
    pfad = c.path or "/"
    return (c.domain or "?") + ("" if pfad == "/" else pfad)


def _zeile(c) -> str:
    """Ein Cookie aus dem Jar zurueck als Netscape-Zeile, ueber dieselbe
    _feld_zeile(), die jeder Import nimmt — also genau sieben Felder, Feld 2
    aus der Domain abgeleitet, Ablauf als Zahl.

    Geschrieben wird aus dem JAR, nicht aus den Textzeilen: das Jar ist, was
    load_dict() liest. Ein zweiter Zeilenparser, der „Zeile gehoert zu
    Cookie" selbst entscheidet, waere die zweite Wahrheit — er muesste
    nachbauen, dass bei gleicher (Domain, Pfad, Name) die LETZTE Zeile gilt,
    dass „0" Sitzung heisst und dass `#HttpOnly_` kein Kommentar ist."""
    if c.value is None:
        # cookiejar liest eine Zeile mit leerem Namen als Name=Wert, Wert=None
        # (so steht es in http.cookiejar). Zurueck also in dieselbe Form.
        name, wert = "", c.name
    else:
        name, wert = c.name, c.value
    return _feld_zeile([c.domain or "", "", c.path or "/",
                        "TRUE" if c.secure else "FALSE",
                        c.expires or 0, name, wert])


def _plan(alle, kritisch, jetzt):
    """Was die Bereinigung entfernt — rein rechnend, ohne Datei.

    Reihenfolge ist die Entscheidung:
      1. Abgelaufene raus (`abgelaufen()`: Ablauf 0 ist Sitzung, nicht alt).
      2. Unter den UEBRIGEN je kritischem Namen mit mehreren Varianten die
         behalten, die auswahl() waehlt — dieselbe Funktion, nach der
         load_dict() den gesendeten Wert bestimmt.

    Warum erst 1, dann 2: so bleibt der Wert, den auch ein Browser senden
    wuerde (der sendet abgelaufene nie). Bis BH-4 war das zugleich die
    einzige Stelle mit dieser Regel — auswahl() las abgelaufene mit, der
    Rang der Domain stand VOR der Expiry, und der Bot sendete eine
    abgelaufene `www.tiktok.com sessionid` statt der gueltigen `.tiktok.com`.
    Seither stellt auswahl() selbst jede gueltige Variante vor jede
    abgelaufene; `vorher` (was der Bot JETZT sendet) rechnet deshalb mit
    derselben Uhr.

    Fuer jeden Namen mit einer gueltigen Variante aendert die Bereinigung
    damit nichts am gesendeten Wert: der Sieger unter den gueltigen ist
    derselbe, vorher wie nachher. Wechselt der Wert doch (die gesendete
    Variante ist eine Zeile, die _feld_zeile() nicht schreiben kann), steht
    der Name in `wert_wechselt` — die Vorschau sagt es, bevor geschrieben
    wird."""
    weg = {}                                      # id(cookie) -> Grund
    for c in alle:
        if abgelaufen(c.expires, jetzt):
            weg[id(c)] = "abgelaufen"
        elif not _zeile(c):
            # Kein Name und kein Wert, oder keine Domain: das Jar nimmt so
            # eine Zeile an, _feld_zeile() nie. Sie fiele beim Neuschreiben
            # ohnehin heraus — dann soll sie in der Vorschau stehen, statt
            # still zu fehlen.
            weg[id(c)] = "unbrauchbar"
    lebend = [c for c in alle if id(c) not in weg]
    gewaehlt = auswahl(lebend, jetzt)
    je_name = {}
    for c in lebend:
        je_name.setdefault(c.name, []).append(c)
    for name in kritisch:
        varianten = je_name.get(name) or []
        if len(varianten) > 1:
            for c in varianten:
                if c is not gewaehlt[name]:
                    weg[id(c)] = "doppelt"
    behalten = [c for c in alle if id(c) not in weg]

    vorher = auswahl(alle, jetzt)
    nachher = auswahl(behalten, jetzt)
    doppelt = []
    for name in sorted({c.name for c in alle if weg.get(id(c)) == "doppelt"}):
        doppelt.append({"name": name, "behalten": _ort(nachher[name]),
                        "entfernt": [_ort(c) for c in alle
                                     if c.name == name and weg.get(id(c)) == "doppelt"]})
    return {
        "behalten": behalten,
        "weg": [c for c in alle if id(c) in weg],
        "abgelaufen": [{"name": c.name, "ort": _ort(c)} for c in alle
                       if weg.get(id(c)) == "abgelaufen"],
        "unbrauchbar": [{"name": c.name or "?", "ort": _ort(c)} for c in alle
                        if weg.get(id(c)) == "unbrauchbar"],
        "doppelt": doppelt,
        # Nur Namen, nie Werte — die Antwort geht ins Deck.
        "wert_wechselt": sorted(n for n in nachher
                                if n in vorher and vorher[n].value != nachher[n].value),
        "login_weg": sorted((set(LOGIN_NAMEN) & {c.name for c in alle})
                            - {c.name for c in behalten}),
    }


def _stand(roh: bytes, weg) -> str:
    """Fingerabdruck aus Dateiinhalt UND Entfernungsliste.

    Die Vorschau gibt ihn heraus, die Ausfuehrung muss ihn zuruecksenden.
    Das ist die Lehre aus W91 (/api/rec/orphans): der Betreiber bestaetigt,
    was er GESEHEN hat. Liegt zwischen Vorschau und Klick ein Auto-Bezug
    oder laeuft ein Cookie ab, ist der Plan ein anderer — und dann wird
    nicht ausgefuehrt, sondern neu gefragt. Gekuerzt und ohne Werte: ein
    Vergleichswert, kein Inhalt."""
    teile = sorted("%s\t%s\t%s" % (c.domain, c.path, c.name) for c in weg)
    h = hashlib.sha256(roh)
    h.update(b"\0" + "\n".join(teile).encode("utf-8", "replace"))
    return h.hexdigest()[:16]


def bereinigen(datei: str, vorschau=False, erwartet=None, kritisch=None,
               jetzt=None) -> dict:
    """Die Cookie-Datei bereinigen: abgelaufene Eintraege und Domain-Duplikate
    kritischer Cookies heraus — nie die Anmeldung.

    vorschau=True rechnet nur und schreibt nichts. erwartet ist der `stand`
    einer Vorschau; passt er nicht mehr, wird nicht geschrieben (siehe
    _stand). kritisch: die Namen, deren Duplikate aufgeloest werden —
    Vorgabe die Liste, die gesundheit() fuer die Duplikat-Warnung nimmt.

    -> {"ok": True, "vorschau", "noetig", "stand", "vorher", "nachher",
        "entfernt", "abgelaufen": [{name, ort}], "doppelt": [{name, behalten,
        entfernt}], "unbrauchbar": [{name, ort}], "wert_wechselt": [Namen],
        "backup": Dateiname|None}
     | {"ok": False, "art": fehlt|unlesbar|login_weg|veraltet|schreiben,
        "detail": str, "namen": [Namen]}

    Nach aussen gehen Namen, Domains und Zahlen — nie ein Wert, nie ein Pfad
    (der Backup-Name ohne Verzeichnis). Bei jedem Fehlschlag bleibt die Datei,
    wie sie war; geschrieben wird ausschliesslich ueber schreibe() (Sperre,
    .bak, 0600, erst laden, dann tauschen)."""
    kritisch = tuple(_nc_cookies.kritisch() if kritisch is None else kritisch)
    jetzt = _time.time() if jetzt is None else jetzt
    if not os.path.exists(datei):
        return {"ok": False, "art": "fehlt", "detail": "", "namen": []}
    try:
        # Einmal die Bytes fuer Stand und Sperren-Vergleich, einmal das Jar
        # ueber lade_jar() — denselben Leser wie load_dict(). Aendert sich
        # die Datei zwischen beiden, faellt das spaetestens unter der Sperre
        # in schreibe() auf: dort wird gegen DIESE Bytes verglichen.
        with open(datei, "rb") as f:
            roh = f.read()
        cj, normalisiert = _nc_cookies.lade_jar(datei)
    except Exception as e:
        return {"ok": False, "art": "unlesbar", "namen": [],
                "detail": _nc_fehlertext.nach_aussen(e, "cookieholen.bereinigen")}
    alle = list(cj)
    p = _plan(alle, kritisch, jetzt)
    stand = _stand(roh, p["weg"])
    if p["login_weg"]:
        # Abbruch statt „Anmeldung behalten und den Rest bereinigen": ein
        # abgelaufener sessionid ist eine tote Anmeldung, und die Abhilfe ist
        # ein neuer Export — nicht eine Datei, in der still ein Login fehlt.
        return {"ok": False, "art": "login_weg", "detail": "",
                "namen": p["login_weg"]}
    bericht = {
        "ok": True, "vorschau": bool(vorschau), "noetig": bool(p["weg"]),
        "stand": stand, "vorher": len(alle), "nachher": len(p["behalten"]),
        "entfernt": len(p["weg"]), "abgelaufen": p["abgelaufen"],
        "doppelt": p["doppelt"], "unbrauchbar": p["unbrauchbar"],
        "wert_wechselt": p["wert_wechselt"], "normalisiert": bool(normalisiert),
        "backup": None,
    }
    if vorschau or not p["weg"]:
        # Nichts zu tun heisst: NICHT schreiben. Ein Schreibvorgang ohne
        # Aenderung setzt die mtime, und das Deck meldet „frisch".
        return bericht
    if erwartet is not None and erwartet != stand:
        return {"ok": False, "art": "veraltet", "detail": "", "namen": []}
    text = "\n".join([_KOPF, "# Bereinigt ueber das Deck: abgelaufene und doppelte "
                      "Eintraege entfernt", ""] + [_zeile(c) for c in p["behalten"]]) + "\n"
    try:
        _anzahl, backup = schreibe(datei, text, nur_wenn=roh)
    except DateiGeaendert as e:
        # Ein anderer Schreiber war dazwischen (Auto-Bezug, Deck, yt-dlp).
        # Kein Fehler, aber eine Zeile wert: wer „bereinigt" geklickt hat und
        # nichts passiert, sucht genau diese.
        return {"ok": False, "art": "veraltet", "namen": [],
                "detail": _nc_fehlertext.nach_aussen(e, "cookieholen.bereinigen")}
    except Exception as e:
        return {"ok": False, "art": "schreiben", "namen": [],
                "detail": _nc_fehlertext.nach_aussen(e, "cookieholen.bereinigen")}
    bericht["backup"] = os.path.basename(datei) + ".bak" if backup else None
    return bericht


# Was zu tun ist, wenn der Bezug scheitert — je Weg. Ein Grund ohne Abhilfe
# ist in diesem Projekt kein Grund (W81, nc/resolvergrund.py). Diese Texte
# landen im Log UND im Bericht, den Deck und Telegram anzeigen.
ABHILFE = {
    "gast": ("Abhilfe: 1) kommt der Server ueberhaupt an tiktok.com? "
             "`curl -sS -o /dev/null -w '%{http_code}' https://www.tiktok.com/` "
             "— antwortet das nicht mit 200, blockt der Egress (Firewall, "
             "Proxy-Policy) und RECORD_PROXY ist der Weg. 2) Sonst die "
             "Cookies einmal von Hand aus dem Browser holen "
             "(Netscape-Format nach tiktok_cookies.txt)."),
    "browser": ("Abhilfe: auf einem Server gibt es kein Browser-Profil — "
                "dieser Weg ist dort der falsche. Cookies auf dem Arbeitsplatz "
                "exportieren und die Datei uebertragen, oder quelle='gast' "
                "nehmen (holt die rotierenden Anti-Bot-Tokens ohne Login)."),
}


def aktualisiere(datei: str, quelle="gast", browser=None, timeout=15,
                 proxy=None, log=None, urls=None, domains=None) -> dict:
    """Der eine Aufruf, den Bot, Deck und Telegram-Befehl teilen.

       quelle: 'gast'    — Anti-Bot-Tokens per HTTPS holen (kein Login nötig)
               'browser' — komplettes TikTok-Profil aus einem Browser lesen

       proxy=None heißt NICHT "direkt", sondern "nimm den konfigurierten
       Weg" (siehe configure). Direkt geht es nur, wenn auch kein Wähler
       hinterlegt ist.

       `urls` und `domains` reicht sie an hole_gastcookies durch — damit der
       Vertrag den ganzen Weg (holen → mischen → schreiben) gegen einen
       lokalen Stub fahren kann. Ein Test, der dafür das echte TikTok
       braucht, prüft in Wahrheit die Netzanbindung des Runners.

       Returns einen Bericht, der auch im Fehlerfall vollständig ist —
       ok=False plus 'error'. Wirft nicht: die Aufrufer sind eine Route, ein
       Telegram-Befehl und eine Dauerschleife; keiner davon soll an einem
       nicht erreichbaren TikTok sterben."""
    log = log or _KONF["log"]
    bericht = {"ok": False, "source": quelle, "browser": browser,
               "fetched": 0, "added": [], "replaced": [], "total": 0,
               "auth_cookie": False, "backed_up": False, "error": None,
               "ts": int(_time.time())}
    try:
        if quelle == "browser":
            neue = aus_browser(browser or "chrome", timeout=max(timeout, 60))
            gast = False
        else:
            neue = hole_gastcookies(urls=urls, timeout=timeout,
                                    proxy=_proxy(proxy), domains=domains)
            gast = True
        bericht["fetched"] = len(neue)
        if not neue:
            bericht["error"] = _t("TikTok hat keine Cookies gesetzt")
            return bericht

        alt = ""
        if os.path.exists(datei):
            with open(datei, "r", encoding="utf-8", errors="replace") as f:
                alt = f.read()
        text, ergaenzt, ersetzt = zusammenfuehren(alt, neue, gast=gast)
        bericht["added"], bericht["replaced"] = ergaenzt, ersetzt

        if not ergaenzt and not ersetzt:
            # Nichts geändert: NICHT schreiben. Ein Schreibvorgang ohne
            # Änderung setzt die mtime — und damit meldet das Deck
            # "Cookies frisch", während in Wahrheit alles beim Alten ist.
            bericht["ok"] = True
            bericht["total"] = sum(1 for z in text.splitlines()
                                   if z and not z.startswith("#"))
            bericht["auth_cookie"] = ("\tsessionid_ss\t" in text
                                      or "\tsessionid\t" in text)
            return bericht

        anzahl, backup = schreibe(datei, text, auth_pflicht=(quelle == "browser"))
        bericht.update(ok=True, total=anzahl, backed_up=backup)
        bericht["auth_cookie"] = ("\tsessionid_ss\t" in text
                                  or "\tsessionid\t" in text)
        if log:
            log.warning("Cookies automatisch bezogen (%s): %d neu, %d erneuert, "
                        "%d in der Datei", quelle, len(ergaenzt), len(ersetzt), anzahl)
    except KeinDesktop as e:
        # v5.1-W187: eine Lage, kein Absturz — eigener Grund, eigener Code
        # in der Route (409). Der Text ist zwar unser eigener, geht aber
        # trotzdem durch dieselbe Barriere (W30, CodeQL sieht nur sie).
        bericht["grund"] = "kein_desktop"
        bericht["error"] = _nc_fehlertext.nach_aussen(e, "cookieholen.aktualisiere")
        bericht["abhilfe"] = ABHILFE["browser"]
        if log:
            log.warning("Cookie-Bezug (browser) nicht moeglich: %s — %s", e,
                        bericht["abhilfe"])
    except Exception as e:
        # nach_aussen() und NICHT str(e): der Wortlaut kommt aus urllib, aus
        # yt-dlp oder aus einem Browser-Profil und traegt Pfade — und dieser
        # Bericht geht als JSON ins Deck, in die Health-Anzeige und nach
        # Telegram. Der volle Text landet im Log, wo er hingehoert; nach
        # aussen geht die gekuerzte, geschwaerzte Fassung (v4.1-W30).
        # Zugleich ist es die Barriere, die .github/codeql/NcSanitizer.qll
        # kennt — saeubern() taete dasselbe, aber CodeQL sieht es nicht und
        # meldet py/stack-trace-exposure. Genau das ist hier passiert.
        bericht["error"] = _nc_fehlertext.nach_aussen(e, "cookieholen.aktualisiere")
        bericht["abhilfe"] = ABHILFE.get(quelle, ABHILFE["gast"])
        if log:
            # v4.2-W100: die Abhilfe gehoert IN die Zeile. Vorher stand da nur
            # der Wortlaut von urllib — gemessen:
            #
            #   Cookie-Auto-Bezug (gast) fehlgeschlagen:
            #   <urlopen error Tunnel connection failed: 403 Forbidden>
            #
            # Richtig und nutzlos, genau wie ein blankes "HTTP 403" (W81).
            # Der Betreiber sieht daran nicht, dass sein Egress tiktok.com
            # nicht durchlaesst und dass es dafuer RECORD_PROXY gibt.
            log.warning("Cookie-Auto-Bezug (%s) fehlgeschlagen: %s — %s",
                        quelle, e, bericht["abhilfe"])
    return bericht
