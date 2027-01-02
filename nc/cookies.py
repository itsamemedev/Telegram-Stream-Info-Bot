"""nc.cookies — Cookie-Format-Verarbeitung (keine Bot-Abhängigkeiten).

Extrahiert aus bot.py: beliebige Cookie-Eingaben (Header-String, JSON-
Export, Netscape) → Netscape-Format, Dedupe, Alarm-Stufen-Bewertung."""

import json
import re
import threading

from nc import tgmeldung
from nc.i18n import t
from nc.textutil import safe

# v4.2-W10: Dieselbe Erkennung, die http.cookiejar benutzt. Wer hier einen
# eigenen Test schreibt ("beginnt mit '# Netscape'"), baut sich eine zweite
# Wahrheit — und genau die hat die Reparatur vorher scheitern lassen: eine
# Datei mit Leerzeile VOR dem Kopf galt als "hat Kopf", MozillaCookieJar
# liest den Kopf aber ausschliesslich in der ERSTEN Zeile.
_NETSCAPE_KOPF_RE = re.compile(r"#( Netscape)? HTTP Cookie File")
_KOPF = "# Netscape HTTP Cookie File"

# Der Schreib-Lock der cookies.txt. Liegt hier und nicht in bot.py, weil
# inzwischen drei Wege schreiben (Auto-Refresh, Dashboard-Update, Auto-Bezug)
# und zwei davon bot-frei sind. Zwei Locks waeren keiner.
DATEI_SPERRE = threading.Lock()


def _ganzzahl(x) -> int:
    """Ablaufzeit als int. MozillaCookieJar ruft int(float(feld)) — ein
       'Session', ein leeres Feld oder ein Datumstext toetet dort das GANZE
       Laden mit LoadError, nicht nur die eine Zeile. 0 = Sitzungs-Cookie."""
    try:
        n = int(float(str(x).strip()))
    except (TypeError, ValueError):
        return 0
    return n if n > 0 else 0


def _sauber(x) -> str:
    """Tabs und Zeilenumbrueche raus — im Netscape-Format sind sie Feld- bzw.
       Satztrenner, in Name und Wert also schlicht illegal."""
    return (str(x).replace("\t", "").replace("\r", "").replace("\n", ""))


def _feld_zeile(felder) -> str:
    """Baut aus rohen Feldern EINE Zeile, die MozillaCookieJar wirklich liest.
       '' wenn nichts Brauchbares drin steht.

       Warum jedes Feld angefasst wird statt nur gezaehlt: der Parser in
       http.cookiejar ist streng und stirbt an der ganzen Datei, sobald eine
       Zeile nicht passt (LoadError → get_cookie_health meldet 'parse_error',
       yt-dlp bricht mit rc=1 ab, _load_cookies_dict liefert leer → TikTok 403).
       Drei Faelle sind uns real begegnet:

         1. Feld 2 passt nicht zur Domain. cookiejar prueft
            `assert domain_specified == initial_dot` — '.tiktok.com' mit FALSE
            (oder 'www.tiktok.com' mit TRUE) ist ein harter Abbruch. Wir
            LEITEN das Feld aus der Domain ab, statt es zu glauben.
         2. Mehr als 7 Felder. cookiejar entpackt in genau sieben Namen →
            ValueError. Ein zusaetzlicher Tab im Wert reicht.
         3. Weniger als 7 Felder. Ein leerer Wert plus ein Editor, der
            Zeilenenden trimmt, ergibt sechs — der Cookie fiel vorher still
            unter den Tisch."""
    if len(felder) < 6:
        return ""
    domain = felder[0].strip()
    if not domain or domain.startswith("#"):
        return ""
    path = felder[2].strip() or "/"
    secure = "TRUE" if felder[3].strip().upper() in ("TRUE", "1", "YES") else "FALSE"
    expiry = _ganzzahl(felder[4])
    name = _sauber(felder[5]).strip()
    # Alles ab Feld 7 gehoert zum Wert. Tabs darin sind der Grund, warum
    # cookiejar die Datei sonst gar nicht laedt — also fallen sie weg.
    wert = _sauber("".join(felder[6:])) if len(felder) > 6 else ""
    if not name and not wert:
        return ""
    # Feld 2 aus der Domain ABGELEITET, nicht uebernommen (Fall 1 oben).
    sub = "TRUE" if domain.startswith(".") else "FALSE"
    return "\t".join([domain, sub, path, secure, str(expiry), name, wert])


_NAME_RE = re.compile(r"^[!#$%&'*+\-.^_`|~0-9A-Za-z]+$")   # RFC 6265 token


def _header_paare(s: str):
    """Ist `s` ein Cookie-Header? -> [(name, wert), ...] oder [].

    Streng, weil der Irrtum teuer ist: eine Netscape-Datei, die hier faelschlich
    als Header durchginge, wuerde zu einem einzigen kaputten Cookie. Also:
    eine Zeile (Zeilenumbrueche am Rand zaehlen nicht), kein Tab, jedes durch
    `;` getrennte Stueck ist `name=wert`, und jeder Name ist ein RFC-6265-Token.
    `Cookie:` davor (aus DevTools kopiert) wird abgenommen."""
    s = s.strip()
    if s[:7].lower() == "cookie:":
        s = s[7:].strip()
    if not s or "\t" in s or "\n" in s or "\r" in s or "=" not in s:
        return []
    paare = []
    for stueck in s.split(";"):
        stueck = stueck.strip()
        if not stueck:
            continue                      # `a=1; ; b=2` und ein `;` am Ende
        name, gleich, wert = stueck.partition("=")
        name = name.strip()
        if not gleich or not _NAME_RE.match(name):
            return []
        wert = wert.strip()
        if len(wert) >= 2 and wert[0] == wert[-1] == '"':
            wert = wert[1:-1]             # RFC 6265 erlaubt den Wert in Anfuehrung
        if any(z.isspace() for z in wert):
            return []                     # kein cookie-octet: Fliesstext, kein Header
        paare.append((name, wert))
    return paare


