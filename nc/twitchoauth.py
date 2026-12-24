"""nc.twitchoauth — Twitch-OAuth ohne manuellen Token-Tanz.

WARUM DAS EXISTIERT:
Der EventSub-Follower-Zaehler brauchte bisher einen von Hand erzeugten
User-Token (TWITCH_EVENTSUB_TOKEN), der
  1. an die richtige Client-ID gebunden sein muss (haeufigste Fehlerquelle:
     Token vom Generator gehoert zu DESSEN Client-ID, nicht zur eigenen),
  2. den Scope moderator:read:followers tragen muss,
  3. nach ~60 Tagen ablaeuft und dann still den Zaehler einfrieren laesst.

Dieser Flow ersetzt das durch: EINMAL im Browser autorisieren, danach hat der
Bot einen Refresh-Token und erneuert den Access-Token selbst — dauerhaft. Der
Nutzer gibt nur Client-ID + Secret an; die Bindung ist automatisch korrekt,
weil die Autorisierung gegen genau diese App laeuft.

Zwei Teile:
  - authorize_url() / exchange_code(): der einmalige Browser-Flow.
  - access_token(): liefert zur Laufzeit einen gueltigen Access-Token, erneuert
    ihn per Refresh-Token, wenn er ablaeuft. Das ist das Gegenstueck zu
    _yt_access_token() fuer YouTube.

Der Refresh-Token wird in einer Datei unter RECORDINGS_DIR persistiert (die .env
kann zur Laufzeit nicht geschrieben werden). Nur der Refresh-Token, keine
Access-Token — die sind kurzlebig und werden nie gespeichert.
"""
import asyncio
import json
import logging
import hmac as _hmac
import os
import re
import threading
import time
import urllib.parse

from nc import fremdantwort as _nc_antwort   # v5.28: Fehlerstatus ist keine Aussage

log = logging.getLogger("TikTokBot")

# Scopes, die der Flow anfragt:
#   moderator:read:followers   — Follower-Zähler (EventSub)
#   chat:read / chat:edit       — AZRAEL liest UND schreibt im Twitch-Chat (IRC)
#   moderator:manage:banned_users — SENTINEL kann auf Twitch timeouten/bannen
#   moderator:manage:chat_messages — eine einzelne Chatzeile entfernen (v5.36)
# Ein Token trägt alle; damit deckt EINE Autorisierung Follower, Chat UND
# Moderation ab.
SCOPES = ["moderator:read:followers", "chat:read", "chat:edit",
          "moderator:manage:banned_users",
          # B142: erlaubt Titel + Kategorie (game_id) via Helix PATCH /channels
          "channel:manage:broadcast",
          # v4.2-W27: erlaubt POST /helix/clips — nur waehrend der Kanal
          # WIRKLICH live auf Twitch sendet (Create Clip schneidet aus der
          # laufenden Uebertragung, nimmt keine Datei entgegen). Eine VOR
          # dieser Version erteilte Autorisierung traegt den Scope nicht;
          # Twitch antwortet dann 401, bis einmal neu verbunden wird — siehe
          # create_clip().
          "clips:edit",
          # v5.36: eine einzelne Chatzeile entfernen. Alte Verbindungen tragen
          # ihn nicht; kann_loeschen() sagt es, statt jede Loeschung an einem
          # 401 scheitern zu lassen.
          "moderator:manage:chat_messages"]
AUTHORIZE = "https://id.twitch.tv/oauth2/authorize"
TOKEN = "https://id.twitch.tv/oauth2/token"
VALIDATE = "https://id.twitch.tv/oauth2/validate"

_state = {
    "store_path": None,
    "redirect_uri": "http://localhost:3000",
    "access": "",
    "access_exp": 0.0,
    "refresh": "",
    "csrf": "",
    "login": "",
    "scopes": None,          # was das Token wirklich traegt (None = noch unbekannt)
    "eigene_id": "",
}


def configure(store_path, redirect_uri=None):
    """Beim Start aufrufen: wo der Refresh-Token liegt, welche Redirect-URI gilt."""
    # v4.2-W9: absolut. bot.py reicht "recordings/..." herein, also relativ
    # zum Arbeitsverzeichnis — ein Start aus einem anderen Verzeichnis haette
    # den Store woanders gesucht und den Token stillschweigend verloren.
    _state["store_path"] = os.path.abspath(store_path) if store_path else store_path
    if redirect_uri:
        _state["redirect_uri"] = redirect_uri.strip()
    _load()


