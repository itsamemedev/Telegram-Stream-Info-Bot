"""nc.crowdsec — v4.0-W18: CrowdSec-Sperrliste über die LAPI statt über cscli.

Warum: bisher las der Bot die Sperren mit `cscli`. Das braucht Root (die
LAPI-Zugangsdaten gehoeren root) und damit eine sudoers-Regel — die haeufigste
Fehlerquelle beim Einrichten. CrowdSec kennt dafuer einen eigenen Zugang:
einen BOUNCER-Schluessel (`cscli bouncers add azrael-dashboard`). Damit fragt
man die LAPI ueber HTTP ab — ohne Root, ohne sudo, mit einem Schluessel, den
man jederzeit widerrufen kann.

Die Rueckgabeform ist absichtlich IDENTISCH zur cscli-Auswertung
(jails/total_banned), damit Dashboard und Weltkarte unveraendert laufen.
"""

from urllib.parse import urlsplit

DECISIONS_PATH = "/v1/decisions"

# v5.43.1: nur, was DIESE Maschine entschieden hat (crowdsec, cscli, Konsole).
# Ohne Filter schickt die LAPI auch die Community-Sperrliste mit — gemessen an
# einer echten LAPI mit 50.000 Eintraegen: 7 MB je Abfrage und 9 s Auswertung,
# waehrend der cscli-Weg sie nie zaehlte (dort braucht es --all). Dieselbe
# Anzeige meinte damit je nach Weg zwei verschiedene Dinge, und jeder Abgleich
# der Community-Liste sah fuer den Waechter aus wie eine Angriffswelle.
# Namen: crowdsec/pkg/types/constants.go; es fehlen dort nur "lists" und "CAPI".
EIGENE_HERKUNFT = ("crowdsec", "cscli", "console", "cscli-import", "remediation_sync")

# Wo eine LAPI ueblicherweise lauscht: 8080 ist die Vorgabe von CrowdSec, 8083
# die dieses Projekts (8080 gehoert hier llama-server).
UEBLICHE_PORTS = (8080, 8083)
_LOKAL = ("127.0.0.1", "localhost", "::1", "[::1]")


def base_url(url=None, host="127.0.0.1", port=8083):
    """Normalisierte LAPI-Basis-URL (ohne Schraegstrich und ohne API-Pfad).

    Wer die ganze Abfrage-Adresse eintraegt (…/v1/decisions), meint dieselbe
    LAPI; angehaengt ergab das /v1/decisions/v1/decisions und ein 404."""
    u = (url or "").strip().strip("\"'")
    if not u:
        u = f"http://{host}:{int(port)}"
    if "://" not in u:
        u = "http://" + u
    u = u.rstrip("/")
    for ende in (DECISIONS_PATH, "/v1"):
        if u.endswith(ende):
            u = u[:-len(ende)].rstrip("/")
    return u


def decisions_url(url=None, host="127.0.0.1", port=8083):
    return (base_url(url, host, port) + DECISIONS_PATH
            + "?origins=" + ",".join(EIGENE_HERKUNFT))


def ausweich_urls(basis):
    """Andere uebliche Adressen auf DIESEM Rechner — leer bei einer fremden
    Maschine: dort wird nicht herumprobiert."""
    teile = urlsplit(basis)
    lokal = (teile.hostname or "") in _LOKAL
    return [u for u in (f"http://127.0.0.1:{p}" for p in UEBLICHE_PORTS)
            if lokal and urlsplit(u).port != teile.port]


def ist_lapi(http_status, koerper):
    """Antwortet dort wirklich eine CrowdSec-LAPI? Gefragt wird OHNE Schluessel:
    die LAPI lehnt das mit 403 „access forbidden" ab. Erst danach bekommt sie
    den Schluessel — auf 8080 sitzt oft ein ganz anderes Programm."""
    return http_status == 403 and "access forbidden" in (koerper or "")


def schluessel_saeubern(roh):
    """Anfuehrungszeichen und Leerraum vom Einfuegen weg."""
    return (roh or "").strip().strip("\"'").strip()


def schluessel_brauchbar(key):
    """Ein Kopfzeilen-Wert: druckbares ASCII ohne Leerraum."""
    return bool(key) and all("!" <= c <= "~" for c in key)


def headers(api_key):
    """Der Bouncer-Schluessel geht als X-Api-Key mit — so erwartet es die LAPI."""
    return {"X-Api-Key": (api_key or "").strip(),
            "Accept": "application/json",
            "User-Agent": "azrael-sentinel-bouncer/1.0"}


def parse_decisions(data):
    """LAPI-Antwort → gleiche Form wie die cscli-Auswertung:
       (jails, total_banned). Die LAPI liefert eine flache Liste oder null."""
    # v5.43.1: je Herkunft eine Menge. `ip not in liste` war quadratisch — 9 s
    # fuer 50.000 Eintraege, und so lange stand jeder andere Thread mit.
    jails, gesehen, total = {}, {}, 0
    for dec in (data or []):
        if not isinstance(dec, dict):
            continue
        ip = (dec.get("value") or "").strip()
        if not ip:
            continue
        origin = (dec.get("origin") or "crowdsec").strip() or "crowdsec"
        e = jails.setdefault(origin, {"jail": origin, "ips": [], "banned_now": 0,
                                      "banned_total": None, "scenarios": {}})
        bekannt = gesehen.setdefault(origin, set())
        if ip not in bekannt:
            bekannt.add(ip)
            e["ips"].append(ip)
            e["banned_now"] += 1
            total += 1
        sc = (dec.get("scenario") or "").split("/")[-1]
        if sc:
            e["scenarios"][sc] = e["scenarios"].get(sc, 0) + 1
    return list(jails.values()), total


def explain_status(http_status):
    """(status, hint, fix) zu einem HTTP-Code — damit im Dashboard steht, WAS zu
       tun ist, statt einer nackten Zahl."""
    if http_status in (401, 403):
        return ("kein_zugang",
                "Der CrowdSec-Zugang wurde abgelehnt — Schluessel falsch oder widerrufen.",
                "sudo cscli bouncers delete azrael-dashboard; sudo cscli bouncers add azrael-dashboard"
                "  → Schluessel in CROWDSEC_BOUNCER_KEY")
    if http_status == 404:
        return ("lapi_pfad",
                "LAPI erreichbar, aber /v1/decisions nicht gefunden — falscher Port/Dienst?",
                "sudo cscli lapi status")
    if http_status == 400:
        return ("lapi_tls",
                "Der Port antwortet, spricht aber kein http — vermutlich laeuft die LAPI mit TLS.",
                "sudo cscli lapi status  → dort steht https; fuer 127.0.0.1 auf http umstellen "
                "(tls: unter api.server in /etc/crowdsec/config.yaml entfernen)")
    return (f"http_{http_status}",
            f"CrowdSec-LAPI antwortete mit HTTP {http_status}.",
            "sudo systemctl status crowdsec && sudo cscli lapi status")
