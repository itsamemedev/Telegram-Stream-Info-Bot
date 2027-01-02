"""nc.abwehrlage — v5.8-W199: Sperrliste (CrowdSec) und SSH-Angriffe, aus bot.py geloest.

Zeigt Angriffe (fehlgeschlagene SSH-Logins) und die Sperrliste, geo-lokalisiert
fuer die Weltkarte im Deck. Liest Server-Logs und CrowdSec; wo dem Bot-User
Rechte fehlen, wird 'sudo -n' versucht und sonst ein klarer Hinweis mit
Abhilfe zurueckgegeben (kein Absturz).

Die Koerper sind woertlich aus dem Monolithen uebernommen (dort ab v4.0-W18,
B132, B138). Ersetzt wurden nur die Namen, die dort Modul-Globals waren:
die vier CROWDSEC_*-Werte liest nc/defensecfg.py bei JEDEM Aufruf. Bis v5.43.0
reichte der Bot sie einmal beim Start herein, waehrend das Deck sie live las:
ein im Deck gesetzter Schluessel stand dort als „gesetzt", und abgefragt wurde
trotzdem ohne ihn. Der Zugang zu den Routen bleibt in nc/routes/abwehr.py:
der Bot traegt crowdsec_status und ssh_angriffe dort als HAKEN ein.

Ohne Bot-Import, ohne Netz beim Import — isoliert pruefbar.
"""

import json
import logging
import os
import re
import shutil
import time
import urllib.error
import urllib.request

from nc import binresolve as _nc_binresolve
from nc import crowdsec as _nc_crowdsec
from nc import defensecfg as _nc_dcfg
from nc import geoip as _nc_geoip
from nc import journalperm as _nc_journalperm
from nc import meldetakt as _nc_meldetakt
from nc import sysrun as _nc_sysrun

log = logging.getLogger("TikTokBot")

_CSCLI_CACHE = [None]      # gefundener Pfad; solange None wird neu gesucht

AUTHLOG_HINT = ("Auth-Log nicht lesbar: Bot-User in die Gruppen 'adm' und 'systemd-journal' "
                "aufnehmen und den Dienst neu starten — Gruppenrechte greifen erst im neuen "
                "Prozess, ein blosses 'usermod' ohne Neustart aendert nichts.")


def _bot_nutzer():
    """Unter welchem Namen laeuft der Bot? Der Name steht in Befehlen, die der
    Betreiber kopiert; fest „ubuntu" ergab auf anderen Maschinen eine
    sudoers-Regel fuer jemanden, den es nicht gibt."""
    try:
        import pwd
        return pwd.getpwuid(os.geteuid()).pw_name
    except (ImportError, AttributeError, KeyError) as e:   # Windows, Nutzer ohne Namenseintrag
        log.debug("Abwehr: Nutzername unbekannt, im Hinweis steht ubuntu: %r", e)
        return "ubuntu"


def _dienst():
    return (os.getenv("SERVICE_NAME", "") or "").strip() or "tiktok-bot"


# B132: fail2ban laeuft auf diesem Server nicht mehr — ersetzt durch CrowdSec.
# Der alte Aufruf blieb im Code stehen und lieferte dauerhaft "nicht
# erreichbar": leere Bannliste, leere Weltkarte, ohne dass irgendwo stand warum.
def cscli_bin():
    """Absoluter cscli-Pfad. Wichtig fuer sudoers: eine Regel wie
       'NOPASSWD: /usr/bin/cscli' matcht nur, wenn sudo GENAU diesen Pfad
       aufruft. Liegt cscli in /usr/local/bin (haeufig bei CrowdSec), scheiterte
       'sudo -n cscli' bisher stumm → Passwortabfrage → Panic vom rechtelosen
       Direktaufruf. Deshalb den echten Pfad ermitteln und ueberall nutzen.

       B138: Rueckgabe None statt des Platzhalters "cscli". Mit dem Platzhalter
       lief 'sudo -n cscli' los, sudo antwortete 'sudo: cscli: command not
       found', und die Fehlerzuordnung sah darin wegen des Praefix 'sudo:' ein
       fehlendes Recht — der Betreiber befolgte eine sudoers-Anleitung fuer ein
       Programm, das es auf dem Server gar nicht gibt."""
    # v4.0-W60: Aufloesung nach nc/binresolve.py (which zuerst, dann Kandidaten,
    # sonst None — which/exists injiziert, gegen Mocks bewiesen).
    return _nc_binresolve.resolve(
        "cscli",
        ("/usr/bin/cscli", "/usr/local/bin/cscli", "/usr/sbin/cscli",
         "/usr/local/sbin/cscli"),
        shutil.which, os.path.exists)


