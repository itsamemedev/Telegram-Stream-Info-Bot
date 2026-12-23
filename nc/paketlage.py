"""Installierte Pakete gegen die Grenzen aus requirements.txt (v5.24-W12).

Die Update-Funktion (nc/updater.py) schreibt Dateien und fuehrt kein pip aus.
Hebt eine Welle eine Untergrenze an — wegen einer Luecke wie bei filelock oder
weil der Code eine neue Schnittstelle braucht —, steht die Zeile danach in
requirements.txt, und auf dem Server laeuft weiter die alte Fassung. Nichts
hat das bisher gesagt: `tools/abhaengigkeiten.py` prueft das Repo, nicht den
Server, und der CI-Job „Produktionsstand" prueft das Lockfile, nicht die
installierten Pakete. Dieselbe Klasse wie der Laufstand aus W104: ein Update,
das nur halb wirkt, und keiner merkt es.

Gleichstand ist still. Unter der Grenze ist ein ERROR beim Start und ein
gelber Befund im Selbsttest, jeweils mit dem Befehl, der es behebt. Ein Paket,
das nicht installiert ist, ist kein Befund: die optionalen fehlen absichtlich,
und ein fehlendes Pflichtpaket bricht schon den Import des Bots.
"""

import importlib.metadata as _md
import logging
import os
import re
import shlex
import sys

log = logging.getLogger("nc.paketlage")

_WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Pakete, die der Bot nicht mehr benutzt und die eine bekannte Luecke tragen.
# Deinstallieren nimmt die Update-Funktion niemandem ab, also wird es gesagt.
ABGELOEST = {
    "orjson": ("seit v5.24 unbenutzt; drei Luecken ohne behobene Fassung "
               "(PYSEC-2026-4403/-4405/-4406)"),
}


def _norm(name):
    """PEP 503: `PyMySQL`, `pymysql` und `py_mysql` sind dasselbe Paket."""
    return re.sub(r"[-_.]+", "-", name).strip().lower()


def fassung(text):
    """'4.3.0' -> (4, 3, 0); Nachsilben ('0.post0', '0b7') zaehlen nur mit
       ihrem Zahlenanfang. Bewusst ohne `packaging`: es ist kein Pflichtpaket."""
    teile = []
    for t in str(text).split("."):
        m = re.match(r"[0-9]+", t)
        if not m:
            break
        teile.append(int(m.group()))
    return tuple(teile)


def _kleiner(a, b):
    laenge = max(len(a), len(b))
    return a + (0,) * (laenge - len(a)) < b + (0,) * (laenge - len(b))


def grenzen(pfad=None):
    """-> {norm-name: (name, grenze, sicherheit)} aus requirements.txt.

    `sicherheit` heisst: unter der Zeile steht ein Kommentar
    „Sicherheitsgrenze" — dann liegt eine bekannte Luecke darunter, nicht nur
    eine fehlende Schnittstelle. Wirft OSError, wenn die Datei fehlt."""
    pfad = pfad or os.path.join(_WURZEL, "requirements.txt")
    aus, zuletzt = {}, None
    with open(pfad, encoding="utf-8") as f:
        for zeile in f:
            s = zeile.strip()
            if s.startswith("#"):
                if zuletzt and "Sicherheitsgrenze" in s:
                    name, grenze, _ = aus[zuletzt]
                    aus[zuletzt] = (name, grenze, True)
                continue
            zuletzt = None
            roh = s.split("#", 1)[0].split(";", 1)[0].strip()
            if ">=" not in roh:
                continue
            name, grenze = roh.split(">=", 1)
            grenze = grenze.split(",", 1)[0].strip()
            if name.strip() and grenze:
                zuletzt = _norm(name)
                aus[zuletzt] = (name.strip(), grenze, False)
    return aus


def installiert():
    """-> {norm-name: Fassung} aller installierten Verteilungen."""
    aus = {}
    for d in _md.distributions():
        name = d.metadata.get("Name") if d.metadata else None
        if name:
            aus[_norm(name)] = d.version
    return aus


def _nutzername(uid):
    """-> Name zu `uid`, ohne Eintrag in passwd die Zahl (Container)."""
    import pwd
    return next((p.pw_name for p in pwd.getpwall() if p.pw_uid == uid), str(uid))


def _dienst():
    """-> (nutzer, gruppe) des laufenden Prozesses, also des Dienstes. Nur
       POSIX — `_pip_befehl` fragt vorher nach `os.name`."""
    import grp
    gid = os.getegid()
    gruppe = next((g.gr_name for g in grp.getgrall() if g.gr_gid == gid), str(gid))
    return _nutzername(os.geteuid()), gruppe


