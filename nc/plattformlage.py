"""nc.plattformlage — v5.14: klappt auf Kick, Twitch UND YouTube, was klappen soll?

DER ANLASS (03.12.)
  Seit v5.14 setzt der Living-Title den Titel auf allen drei Plattformen, und
  die Zuschauerzahl kommt von allen dreien. Beides geht ueber fremde APIs mit
  eigenen Rechten und Kontingenten: Twitch verlangt den Scope
  channel:manage:broadcast (wer vor B142 verbunden hat, hat ihn nicht), und
  YouTube sperrt bis Mitternacht, wenn das Tageskontingent leer ist. Bis
  dahin scheiterte das still — ein Titel, der nie ankommt, sieht im Deck aus
  wie ein Thema ohne Wechsel.

DIE FOLGE
  Je (Art, Plattform) zaehlt eine Folge von Fehlschlaegen; ein Erfolg setzt
  sie zurueck. Ab FOLGE_AB in Folge ist es ein Befund mit Grund UND Abhilfe —
  ein einzelner Fehlschlag ist ein Netzhaenger, kein Zustand. Was keine
  Stoerung ist („kein aktiver YouTube-Broadcast": dort wird gerade nicht
  gesendet), zaehlt der Aufrufer gar nicht erst.

Bot-frei, ohne Uhr: die Zeit kommt vom Aufrufer.
"""

import threading

ARTEN = ("titel", "zuschauer")
FOLGE_AB = 3
_FOLGE = {}          # (art, plattform) -> [anzahl, grund, seit]
_SPERRE = threading.Lock()

_NAME = {"kick": "Kick", "twitch": "Twitch", "youtube": "YouTube"}
_ART = {"titel": "Titel", "zuschauer": "Zuschauerzahl"}


def abhilfe(plattform, grund) -> str:
    """Der Handgriff zum Grund — „HTTP 401" allein hilft niemandem (W81)."""
    g = str(grund or "").lower()
    if plattform == "twitch" and ("401" in g or "403" in g or "scope" in g or "kein token" in g):
        return ("im Deck „Twitch verbinden“ erneut klicken — der Scope "
                "channel:manage:broadcast fehlt in alten Verbindungen")
    if plattform == "youtube" and ("quota" in g or "kontingent" in g):
        return ("YouTube-Tageskontingent erschoepft (Reset um Mitternacht pazifischer Zeit) — "
                "LIVING_TITLE_YOUTUBE_ABSTAND_S und ZUSCHAUER_TAKT_YOUTUBE_S erhoehen")
    if plattform == "youtube" and ("oauth" in g or "401" in g or "invalid_grant" in g):
        return "im Deck „YouTube verbinden“ erneut klicken (Token abgelaufen oder widerrufen)"
    if plattform == "kick" and ("401" in g or "403" in g or "token" in g):
        return "Kick-OAuth im Deck neu verbinden (Scope channel:write)"
    if "timeout" in g or "zeitueberschreitung" in g:
        return "die API antwortet nicht — Netz/Tunnel pruefen (/api/tunnel/status)"
    return "Grund oben; der naechste Versuch laeuft von selbst"


def abhilfe_moderation(plattform, grund) -> str:
    """Der Handgriff, wenn eine Auszeit oder eine Loeschung nicht greift.
    Eigene Liste: die Titel-Rechte aus abhilfe() helfen hier niemandem."""
    g = str(grund or "").lower()
    if "token" in g or "401" in g or "403" in g or "scope" in g:
        return {"kick": "Kick im Deck neu verbinden (Rechte moderation:ban und "
                        "moderation:chat_message:manage) — das Konto muss Inhaber oder "
                        "Moderator des Kanals sein",
                "twitch": "im Deck „Twitch verbinden“ erneut klicken (Rechte "
                          "moderator:manage:banned_users und moderator:manage:chat_messages)",
                }.get(plattform) or abhilfe(plattform, grund)
    return abhilfe(plattform, grund)


def fehler(art, plattform, grund, jetzt) -> int:
    """Einen Fehlschlag zaehlen. -> Laenge der Folge."""
    with _SPERRE:
        f = _FOLGE.setdefault((art, plattform), [0, "", float(jetzt)])
        if f[0] == 0:
            f[2] = float(jetzt)
        f[0] += 1
        f[1] = str(grund or "unbekannt")[:160]
        return f[0]


def erfolg(art, plattform) -> None:
    with _SPERRE:
        _FOLGE.pop((art, plattform), None)


def befunde(jetzt, folge_ab=FOLGE_AB) -> list:
    """-> [(schwere, plattform, text)] fuer jede Folge ab `folge_ab`."""
    with _SPERRE:
        stand = sorted(_FOLGE.items())
    aus = []
    for (art, p), (n, grund, seit) in stand:
        if n < folge_ab:
            continue
        minuten = max(0, int((float(jetzt) - seit) // 60))
        aus.append(("warn", p, "%s: %s scheitert seit %d Versuchen (%d min) — %s. Abhilfe: %s"
                    % (_NAME.get(p, p), _ART.get(art, art), n, minuten, grund,
                       abhilfe(p, grund))))
    return aus


def leeren() -> None:
    with _SPERRE:
        _FOLGE.clear()