def cscli_path():
    """Pfad zur Laufzeit ermitteln statt beim Import einzufrieren.

       B138: vorher stand das Ergebnis in der Modul-Konstante _CSCLI. Wer
       CrowdSec nachinstalliert hatte, bekam bis zum naechsten Bot-Neustart
       weiter 'cscli nicht gefunden'. Ein Fund wird gemerkt, ein Fehlschlag
       nicht — nur so wirkt eine Nachinstallation sofort, und shutil.which plus
       vier os.path.exists sind pro Panel-Aufruf billig genug."""
    if _CSCLI_CACHE[0]:
        return _CSCLI_CACHE[0]
    p = cscli_bin()
    if p:
        _CSCLI_CACHE[0] = p
    return p


def sudo_hinweis():
    """Hinweis mit dem ECHTEN Pfad. sudoers verlangt einen absoluten Pfad — der
       frueher eingebaute Platzhalter 'cscli' haette eine Regel ergeben, die
       sudo stillschweigend nie anwendet."""
    p = cscli_path() or "/usr/bin/cscli"
    u = _bot_nutzer()
    return (f"CrowdSec nicht abfragbar: dem Bot-User ({u}) passwortlosen Zugriff geben — "
            f"/etc/sudoers.d/nightcrawler: '{u} ALL=(root) NOPASSWD: {p}' "
            "(Pfad muss exakt stimmen), danach prüfen: sudo systemctl status crowdsec")


def darf_journal_lesen():
    """Darf dieser Prozess Auth-Logs/Journal ueberhaupt lesen?

       Braucht es, weil journalctl ohne Gruppenrecht mit rc=0 und
       '-- No entries --' antwortet: Erfolg im Rueckgabecode, Leere im Inhalt.
       Ohne diese Pruefung ist 'niemand greift an' nicht von 'ich darf nicht
       hinsehen' zu unterscheiden — genau das leere Panel."""
    try:
        import grp

        def _gid_of(name):
            try:
                return grp.getgrnam(name).gr_gid
            except KeyError:
                return None
        # v4.0-W62b: Entscheidung nach nc/journalperm.py (Werte injiziert, bewiesen).
        return _nc_journalperm.may_read(set(os.getgroups()), _gid_of, os.geteuid())
    except Exception:
        return True   # Nicht-Linux/unklar: lieber nicht faelschlich Alarm schlagen


def _holen(url, key=""):
    """GET an die LAPI -> (http_status, text). Wirft bei Netzfehlern.

    Bewusst an HTTP_PROXY vorbei: die LAPI steht auf diesem Rechner oder im
    eigenen Netz, und ein Proxy antwortet fuer 127.0.0.1 mit SEINEM 403 — das
    saehe aus wie ein falscher Schluessel."""
    kopf = _nc_crowdsec.headers(key)
    if not key:
        kopf.pop("X-Api-Key")
    oeffner = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with oeffner.open(urllib.request.Request(url, headers=kopf), timeout=6) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        with e:
            return e.code, e.read(2000).decode("utf-8", "replace")


