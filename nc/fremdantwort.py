"""nc.fremdantwort — die Antwort einer fremden API lesen, ohne sie misszuverstehen. (bot-frei)

v5.28. Zwei Fehlerbilder, gefunden mit 57 kaputten Antworten gegen jede
Funktion, die mit Twitch, YouTube und Kick spricht:

**Ein Fehlerstatus wurde als Aussage gelesen.** `j.get("data") or []` auf einer
429 ist leer, und leer hiess „nicht live, 0 Zuschauer". Der Plattform-Waechter
zaehlt Fehler — hier kam keiner an, das Deck zeigte einen ruhigen Kanal, waehrend
die Schnittstelle abwies. `objekt()` wirft stattdessen, mit Dienst, Status und
dem Wortlaut der Gegenseite.

**Der Fehlerpfad selbst stuerzte.** Ein 502 traegt HTML oder gar nichts;
`json()` liefert dann None oder wirft, und das folgende `j.get(...)` stand
ausserhalb des `try`. `lesen()` gibt immer ein Woerterbuch zurueck, und ein
unlesbarer Koerper steht darin als `error`.

`dauer()` ist die Ablaufzeit eines Tokens: `int(j.get("expires_in", 3600))`
wirft bei `null` — NACHDEM der Token schon uebernommen war.
"""

from nc.envnum import ziffern


class ApiFehler(RuntimeError):
    """Die Gegenseite hat abgelehnt. `status` fuer Entscheidungen, str() fuer Menschen."""

    def __init__(self, dienst, status, daten=None):
        self.dienst, self.status, self.daten = dienst, status, daten or {}
        self.grund = grund(self.daten)
        super().__init__("%s HTTP %s%s" % (dienst, status,
                                           ": " + self.grund if self.grund else ""))


async def _koerper(r):
    """Das JSON-Objekt oder None. Der stille Fang ist richtig: „kein JSON" ist
    hier das Ergebnis, und beide Aufrufer machen einen Grund daraus."""
    try:
        j = await r.json(content_type=None)
    except ValueError:                    # JSONDecodeError, UnicodeDecodeError
        return None
    return j if isinstance(j, dict) else None


async def lesen(r) -> dict:
    """Der JSON-Koerper als Woerterbuch — immer. Kein Objekt (leer, HTML, Liste):
    `{"error": "HTTP 502 ohne JSON"}`, damit der Aufrufer den Grund weitergibt."""
    j = await _koerper(r)
    return {"error": "HTTP %s ohne JSON" % r.status} if j is None else j


async def objekt(r, dienst) -> dict:
    """Wie lesen(), aber nur eine echte Antwort kommt zurueck. Sonst ApiFehler."""
    j = await _koerper(r)
    if r.status != 200 or j is None:
        raise ApiFehler(dienst, r.status, {"error": "Antwort ohne JSON"} if j is None else j)
    return j


def grund(j) -> str:
    """Der Fehlertext der Gegenseite, in den Formen, die vorkommen:
    Twitch {"error": "Unauthorized", "message": "…"}, OAuth {"error": "invalid_client",
    "error_description": "…"}, Google {"error": {"message": …, "errors": […]}}."""
    j = j if isinstance(j, dict) else {}
    err = j.get("error")
    if isinstance(err, dict):
        from nc.youtube_api import parse_error
        return parse_error(j)
    teile = [str(t).strip() for t in (err, j.get("error_description") or j.get("message")) if t]
    return ": ".join(dict.fromkeys(teile))[:160]


def dauer(wert, vorgabe=3600) -> int:
    """Gueltigkeit in Sekunden. Kein Wert, Unsinn oder <= 0: die Vorgabe."""
    if ziffern(wert):
        wert = int(wert)
    return int(wert) if isinstance(wert, (int, float)) and 0 < wert < 1e10 else vorgabe