def _client():
    cid = (os.getenv("TWITCH_CLIENT_ID", "") or "").strip()
    csec = (os.getenv("TWITCH_CLIENT_SECRET", "") or "").strip()
    return cid, csec


def _load():
    p = _state.get("store_path")
    if not p or not os.path.exists(p):
        return
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        _state["refresh"] = (d.get("refresh_token") or "").strip()
    except Exception as e:
        log.debug("twitchoauth: Store nicht lesbar: %s", e)


def _save():
    """Die Verbindung sichern.

    v4.2-W9: _save schreibt nur eine VERBINDUNG, nie ihre Abwesenheit —
    dieselbe Regel wie in nc.ytoauth. Geloescht wird ueber forget(), und das
    entfernt die Datei. Sonst kann jeder beliebige Speichervorgang eine
    gueltige Verbindung ausloeschen, sobald der Speicher gerade leer ist.
    """
    p = _state.get("store_path")
    if not p:
        return
    if not (_state.get("refresh") or "").strip():
        log.debug("twitchoauth: _save ohne Refresh-Token uebersprungen "
                  "(Loeschen laeuft ueber forget())")
        return
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        # v5.12.1: eigener Name je Thread — _save laeuft jetzt im Thread, und
        # zwei gleichzeitige Laeufe haetten sich eine .tmp-Datei geteilt.
        tmp = "%s.%d.tmp" % (p, threading.get_ident())
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"refresh_token": _state["refresh"]}, f)
        os.replace(tmp, p)
        try:
            os.chmod(p, 0o600)     # Refresh-Token ist ein Geheimnis
        except OSError:
            pass
    except Exception as e:
        # v4.2-W9 auf error: ein ERROR-Log zeigt warning NIE (CLAUDE.md).
        # Genau so blieb "der Token wird nicht gespeichert" unsichtbar.
        log.error("twitchoauth: Store nicht schreibbar (%s) — die Verbindung "
                  "ueberlebt den naechsten Neustart NICHT: %s", p, e)


def forget():
    """Verbindung loesen: Refresh-Token verwerfen und Store LOESCHEN.

    v4.2-W9. Vorher gab es das hier nicht: access_token() setzte
    _state["refresh"]="" und rief _save(). Seit _save() nur noch Verbindungen
    schreibt, waere das ein Nichts-Tun — der tote Token bliebe auf der Platte
    liegen und kaeme beim naechsten Start zurueck. Genau der Fehler, der in
    nc.ytoauth jahrelang drinsteckte; hier wird er nicht wiederholt.
    """
    _state.update(refresh="", access="", access_exp=0.0, scopes=None, eigene_id="")
    p = _state.get("store_path")
    if p and os.path.exists(p):
        try:
            os.remove(p)
        except OSError as e:
            log.error("twitchoauth: Store nicht loeschbar (%s): %s", p, e)
    return True


def status():
    """Fuers Dashboard: was ist konfiguriert, ist der Flow abgeschlossen?"""
    cid, csec = _client()
    return {
        "has_client_id": bool(cid),
        "has_secret": bool(csec),
        "has_refresh": bool(_state["refresh"]),
        "ready": bool(cid and csec and _state["refresh"]),
        "redirect_uri": _state["redirect_uri"],
        "scopes": SCOPES,
        "loeschen": kann_loeschen(),
    }


def kann_loeschen():
    """Traegt das Token das Recht, eine Chatzeile zu entfernen? None = das hat
    Twitch noch nicht gesagt (vor dem ersten Token)."""
    s = _state["scopes"]
    return None if s is None else "moderator:manage:chat_messages" in s


def verwerfen():
    """v5.36: Twitch hat das laufende Token abgelehnt — das naechste kommt
    frisch per Refresh, auch wenn seine Uhr noch laeuft."""
    _state.update(access="", access_exp=0.0)