def _lapi_fehler(status, error, hint, fix):
    return {"ok": False, "status": status, "error": error, "hint": hint, "fix": fix,
            "jails": [], "total_banned": 0, "engine": "crowdsec", "via": "lapi"}


def _lapi_abfragen(basis, key):
    """Eine Adresse fragen -> dieselbe Form wie crowdsec_status()."""
    try:
        code, text = _holen(_nc_crowdsec.decisions_url(basis), key)
    except Exception as e:
        grund = str(getattr(e, "reason", None) or e)[:160]
        # Laut und gedrosselt meldet crowdsec_via_lapi(), hier nur die Adresse.
        log.debug("Abwehr: %s: %s", basis, grund)
        if "certificate" in grund.lower() or "ssl" in grund.lower():
            _s, hint, fix = _nc_crowdsec.explain_status(400)
            return _lapi_fehler("lapi_tls", grund, hint, fix)
        if "timed out" in grund.lower():
            return _lapi_fehler("lapi_timeout", grund,
                                f"CrowdSec-LAPI ({basis}) antwortet nicht innerhalb von 6 s.",
                                "sudo systemctl restart crowdsec && sudo cscli lapi status")
        return _lapi_fehler("lapi_tot", grund, f"CrowdSec-LAPI ({basis}) nicht erreichbar.",
                            "sudo systemctl status crowdsec; sudo cscli lapi status  "
                            "→ Port in CROWDSEC_LAPI_PORT")
    if code != 200:
        status, hint, fix = _nc_crowdsec.explain_status(code)
        return _lapi_fehler(status, f"HTTP {code}", f"{hint} ({basis})", fix)
    try:
        data = json.loads(text) if text.strip() else None
    except ValueError as e:
        log.debug("Abwehr: %s antwortet kein JSON: %s", basis, e)
        data = False
    # Ohne Sperren sagt die LAPI `null`. Alles andere als null oder eine Liste
    # kommt von einem fremden Programm — „verbunden, niemand gesperrt" waere
    # bei einer Sicherheitsanzeige die gefaehrlichste Auskunft.
    if data is not None and not isinstance(data, list):
        return _lapi_fehler("lapi_pfad", "keine CrowdSec-Antwort",
                            f"Unter {basis} antwortet ein anderes Programm, nicht CrowdSec.",
                            "sudo cscli lapi status  → Port in CROWDSEC_LAPI_PORT")
    jails, total = _nc_crowdsec.parse_decisions(data)
    return {"ok": True, "status": ("ok" if total else "leer"), "via_sudo": False,
            "engine": "crowdsec", "via": "lapi", "jails": jails, "lapi_url": basis,
            "total_banned": total}


def _lapi_suchen(basis, key, erster):
    """v5.43.1: unter `basis` ist keine LAPI — steht sie an einem der ueblichen
    Ports dieses Rechners? CrowdSec kommt mit 8080, die Vorgabe hier ist 8083;
    nach einer Neuinstallation von CrowdSec half deshalb auch der richtige
    Schluessel nichts. Gesucht wird nur im Fehlerfall."""
    fremd = ""
    for andere in _nc_crowdsec.ausweich_urls(basis):
        try:
            code, text = _holen(_nc_crowdsec.decisions_url(andere))
        except Exception as e:
            log.debug("Abwehr: %s ist keine LAPI: %s", andere, e)
            continue
        if not _nc_crowdsec.ist_lapi(code, text):
            fremd = andere
            continue
        r = _lapi_abfragen(andere, key)
        r["lapi_url"] = andere
        port = andere.rsplit(":", 1)[1]
        r["hinweis"] = (f"CrowdSec antwortet auf {andere}, eingetragen ist {basis} — "
                        f"CROWDSEC_LAPI_PORT={port} setzen (und CROWDSEC_LAPI_URL leeren).")
        return r
    if fremd.endswith(":8080"):
        # Der haeufigste Grund fuer ein CrowdSec, das nach der Installation
        # nicht laeuft: sein Port ist belegt, und das Paket startet es dann nicht.
        erster["hint"] += (" Auf 8080, dem Vorgabe-Port von CrowdSec, sitzt ein anderes Programm "
                           "(meist llama-server) — dann startet CrowdSec nicht.")
        erster["fix"] = ("in /etc/crowdsec/config.yaml listen_uri: 127.0.0.1:8083 und in "
                         "/etc/crowdsec/local_api_credentials.yaml url: http://127.0.0.1:8083 "
                         "setzen, dann: sudo systemctl restart crowdsec")
    return erster


