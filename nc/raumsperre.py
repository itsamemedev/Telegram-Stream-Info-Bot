"""nc.raumsperre — v5.4-W195: WARUM ein Raum live ist, aber keine Adresse hat (bot-frei).

DER BEFUND (Betreiber, 12.11.)
  `api-live/user/room` meldet `status=2` ohne `stream_data`, yt-dlp sagt
  „The channel is not currently live", und der Bot riet „Abo-Live oder
  Sitzung/IP". Eine Abfrage von `webcast/room/info` mit derselben room_id
  sagte es woertlich:

      status_code: 4003110   data: {"prompts": ...}

  4003110 ist TikToks Code fuer ein altersbeschraenktes Live (18+): die
  Adresse gibt es nur mit der Anmeldung eines altersbestaetigten Kontos.
  TikTokLive fuehrt denselben Code als AgeRestrictedError. Weder die
  Abo-Erkennung noch yt-dlp konnten das sagen — yt-dlp macht aus jedem
  Status ausser 2 ein „nicht live". Dazu stand in der Cookie-Datei des
  Betreibers kein sessionid, nur die Gast-Tokens des Auto-Bezugs.

DIE REGEL
  Fragen, wo die Antwort steht: einmal `webcast/room/info` je Raum, und das
  nur im Zweig „live ohne Adresse" und hoechstens alle RUHE_S je Raum. Die
  Deutung hier, die Anfrage beim Aufrufer (er hat Sitzung, Proxy, Cookies).

PRIVATE LIVES (v5.42-W30, Betreiber am 31.12.: „der bot findet private tiktok
streams der angelegten User nicht")
  Ein privates Konto beantwortet `api-live/user/room` jedem, der ihm nicht folgt,
  mit einer leeren Huelle: status 4, kein Raum, kein Titel. Der Bot las daraus ein
  sicheres „offline". Der Raum-Server ist ehrlicher: `room/info_by_user` nennt
  30003, wenn nichts laeuft (gemessen an 195 von 207 Namen und an privaten Konten), und fuer
  einen laufenden, aber gesperrten Raum einen eigenen Code. Die Codes stehen in
  TikToks eigenem Web-Player; ein laufendes privates Live liess sich ohne
  zugelassenes Konto nicht messen — dafuer gibt es tools/zugang_mess.py.

  Umgangen wird nichts: hinein kommt der Bot nur mit der Anmeldung eines Kontos,
  das der Streamer zugelassen hat.
"""

import os
import re
import time

from nc.abo import room_is_abo

URL = "https://webcast.tiktok.com/webcast/room/info/"
URL_KONTO = "https://webcast.tiktok.com/webcast/room/info_by_user/"
RUHE_S = 600            # je Raum hoechstens alle 10 min fragen
NACHSEHEN_S = 120       # je oeffentlichem Konto, das „offline" sagt (Live nur fuer Freunde)
AB18 = 4003110
ZU_ENDE = 30003         # „room has finished"

# TikToks Codes fuer einen Raum, der laeuft, aber nicht fuer uns.
GRUND = {AB18: "ab18",
         4003043: "privat",                         # keine Berechtigung fuer diesen Raum
         30006: "privat",                           # privates Konto, dem wir nicht folgen
         4003135: "abo", 4003072: "bezahlt",
         4003157: "region", 4003160: "region"}
# Laeuft ebenfalls, den Grund nennen wir nicht: eingeschraenkter Modus, Verkaufs-Lives.
_LAEUFT = frozenset(GRUND) | {4003175, 4003176, 4003182, 4003185, 4003186}
NUR_ZUGELASSENE = "privat"
ZU = ("privat", "abo", "bezahlt")                   # ohne Berechtigung gibt es keine Adresse

SCHALTER = "private_lives"                          # app_config: {"aufnehmen": bool}
LAUFENDE = "private_lives_laufend"                  # app_config: Liste der Namen, s. private()

_STAND = {}             # name -> {"raum": str, "lage": str, "code": int|None, "zeit": float}
_SICHT = {}             # name -> True (nur fuer Zugelassene) | False (fuer alle)
_GEFRAGT = {}           # raum oder "@name" -> monotonic
_NUR_KONTO = set()      # Namen, deren Live allein der Raum-Server kennt