LOGIN_NAMEN = ("sessionid_ss", "sessionid")


def hat_login(namen) -> bool:
    """Steht ein Anmelde-Cookie in dieser Namensmenge? Dieselbe Regel wie die
    Import-Pruefung und gesundheit() — an einer Stelle, damit die drei nicht
    auseinanderlaufen."""
    return bool(set(namen) & set(LOGIN_NAMEN))


def _cookies_input_to_netscape(raw: str):
    """B63: Konvertiert beliebigen Cookie-Input nach Netscape-Format (das was
       MozillaCookieJar / yt-dlp lesen). Akzeptiert zwei Formate:

         1) Netscape-Text  — wie ihn die Extension 'Get cookies.txt LOCALLY'
            exportiert (tab-getrennt, '# Netscape HTTP Cookie File'-Header).
         2) JSON-Array     — wie ihn 'Cookie-Editor' / 'EditThisCookie' liefert:
            [{"name","value","domain","path","secure","expirationDate"}, ...]

       Returns (netscape_text, anzahl_cookies). Wirft bei kaputtem JSON.

       Die Ausgabe ist NORMALISIERT, nicht durchgereicht: jede Datenzeile hat
       exakt sieben Felder, Feld 2 passt zur Domain, die Ablaufzeit ist eine
       Zahl, und der Kopf steht in Zeile 1. Alles andere hat MozillaCookieJar
       schon abgelehnt — siehe _feld_zeile().

       Wichtig:
         - HttpOnly-Cookies: manche Tools schreiben '#HttpOnly_<domain>' an den
           Zeilenanfang. MozillaCookieJar würde die als Kommentar werfen → die
           kritischen Auth-Cookies (sessionid_ss) gingen verloren. Wir strippen
           den Marker, damit sie geparst werden.
         - Tabs-zu-Spaces: Copy-Paste macht aus Tabs oft Spaces. Wir reparieren
           solche Zeilen, damit MozillaCookieJar sie wieder versteht.
         - BOM: Editoren unter Windows schreiben ein U+FEFF vor den Kopf.
           Das verschiebt die Formaterkennung um ein Zeichen.
    """
    roh = (raw or "").lstrip("\ufeff")
    s = roh.lstrip().lstrip("\ufeff")
    if not s:
        return _KOPF + "\n", 0

    # ── Format 3: Header-String (v5.4-W195) ─────────────────────────────────
    # `sessionid=…; ttwid=…` — der Export „Header String" von Cookie-Editor,
    # das, was DevTools unter „Cookie:" zeigen, und der einzige Weg, der auf
    # Android ohne Datei auskommt. Der Modulkopf nannte das Format seit B63,
    # die Funktion konnte es nie: gemessen 0 erkannte Cookies.
    paare = _header_paare(s)
    if paare:
        out = [_KOPF, "# Aus einem Header-String uebernommen (ohne Ablaufdaten)", ""]
        for name, wert in paare:
            # Ablauf 0 = Sitzungs-Cookie: ein Header traegt keine Ablaufzeit,
            # und eine erfundene waere eine falsche Auskunft im Deck.
            out.append(_feld_zeile([".tiktok.com", "", "/", "TRUE", 0, name, wert]))
        return "\n".join(out) + "\n", len(paare)

    # ── Format 1: JSON (Cookie-Editor / EditThisCookie) ──────────────────────
    if s[:1] in ("[", "{"):
        data = json.loads(s)
        if isinstance(data, dict) and data and all(
                isinstance(k, str) and isinstance(v, str) for k, v in data.items()):
            # v5.4-W195: {"sessionid": "…", "ttwid": "…"} — was eine
            # Konsolen-Zeile wie Object.fromEntries(...) liefert. Ohne das
            # fiel die Eingabe in den Zweig darunter und ergab 0 Cookies.
            data = [{"name": k, "value": v} for k, v in data.items()]
        if isinstance(data, dict):
            # manche Tools wrappen: {"cookies":[...]} oder {"data":[...]}
            data = data.get("cookies") or data.get("data") or []
        if not isinstance(data, list):
            return _KOPF + "\n", 0
        out = [_KOPF, "# Aktualisiert via TikTokBot-Dashboard", ""]
        count = 0
        for c in data:
            if not isinstance(c, dict):
                continue
            name = c.get("name")
            if not name:
                continue
            exp = (c.get("expirationDate") or c.get("expires")
                   or c.get("expiry") or 0)
            zeile = _feld_zeile([
                str(c.get("domain") or ".tiktok.com"),
                "",                                    # wird abgeleitet
                str(c.get("path") or "/"),
                "TRUE" if c.get("secure") else "FALSE",
                exp,
                name,
                "" if c.get("value") is None else c.get("value"),
            ])
            if zeile:
                out.append(zeile)
                count += 1
        return "\n".join(out) + "\n", count

    # ── Format 2: Netscape-Text ──────────────────────────────────────────────
    lines = roh.splitlines()
    out = []
    # Der Kopf muss in ZEILE 1 stehen — cookiejar liest genau eine Zeile weit.
    if not (lines and _NETSCAPE_KOPF_RE.search(lines[0])):
        out.append(_KOPF)
    count = 0
    for l in lines:
        ls = l.strip()
        # HttpOnly-Marker entfernen, damit der Cookie nicht als Kommentar verschwindet
        if ls.startswith("#HttpOnly_"):
            ls = ls[len("#HttpOnly_"):]
        if not ls:
            out.append("")
            continue
        if ls.startswith(("#", "$")):
            out.append(ls)
            continue
        felder = ls.split("\t")
        if len(felder) < 6:
            # evtl. mit Spaces statt Tabs (Copy-Paste-Schaden)? reparieren.
            # Ab Feld 7 wieder mit Space zusammensetzen — der Wert selbst darf
            # welche enthalten, die sechs Kopffelder nie.
            teile = ls.split()
            if len(teile) < 6:
                continue                     # Muell-Zeile ueberspringen
            felder = teile[:6] + ([" ".join(teile[6:])] if len(teile) > 6 else [])
        zeile = _feld_zeile(felder)
        if zeile:
            out.append(zeile)
            count += 1
    return "\n".join(out) + "\n", count