def crowdsec_via_lapi():
    """v4.0-W18: Sperrliste ueber die CrowdSec-LAPI mit einem Bouncer-Schluessel.
       Braucht KEIN Root (der cscli-Weg schon — daher die sudoers-Regel). Gibt
       None zurueck, wenn kein Schluessel gesetzt ist -> Aufrufer nimmt cscli."""
    roh = _nc_dcfg.bouncer_key()
    if not roh:
        return None
    key = _nc_crowdsec.schluessel_saeubern(roh)
    basis = _nc_crowdsec.base_url(_nc_dcfg.lapi_url(), _nc_dcfg.lapi_host(), _nc_dcfg.lapi_port())
    if not _nc_crowdsec.schluessel_brauchbar(key):
        r = _lapi_fehler("kein_zugang", "Schluessel unbrauchbar",
                         "CROWDSEC_BOUNCER_KEY enthaelt Leerraum oder Sonderzeichen — beim "
                         "Kopieren ist etwas mitgekommen.",
                         _nc_crowdsec.explain_status(403)[2])
    else:
        r = _lapi_abfragen(basis, key)
        if r["status"] in ("lapi_tot", "lapi_pfad"):
            r = _lapi_suchen(basis, key, r)
    r.setdefault("lapi_url", basis)
    # Gedrosselt UND mit Abhilfe (v4.1-W12): das Deck fragt alle zwei Minuten,
    # und ein 403 ist ein Dauerzustand. Eigener Kanal: antwortet cscli an
    # Stelle der LAPI, setzt dessen Erfolg diese Drossel nicht zurueck.
    if r["ok"] and not r.get("hinweis"):
        _nc_meldetakt.zuruecksetzen("crowdsec-lapi")
        return r
    grund = "anderer_port" if r["ok"] else r["status"]
    laut, weg = _nc_meldetakt.melden("crowdsec-lapi", grund, time.monotonic())
    if laut:
        text = [r["hinweis"]] if r.get("hinweis") else []
        if not r["ok"]:
            text.append(f"{r['error']} — {r['hint']} Abhilfe: {r['fix']}")
        log.warning("Abwehr: CrowdSec-LAPI [%s] %s%s", grund, " ".join(text),
                    _nc_meldetakt.zusatz(weg))
    return r


