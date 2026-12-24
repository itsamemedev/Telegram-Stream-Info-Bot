"""nc.neustart — v5.34-W22: was ein Neustart mit laufender Arbeit macht.

Jedes Update braucht `systemctl restart`. Gemessen an einem echten Prozess
gegen nachgebaute Gegenseiten (Telegram, Live-Quelle, RTMP), Stand v5.33:

    Aufnahme   rc=-9 (SIGKILL), je nach Timing eingetragen und hochgeladen
               oder eingetragen und NIE hochgeladen
    Chat       „OFFLINE · Stream beendet", obwohl weitergesendet wird, und
               nach dem Neustart ein zweites „LIVE"
    Absturz    die Datei liegt ohne Zeile da (Loeschkandidat), der Versuch
               steht fuer immer auf 'running'

Hier steht, was davon ohne Bot pruefbar ist: welche Aufnahmen ein Absturz
liegen liess, ob ihr Aufnehmer noch lebt, und seit wann eine Sitzung laeuft,
die der Neustart mitten durchschneidet. Datenbank und Uhr kommen herein.
"""
from __future__ import annotations

import contextlib
import os
import signal
import threading
import time
from datetime import datetime, timezone

from nc import aufnahmesitzung as _sitzung
from nc import i18n as _i18n
from nc import uploadschlange as _schlange
from nc.evolution import json_atomar


def _t(s, **kw):
    """An der Quelle uebersetzen: der Text geht nach Telegram und ins Deck."""
    return _i18n.t(s, **kw)


ABSTURZ = "Absturz"          # Grund am Versuch — nicht „shutdown", das ist der geordnete Stopp


def laufend(conn, sendungen, sprache=None) -> dict:
    """Was ein Neustart gerade unterbricht — bevor jemand auf den Knopf drueckt.

    -> {"aufnahmen": [Namen], "sendungen": n, "text": fertiger Satz}

    Bis v5.33 stand im Deck fest „Laufende Aufnahmen und Restreams brechen
    ab", auch wenn nichts lief — und wenn etwas lief, nicht was.

    `sprache`: das Deck reicht die des Browsers herein. Ein Satz mit Namen
    darin steht in keinem Katalog, der Uebersetzer im Browser faende ihn nicht."""
    namen = {r["username"] for r in conn.execute(
        "SELECT username FROM trackings WHERE recording=1").fetchall()}
    namen |= {r["username"] for r in haengende_manuelle(conn)}
    namen = sorted(namen, key=str.lower)
    z = []
    if namen:
        z.append(_t("Gerade laufen {zahl} Aufnahme(n): {namen}. Sie werden gesichert, "
                    "ausstehende Uploads folgen nach dem Neustart.", zahl=len(namen),
                    namen=", ".join("@" + n for n in namen[:8]) + (" …" if len(namen) > 8 else ""),
                    sprache=sprache))
    if sendungen:
        z.append(_t("Die Sendung ist kurz weg und läuft danach von selbst weiter.", sprache=sprache))
    return {"aufnahmen": namen, "sendungen": int(sendungen),
            "text": " ".join(z) or _t("Gerade läuft keine Aufnahme und keine Sendung.", sprache=sprache)}


def haengende(conn) -> list:
    """Aufnahmen, die beim letzten Ende des Prozesses noch liefen.

    -> [{"tracking_id", "username", "datei", "pid", "beginn", "versuch"}]

    Nach einem geordneten Stopp ist die Liste leer: `clear_recording` hat die
    Sperre geloest. Steht hier etwas, wurde der Prozess hart beendet."""
    aus = []
    for r in conn.execute("SELECT id, username, output_file, pid FROM trackings "
                          "WHERE recording=1 AND output_file IS NOT NULL").fetchall():
        v = conn.execute("SELECT id, started_at FROM recording_attempts "
                         "WHERE tracking_id=? AND outcome='running' ORDER BY id DESC LIMIT 1",
                         (r["id"],)).fetchone()
        aus.append({"tracking_id": r["id"], "username": r["username"],
                    "datei": r["output_file"], "pid": r["pid"],
                    "beginn": v["started_at"] if v else None, "versuch": v["id"] if v else None})
    return aus


def haengende_manuelle(conn) -> list:
    """Dasselbe fuer Aufnahmen aus dem Deck (`manual_recordings`)."""
    return [{"id": r["id"], "username": r["username"], "datei": r["output_file"],
             "pid": r["recorder_pid"], "beginn": r["started_at"]}
            for r in conn.execute("SELECT id, username, output_file, recorder_pid, started_at "
                                  "FROM manual_recordings WHERE status IN ('running','starting')"
                                  ).fetchall()]


def eingetragen(conn, datei) -> bool:
    return conn.execute("SELECT 1 FROM recordings WHERE filepath=? LIMIT 1",
                        (datei,)).fetchone() is not None


def versuche_schliessen(conn, jetzt_iso) -> int:
    """Versuche auf 'running' gehoeren keinem Prozess mehr. -> wie viele.

    Die Zeile blieb sonst fuer immer stehen, und `decide_preferred_recorder`
    las „laeuft" als „war gut"."""
    cur = conn.execute("UPDATE recording_attempts SET outcome='cancelled', error=?, ended_at=? "
                       "WHERE outcome='running'", (ABSTURZ, jetzt_iso))
    return max(0, cur.rowcount or 0)


def _befehl(pid) -> str:
    """Kommandozeile eines Prozesses, leer wenn es ihn nicht gibt."""
    text = ""
    try:
        with open("/proc/%d/cmdline" % int(pid), "rb") as f:
            text = f.read().replace(b"\0", b" ").decode("utf-8", "replace")
    except (OSError, TypeError, ValueError):
        pass                    # kein Prozess, keine PID oder kein /proc: nichts zu beenden
    return text


