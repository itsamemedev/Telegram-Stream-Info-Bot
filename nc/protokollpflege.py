"""nc.protokollpflege — v5.35-W23: Protokolltabellen auf ihre Frist kuerzen.

Die Fristen gab es seit B122/B127/W15: CHECKS_RETENTION_DAYS,
EVENTLOG_RETENTION_DAYS, AI_LOG_RETENTION_DAYS, MODLOG_RETENTION_DAYS … mit
Vorgabe, in der .env.example, und das Deck zeigt sie unter „Aufbewahrung" an.
Durchgesetzt hat sie genau eine Stelle: der Telegram-Befehl /cleanup. Wer ihn
nie tippt, dessen Protokolle wachsen, seit es den Bot gibt. Der Kommentar in
bot.py sagt ueber AI_LOG_RETENTION_DAYS „die Einstellung suggerierte ein
Aufraeumen, das nie stattfand" — und die Reparatur daneben hatte denselben
Fehler (W107: ein Automat, der an etwas anderem haengt, laeuft nur mit dem).

Dazu fehlten zwei Tabellen ganz. `ai_interactions` bekommt eine Zeile je
KI-Anfrage, bei Live-Kommentaren rund 3400 am Tag: 157 MB im Jahr.
`recording_attempts` hatte eine Frist von 30 Tagen, die es nur in /cleanup
gab; davon lebt aber „seit wann war der nicht mehr live". Sie bleibt jetzt ein
Jahr, und der juengste Versuch jedes Nutzers bleibt immer.

GELOESCHT WIRD IN STUECKEN
Der erste Lauf findet Monate vor. Ein einziges DELETE ueber eine Million
Zeilen haelt unter SQLite die Schreibsperre, bis es fertig ist, und der
Recorder bekommt „database is locked". Deshalb STUECK Zeilen, Commit, kurze
Pause. Gesucht wird nach der id aufwaerts, begrenzt durch die hoechste id, die
ueberhaupt aelter ist: das kommt an Zeilen vorbei, die bleiben, und liest den
jungen Teil der Tabelle nie.

Der Zeilendeckel fuer tiktok_checks lief unter MariaDB gar nicht: `DELETE …
WHERE id IN (SELECT … LIMIT ?)` lehnt sie ab (Fehler 1235), und weil beides in
einer Transaktion stand, war auch die Loeschung nach Alter verworfen.
"""
from __future__ import annotations

import logging
import threading
import time
from datetime import datetime, timedelta, timezone
from typing import NamedTuple

from nc.dbwrap import db_conn

log = logging.getLogger("TikTokBot")

STUECK = 900               # unter 999: die alte Grenze fuer Platzhalter in SQLite
PAUSE_S = 0.05


class Regel(NamedTuple):
    tabelle: str
    spalte: str            # ISO-Zeitstempel als Text
    nicht: str = ""        # Bedingung fuer Zeilen, die nie gehen
    juengste: str = ""     # GROUP BY: je Gruppe bleibt die juengste Zeile


REGELN = (
    Regel("tiktok_checks", "created_at"),
    Regel("event_log", "ts"),
    Regel("ai_log", "created_at"),
    Regel("ai_interactions", "created_at"),
    # GELD: 'donation' geht NIE. Die Zeilen speisen Spendenziel und Gegenprobe
    # der Finanzamt-Auswertung (nc/ledger.crosscheck).
    Regel("overlay_events", "ts", nicht="kind <> 'donation'"),
    Regel("kick_mod_log", "ts"),
    Regel("audit_log", "created_at"),
    Regel("recording_attempts", "started_at", juengste="username"),
    # AUSDUENNEN: je Nutzer und Tag bleibt einer, die Wachstumskurve haelt.
    Regel("profile_snapshots", "captured_at",
          juengste="username, substr(captured_at,1,10)"),
)

_SPERRE = threading.Lock()


def _loeschen(conn, r: Regel, bis: int, wo: str, werte: tuple, behalten, pause) -> int:
    """Zeilen mit id <= bis in Stuecken loeschen. -> Zahl der geloeschten."""
    weg, ab = 0, 0
    while True:
        ids = [z["id"] for z in conn.execute(
            "SELECT id FROM %s WHERE id > ? AND id <= ?%s ORDER BY id LIMIT %d"
            % (r.tabelle, wo, STUECK), (ab, bis) + werte).fetchall()]
        if not ids:
            break
        ab = ids[-1]
        ids = [i for i in ids if i not in behalten]
        if ids:
            weg += conn.execute(
                "DELETE FROM %s WHERE id IN (%s)" % (r.tabelle, ",".join("?" * len(ids))),
                tuple(ids)).rowcount or 0
            conn.commit()
            pause(PAUSE_S)
    return weg


def kuerzen(conn, r: Regel, tage: int, jetzt: datetime, pause=time.sleep) -> int:
    """Eine Tabelle auf `tage` kuerzen. -> Zahl der geloeschten Zeilen."""
    grenze = (jetzt - timedelta(days=tage)).isoformat()
    wo = " AND %s < ?" % r.spalte + (" AND " + r.nicht if r.nicht else "")
    bis = conn.execute("SELECT MAX(id) AS m FROM %s WHERE %s < ?"
                       % (r.tabelle, r.spalte), (grenze,)).fetchone()["m"] or 0
    behalten = set()
    if r.juengste and bis:
        behalten = {z["m"] for z in conn.execute(
            "SELECT MAX(id) AS m FROM %s GROUP BY %s" % (r.tabelle, r.juengste)).fetchall()}
    return _loeschen(conn, r, bis, wo, (grenze,), behalten, pause)


def deckeln(conn, r: Regel, zeilen: int, pause=time.sleep) -> int:
    """Hoechstens `zeilen` Zeilen behalten, die aeltesten gehen."""
    z = conn.execute("SELECT id FROM %s ORDER BY id DESC LIMIT 1 OFFSET %d"
                     % (r.tabelle, int(zeilen))).fetchone()
    return _loeschen(conn, r, z["id"] if z else 0, "", (), (), pause)


def pflegen(tage: dict, deckel: dict, jetzt=None, pause=time.sleep):
    """Alle Regeln. -> ({tabelle: geloescht}, {tabelle: Fehlertext}).

    Eine Frist oder ein Deckel von 0 schaltet genau diese Regel ab.
    Eine Tabelle, die nicht geht, haelt die anderen nicht auf. Eine Tabelle
    ohne Eintrag in `tage` ist ein Fehler im Aufrufer: KeyError."""
    jetzt = jetzt or datetime.now(timezone.utc)
    weg, fehler = {}, {}
    with _SPERRE:
        for r in REGELN:
            frist, hoechstens = tage[r.tabelle], deckel.get(r.tabelle, 0)
            try:
                with db_conn() as conn:
                    weg[r.tabelle] = (
                        (kuerzen(conn, r, frist, jetzt, pause) if frist > 0 else 0)
                        + (deckeln(conn, r, hoechstens, pause) if hoechstens > 0 else 0))
            except Exception as e:
                fehler[r.tabelle] = "%s: %s" % (type(e).__name__, e)
                log.warning("Protokollpflege: %s nicht gekuerzt — %s.", r.tabelle, fehler[r.tabelle])
    return weg, fehler