def crowdsec_status():
    """B132: Bannliste aus CrowdSec statt fail2ban.

    CrowdSec ist hier nicht nur das Vorhandene, sondern der bessere Partner:
    `cscli -o json` liefert strukturierte Daten. Das alte fail2ban-Modul
    parste Freitext ("Jail list:", "Currently banned:") — bei jeder
    Formataenderung ein stiller Ausfall.

    Die Rueckgabeform bleibt bewusst identisch (jails / total_banned), damit
    Weltkarte und alle Aufrufer unveraendert weiterlaufen. Eine CrowdSec-
    Entscheidung wird auf das Jail-Modell abgebildet: 'jail' ist die Herkunft
    (crowdsec, cscli, CAPI), 'ips' sind die gesperrten Adressen.
    """
    # W18: wenn ein Bouncer-Schluessel hinterlegt ist, ueber die LAPI gehen —
    # kein Root noetig. Nur wenn das fehlschlaegt/fehlt, der alte cscli-Weg.
    _lapi = crowdsec_via_lapi()
    if _lapi is not None and _lapi.get("ok"):
        _nc_meldetakt.zuruecksetzen("crowdsec")
        return _lapi
    r = _crowdsec_via_cscli(laut=_lapi is None)
    if _lapi is None:
        return r
    # v5.43.1: ein Schluessel ist gesetzt, also ist die LAPI der gewollte Weg
    # und IHR Fehler die Auskunft. Bis v5.43.0 gewann der Fehler des Ersatzwegs:
    # bei falschem Port oder Schluessel stand im Deck „CrowdSec ist auf diesem
    # Server nicht installiert" oder eine sudoers-Anleitung.
    if not r["ok"]:
        return _lapi
    r["hinweis"] = f"Die LAPI antwortet nicht wie erwartet ({_lapi['hint']}) — gelesen ueber cscli."
    r["hinweis_fix"] = _lapi["fix"]
    r["lapi_url"] = _lapi["lapi_url"]
    return r


def _crowdsec_via_cscli(laut=True):
    """Der Weg ohne Schluessel: cscli als root. `laut=False`, wenn er nur der
    Ersatz fuer eine LAPI ist, deren Fehler schon gemeldet wurde."""
    host, port = _nc_dcfg.lapi_host(), _nc_dcfg.lapi_port()
    cscli = cscli_path()
    if not cscli:
        # B138: zuerst pruefen, OB es das Programm gibt. sudo meldet ein
        # fehlendes Programm mit einer Zeile, die mit 'sudo:' beginnt — die
        # Zuordnung unten hat das bisher als fehlendes Recht gedeutet und den
        # Betreiber in eine sudoers-Datei geschickt, die nichts repariert.
        if laut and _nc_meldetakt.melden("crowdsec", "fehlt", time.monotonic())[0]:
            log.warning("Abwehr: cscli nicht gefunden — weder im PATH noch in /usr/bin, "
                        "/usr/local/bin, /usr/sbin, /usr/local/sbin")
        return {"ok": False, "status": "fehlt",
                "error": "cscli nicht gefunden",
                "hint": "CrowdSec ist auf diesem Server nicht installiert — "
                        "es fehlt also nicht das Recht, sondern das Programm.",
                "fix": "sudo apt install crowdsec && sudo systemctl enable --now crowdsec",
                "jails": [], "total_banned": 0, "engine": "crowdsec"}
    rc, out, err, sudo = _nc_sysrun.run_priv([cscli, "decisions", "list", "-o", "json"],
                                             sudo_first=True)
    if rc != 0:
        e = ((err or out or "").strip())
        el = e.lower()
        if rc == 124 or "zeitüberschreitung" in el or "timed out" in el:
            status = "timeout"
            hint = "cscli antwortet nicht innerhalb des Zeitlimits — haengt die LAPI?"
            fix = "sudo systemctl restart crowdsec && sudo cscli lapi status"
        elif ("password is required" in el or "a terminal is required" in el
              or el.startswith("sudo:")):
            status = "kein_sudo"
            hint = sudo_hinweis()
            fix = (f"echo '{_bot_nutzer()} ALL=(root) NOPASSWD: {cscli}' | sudo tee "
                   f"/etc/sudoers.d/nightcrawler && sudo systemctl restart {_dienst()}")
        elif ("connection refused" in el or f":{port}" in el
              or ":8080" in el or "panic" in el
              or "nil pointer" in el or "unable to list decisions" in el
              or "dial tcp" in el):
            status = "lapi_tot"
            # W17: Port ist konfigurierbar (Henry faehrt die LAPI auf 8083) —
            # ein fest verdrahtetes 8080 im Hinweis schickt den Betreiber sonst
            # auf die falsche Faehrte.
            hint = (f"CrowdSec-Dienst/LAPI ({host}:{port}) "
                    "antwortet nicht.")
            fix = "sudo systemctl restart crowdsec && sudo cscli lapi status"
        else:
            status = "fehler"
            hint = sudo_hinweis()
            fix = f"sudo -n {cscli} decisions list -o json"
        # log.warning statt stillem Verschlucken: ein leeres Abwehr-Panel war
        # bisher im journalctl nicht wiederzufinden.
        # v4.2-W133: gedrosselt — das Deck fragt im Minutentakt, und ein
        # Dauerzustand schrieb 106 gleiche Zeilen in dreieinhalb Stunden.
        # Ein neuer Status meldet sich sofort (nc/meldetakt.py).
        melden, weg = _nc_meldetakt.melden("crowdsec", status, time.monotonic())
        if melden and laut:
            log.warning("Abwehr: cscli rc=%s status=%s: %s — Abhilfe: %s%s", rc,
                        status, e[:200], fix, _nc_meldetakt.zusatz(weg))
        return {"ok": False, "status": status,
                "error": (e or "cscli nicht erreichbar")[:300],
                "hint": hint, "fix": fix, "jails": [], "total_banned": 0,
                "engine": "crowdsec"}
    try:
        data = json.loads(out or "null")
    except ValueError:
        log.warning("Abwehr: cscli lieferte kein JSON (%d Zeichen Ausgabe)", len(out or ""))
        return {"ok": False, "status": "json_kaputt",
                "error": "cscli lieferte kein gueltiges JSON",
                "hint": "Das Ausgabeformat hat sich geaendert oder eine Warnung stand vor dem JSON.",
                "fix": f"{cscli} decisions list -o json | head -c 400",
                "jails": [], "total_banned": 0, "engine": "crowdsec"}
    # Ohne Entscheidungen gibt cscli 'null' aus, nicht '[]'. Das ist ein
    # Erfolg, kein Fehler — dann ist schlicht niemand gesperrt.
    _nc_meldetakt.zuruecksetzen("crowdsec")   # naechster Ausfall meldet sofort
    # Je nach cscli-Version flach oder unter 'decisions' geschachtelt. Beides
    # akzeptieren; gezaehlt wird an EINER Stelle (nc.crowdsec).
    jails, total = _nc_crowdsec.parse_decisions(
        [dec for d in (data or []) if isinstance(d, dict) for dec in (d.get("decisions") or [d])])
    # B138: 'leer' ist ein Erfolgszustand — cscli hat geantwortet, es ist nur
    # niemand gesperrt. Das Frontend muss das vom Rechteproblem trennen koennen.
    return {"ok": True, "status": ("ok" if total else "leer"), "via_sudo": sudo,
            "engine": "crowdsec", "via": "cscli", "cscli": cscli,
            "jails": jails, "total_banned": total}