def _in_venv(pfad):
    """Liegt `pfad` in der venv, in der der Bot laeuft? Ohne venv nie — ein
       `chown -R` auf sys.prefix waere dort ein chown auf /usr."""
    wurzel = os.path.realpath(sys.prefix)
    return sys.prefix != sys.base_prefix and \
        os.path.commonpath([wurzel, os.path.realpath(pfad)]) == wurzel


def _fremd(namen, dists=None):
    """-> erster Ordner der Verteilungen `namen`, den der Dienst nicht
       schreiben darf oder der einem anderen Nutzer gehoert; sonst None.

    v5.24.1. Beim Betreiber am 12.12. scheiterte der Befehl aus der Abhilfe
    mit „Permission denied" auf filelock-4.2.4.dist-info: irgendwann hatte
    jemand als root in die venv des Dienstnutzers installiert. Lesen geht
    dann weiter, aendern nur noch als root — und der Bot riet trotzdem den
    nackten pip-Befehl. Gezaehlt werden Ordner, weil pip beim Entfernen in
    ihnen loescht und umbenennt; dazu das site-packages selbst. Nur POSIX,
    wie `_dienst`."""
    ziele = {_norm(n) for n in namen}
    dists = _md.distributions() if dists is None else dists
    ordner = set()
    for d in dists:
        wer = d.metadata.get("Name") if d.metadata else None
        if not wer or _norm(wer) not in ziele:
            continue
        ordner.add(os.path.abspath(str(d.locate_file(""))))
        for f in (d.files or ()):
            ordner.add(os.path.dirname(os.path.abspath(str(d.locate_file(f)))))
    ich = os.geteuid()
    return next((o for o in sorted(ordner) if os.path.isdir(o) and
                 (os.stat(o).st_uid != ich or not os.access(o, os.W_OK))), None)


def _pip_befehl(rest, namen, dists=None):
    """-> (Befehlszeile, fremder Ordner oder None).

    Der Befehl laeuft als Dienstnutzer (`sudo -H -u`): wer ihn als anderer
    Nutzer absetzt — der Betreiber meldet sich als ubuntu an —, scheitert
    sonst an fremden Dateien oder, schlimmer, legt als root neue hinein, und
    beim naechsten Mal scheitert der Dienstnutzer. Gehoert schon etwas einem
    anderen, steht der chown davor, aber nur auf die venv (`_in_venv`)."""
    befehl = f"{shlex.quote(sys.executable)} -m pip {rest}"
    if os.name != "posix":     # Windows: kein sudo, kein Dienstnutzer
        return befehl, None
    nutzer, gruppe = _dienst()
    fremd = _fremd(namen, dists)
    befehl = f"sudo -H -u {shlex.quote(nutzer)} {befehl}"
    if fremd and _in_venv(fremd):
        befehl = (f"sudo chown -hR {shlex.quote(nutzer + ':' + gruppe)} "
                  f"{shlex.quote(sys.prefix)} && {befehl}")
    return befehl, fremd


def _fremd_text(fremd):
    """Satzteil fuer den Befund, wenn `_fremd` etwas gefunden hat."""
    return (f" — {fremd} gehoert {_nutzername(os.stat(fremd).st_uid)}, der Dienst "
            f"laeuft als {_dienst()[0]}: pip scheitert dort mit „Permission denied“")


def befunde(pfad=None, vorhanden=None, dists=None):
    """-> Liste {paket, ist, soll, sicherheit, text, fix} fuer jedes
       installierte Paket unter seiner Grenze."""
    vorhanden = installiert() if vorhanden is None else vorhanden
    aus = []
    for norm, (name, grenze, sicherheit) in sorted(grenzen(pfad).items()):
        ist = vorhanden.get(norm)
        if ist is None or not _kleiner(fassung(ist), fassung(grenze)):
            continue
        text = f"{name} {ist} liegt unter der Grenze {grenze} aus requirements.txt"
        if sicherheit:
            text += " — Sicherheitsgrenze: in dieser Fassung stehen bekannte Luecken"
        fix, fremd = _pip_befehl(f"install {shlex.quote(f'{name}>={grenze}')}", [name], dists)
        if fremd:
            text += _fremd_text(fremd)
        aus.append({"paket": name, "ist": ist, "soll": grenze,
                    "sicherheit": sicherheit, "text": text,
                    "fix": f"{fix} && sudo systemctl restart tiktok-bot"})
    return aus


_NAME = re.compile(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)")


