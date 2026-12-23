"""nc.probestart — startet der neue Stand auf DIESEM Rechner? (v5.33-W21)

Die Update-Funktion (nc/updater.py) schrieb bis v5.32 jeden Stand, den sie
bekam. Nachgestellt: ein Import, den der Server nicht hat, wurde mit „1
Datei(en) eingespielt" quittiert, und nach dem Neustart gab es keinen Bot mehr —
also auch kein Deck und kein Telegram, ueber die man haette zurueckrollen
koennen. Ein Update fuehrt kein pip aus, und die CI prueft gegen das Lockfile,
nicht gegen die Pakete, die auf dem Server wirklich liegen.

Deshalb wird der neue Stand vor dem ersten Schreibzugriff in einem eigenen
Ordner entpackt und dort in einem eigenen Prozess geladen: bot.py, alle Module
(auch die, die sonst erst spaeter geladen werden), das Schema auf einer leeren
SQLite, die Startseite des Decks. Gemessen mit dem Produktionsstand: 5 s auf
einem Kern, keine Netzverbindung, kein Zugriff ausserhalb des Ordners.

Drei Ausgaenge, und nur einer haelt ein Update auf:

  bestanden     der Stand startet hier
  gescheitert   er startet hier nicht — mit Grund und Abhilfe
  offen         die Probe selbst ging nicht (Platte voll, Zeitlimit, oder der
                LAUFENDE Stand scheitert genauso). Dann ist sie kein Beweis
                gegen den neuen und sperrt nichts: eine Probe, die immer
                scheitert, haette sonst jedes Update verhindert, auch das, das
                sie repariert.
"""

import json
import logging
import os
import shutil
import signal
import subprocess
import sys
import tempfile

from nc import paketlage as _paketlage

log = logging.getLogger("nc.probestart")

BESTANDEN = "bestanden"
GESCHEITERT = "gescheitert"
OFFEN = "offen"
ENTFAELLT = "entfaellt"        # nichts dabei, was einen Start verhindern kann

ZEITLIMIT_S = 180              # auf einer ausgelasteten Box dauert der Import
_MARKE = "NC-PROBE "           # die Ergebniszeile von nc/probearbeiter.py
_ARBEITER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "probearbeiter.py")


def _t(text):
    """Markiert Benutzertext fuer tools/i18n_extract.py; uebersetzt wird dort,
       wo die Sprache des Lesers bekannt ist (Route, Telegram, Deck)."""
    return text


KEIN_PLATZ = _t("Der neue Stand ließ sich nicht zur Probe entpacken.")
ZU_LANGE = _t("Der Probestart hat zu lange gedauert.")
ABGEWUERGT = _t("Das System hat den Probestart beendet, vermutlich fehlt Speicher.")
KEIN_PROZESS = _t("Der Probestart ließ sich nicht starten.")
AUCH_ALT = _t("Auch der laufende Stand besteht die Probe hier nicht, sie sagt also nichts über den neuen.")
STARTET_NICHT = _t("Der neue Stand startet auf diesem Rechner nicht.")


def noetig(geaendert):
    """Kann eine dieser Dateien einen Start verhindern? Doku und Bilder nicht."""
    return any(r.endswith(".py") or r.startswith(("templates/", "locales/"))
               for r in geaendert)


# Nur das, was Python und seine Pakete brauchen. Die Umgebung des Bots traegt
# nach load_dotenv() Tokens, Schluessel und die Adresse der echten Datenbank —
# nichts davon darf in einen Prozess, der fremden Code zum ersten Mal ausfuehrt.
_DURCHREICHEN = ("PATH", "HOME", "LANG", "LC_ALL", "LC_CTYPE", "TZ", "TMPDIR",
                 "VIRTUAL_ENV", "PYTHONPATH", "PYTHONHOME", "PYTHONUTF8",
                 "LD_LIBRARY_PATH", "SYSTEMROOT", "TEMP", "TMP", "USERPROFILE",
                 "APPDATA", "LOCALAPPDATA")