_PAT_FAIL = re.compile(r"Failed password for (?:invalid user )?(\S+) from (\d{1,3}(?:\.\d{1,3}){3})")
_PAT_INV = re.compile(r"Invalid user (\S+) from (\d{1,3}(?:\.\d{1,3}){3})")
_PAT_IP = re.compile(r"from (\d{1,3}(?:\.\d{1,3}){3})")


def ssh_angriffe(limit=300):
    """Aggregiert fehlgeschlagene SSH-Logins (Angriffe) pro IP aus auth.log/secure,
       Fallback journalctl bzw. sudo. Returns {ok, attacks:[{ip,count,last,users}], ...}."""
    # B138: die Ursache wird festgehalten statt weggeworfen. Vorher verschluckte
    # 'except (PermissionError, FileNotFoundError, OSError): continue' beide
    # Faelle gleich, und journalctl antwortet ohne Gruppenrecht mit rc=0 und
    # '-- No entries --' — das Panel meldete dann 'Keine Angriffe protokolliert',
    # obwohl es nichts lesen durfte. Auf Ubuntu 24.04 gibt es /var/log/auth.log
    # gar nicht mehr, damit war das der Normalfall, nicht der Ausnahmefall.
    text, source, denied = "", None, False
    for p in ("/var/log/auth.log", "/var/log/auth.log.1", "/var/log/secure"):
        if not os.path.exists(p):
            continue
        try:
            with open(p, "r", errors="ignore") as f:
                text += f.read()
                source = p
        except PermissionError:
            denied = True
        except OSError as ex:
            log.warning("Abwehr: %s existiert, ist aber nicht lesbar: %s", p, ex)
    if not text:
        rc, out, _e, sudo = _nc_sysrun.run_priv(["journalctl", "-u", "ssh", "-u", "sshd",
                                                 "--no-pager", "-n", "8000"], timeout=8)
        leer = (rc == 0 and "no entries" in (out or "").strip().lower())
        if rc == 0 and out and not leer:
            text, source = out, "journalctl" + ("+sudo" if sudo else "")
        elif leer and darf_journal_lesen():
            # Wir duerfen lesen und es steht wirklich nichts drin: der gute Fall.
            return {"ok": True, "status": "leer", "source": "journalctl",
                    "attacks": [], "total": 0, "unique_ips": 0}
        else:
            denied = True
    if not text:
        rc, out, _e, sudo = _nc_sysrun.run_priv(["cat", "/var/log/auth.log"], timeout=8)
        if rc == 0 and out:
            text, source = out, "auth.log+sudo"
        else:
            denied = True
    if not text:
        status = "keine_rechte" if denied else "keine_logs"
        log.warning("Abwehr: kein Auth-Log lesbar (status=%s)", status)
        return {"ok": False, "status": status,
                "error": ("Auth-Log vorhanden, aber nicht lesbar" if status == "keine_rechte"
                          else "kein Auth-Log und kein Journal-Eintrag gefunden"),
                "hint": (AUTHLOG_HINT if status == "keine_rechte" else
                         "Weder /var/log/auth.log noch das Journal liefern SSH-Zeilen — "
                         "laeuft auf diesem Server ueberhaupt ein sshd?"),
                "fix": (f"sudo usermod -aG adm,systemd-journal {_bot_nutzer()} && "
                        f"sudo systemctl restart {_dienst()}"
                        if status == "keine_rechte" else "systemctl status ssh"),
                "attacks": [], "total": 0, "unique_ips": 0}
    return auswerten(text, source, limit)