def _name(n):
    return (n or "").lstrip("@").lower()


def faellig(raum, jetzt=None, ruhe_s=RUHE_S) -> bool:
    """Soll fuer diesen Raum jetzt gefragt werden? Stempelt sofort — zwei
    gleichzeitige Aufloesungen fragen sonst beide (dieselbe Falle wie der
    Live-Cache vor W103)."""
    if not raum:
        return False
    jetzt = time.monotonic() if jetzt is None else jetzt
    if jetzt - _GEFRAGT.get(raum, -1e9) < ruhe_s:
        return False
    _GEFRAGT[raum] = jetzt
    if len(_GEFRAGT) > 2000:
        for r in sorted(_GEFRAGT, key=_GEFRAGT.get)[:1000]:
            del _GEFRAGT[r]
    return True


def konto_faellig(name, jetzt=None) -> bool:
    """Dasselbe je Konto, fuer die Frage „wirklich offline?". Kennt allein der
    Raum-Server dieses Live, wird jedes Mal gefragt — sonst waere der Nutzer
    zwischen zwei Fragen offline."""
    return nur_konto(name) or faellig("@" + _name(name), jetzt, NACHSEHEN_S)


def nur_konto(name) -> bool:
    return _name(name) in _NUR_KONTO


def nur_konto_merken(name, live):
    (_NUR_KONTO.add if live else _NUR_KONTO.discard)(_name(name))


def noch_einmal(raum):
    """Die Frage kam nicht durch — beim naechsten Mal wieder stellen."""
    _GEFRAGT.pop(raum, None)


def deuten(antwort) -> tuple:
    """Antwort von webcast/room/info -> (lage, code).

    lage: "ab18"          4003110 — Anmeldung eines altersbestaetigten Kontos noetig
          "privat", "abo", "bezahlt", "region"   s. GRUND
          "offen"         status_code 0 und eine stream_url — der Raum gibt sie her
          "ohne_adresse"  status_code 0, aber keine stream_url
          "fehler"        ein anderer Code (steht in `code`)
          "unlesbar"      keine erkennbare Antwort"""
    if not isinstance(antwort, dict):
        return "unlesbar", None
    code = antwort.get("status_code")
    if not isinstance(code, int):
        return "unlesbar", None
    if code != 0:
        return GRUND.get(code, "fehler"), code
    daten = antwort.get("data") if isinstance(antwort.get("data"), dict) else {}
    return ("offen" if daten.get("stream_url") else "ohne_adresse"), code


def nur_zugelassene(antwort):
    """Wer darf diesen Raum sehen? True: nur, wen der Streamer zulaesst. False: alle.
    None: das steht nicht in der Antwort."""
    lage, code = deuten(antwort)
    if lage == NUR_ZUGELASSENE:
        return True
    if code is None:
        return None                       # unlesbar — nicht raten
    d = antwort.get("data") if isinstance(antwort.get("data"), dict) else {}
    if room_is_abo(d):
        return False                      # Abo-Live: eigene Regeln (nc/abo.py), nicht „privat"
    besitzer = d.get("owner") if isinstance(d.get("owner"), dict) else {}
    bezahlt = d.get("paid_event") if isinstance(d.get("paid_event"), dict) else {}
    return any(bool(w) for w in (d.get("visible_scope_type"), d.get("secret_room_access"),
                                 d.get("is_gated_room"), besitzer.get("secret"),
                                 bezahlt.get("paid_type")))


def konto_deuten(antwort) -> tuple:
    """Antwort von webcast/room/info_by_user -> (sendet, lage, code, raum).
    sendet: True | False | None — None heisst: sagt nichts, also nichts daraus machen.

    „Sendet, aber gesperrt" gilt nur fuer Codes, die es ohne laufenden Raum nicht
    gibt. Alles Fremde bleibt unbekannt: ein erfundenes LIVE waere eine Meldung."""
    lage, code = deuten(antwort)
    if code == ZU_ENDE:
        return False, "", code, ""
    if code in _LAEUFT:
        return True, lage, code, ""
    d = antwort.get("data") if code == 0 and isinstance(antwort.get("data"), dict) else {}
    raum = str(d.get("id_str") or d.get("id") or "")
    return {2: True, 4: False}.get(d.get("status")), lage, code, raum