def rest_beenden(pid, datei, frist_s=5.0, schlafen=time.sleep) -> str:
    """Einen Aufnehmer beenden, der seinen Bot ueberlebt hat. -> "" | "term" | "kill"

    Unter systemd raeumt KillMode=mixed die Gruppe ab; von Hand gestartet
    schreibt ffmpeg weiter, waehrend der neue Bot dieselbe Sendung noch einmal
    aufnimmt. Beendet wird nur ein Prozess, dessen Kommandozeile DIESE Datei
    nennt: nach einem Neustart der Maschine gehoert die PID laengst jemand
    anderem."""
    name = os.path.basename(datei or "")
    wie = ""
    if not name or name not in _befehl(pid):
        return wie
    for wie, sig in (("term", signal.SIGTERM), ("kill", signal.SIGKILL)):
        with contextlib.suppress(ProcessLookupError):     # eben selbst zu Ende gegangen
            os.kill(int(pid), sig)
        ende = time.monotonic() + frist_s
        while time.monotonic() < ende:
            if name not in _befehl(pid):        # weg, oder nur noch ein Zombie
                return wie
            schlafen(0.1)
    return wie


# ── Vermerk: fertige Aufnahmen, die noch nicht ueberall angekommen sind ──────
# Sobald ffmpeg weg ist, loest der Bot die Sperre am Tracking — die naechste
# Aufnahme soll nicht auf den Upload warten (v4.2-W131). Ab da stand nur im
# Speicher, dass diese Datei noch eingetragen und verschickt werden muss, und
# das dauert bei grossen Aufnahmen viele Minuten. Ein harter Abbruch in dieser
# Zeit kostete Eintrag oder Upload, und kein Start fand sie (Review #259).
NACHLAUF = "nachlauf.json"
_NACHLAUF_SPERRE = threading.Lock()


def _nachlauf_aendern(pfad, datei, neu):
    """Den Eintrag zu `datei` ersetzen; `neu(alt)` -> Eintrag oder None (weg)."""
    with _NACHLAUF_SPERRE:
        alle = _schlange.lesen(pfad)
        alt = next((e for e in alle if e.get("datei") == datei), None)
        eintrag = neu(alt)
        if eintrag == alt:
            return
        rest = [e for e in alle if e.get("datei") != datei]
        json_atomar(pfad, rest + ([eintrag] if eintrag else []))


def nachlauf_merken(pfad, datei, **felder):
    """Festhalten, was fuer eine fertige Aufnahme noch aussteht.

    Felder: username, tracking_id, beginn, ende (ISO) und `ziele`, sobald sie
    feststehen. Ohne `ziele` heisst der Eintrag „noch nichts verschickt". Fehlt
    der erste Vermerk (Platte voll), hilft ein Ziel ohne Namen niemandem."""
    _nachlauf_aendern(pfad, datei, lambda alt: {**(alt or {}), "datei": datei, **felder}
                      if alt or felder.get("username") else None)


def nachlauf_fertig(pfad, datei):
    """Eingetragen und ueberall angekommen (oder eingereiht): Eintrag weg."""
    _nachlauf_aendern(pfad, datei, lambda _alt: None)


def nachlauf_ziele(eintrag, schlange) -> list | None:
    """Wohin muss eine Aufnahme nach dem Start noch? -> Ziele, None = an alle.

    `schlange` sind die Eintraege, die schon auf den Upload warten. Starb der
    Prozess zwischen Einreihen und Vermerk, stuende das Ziel sonst doppelt an."""
    schon = [e.get("ziel") or e.get("chat_id") for e in schlange
             if e.get("file") == eintrag["datei"]]
    if eintrag.get("ziele") is None:
        return [] if schon else None
    return [z for z in eintrag["ziele"] if z not in schon]


def zeiten(beginn_iso, datei) -> tuple:
    """(Beginn, Ende) einer Aufnahme, deren Ende niemand gesehen hat.

    Das Ende ist der letzte Schreibzugriff — nicht „jetzt": zwischen Absturz
    und Start koennen Stunden liegen, und die stuenden sonst als Aufnahmedauer
    im Deck und in der Bildunterschrift."""
    ende = datetime.fromtimestamp(os.path.getmtime(datei), tz=timezone.utc)
    beginn = _sitzung.sekunden(beginn_iso)
    if beginn is None or beginn > ende.timestamp():
        return ende, ende
    return datetime.fromtimestamp(beginn, tz=timezone.utc), ende


def sitzungsbeginn(conn, username, jetzt):
    """Seit wann sendet jemand, der beim Start schon als live gilt?

    Nach einem Neustart gibt es keinen Uebergang auf LIVE mehr (er steht in
    der Datenbank schon auf live), also auch keinen Sitzungsstart im Speicher
    — Zuschauerkurve, Deck und Bilanz hielten den Nutzer fuer nicht live. Der
    Beginn der juengsten Aufnahme-Sitzung, wenn sie bis eben lief; sonst
    `jetzt`. -> Sekunden"""
    r = conn.execute("SELECT session_id, ended_at, created_at FROM recordings "
                     "WHERE LOWER(username)=LOWER(?) AND session_id IS NOT NULL "
                     "ORDER BY id DESC LIMIT 1", (username,)).fetchone()
    if not r or not _sitzung.gehoert_dazu(
            _sitzung.sekunden(r["ended_at"] or r["created_at"]), jetzt):
        return jetzt
    erst = conn.execute("SELECT MIN(started_at) AS b FROM recordings WHERE session_id=?",
                        (r["session_id"],)).fetchone()
    beginn = _sitzung.sekunden(erst["b"] if erst else None)
    return beginn if beginn is not None and beginn <= jetzt else jetzt