def _umgebung():
    env = {k: os.environ[k] for k in _DURCHREICHEN if k in os.environ}
    env.update(DB_BACKEND="sqlite", PYTHONDONTWRITEBYTECODE="1", LIVE_REACT_ENABLED="0")
    return env


def _beenden(p):
    try:
        if hasattr(os, "killpg"):
            os.killpg(p.pid, signal.SIGKILL)
        else:
            p.kill()
    except ProcessLookupError as e:
        log.debug("Probestart war schon beendet: %s", e)
    p.wait()


def _fahren(baum, zeit_s):
    """-> (ergebnis oder None, grund). None heisst: die Probe ging nicht."""
    # Eine leere .env im Ordner: load_dotenv() sucht sonst aufwaerts weiter und
    # faende womoeglich die echte.
    with open(os.path.join(baum, ".env"), "w", encoding="utf-8"):
        pass
    # Der Arbeiter laeuft in der Fassung des LAUFENDEN Bots; aus `baum` kommt
    # nur der Pruefling.
    try:
        p = subprocess.Popen([sys.executable, _ARBEITER, baum],
                             cwd=baum, env=_umgebung(), stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             start_new_session=True)
    except OSError as e:
        log.warning("Probestart: %s", e)
        return None, KEIN_PROZESS
    try:
        aus, _ = p.communicate(timeout=zeit_s)
    except subprocess.TimeoutExpired:
        _beenden(p)
        return None, ZU_LANGE
    for zeile in reversed(aus.decode("utf-8", "replace").splitlines()):
        if zeile.startswith(_MARKE):
            return json.loads(zeile[len(_MARKE):]), ""
    if p.returncode == -signal.SIGTERM or p.returncode == -getattr(signal, "SIGKILL", 9):
        return None, ABGEWUERGT
    # Ohne Ergebniszeile zu Ende: ein Absturz unterhalb von Python.
    return {"ok": False, "schritt": "bot", "art": "Absturz",
            "text": "Exitcode %s" % p.returncode, "ort": ""}, ""


def _detail(erg):
    ort = " (%s)" % erg["ort"] if erg.get("ort") else ""
    return "%s: %s%s" % (erg["art"], erg["text"], ort)


def _gleich(a, b):
    return bool(a and b and not a["ok"] and not b["ok"]
                and (a["art"], a["text"]) == (b["art"], b["text"]))


def pruefen(entpacken, zuruecksetzen, requirements_alt, zeit_s=ZEITLIMIT_S):
    """-> {lage, text, detail, abhilfe, pakete}.

    `entpacken(ordner)` legt den neuen Stand dort ab, `zuruecksetzen(ordner)`
    macht daraus den laufenden — fuer die Gegenprobe, wenn der neue scheitert.
    `requirements_alt` ist die requirements.txt des laufenden Stands."""
    aus = {"lage": OFFEN, "text": "", "detail": "", "abhilfe": "", "pakete": None}
    baum = None
    try:
        try:
            baum = os.path.realpath(tempfile.mkdtemp(prefix="nc_probe_"))
            entpacken(baum)
        except OSError as e:
            log.warning("Probestart: Entpacken ging nicht: %s", e)
            aus.update(text=KEIN_PLATZ, detail=str(e))
            return aus
        neu = os.path.join(baum, "requirements.txt")
        if os.path.isfile(neu):
            aus["pakete"] = _paketlage.nachzuziehen(neu, requirements_alt)
        erg, grund = _fahren(baum, zeit_s)
        if erg is None:
            log.warning("Probestart ohne Ergebnis, es wird nichts aufgehalten: %s", grund)
            aus["text"] = grund
            return aus
        if erg["ok"]:
            aus["lage"] = BESTANDEN
            return aus
        aus["detail"] = _detail(erg)
        zuruecksetzen(baum)
        gegen, _ = _fahren(baum, zeit_s)
        if _gleich(erg, gegen):
            aus["text"] = AUCH_ALT
            return aus
        aus.update(lage=GESCHEITERT, text=STARTET_NICHT,
                   abhilfe=(aus["pakete"] or {}).get("befehl", ""))
        return aus
    finally:
        if baum:
            shutil.rmtree(baum, ignore_errors=True)