def merken(name, raum, lage, code, jetzt=None):
    _STAND[_name(name)] = {"raum": raum, "lage": lage, "code": code,
                           "zeit": time.time() if jetzt is None else jetzt}
    if lage == NUR_ZUGELASSENE:
        sicht_merken(name, True)


def sicht_merken(name, nur_zugelassene_):
    if nur_zugelassene_ is not None:
        _SICHT[_name(name)] = bool(nur_zugelassene_)


def privat(name) -> bool:
    """Ist das laufende Live nur fuer Zugelassene?"""
    return _SICHT.get(_name(name)) is True


def private() -> list:
    """Die Namen, deren laufendes Live nur Zugelassene sehen. Der Bot speichert sie:
    nach einem Neustart steht in der Datenbank „live", und bis zur ersten Pruefung
    stuende der Name sonst in der Live-Liste auf Discord."""
    return sorted(n for n, zu in list(_SICHT.items()) if zu)


def laden(namen):
    """Die gespeicherten Namen nach dem Start. Was die erste Pruefung sagt, gilt mehr."""
    for n in namen if isinstance(namen, list) else ():
        if isinstance(n, str):
            _SICHT.setdefault(_name(n), True)


def umbenennen(alt, neu):
    if privat(alt):
        sicht_merken(neu, True)


def sicht_offen(name) -> bool:
    """Wissen wir noch nicht, wer dieses Live sehen darf?"""
    return _name(name) not in _SICHT


def verschlossen(name) -> bool:
    """Laeuft, und ohne Berechtigung gibt es keine Adresse. Dann sind Live-Seite,
    yt-dlp und Recorder vergebliche Muehe."""
    return (_STAND.get(_name(name)) or {}).get("lage") in ZU


def lage(name):
    """Letzte Deutung fuer diesen Nutzer oder None."""
    return _STAND.get(_name(name))


def offen(name):
    """Eine Adresse ist da: was vorher zu war, ist es nicht mehr."""
    _STAND.pop(_name(name), None)


def behalten(namen):
    """Alles ausser diesen Namen verwerfen."""
    halten = {_name(n) for n in namen}
    for stand in (_STAND, _SICHT):
        for k in [k for k in list(stand) if k not in halten]:
            stand.pop(k, None)
    _NUR_KONTO.intersection_update(halten)


def vergessen(name):
    """Neues Live, neue Lage — sonst haengt ein altes 18+ am naechsten Raum."""
    _STAND.pop(_name(name), None)
    _SICHT.pop(_name(name), None)
    _NUR_KONTO.discard(_name(name))


_ZUGANG = {
    "abo": "TikTok zeigt dieses Live nur Abonnenten (Code %s). Hinein kommt der Bot nur mit den "
           "Cookies eines Kontos, das diesen Streamer abonniert hat.",
    "bezahlt": "Dieses Live kostet Eintritt (Code %s). Hinein kommt der Bot nur mit den Cookies "
               "eines Kontos, das bezahlt hat.",
    "region": "TikTok sperrt dieses Live fuer die Region dieser Adresse (Code %s). Abhilfe: "
              "RECORD_PROXY mit einem Ausgang in einer anderen Region."}


def text(eintrag, hat_login) -> str:
    """Der Satz fuer Log und Telegram — mit Abhilfe, oder '' ohne Befund."""
    if not eintrag:
        return ""
    if eintrag["lage"] == "ab18":
        if not hat_login:
            return ("TikTok meldet 18+ (Code 4003110), und die Cookie-Datei traegt keine gueltige "
                    "Anmeldung (kein sessionid, oder er ist abgelaufen). Abhilfe: Cookies eines eingeloggten, "
                    "altersbestaetigten Kontos hinterlegen — /cookies in Telegram nennt die Wege.")
        return ("TikTok meldet 18+ (Code 4003110), obwohl ein sessionid hinterlegt ist: das "
                "Konto ist nicht altersbestaetigt, oder die Anmeldung ist abgelaufen. "
                "Abhilfe: im Browser mit diesem Konto ein 18+-Live oeffnen und neu exportieren.")
    if eintrag["lage"] == "privat":
        return ("Dieses Live ist privat%s: TikTok zeigt es nur Zuschauern, die der "
                "Streamer zugelassen hat. %s" % (
                    " (Code %s)" % eintrag["code"] if eintrag["code"] else "", (
                    "Das TikTok-Konto in der Cookie-Datei gehoert nicht dazu. Abhilfe: dem "
                    "Streamer damit folgen und warten, bis er die Anfrage annimmt."
                    if hat_login else
                    "Der Bot ist bei TikTok nicht angemeldet (kein sessionid, oder er ist abgelaufen). Abhilfe: Cookies "
                    "eines Kontos hinterlegen, dem der Streamer das Folgen erlaubt hat — "
                    "/cookies in Telegram nennt die Wege.")))
    if eintrag["lage"] in _ZUGANG:
        return _ZUGANG[eintrag["lage"]] % eintrag["code"]
    if eintrag["lage"] == "fehler":
        return "webcast/room/info antwortet mit Code %s." % eintrag["code"]
    return ""