def _dedupe_cookie_text(netscape_text: str, jetzt=None):
    """Entfernt doppelte Cookie-NAMEN (z.B. msToken unter .tiktok.com UND
       www.tiktok.com) und behält pro Name nur die beste Variante — exakt nach
       derselben Regel wie _load_cookies_dict(): eine gueltige Variante vor
       jeder abgelaufenen, dann die spezifischere Domain (ohne führenden
       Punkt), bei Gleichstand die längere Expiry. So
       verschwindet die 'mehrfach unter verschiedenen Domains'-Warnung und der
       Bot sendet garantiert den Wert, den auch die Health-Anzeige sieht.
       Werte werden NICHT verändert — nur die unterlegene Zeile entfällt.
       Returns (bereinigter_text, anzahl_entfernt).

       BH-4: ohne den Gueltig-Rang loeschte der Import (uebernehmen, Auto-
       Bezug) beim Dedupe die GUELTIGE `.tiktok.com sessionid` und behielt
       die abgelaufene `www.tiktok.com`-Zeile — die Domain stand vor der
       Expiry. Das war nicht nur der falsche gesendete Wert wie in
       load_dict(), sondern der gueltige Login physisch aus der Datei."""
    jetzt = _time.time() if jetzt is None else jetzt
    lines = netscape_text.splitlines()
    best = {}                  # name -> (lebend, spec, expiry, idx)
    is_data = set()
    for i, l in enumerate(lines):
        ls = l.strip()
        if not ls or ls.startswith("#"):
            continue
        parts = ls.split("\t")
        if len(parts) < 7:
            continue
        is_data.add(i)
        domain, name = parts[0], parts[5]
        try: expiry = int(parts[4])
        except (ValueError, IndexError): expiry = 0
        spec = 0 if domain.startswith(".") else 1
        lebend = 0 if abgelaufen(expiry, jetzt) else 1
        prev = best.get(name)
        if prev is None or (lebend, spec, expiry) > prev[:3]:
            best[name] = (lebend, spec, expiry, i)
    keep = {v[3] for v in best.values()}
    out, removed = [], 0
    for i, l in enumerate(lines):
        if i in is_data and i not in keep:
            removed += 1
            continue
        out.append(l)
    return "\n".join(out) + "\n", removed

def _cookie_alarm_level(h):
    """get_cookie_health() → (level, telegram_html). level: ok|warn|crit.
       Nutzt das bereits berechnete status/headline aus get_cookie_health()."""
    status = h.get("status")
    head = h.get("headline") or t("Cookie-Problem")
    if status in ("missing", "parse_error", "critical"):
        return "crit", tgmeldung.nachricht(
            tgmeldung.kopf("🚨", t("COOKIE-ALARM")), tgmeldung.kasten([safe(head)]),
            "<i>" + t("Ohne gültige Auth-Cookies scheitern Aufnahmen (TikTok 403). "
                      "Bitte <code>cookies.txt</code> neu exportieren.") + "</i>")
    if status == "warning":
        od = h.get("oldest_expiry_days")
        return "warn", tgmeldung.nachricht(
            tgmeldung.kopf("⚠️", t("COOKIE-WARNUNG")),
            tgmeldung.kasten([safe(head), "⏳ " + t("Kritischer Cookie noch ~{tage}d gültig.", tage=od)
                              if od is not None and od >= 0 else ""]),
            "<i>" + t("Vor Ablauf neu exportieren — sonst brechen Aufnahmen still ab.") + "</i>")
    return "ok", ""


# ─────────────────────────────────────────────────────────────────────────────
# v4.1-W32: cookies.txt lesen — aus bot.py hierher.
#
# Warum es hierher gehoert: die Funktion parst eine Datei und loest eine
# Namenskollision auf. Beides ist Cookie-Format-Verarbeitung, also genau das,
# wofuer dieses Modul da ist. Im Monolithen hing sie nur an der Konstanten
# COOKIE_FILE und am Logger fest.
#
# Der Rumpf ist woertlich uebernommen — die Aufloesung nach Domain-Spezifitaet
# und Expiry ist ein Bugfix, dessen Symptom ("Dashboard zeigt Cookies aktuell,
# TikTok liefert trotzdem 403") niemand ein zweites Mal suchen will.
import os
import time as _time
from http.cookiejar import LoadError, MozillaCookieJar

_KONF = {"datei": "tiktok_cookies.txt", "log": None}


