"""nc.tiktokkonto — v5.42-W30: ist der Bot bei TikTok angemeldet, und als wer? (bot-frei)

Private Lives, Abo-Lives und 18+ gibt TikTok nur angemeldeten Konten. Ob eine
Anmeldung da ist, las der Bot bisher an der Cookie-Datei ab: steht ein sessionid
darin, gilt sie. Eine laengst widerrufene Sitzung sah damit aus wie eine gueltige,
und „der Bot findet es nicht" hatte keinen Grund.

`passport/web/account/info` beantwortet die Frage. Gemessen: ohne Anmeldung und mit
einem erfundenen sessionid kommt HTTP 200 mit `message: error` und error_code 13
(session_expired). Mit einer gueltigen kommt `message: success` und `data.username`.

Hier stehen Deutung und Stand; gefragt wird im Bot, mit seinen Cookies.
"""

import time

from nc import cookies, liveabfrage, meldetakt

URL = "https://www.tiktok.com/passport/web/account/info/"
FRISCH_S = 3600
ABGELAUFEN = 13

# lage: "da" | "abgelaufen" | "keine" (kein sessionid) | None (noch nicht gefragt)
_STAND = {"lage": None, "name": "", "am": meldetakt.NIE, "marke": None}


def deuten(text) -> tuple:
    """Antwort -> ("da", name) | ("abgelaufen", "") | (None, "") — None: keine Auskunft."""
    d = liveabfrage.lesen(text)           # Captcha-Seite, leere Antwort: {}
    daten = d.get("data") if isinstance(d.get("data"), dict) else {}
    name = daten.get("username")
    if d.get("message") == "success" and isinstance(name, str) and name:
        return "da", name
    return ("abgelaufen" if daten.get("error_code") == ABGELAUFEN else None), ""


def marke(jar):
    """Woran man eine neue Anmeldung erkennt, ohne sie aufzuheben."""
    return hash(tuple(str(jar.get(n) or "") for n in cookies.LOGIN_NAMEN))


def faellig(jar, jetzt=None) -> bool:
    """Neu fragen? Bei anderen Cookies sofort, sonst einmal je Stunde. Ohne sessionid
    gibt es nichts zu fragen."""
    jetzt = time.monotonic() if jetzt is None else jetzt
    if not cookies.hat_login(jar):
        _STAND.update(lage="keine", name="", am=meldetakt.NIE, marke=None)
        return False
    return _STAND["marke"] != marke(jar) or jetzt - _STAND["am"] >= FRISCH_S


def merken(jar, lage, name, jetzt=None) -> bool:
    """Ergebnis eintragen. -> True, wenn sich die Lage geaendert hat. Ohne Auskunft
    bleibt der alte Stand, solange es dieselbe Anmeldung ist."""
    neu = marke(jar)
    if lage is None and _STAND["marke"] == neu:
        return False
    vorher = (_STAND["lage"], _STAND["name"])
    jetzt = time.monotonic() if jetzt is None else jetzt
    _STAND.update(lage=lage, name=name, marke=neu,
                  am=jetzt if lage else jetzt - FRISCH_S + 300)     # keine Auskunft: bald wieder
    return vorher != (lage, name)


def angemeldet() -> bool:
    return _STAND["lage"] == "da"


def _t(text):
    """Markiert Benutzertext fuer tools/i18n_extract.py."""
    return text


TEXT = {
    "da": _t("angemeldet"),
    "abgelaufen": _t("Anmeldung abgelaufen. Private Lives, Abo-Lives und 18+ bleiben zu, bis "
                     "neue Cookies eines eingeloggten Kontos da sind."),
    "keine": _t("nicht angemeldet. Private Lives, Abo-Lives und 18+ bleiben zu. Dafür braucht der "
                "Bot die Cookies eines eingeloggten Kontos."),
    None: _t("noch nicht geprüft")}


def auskunft() -> dict:
    """Fuer Deck und Telegram. `text` ist der deutsche Schluessel."""
    return {"lage": _STAND["lage"], "name": _STAND["name"], "text": TEXT[_STAND["lage"]]}