def authorize_url(csrf, redirect_uri=None):
    """Schritt 1: den Link, den der Nutzer im Browser oeffnet. csrf schuetzt vor
       untergeschobenen Codes (state-Parameter).

       redirect_uri: die Adresse, an die Twitch zurueckschickt. Standard ist der
       konfigurierte Wert, aber das Dashboard uebergibt hier die tatsaechliche
       eigene URL — sonst zeigt der Redirect auf localhost:3000 (= das Geraet mit
       dem Browser, nicht der Server, auf dem der Bot laeuft)."""
    cid, _ = _client()
    if not cid:
        return None
    _state["csrf"] = csrf
    ru = (redirect_uri or _state["redirect_uri"]).strip()
    _state["last_redirect"] = ru      # fuer den Token-Tausch merken (muss gleich sein)
    q = urllib.parse.urlencode({
        "client_id": cid,
        "redirect_uri": ru,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "state": csrf,
        "force_verify": "true",
    })
    return AUTHORIZE + "?" + q


async def exchange_code(code, state, aiohttp):
    """Schritt 2: den ?code aus dem Redirect gegen Access+Refresh tauschen.
       Gibt (ok, meldung) zurueck."""
    # v4.0-W118 (SEC): frueher `if state and _state["csrf"] and ...` — die
    # Pruefung fiel weg, sobald der Rueckruf GAR KEINEN state mitbrachte. Genau
    # das kann ein Angreifer: er baut den Callback-Aufruf selbst und laesst den
    # Parameter einfach weg. Damit war der CSRF-Schutz mit einem Handgriff
    # abschaltbar. Jetzt gilt: wurde ein state ausgegeben, MUSS er passen.
    # v4.2-W149: die W118-Fassung `if _state["csrf"] and state != …` liess
    # den Fall offen, dass GAR KEIN Flow laeuft (frischer Start, csrf leer):
    # dann galt jeder Code. Der Rueckruf ist ohne Anmeldung erreichbar —
    # ein Angreifer holt sich mit unserer oeffentlichen client_id einen Code
    # fuer SEIN Konto und ruft den Rueckruf damit auf; der Bot bindet sich an
    # das fremde Konto. Ausserdem war der state wiederverwendbar. Jetzt: ohne
    # ausgegebenen state kein Tausch, und jeder state gilt genau einmal.
    # Verbraucht wird er erst NACH dem Treffer (Codex #195): ein falscher
    # Aufruf des oeffentlichen Rueckrufs darf den laufenden Flow des
    # Betreibers nicht ungueltig machen.
    erwartet = _state["csrf"]
    if not erwartet or not _hmac.compare_digest(str(state or ""), erwartet):
        return False, "state fehlt oder stimmt nicht (CSRF) — Flow neu starten"
    _state["csrf"] = ""
    cid, csec = _client()
    if not (cid and csec):
        return False, "TWITCH_CLIENT_ID + TWITCH_CLIENT_SECRET fehlen"
    try:
        async with aiohttp.ClientSession() as s:
            async with s.post(TOKEN, data={
                    "client_id": cid, "client_secret": csec,
                    "code": code, "grant_type": "authorization_code",
                    # MUSS exakt die Redirect-URI aus dem authorize-Schritt sein,
                    # sonst lehnt Twitch mit "redirect mismatch" ab.
                    "redirect_uri": _state.get("last_redirect") or _state["redirect_uri"]},
                    timeout=aiohttp.ClientTimeout(total=15)) as r:
                j = await _nc_antwort.lesen(r)
    except Exception as e:
        return False, f"Netzwerkfehler: {e}"
    rt = j.get("refresh_token")
    at = j.get("access_token")
    if not rt:
        return False, "Twitch gab keinen Refresh-Token (%s)" % (_nc_antwort.grund(j) or "?")
    _state["refresh"] = rt
    _state["access"] = at or ""
    _state["access_exp"] = time.time() + _nc_antwort.dauer(j.get("expires_in")) - 120
    _state["eigene_id"] = ""           # es kann ein anderes Konto sein
    _rechte_merken(j)
    # v5.12.1: Dateizugriff im Thread — stand im Log 1,0 s auf dem Event-Loop.
    await asyncio.to_thread(_save)
    return True, "Twitch verbunden — Refresh-Token gespeichert, Follower-Zaehler aktiv"