def auswerten(text, source, limit=300):
    """Auth-Log-Text zu Angriffen je IP verdichten — rein, ohne Dateizugriff.

    v5.8-W199: aus dem Ende von _parse_ssh_attacks geloest, damit sich die
    Auswertung ohne /var/log pruefen laesst. Private Adressen zaehlen nicht:
    der eigene Rechner und das LAN sind kein Angriff."""
    agg = {}
    for line in text.splitlines():
        if not ("Failed password" in line or "Invalid user" in line
                or "authentication failure" in line or "Connection closed by authenticating" in line):
            continue
        mm = _PAT_FAIL.search(line) or _PAT_INV.search(line)
        if mm:
            user, ip = mm.group(1), mm.group(2)
        else:
            ipm = _PAT_IP.search(line)
            if not ipm:
                continue
            user, ip = "?", ipm.group(1)
        if _nc_geoip.ist_privat(ip):
            continue
        d = agg.setdefault(ip, {"ip": ip, "count": 0, "last": line[:15], "users": set()})
        d["count"] += 1
        d["last"] = line[:15]
        if user and user != "?":
            d["users"].add(user)
    attacks = sorted(agg.values(), key=lambda x: x["count"], reverse=True)[:limit]
    for a in attacks:
        a["users"] = sorted(a["users"])[:6]
    return {"ok": True, "status": ("ok" if agg else "leer"), "source": source,
            "attacks": attacks, "total": sum(a["count"] for a in agg.values()),
            "unique_ips": len(agg)}