def configure(datei=None, log=None, kritisch=None, reparieren=None,
              autorefresh_info=None, autofetch_info=None):
    """Vom Bot einmal beim Start gerufen.

    Die vier Zusaetze aus v4.2-W21 gehoeren zu gesundheit(): die Liste der
    kritischen Cookie-Namen, der Reparaturweg (schreibt die Datei neu, liegt
    bot-seitig weil er den Schreib-Lock und das Backup fuehrt) und die beiden
    Auskuenfte ueber Auto-Refresh und Auto-Bezug fuers Deck.
    """
    global _KRITISCH
    if datei is not None:
        _KONF["datei"] = datei
    if log is not None:
        _KONF["log"] = log
    if kritisch is not None:
        _KRITISCH = tuple(kritisch)
    for k, v in (("reparieren", reparieren),
                 ("autorefresh_info", autorefresh_info),
                 ("autofetch_info", autofetch_info)):
        if v is not None:
            _KONF[k] = v


def _warnen(text: str):
    """Gedrosselte Warnung (max. alle 60s).

    BUG-FIX (Tiefenbughunt): bei Permission-denied/Lesefehler landet JEDER der
    21 Aufrufer hier und loggt erneut — im Live-Log sahen wir mehrere Warnungen
    pro Sekunde. Der Erfolgs-Cache greift nicht (wird nur bei Erfolg gesetzt).
    Der Fehler selbst wird NICHT verschluckt — nur die Wiederholung entschaerft."""
    log = _KONF["log"]
    if log is None:
        return
    _now = _time.monotonic()
    if _now - _COOKIE_WARN_TS.get("last", -1e9) >= 60:
        _COOKIE_WARN_TS["last"] = _now
        log.warning(text)
    else:
        log.debug(text + " (gedrosselt)")