async def login_name(aiohttp):
    """Der Login-Name des autorisierten Accounts (fuer den IRC-NICK beim Chat).
       Twitch verlangt, dass NICK = der Account ist, dem der Token gehoert.
       Gecacht, damit nicht jeder Reconnect eine Validate-Anfrage ausloest."""
    if _state.get("login"):
        return _state["login"]
    tok = await access_token(aiohttp)
    if not tok:
        return None
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(VALIDATE,
                             headers={"Authorization": "OAuth " + tok},
                             timeout=aiohttp.ClientTimeout(total=10)) as r:
                j = await _nc_antwort.objekt(r, "Twitch")
        _state["login"] = (j.get("login") or "").strip().lower()
        return _state["login"] or None
    except Exception as e:
        log.debug("twitchoauth: login_name-Fehler: %s", e)
        return None


async def _moderieren(aiohttp, methode, pfad, params, koerper=None):
    """Ein Helix-Moderationsaufruf. broadcaster = moderator = das verbundene
    Konto. -> (ok, grund)"""
    cid, _ = _client()
    tok = await access_token(aiohttp)
    if not (cid and tok):
        return False, "kein OAuth-Token"
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as s:
            hdr = {"Client-Id": cid, "Authorization": "Bearer " + tok}
            if not _state["eigene_id"]:
                _state["eigene_id"] = await _user_id(s, hdr) or ""
            eigene = _state["eigene_id"]
            if not eigene:
                return False, "der eigene Twitch-Name ist nicht auflösbar"
            login = params.pop("login", None)
            if login:
                ziel = await _user_id(s, hdr, login)
                if not ziel:
                    return False, "@%s gibt es auf Twitch nicht (mehr)" % login
                koerper["data"]["user_id"] = ziel
            async with s.request(methode, "https://api.twitch.tv/helix/moderation/" + pfad,
                                 params=dict(params, broadcaster_id=eigene, moderator_id=eigene),
                                 headers=hdr, json=koerper) as r:
                if r.status in (200, 201, 204):
                    return True, ""
                j = await _nc_antwort.lesen(r)
                return False, "Twitch %s: %s" % (r.status, _nc_antwort.grund(j) or "?")
    except Exception as e:
        return False, "%s: %s" % (type(e).__name__, e)


async def timeout_user(aiohttp, login, minutes, reason="", user_id=""):
    """SENTINEL-Timeout auf Twitch über die Helix-API. Braucht Scope
       moderator:manage:banned_users. Gibt (ok, meldung) zurück.

       user_id: aus dem Chat-Tag `user-id`. v5.36 — bis dahin wurde der
       ANZEIGENAME nachgeschlagen; bei koreanischen und japanischen Konten ist
       das nicht der Anmeldename, Helix antwortete 400, und genau diese Konten
       liessen sich nicht stummschalten. login nur ohne Kennung.
    """
    if not (user_id or login):
        return False, "weder Kennung noch Name des Nutzers"
    return await _moderieren(
        aiohttp, "POST", "bans", {} if user_id else {"login": login},
        {"data": {"user_id": str(user_id), "duration": max(1, min(int(minutes) * 60, 1209600)),
                  "reason": (reason or "")[:500]}})


async def loeschen(aiohttp, nachricht_id):
    """Eine Chatzeile entfernen. -> (ok, grund)

    OHNE message_id leert derselbe Aufruf den GANZEN Chat — deshalb der Riegel
    vor allem anderen."""
    if not re.fullmatch(r"[0-9A-Za-z-]{8,64}", str(nachricht_id or "")):
        return False, "keine gueltige Nachrichten-Kennung"
    return await _moderieren(aiohttp, "DELETE", "chat", {"message_id": str(nachricht_id)})


async def _user_id(session, hdr, login=None):
    """Die Twitch-ID zu einem Namen, ohne Namen die des Token-Inhabers (B142).
    None heisst: diesen Namen gibt es nicht. Jede Ablehnung wirft ApiFehler.

    v5.28: hier stand `except Exception: return None` — ein abgelaufener Token
    (401) und ein Ratenlimit (429) hiessen damit „User-ID nicht auflösbar", und
    der Betreiber suchte beim Namen statt bei der Verbindung."""
    async with session.get("https://api.twitch.tv/helix/users",
                           params={"login": login} if login else None, headers=hdr,
                           timeout=session._timeout) as r:
        j = await _nc_antwort.objekt(r, "Twitch")
    d = j.get("data") or []
    return d[0]["id"] if d else None