def verlangt_von(name, dists=None):
    """-> sortierte Namen installierter Pakete, die `name` OHNE Extra verlangen.

    Wie „Required-by" bei `pip show`: eine Anforderung hinter `extra == …`
    zaehlt nicht. discord.py fuehrt `orjson; extra == "speed"` in jeder
    Installation, auch ohne [speed] — wer das mitzaehlte, liesse orjson nie
    entfernen. Andere Marker (python_version, sys_platform) zaehlen mit: im
    Zweifel bleibt ein Paket liegen, statt einem anderen den Boden zu nehmen."""
    ziel = _norm(name)
    dists = _md.distributions() if dists is None else dists
    aus = set()
    for d in dists:
        wer = d.metadata.get("Name") if d.metadata else None
        if not wer or _norm(wer) == ziel:
            continue
        for req in (d.requires or ()):
            kopf, _, marker = req.partition(";")
            m = _NAME.match(kopf)
            if m and _norm(m.group(1)) == ziel and not re.search(r"\bextra\b", marker):
                aus.add(wer)
    return sorted(aus)


def entfernbar(vorhanden=None, dists=None):
    """-> Namen aus ABGELOEST, die installiert sind und die kein anderes Paket
       verlangt. Genau diese entfernt tools/update.sh (ueber
       `tools/anforderungen.py --abgeloest`) — eine Liste fuer beide Wege."""
    vorhanden = installiert() if vorhanden is None else vorhanden
    dists = list(_md.distributions()) if dists is None else list(dists)
    return [n for n in sorted(ABGELOEST)
            if _norm(n) in vorhanden and not verlangt_von(n, dists)]


def nachzuziehen(neu, alt, vorhanden=None, dists=None):
    """-> {fehlt, zu_alt, befehl} — was ein Update an Paketen voraussetzt, bevor
       es eingespielt ist (v5.33). `neu` und `alt` sind requirements.txt-Pfade.

    `fehlt` nennt nur, was `alt` noch nicht verlangte: ein Paket, das schon
    vorher fehlte, ist ein optionales und kein Befund ueber dieses Update."""
    vorhanden = installiert() if vorhanden is None else vorhanden
    try:
        bisher = grenzen(alt)
    except OSError as e:
        log.info("Paketlage: %s nicht lesbar (%s), alles gilt als neu verlangt", alt, e)
        bisher = {}
    fehlt, zu_alt, holen = [], [], []
    for norm, (name, grenze, _s) in sorted(grenzen(neu).items()):
        ist = vorhanden.get(norm)
        if ist is None and norm not in bisher:
            fehlt.append(name)
        elif ist is not None and _kleiner(fassung(ist), fassung(grenze)):
            zu_alt.append(f"{name} {ist} < {grenze}")
        else:
            continue
        holen.append((name, grenze))
    befehl = ""
    if holen:
        befehl, _fremder = _pip_befehl(
            "install " + " ".join(shlex.quote(f"{n}>={g}") for n, g in holen),
            [n for n, _g in holen], dists)
    return {"fehlt": fehlt, "zu_alt": zu_alt, "befehl": befehl}


def abgeloest(vorhanden=None, dists=None):
    """-> Liste {paket, ist, text, fix} fuer installierte Pakete aus ABGELOEST.

    Verlangt ein anderes Paket es ohne Extra, nennt der Befund dieses Paket:
    ein blindes `pip uninstall` naehme ihm sonst den Boden."""
    vorhanden = installiert() if vorhanden is None else vorhanden
    dists = list(_md.distributions()) if dists is None else list(dists)
    aus = []
    for name, grund in sorted(ABGELOEST.items()):
        ist = vorhanden.get(_norm(name))
        if ist is None:
            continue
        text = f"{name} {ist} ist noch installiert — {grund}"
        fix, fremd = _pip_befehl(f"uninstall -y {shlex.quote(name)}", [name], dists)
        if fremd:
            text += _fremd_text(fremd)
        wer = verlangt_von(name, dists)
        if wer:
            text += f"; verlangt von {', '.join(wer)}"
            fix = f"erst {', '.join(wer)} ersetzen oder ohne {name} neu installieren, dann: {fix}"
        aus.append({"paket": name, "ist": ist, "text": text, "fix": fix})
    return aus


def melden(logger=None):
    """Beim Start: unter der Grenze -> ERROR je Paket, Abgeloestes -> INFO.
       Gleichstand ist still. `logger` ist der des Bots (sonst nc.paketlage)."""
    logger = logger or log
    try:
        unter = befunde()
        alt = abgeloest()
    except OSError as e:
        logger.info("Paketlage nicht pruefbar (%s) — requirements.txt fehlt "
                    "neben bot.py?", e)
        return
    for f in unter:
        logger.error("Paketlage: %s. Die Update-Funktion fuehrt kein pip aus. "
                     "Abhilfe: %s", f["text"], f["fix"])
    for f in alt:
        logger.info("Paketlage: %s. Entfernen: %s", f["text"], f["fix"])