def lade_jar(datei=None):
    """v4.2-W10: cookies.txt als MozillaCookieJar — auch wenn die Datei KEIN
       sauberes Netscape-Format ist. Returns (jar, normalisiert).

       Warum es das braucht: cookiejar.load() ist alles-oder-nichts. Eine
       einzige Zeile mit falschem Domain-Flag, einem Extra-Tab oder einer
       Ablaufzeit 'Session' liess bisher JEDEN Leser leer ausgehen — der
       Recorder fuhr ohne Cookies los (TikTok 403), und das Deck meldete
       'parse_error', obwohl 40 gueltige Cookies in der Datei standen.
       Hier wird deshalb im Fehlerfall die normalisierte Fassung gelesen.

       Diese Funktion SCHREIBT NICHT zurueck. Das Reparieren der Datei bleibt
       bei _ensure_cookie_file_netscape() im Bot — ein Leser, der nebenbei
       Dateien umschreibt, ist genau die Sorte Nebenwirkung, die man um drei
       Uhr nachts nicht sucht."""
    pfad = datei or _KONF["datei"]
    cj = MozillaCookieJar(pfad)
    try:
        cj.load(ignore_discard=True, ignore_expires=True)
        return cj, False
    except LoadError as e:
        # ACHTUNG: LoadError ERBT VON OSError. Ein "except OSError: raise" davor
        # faengt genau den Formatfehler weg, um den es hier geht — die
        # Normalisierung liefe dann nie. Deshalb steht dieser Zweig zuerst.
        urspruenglich = e
    except OSError:
        raise                       # fehlt/keine Rechte — nichts zu normalisieren
    except Exception as e:
        # Festhalten: Python raeumt den Namen am Ende des except-Blocks weg,
        # und weiter unten ist genau DIESE Meldung die aussagekraeftige.
        urspruenglich = e

    try:
        with open(pfad, "r", encoding="utf-8", errors="replace") as f:
            text, anzahl = _cookies_input_to_netscape(f.read())
        if anzahl <= 0:
            raise urspruenglich
        # Ueber eine Temp-Datei NEBEN dem Original, nicht im System-Temp:
        # das hier sind Zugangsdaten, und /tmp ist welt-lesbar. 0600, und
        # weg ist sie wieder, bevor die Funktion zurueckkehrt.
        tmp = pfad + ".lesen.tmp"
        fd = os.open(tmp, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(text)
            cj2 = MozillaCookieJar(tmp)
            cj2.load(ignore_discard=True, ignore_expires=True)
        finally:
            try:
                os.remove(tmp)
            except OSError:
                pass
        cj2.filename = pfad         # sonst zeigt ein spaeteres save() ins Nirwana
        return cj2, True
    except LoadError:
        raise urspruenglich from None   # auch normalisiert unlesbar
    except OSError:
        raise
    except Exception:
        raise urspruenglich from None


def load_dict() -> dict:
    """Lädt cookies.txt als dict. B6-Fix: TTL-Cache (5s) damit Recording-
       Bursts nicht für jeden Resolve+ffmpeg-Bau die Datei neu parsen.
       Cache wird invalidiert wenn sich die mtime ändert.

       BUG-FIX (Tiefenbughunt): Browser-Cookie-Exports (z.B. "Get cookies.txt
       LOCALLY") legen denselben Cookie-NAMEN oft mehrfach mit verschiedenen
       DOMAIN-Scopes an — TikTok setzt sessionid teils auf '.tiktok.com',
       teils zusätzlich auf 'www.tiktok.com' je nachdem welche Subdomain
       zuletzt besucht wurde. Die alte Implementierung baute das Ergebnis-
       dict per {c.name: c.value for c in cj} — bei Namens-Kollision über
       mehrere Domains gewinnt schlicht der in MozillaCookieJar zuletzt
       iterierte Eintrag. Das ist NICHT deterministisch nach Aktualität,
       sondern nach Datei-Reihenfolge. Symptom exakt wie beobachtet: das
       Dashboard zeigt 'Cookies aktuell' (get_cookie_health() prüft nur ob
       der NAME vorkommt, nicht welcher Domain-Wert gewinnt), aber TikTok
       liefert trotzdem 403 weil der tatsächlich gesendete sessionid-Wert
       aus einer veralteten/falschen Domain-Variante stammt.

       Fix: bei Namens-Kollision gewinnt der Eintrag mit der SPEZIFISCHEREN
       Domain (ohne führenden Punkt = Domain-exakt, nicht Subdomain-Wildcard)
       UND falls beide gleich spezifisch sind, der mit der LÄNGEREN Expiry
       (= zuletzt vom Server gesetzt/erneuert, meist der frischere Login)."""
    if not os.path.exists(_KONF["datei"]):
        # Nicht cachen damit wir's mitbekommen wenn die Datei plötzlich da ist
        return {}
    try:
        mtime = os.path.getmtime(_KONF["datei"])
    except OSError:
        return {}
    now = _time.monotonic()
    cached = _COOKIES_CACHE.get("v")
    if cached and cached[0] == mtime and (now - cached[1]) < 5.0:
        return cached[2]
    if cached and cached[2] and _im_event_loop():
        # v4.2-W167: auf dem Event-Loop NIE parsen, wenn ein Stand da ist.
        # Gemessen im Fehlerlog vom 06.11. 23:13: „Event-Loop 1832 ms
        # gestanden an nc/cookies.py:load_dict > lade_jar <- cookiejar.load"
        # — rund 20 Aufrufstellen lesen synchron, auch aus Resolvern und
        # Befehlsbauern im Loop. Der vorhandene Stand ist Sekunden alt; der
        # frische kommt aus einem Hintergrund-Thread.
        _im_hintergrund_neu_lesen()
        return cached[2]
    return _lesen(mtime, now)


_NEU_LESEN = threading.Lock()


def _im_event_loop() -> bool:
    """Laeuft dieser Aufruf im Thread eines laufenden asyncio-Loops?
    `_get_running_loop()` gibt None statt zu werfen — „kein Loop" ist hier
    die Antwort, kein Fehler."""
    import asyncio
    return asyncio._get_running_loop() is not None


def _im_hintergrund_neu_lesen():
    """Einmal neu lesen, in einem Thread — ein zweiter Aufruf, waehrend der
    erste noch liest, tut nichts (sonst stapeln sich Leser bei jeder Anfrage)."""
    if not _NEU_LESEN.acquire(blocking=False):
        return

    def _lauf():
        try:
            if os.path.exists(_KONF["datei"]):
                _lesen(os.path.getmtime(_KONF["datei"]), _time.monotonic())
        except OSError as e:
            _warnen(f"Cookies im Hintergrund nicht neu gelesen: {e}")
        finally:
            _NEU_LESEN.release()
    threading.Thread(target=_lauf, name="cookies-neu-lesen", daemon=True).start()


def auswahl(cookies, jetzt) -> dict:
    """Name -> der Cookie, dessen Wert der Bot sendet.

    v5.6-W197: aus _lesen() herausgezogen, damit der Bereinigungs-Knopf
    (nc/cookieholen.bereinigen) DIESELBE Regel nimmt und nicht eine zweite,
    die nur so aussieht. Die naheliegende zweite gab es schon:
    _dedupe_cookie_text() entscheidet einen Gleichstand nach Zeilenfolge der
    Datei, diese Schleife nach der Reihenfolge, in der MozillaCookieJar
    liefert — gruppiert nach Domain und Pfad, in der Folge ihres ERSTEN
    Auftretens (gemessen unter 3.11, 3.12 und 3.13). Steht eine Domain schon
    weiter oben mit einem anderen Cookie, kommen ihre Eintraege vor denen
    einer Domain, deren Zeile in der Datei frueher steht. Ein Knopf, der nach
    der Dateifolge bereinigt, laesst im Gleichstand die Variante stehen, die
    der Bot NICHT gesendet hat, und aendert damit still den gesendeten Wert.

    Die Regel selbst ist der Bugfix aus dem Tiefenbughunt (siehe load_dict):
    Rang 1 = exakte Domain (kein fuehrender Punkt — das, was ein Browser fuer
    die besuchte Seite tatsaechlich sendet), Rang 0 = Wildcard ('.tiktok.com');
    bei gleichem Rang die laengere Expiry; bei vollem Gleichstand der ERSTE
    in der uebergebenen Reihenfolge (striktes `>`). Wer hier etwas aendert,
    aendert den gesendeten Wert UND die Bereinigung — absichtlich zusammen.

    BH-4: VOR der Domain steht, ob die Variante noch gilt (`abgelaufen()`,
    dieselbe Lesart wie Deck und Bereinigungs-Knopf; Ablauf 0 ist Sitzung).
    lade_jar() liest mit ignore_expires, und ohne diesen Rang schlug eine
    abgelaufene `www.tiktok.com sessionid` (Rang 1, kleiner Zeitstempel) die
    gueltige `.tiktok.com sessionid` (Rang 0) — der Bot sendete den toten
    Wert, waehrend das Deck „sessionid vorhanden" zeigte, und TikTok
    antwortete 403. Ein Browser sendet einen abgelaufenen Cookie nie.

    Sind ALLE Varianten eines Namens abgelaufen, gewinnt trotzdem die beste
    davon, statt den Namen wegzulassen: das war bisher das Verhalten in
    diesem Fall, der Ablauf in der Datei ist nur der Hinweis des Browsers
    (gueltig ist, was TikTok serverseitig annimmt), und ohne Wert ginge die
    Anfrage sicher als Gast hinaus. Laut ist der Fall trotzdem —
    gesundheit() meldet eine Anmeldung ohne gueltige Variante als kritisch."""
    best: dict = {}
    for c in cookies:
        lebend = 0 if abgelaufen(c.expires, jetzt) else 1
        specificity = 0 if (c.domain or "").startswith(".") else 1
        rang = (lebend, specificity, c.expires or 0)
        prev = best.get(c.name)
        if prev is None or rang > prev[0]:
            best[c.name] = (rang, c)
    return {name: c for name, (_, c) in best.items()}


def abgelaufen(expires, jetzt) -> bool:
    """Ist ein Cookie mit dieser Ablaufzeit abgelaufen?

    Ablauf 0/None ist ein SITZUNGS-Cookie, kein abgelaufener — curl, wget und
    jeder Header-String-Import schreiben 0. MozillaCookieJar liefert dafuer
    je nach Fassung None (3.13) oder 0 (3.11/3.12, nachgesehen); beides muss
    hier „Sitzung" heissen. Wer `expires < jetzt` ohne die Null-Pruefung rechnet,
    raeumt jeden Sitzungs-Cookie weg, beim Header-Import also die ganze
    Anmeldung. Eine Stelle fuer gesundheit() und den Bereinigungs-Knopf:
    was das Deck als abgelaufen zaehlt, ist genau das, was der Knopf entfernt."""
    return bool(expires) and 0 < expires < jetzt


def _lesen(mtime, now) -> dict:
    """Die Datei parsen und den Cache setzen (der eigentliche Lesevorgang)."""
    try:
        cj, normalisiert = lade_jar(_KONF["datei"])
        if normalisiert:
            _warnen("cookies.txt ist kein sauberes Netscape-Format — beim Lesen "
                    "normalisiert. Einmal ueber das Deck neu einspielen oder "
                    "automatisch holen lassen, sonst bleibt es Gluecksache.")
        # Die Kollisionsregel steht in auswahl() — dieselbe, nach der der
        # Bereinigungs-Knopf entscheidet, welche Variante stehen bleibt.
        # Wanduhr, nicht `now` (monotonic): der Ablauf in der Datei ist eine
        # Unix-Zeit, gegen die Monotonuhr waere JEDER Cookie „gueltig".
        alle = list(cj)
        gewaehlt = auswahl(alle, _time.time())
        d = {name: c.value for name, c in gewaehlt.items()}
        skipped_collisions = len(alle) - len(gewaehlt)
        if skipped_collisions:
            _KONF["log"].debug(f"load_dict: {skipped_collisions} Domain-Duplikate "
                      f"aufgelöst (spezifischste/frischeste Variante gewählt)")
        _COOKIES_CACHE["v"] = (mtime, now, d)
        return d
    except Exception as e:
        # BUG-FIX (Tiefenbughunt): bei Permission-denied/Lesefehler landet JEDER
        # der 21 Aufrufer hier und loggt erneut — im Live-Log sahen wir mehrere
        # Warnungen pro Sekunde. Der Erfolgs-Cache greift nicht (wird nur bei
        # Erfolg gesetzt). Darum die Warnung hier drosseln: max. alle 60s, sonst
        # verstopft ein einziges Rechteproblem das komplette Log und versteckt
        # echte Fehler. Der Fehler selbst wird NICHT verschluckt — nur die
        # Wiederholung entschärft.
        #
        # v4.2-W132: einen gueltigen Vorstand NICHT wegwerfen. yt-dlp schreibt
        # seine Cookie-Datei (`--cookies`) beim Beenden zurueck, und zwar
        # nicht atomar: oeffnen mit Kuerzen, dann schreiben. Wer in dieser
        # Spanne liest, sieht eine leere oder halbe Datei — am 30.10. dreimal
        # als "does not look like a Netscape format cookies file", jedesmal
        # mitten im Betrieb und nach einem sauberen Start. Mit `{}` gingen
        # die naechsten Anfragen ohne Cookies raus (TikTok antwortet darauf
        # mit 403). Der letzte gelesene Stand ist dagegen Sekunden alt.
        vorher = _COOKIES_CACHE.get("v")
        if vorher and vorher[2]:
            _warnen(f"Cookies konnten nicht geladen werden: {e} — der zuletzt "
                    f"gelesene Stand ({len(vorher[2])} Cookies) bleibt in "
                    f"Gebrauch. Haeufigste Ursache: yt-dlp schreibt die Datei "
                    f"gerade zurueck.")
            return vorher[2]
        _warnen(f"Cookies konnten nicht geladen werden: {e}")
        return {}


_COOKIES_CACHE = {}     # B6: {"v": (mtime, loaded_at_monotonic, dict)}
_COOKIE_WARN_TS = {}    # Tiefenbughunt: drosselt die "Cookies unlesbar"-Warnung (max alle 60s)

# Geteilter Zustand, kein Implementierungsdetail: der Bot leert den Cache nach
# einer Cookie-Reparatur, und das Deck liest ihn ueber ctx.cfg. Beide muessen
# DASSELBE Dict sehen — deshalb ein oeffentlicher Name statt einer Kopie.
CACHE = _COOKIES_CACHE


# ══════════════════════════════════════════════════════════════════════════
# v4.2-W21: die Gesundheitsbewertung der cookies.txt, aus bot.py heraus.
#
# Sie stand dort als 147-Zeilen-Funktion mitten im Monolithen und war NIE
# ausgefuehrt worden — obwohl sie die Leiter ist, an der der Betreiber
# ablesen soll, warum ein Pull 403 bekommt. Genau in dieser Leiter steckt
# die Diagnose fuer "403 trotz aktuellem Cookie laut Dashboard": ein
# kritischer Cookie, der unter MEHREREN Domains in der Datei steht. Der
# Browser waehlt je Subdomain situativ, der Bot statisch — er kann den
# falschen erwischen.
#
# Sie gehoert hierher und nicht in ein eigenes Modul: lade_jar() liest die
# Datei, _cookie_alarm_level() liest das Ergebnis. Drei Teile einer Frage.
# ══════════════════════════════════════════════════════════════════════════

# Cookies, ohne die TikTok den Pull ablehnt. Der Bot reicht die Liste herein,
# damit sie an EINER Stelle in .env/bot.py steht.
_KRITISCH: tuple = ()


def kritisch() -> tuple:
    """Die kritischen Cookie-Namen, zur AUFRUFZEIT gelesen. Ein
    `from nc.cookies import _KRITISCH` in einem anderen Modul hielte das
    leere Tupel vom Import fest — configure() bindet den Namen hier neu, und
    der Bereinigungs-Knopf saehe nie ein Duplikat (CLAUDE.md: Modul-Konstanten
    frieren ein)."""
    return _KRITISCH

# Merkt sich, fuer welchen Dateistand die Reparatur schon versucht wurde.
# Der Versuch haengt an der mtime, NICHT am Aufruf: das Deck pollt diese
# Funktion im Sekundentakt. Scheitert das Schreiben (Datei nur lesbar, volle
# Platte), stuende sonst jede Sekunde ein log.error im Journal — und der eine
# echte Grund ginge darin unter.
_COOKIE_REPAIR_STAND: dict = {"mtime": None}


def gesundheit() -> dict:
    """Liefert Dashboard-Widget-Daten. Defensive — gibt immer was zurück,
       auch wenn Datei fehlt."""
    if not os.path.exists(_KONF["datei"]):
        return {
            "exists": False,
            "status": "missing",
            "headline": t("cookies.txt fehlt"),
            "file_mtime": None, "file_age_days": None,
            "total": 0, "expiring_soon": [], "expired": [],
            "critical_present": [], "critical_missing": list(_KRITISCH),
            "critical_expired": [],
            "oldest_expiry_days": None,
            "duplicate_domain_cookies": [],
            # v5.28: gerade OHNE Datei zaehlt der Automat — das Deck zeigt nur
            # mit `autofetch` den Zeitplan und den Knopf „JETZT HOLEN".
            "autorefresh": _KONF["autorefresh_info"](),
            "autofetch": _KONF["autofetch_info"](),
        }
    try:
        st = os.stat(_KONF["datei"])
        mtime = st.st_mtime
        age_days = (_time.time() - mtime) / 86400
    except OSError:
        mtime = None; age_days = None

    # v4.2-W10: NICHT mehr direkt MozillaCookieJar.load(). Der Parser ist
    # alles-oder-nichts — ein falsches Domain-Flag, ein Extra-Tab oder eine
    # Ablaufzeit "Session" reichte, und das Deck meldete "parse_error", obwohl
    # 40 gueltige Cookies in der Datei standen. lade_jar() liest solche Dateien
    # normalisiert; ist das noetig, wird die Datei EINMAL wirklich repariert
    # (mit Backup), damit auch yt-dlp sie wieder frisst.
    krumm = repariert = False
    try:
        cj, normalisiert = lade_jar(_KONF["datei"])
        all_cookies = list(cj)
        if normalisiert:
            krumm = True
            # Der Versuch haengt an der mtime, nicht am Aufruf: das Deck pollt
            # diese Funktion im Sekundentakt. Scheitert das Schreiben (Datei
            # nur lesbar, volle Platte), stuende sonst jede Sekunde ein
            # log.error im Journal — und der eine echte Grund ginge darin
            # unter. Aendert sich die Datei, wird es neu versucht.
            if _COOKIE_REPAIR_STAND.get("mtime") != mtime:
                _COOKIE_REPAIR_STAND["mtime"] = mtime
                repariert = _KONF["reparieren"]()
    except Exception as e:
        return {
            "exists": True, "status": "parse_error",
            "headline": t("cookies.txt unleserlich: {grund}", grund=e),
            "file_mtime": mtime, "file_age_days": age_days,
            "total": 0, "expiring_soon": [], "expired": [],
            "critical_present": [], "critical_missing": list(_KRITISCH),
            "critical_expired": [],
            "oldest_expiry_days": None,
            "duplicate_domain_cookies": [],
            "repaired": False,
        }

    now = _time.time()
    expiring_soon = []   # < 7 Tage
    expired = []
    present_names = set()
    oldest_expiry_days = None
    # BUG-FIX: trackt pro Cookie-Name ALLE Domain-Varianten. Wenn ein
    # kritischer Cookie (sessionid etc.) unter mehreren Domains gleichzeitig
    # existiert, sendet _load_cookies_dict() nur EINEN davon — der Browser
    # selbst entscheidet je Subdomain situativ, der Bot aber statisch. Das
    # ist die Hauptursache für "403 trotz aktuellem Cookie laut Dashboard".
    name_domains: dict = {}

    for c in all_cookies:
        present_names.add(c.name)
        name_domains.setdefault(c.name, set()).add(c.domain or "?")
        exp = c.expires
        if not exp or exp <= 0:
            # session cookie ohne Expiry — überleben den Browser-Close eh nicht,
            # aber für unsere Zwecke ist das "ewig gültig"
            continue
        days_left = (exp - now) / 86400
        if abgelaufen(exp, now):
            expired.append({"name": c.name, "days_ago": round(-days_left, 1)})
        elif days_left < 7:
            expiring_soon.append({"name": c.name, "days_left": round(days_left, 1)})
        # Track oldest (nur kritische zählen — Bot-Cookies wie analytics sind egal)
        if c.name in _KRITISCH:
            if oldest_expiry_days is None or days_left < oldest_expiry_days:
                oldest_expiry_days = round(days_left, 1)

    critical_present = [n for n in _KRITISCH if n in present_names]
    critical_missing = [n for n in _KRITISCH if n not in present_names]
    # BH-4: welcher Wert GESENDET wird, nicht nur, ob der Name vorkommt —
    # dieselbe auswahl() wie load_dict(). Ist die gesendete Variante
    # abgelaufen, gibt es keine gueltige mehr (eine gueltige gewinnt immer),
    # und „Vorhanden: sessionid" im Deck war die falsche Auskunft.
    gesendet = auswahl(all_cookies, now)
    critical_expired = [n for n in critical_present
                        if abgelaufen(gesendet[n].expires, now)]
    login_tot = [n for n in LOGIN_NAMEN
                 if n in gesendet and abgelaufen(gesendet[n].expires, now)]
    # BUG-FIX: kritische Cookies mit >1 Domain-Variante in der Datei —
    # potenzielle Quelle für falsch aufgelöste/veraltete Werte beim Senden.
    duplicate_domain_cookies = sorted(
        n for n in _KRITISCH
        if len(name_domains.get(n, set())) > 1
    )

    # Status-Bewertung — drei Stufen
    if not critical_present:
        status = "critical"
        headline = t("Keine kritischen Auth-Cookies vorhanden")
    elif not hat_login(present_names):
        status = "critical"
        # v5.4-W195: „sessionid(_ss) fehlt" sagte nicht, was das heisst. Beim
        # Betreiber standen nur die Gast-Tokens des Auto-Bezugs in der Datei,
        # und jedes 18+-Live blieb zu (TikTok 4003110).
        headline = t("Keine Anmeldung in der Cookie-Datei (kein sessionid, nur {namen}) — private, "
                     "18+- und Abo-Lives bleiben zu. Eingeloggt neu exportieren.",
                     namen=", ".join(sorted(present_names)[:4]))
    elif not hat_login(set(present_names) - set(login_tot)):
        # BH-4: Anmelde-Cookies stehen da, aber keine Variante gilt mehr. Bis
        # dahin war das „warning: N Cookie(s) abgelaufen" — dieselbe Zeile wie
        # ein abgelaufenes Analyse-Token, obwohl die Anmeldung tot ist.
        status = "critical"
        headline = t("Anmeldung abgelaufen ({namen}: keine gueltige Variante mehr) — der Bot sendet "
                     "den abgelaufenen Wert, private, 18+- und Abo-Lives bleiben damit "
                     "voraussichtlich zu. Eingeloggt neu exportieren.", namen=", ".join(login_tot))
    elif expired:
        status = "warning"
        headline = t("{zahl} Cookie(s) abgelaufen", zahl=len(expired))
    elif duplicate_domain_cookies:
        # BUG-FIX: das ist die neue, sichtbare Warnung für genau das Problem
        # das du gemeldet hast — "403 trotz aktuellem Cookie".
        status = "warning"
        headline = t("{namen} mehrfach unter verschiedenen Domains vorhanden — Bot kann den "
                     "falschen Wert wählen. cookies.txt bereinigen (alte Einträge löschen, "
                     "frisch exportieren).", namen=", ".join(duplicate_domain_cookies))
    elif oldest_expiry_days is not None and oldest_expiry_days < 7:
        status = "warning"
        headline = t("Kritischer Cookie läuft in {tage}d ab", tage=oldest_expiry_days)
    elif age_days and age_days > 30:
        status = "warning"
        headline = t("cookies.txt seit {tage}d nicht aktualisiert", tage=int(age_days))
    elif krumm:
        # Sichtbar machen, aber nur wenn sonst nichts ansteht: der Betreiber
        # soll wissen, dass sein Export kaputt war — sonst exportiert er beim
        # naechsten Mal wieder genauso, und die Reparatur bleibt Dauerzustand.
        status = "warning"
        headline = (t("cookies.txt war kein gueltiges Netscape-Format — "
                      "automatisch repariert (Backup: .bak)") if repariert else
                    t("cookies.txt ist kein gueltiges Netscape-Format und liess "
                      "sich nicht reparieren — sie wird nur notduerftig gelesen, "
                      "yt-dlp scheitert daran. Bitte neu exportieren."))
    else:
        status = "ok"
        headline = t("Cookies sehen gesund aus")

    return {
        "exists": True, "status": status, "headline": headline,
        "file_mtime": mtime, "file_age_days": round(age_days, 1) if age_days else None,
        "total": len(all_cookies),
        "expiring_soon": sorted(expiring_soon, key=lambda x: x["days_left"]),
        "expired": expired,
        "critical_present": critical_present,
        "critical_missing": critical_missing,
        # BH-4: kritische Namen, deren GESENDETER Wert abgelaufen ist — das
        # Deck faerbt sie unter „Vorhanden" rot statt gruen.
        "critical_expired": critical_expired,
        "oldest_expiry_days": oldest_expiry_days,
        "duplicate_domain_cookies": duplicate_domain_cookies,
        "repaired": krumm,
        "autorefresh": _KONF["autorefresh_info"](),
        "autofetch": _KONF["autofetch_info"](),
    }