def _rechte_merken(j):
    """Die Rechte aus der Token-Antwort ("scope": [...])."""
    s = j.get("scope")
    if isinstance(s, (list, str)):
        _state["scopes"] = frozenset(s.split() if isinstance(s, str) else map(str, s))


async def access_token(aiohttp):
    """Zur Laufzeit: gueltiger Access-Token, bei Bedarf per Refresh erneuert.
       None, wenn nichts konfiguriert ist. Gegenstueck zu _yt_access_token()."""
    now = time.time()
    if _state["access"] and now < _state["access_exp"]:
        return _state["access"]
    cid, csec = _client()
    rt = _state["refresh"]
    if not (cid and csec and rt):
        return None
    try:
        async with aiohttp.ClientSession() as s:
            async with s.post(TOKEN, data={
                    "client_id": cid, "client_secret": csec,
                    "refresh_token": rt, "grant_type": "refresh_token"},
                    timeout=aiohttp.ClientTimeout(total=15)) as r:
                _status = r.status
                j = await _nc_antwort.lesen(r)
    except Exception as e:
        log.warning("twitchoauth: Refresh-Netzwerkfehler: %s", e)
        return None
    at = j.get("access_token")
    if not at:
        # v4.2-W9: NUR loeschen, wenn Twitch den Token wirklich ablehnt.
        #
        # Vorher flog der Refresh-Token bei jedem ausbleibenden Access-Token
        # raus — also auch bei einem 500er von Twitch, einem Wartungsfenster
        # oder einer Antwort, die sich nicht als JSON lesen liess. Ein
        # Schluckauf auf Twitchs Seite kostete damit die gespeicherte
        # Verbindung, und der Betreiber musste neu autorisieren, obwohl an
        # seinem Token nie etwas falsch war.
        #
        # Tot ist ein Grant nur bei 400/401 mit ausdruecklicher Ablehnung.
        # Alles andere ist eine Stoerung: dann behalten wir den Token und
        # versuchen es beim naechsten Mal wieder.
        _grund = str(j.get("message", j.get("error", "?")))
        _tot = (_status in (400, 401)
                and ("invalid" in _grund.lower() or "expired" in _grund.lower()
                     or j.get("error") == "invalid_grant"))
        if not _tot:
            log.warning("twitchoauth: Refresh vorerst fehlgeschlagen "
                        "(HTTP %s, %s) — Token BLEIBT, naechster Versuch "
                        "spaeter", _status, _grund)
            return None
        log.error("twitchoauth: Refresh-Token abgelehnt (HTTP %s, %s) — "
                  "Verbindung geloest, im Dashboard neu autorisieren",
                  _status, _grund)
        forget()
        return None
    _state["access"] = at
    _state["access_exp"] = now + _nc_antwort.dauer(j.get("expires_in")) - 120
    _rechte_merken(j)
    # Twitch rotiert den Refresh-Token bei jedem Refresh mit
    if j.get("refresh_token"):
        _state["refresh"] = j["refresh_token"]
        # v5.12.1: Dateizugriff im Thread — stand im Log 1,0 s auf dem Event-Loop.
        await asyncio.to_thread(_save)
    return at


async def search_category(aiohttp, query):
    """B142: Twitch-Kategorie (Spiel/IRL) per Name suchen → (game_id, name) oder
       (None, None). Nutzt Helix /search/categories; nimmt bevorzugt einen
       exakten (case-insensitiven) Namenstreffer, sonst den ersten Treffer."""
    q = (query or "").strip()
    if not q:
        return None, None
    tok = await access_token(aiohttp)
    cid, _ = _client()
    if not (tok and cid):
        return None, None
    hdr = {"Authorization": f"Bearer {tok}", "Client-Id": cid}
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get("https://api.twitch.tv/helix/search/categories",
                             params={"query": q, "first": 20}, headers=hdr,
                             timeout=aiohttp.ClientTimeout(total=15)) as r:
                j = await _nc_antwort.objekt(r, "Twitch")
        data = j.get("data") or []
        if not data:
            return None, None
        exact = next((d for d in data
                      if (d.get("name") or "").strip().lower() == q.lower()), None)
        pick = exact or data[0]
        return pick.get("id"), pick.get("name")
    except Exception as e:
        log.warning("Twitch-Kategorie „%s\" nicht nachschlagbar: %s", q, e)   # je Klick einmal
        return None, None