def _t(text):
    """Markiert Benutzertext fuer tools/i18n_extract.py."""
    return text


_KURZ = {
    "abo": _t("Nur für Abonnenten."),
    "bezahlt": _t("Nur mit Eintrittskarte."),
    "ab18": _t("Ab 18. Dafür braucht der Bot ein altersbestätigtes TikTok-Konto."),
    "region": _t("In der Region dieses Servers gesperrt.")}


def kurz(name, angemeldet) -> str:
    """Eine kurze Zeile fuer Deck, /live und /tracklist, uebersetzbar; '' = nichts zu sagen."""
    grund = (_STAND.get(_name(name)) or {}).get("lage")
    if privat(name):
        if grund != NUR_ZUGELASSENE:
            return _t("Nur für zugelassene Zuschauer. Der Bot hat Zugang.")
        if angemeldet:
            return _t("Nur für zugelassene Zuschauer. Das TikTok-Konto des Bots gehört nicht dazu.")
        return _t("Nur für zugelassene Zuschauer. Der Bot ist bei TikTok nicht angemeldet.")
    return _KURZ.get(grund, "")


def art(name) -> str:
    """"privat" | "abo" | "bezahlt" | "" — fuer die Meldung und die Liste im Deck."""
    grund = (_STAND.get(_name(name)) or {}).get("lage")
    return "privat" if privat(name) else grund if grund in ZU else ""


def folge(name, aufnehmen) -> str:
    """Was der Bot mit einem solchen Live macht — der zweite Satz der Meldung."""
    if art(name) == "bezahlt":
        return _t("Hinein kommt der Bot nur mit den Cookies eines TikTok-Kontos, das bezahlt hat: "
                  "/cookies")
    if verschlossen(name):
        return _t("Zum Mitschneiden braucht der Bot die Cookies eines TikTok-Kontos, dem der "
                  "Streamer das Folgen erlaubt hat: /cookies")
    if aufnehmen:
        return _t("Die Aufnahme startet. Restream und Discord bleiben aus.")
    return _t("Der Bot nimmt es nicht auf: private Aufnahmen sind im Deck ausgeschaltet "
              "(Eingeschränkte Lives).")


def snapshot() -> dict:
    """Wer gerade aus welchem Grund verschlossen ist."""
    return {n: {"lage": e["lage"], "code": e["code"]} for n, e in list(_STAND.items())}


# ── Aufnahmen privater Lives ──────────────────────────────────────────────
# Der Vermerk steht im Dateinamen, hinter der Uhrzeit: er muss einen Neustart und
# die Warteschlange ueberleben, und ein Nutzer darf „max_privat" heissen.

DATEI_ZUSATZ = "_privat"
# …_20261231_201500_privat (Aufnahme) und …_20261231T2015_privat (Sitzung, v5.43)
_PRIVATE_DATEI = re.compile(r"_[0-9]{8}(?:_[0-9]{6}|T[0-9]{4})" + DATEI_ZUSATZ
                            + r"(?![A-Za-z0-9])")


def dateizusatz(name) -> str:
    return DATEI_ZUSATZ if privat(name) else ""


def privat_datei(pfad) -> bool:
    """Aufnahme eines privaten Lives? Solche Dateien gehen nie nach Discord."""
    return bool(_PRIVATE_DATEI.search(os.path.basename(pfad or "")))