async def update_channel(aiohttp, title=None, game_id=None):
    """B142: Titel und/oder Kategorie (game_id) des eigenen Kanals setzen via
       Helix PATCH /channels. Braucht Scope channel:manage:broadcast — wurde er
       vor dieser Version autorisiert, fehlt er und Twitch antwortet 401; dann
       im Dashboard einmal neu verbinden. Rueckgabe (ok, err)."""
    tok = await access_token(aiohttp)
    cid, _ = _client()
    if not (tok and cid):
        return False, "kein Token"
    hdr = {"Authorization": f"Bearer {tok}", "Client-Id": cid,
           "Content-Type": "application/json"}
    body = {}
    if title is not None:
        body["title"] = str(title)[:140]
    if game_id:
        body["game_id"] = str(game_id)
    if not body:
        return False, "nichts zu ändern"
    try:
        async with aiohttp.ClientSession() as s:
            bid = await _user_id(s, hdr)
            if not bid:
                return False, "broadcaster_id nicht auflösbar"
            async with s.patch("https://api.twitch.tv/helix/channels",
                               params={"broadcaster_id": bid},
                               json=body, headers=hdr,
                               timeout=aiohttp.ClientTimeout(total=15)) as r:
                if r.status == 204:
                    return True, None
                txt = (await r.text())[:200]
                if r.status == 401:
                    return False, "401 — Scope channel:manage:broadcast fehlt, Twitch neu verbinden"
                return False, f"HTTP {r.status}: {txt}"
    except Exception as e:
        return False, str(e)


async def create_clip(aiohttp):
    """v4.2-W27: schneidet einen Clip aus der GERADE LAUFENDEN Twitch-
    Übertragung — Helix POST /clips, Scope clips:edit.

    ANDERS ALS ein Datei-Upload: Twitch nimmt keine Videodatei entgegen, es
    kapselt die letzten Sekunden der eigenen, live sendenden Übertragung. Ist
    der Kanal gerade nicht live auf Twitch (kein aktiver Restream dorthin),
    lehnt Twitch ab — der Aufrufer bekommt das als (False, Fehlertext)
    zurück, nie als Absturz.

    Die Erstellung ist bei Twitch selbst ASYNCHRON: der Rückgabewert enthält
    eine `edit_url`, der fertige Clip kann aber noch ein paar Sekunden
    brauchen, bis er wirklich abspielbar ist. Rückgabe (ok, wert) — wert ist
    bei Erfolg die edit_url, sonst ein Fehlertext.
    """
    tok = await access_token(aiohttp)
    cid, _ = _client()
    if not (tok and cid):
        return False, "kein Token"
    hdr = {"Authorization": f"Bearer {tok}", "Client-Id": cid}
    try:
        async with aiohttp.ClientSession() as s:
            bid = await _user_id(s, hdr)
            if not bid:
                return False, "broadcaster_id nicht auflösbar"
            async with s.post("https://api.twitch.tv/helix/clips",
                              params={"broadcaster_id": bid},
                              headers=hdr,
                              timeout=aiohttp.ClientTimeout(total=15)) as r:
                if r.status in (200, 202):
                    j = await r.json(content_type=None)
                    data = j.get("data") or []
                    if not data:
                        return False, "Twitch meldet Erfolg ohne Clip-Daten"
                    return True, data[0].get("edit_url") or data[0].get("id")
                txt = (await r.text())[:200]
                if r.status == 401:
                    return False, "401 — Scope clips:edit fehlt, Twitch neu verbinden"
                if r.status == 404:
                    return False, "404 — Kanal ist gerade nicht live auf Twitch"
                return False, f"HTTP {r.status}: {txt}"
    except Exception as e:
        return False, str(e)
