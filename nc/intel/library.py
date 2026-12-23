"""nc.intel.library — Feature A: Semantisches Stream-Archiv („Frag dein Archiv").

Indiziert Transkript-Segmente (aus nc.intel.transcripts) semantisch und
beantwortet Bedeutungs-Suchen: „Wann ging es um X?" → Trefferliste mit
recording_id + Zeitstempel (Sprung direkt in den Clip).

Nutzt das vorhandene semantische Gedächtnis (brain.semantic.SemanticMemory) über
eine schmale, injizierte Schnittstelle — KEIN harter Import, damit unit-testbar
mit einem Fake-Backend. Erwartete Backend-API:

    backend.index_text(kind, username, text, ref="", ts=None) -> bool
    backend.search(query, k=?, username=None) -> {"ok":bool, "hits":[{ref,text,score,...}]}

Segment-Referenz-Format:  rec:<recording_id>:<t_start_int>
"""
from __future__ import annotations

import logging
import re
import time

from .. import fehlertext as _fehlertext
from .. import meldetakt as _meldetakt
from . import transcripts as T

log = logging.getLogger("nc.intel.library")
_KANAL = "archiv-index"

KIND = "recording"
_REF = re.compile(r"^rec:(\d+):(\d+)$")


def make_ref(recording_id: int, t_start: float) -> str:
    return "rec:%d:%d" % (int(recording_id), int(t_start or 0))


def parse_ref(ref: str):
    """rec:<id>:<t> -> (recording_id, t_start) oder None."""
    m = _REF.match(ref or "")
    if not m:
        return None
    return int(m.group(1)), int(m.group(2))


def index_recording(conn, backend, recording_id: int, username: str = "",
                    created_at: float = None, paramstyle: str = "qmark",
                    min_chars: int = 12) -> dict:
    """Alle Segmente einer Aufnahme in den semantischen Index schreiben.
       Sehr kurze Segmente (< min_chars) werden übersprungen (Rauschen wie „ja",
       „okay"). Setzt indexed=1 in der Meta. Gibt Zählwerte zurück."""
    segs = T.get_segments(conn, recording_id, paramstyle)
    if not segs:
        return {"ok": False, "error": "keine Segmente", "indexed": 0}
    aktiv = getattr(backend, "aktiv", None)
    if callable(aktiv) and not aktiv():
        # BRAIN_EMBED_BACKEND=off ist eine Entscheidung, kein Ausfall: still,
        # indexed bleibt 0 — wird das Backend eingeschaltet, holt der Lauf
        # die Aufnahme nach.
        return {"ok": False, "error": "Embedding aus (BRAIN_EMBED_BACKEND=off)",
                "indexed": 0, "of": len(segs)}
    done = 0
    geeignet = 0
    grund = "Backend nahm kein Segment an (Embedding-Server erreichbar?)"
    for s in segs:
        text = (s["text"] or "").strip()
        if len(text) < min_chars:
            continue
        geeignet += 1
        ref = make_ref(recording_id, s["start"])
        try:
            if backend.index_text(KIND, username or "", text, ref=ref, ts=created_at):
                done += 1
        except Exception as e:  # noqa: BLE001
            grund = "%s: %s" % (type(e).__name__, str(e)[:160])
            continue
    if geeignet and not done:
        # v4.2-W177: vorher stand indexed=1 auch bei done == 0. Lief der
        # Embedding-Server nicht, galt jede Aufnahme als indiziert, wurde nie
        # wieder versucht, und "Frag dein Archiv" fand sie nie — ohne eine
        # Zeile im Log. Jetzt bleibt indexed=0 (der naechste Lauf versucht es
        # erneut), und der Ausfall wird gedrosselt gemeldet.
        laut, unterdrueckt = _meldetakt.melden(_KANAL, grund.split(":")[0], time.time())
        if laut:
            log.warning("Archiv-Index: Aufnahme %s nicht indiziert — %d Segmente, "
                        "keines angenommen (%s). Abhilfe: Embedding-Server auf "
                        "BRAIN_EMBED_URL starten (llama-server --embedding, Vorgabe "
                        "Port 8089) oder BRAIN_EMBED_BACKEND=off setzen.%s",
                        recording_id, geeignet, grund, _meldetakt.zusatz(unterdrueckt))
        return {"ok": False, "error": grund, "indexed": 0, "of": len(segs)}
    T.set_status(conn, recording_id, T.DONE, indexed=1, paramstyle=paramstyle)
    if done:
        _meldetakt.zuruecksetzen(_KANAL)
    return {"ok": True, "indexed": done, "of": len(segs)}


def unindexed_ids(conn, candidate_ids, paramstyle: str = "qmark") -> list:
    """Aufnahmen mit fertigem Transkript, aber noch nicht semantisch indiziert."""
    cand = [int(x) for x in candidate_ids]
    if not cand:
        return []
    cur = conn.cursor()
    ph = "%s" if paramstyle == "format" else "?"
    out = []
    for i in range(0, len(cand), 400):
        chunk = cand[i:i + 400]
        marks = ",".join([ph] * len(chunk))
        rows = cur.execute(
            "SELECT recording_id FROM intel_transcript_meta "
            "WHERE status=" + ph + " AND indexed=0 AND recording_id IN (" + marks + ")",
            [T.DONE] + chunk).fetchall()
        out.extend(r[0] for r in rows)
    return out


def _context_snippet(conn, recording_id: int, t_start: int, paramstyle: str,
                     window: int = 1) -> str:
    """Kleiner Kontext um einen Treffer: das getroffene Segment plus je `window`
       Nachbarn — liest sich im UI besser als ein isolierter Fetzen."""
    segs = T.get_segments(conn, recording_id, paramstyle)
    if not segs:
        return ""
    idx = min(range(len(segs)), key=lambda i: abs(int(segs[i]["start"]) - t_start))
    lo, hi = max(0, idx - window), min(len(segs), idx + window + 1)
    return " ".join(s["text"] for s in segs[lo:hi]).strip()


def search(conn, backend, query: str, k: int = 8, username: str = None,
           paramstyle: str = "qmark", with_context: bool = True, gilt=None) -> dict:
    """Bedeutungs-Suche über alle transkribierten Aufnahmen. `gilt(rid)` sagt,
       ob eine Aufnahme noch zählt: der Vektorspeicher vergisst nicht, wenn eine
       geht, und fünf gelöschte vorneweg ließen sonst keinen Platz für die, die
       es gibt.
       Rückgabe: {ok, query, hits:[{recording_id, t_start, score, text, context}]}.
       Filtert auf KIND='recording' und parst die Segment-Referenz zurück in
       recording_id + Zeitstempel."""
    q = (query or "").strip()
    if not q:
        return {"ok": False, "error": "leere Anfrage", "hits": []}
    menge = max(k * 3, 12)
    while True:
        try:
            res = backend.search(q, k=menge, username=username)
        except Exception as e:  # noqa: BLE001
            # Der Wortlaut ins Log: diese Antwort geht so an den Browser.
            return {"ok": False, "hits": [], "error": "Suche fehlgeschlagen: "
                    + _fehlertext.nach_aussen(e, "archiv-suche")}
        if not res or not res.get("ok"):
            return {"ok": False, "error": (res or {}).get("error", "Backend nicht erreichbar"),
                    "hits": []}
        roh = res.get("hits", [])
        hits = _auswahl(conn, roh, k, paramstyle, with_context, gilt)
        if len(hits) >= k or len(roh) < menge or gilt is None:
            return {"ok": True, "query": q, "hits": hits}
        menge *= 4


def _auswahl(conn, roh, k, paramstyle, with_context, gilt):
    """Aus den Treffern des Vektorspeichers die ersten `k`, die zählen."""
    hits, seen, zaehlt = [], set(), {}
    for h in roh:
        if h.get("kind") and h.get("kind") != KIND:
            continue
        pr = parse_ref(h.get("ref", ""))
        if not pr:
            continue
        rid, t0 = pr
        key = (rid, t0)
        if key in seen:
            continue
        seen.add(key)
        if gilt is not None:
            if rid not in zaehlt:
                zaehlt[rid] = gilt(rid)
            if not zaehlt[rid]:
                continue
        item = {"recording_id": rid, "t_start": t0,
                "score": h.get("score"), "text": h.get("text", ""),
                "username": h.get("username", "")}
        if with_context:
            item["context"] = _context_snippet(conn, rid, t0, paramstyle)
        hits.append(item)
        if len(hits) >= k:
            break
    return hits


def coverage(conn, backend=None, paramstyle: str = "qmark") -> dict:
    """Kennzahlen fürs Dashboard: wie viel des Archivs ist transkribiert/indiziert."""
    st = T.stats(conn, paramstyle)
    out = {"transcribed": st["transcribed"], "indexed": st["indexed"],
           "segments": st["segments"]}
    if backend is not None:
        try:
            out["backend"] = backend.stats() if hasattr(backend, "stats") else {}
        except Exception:  # noqa: BLE001
            out["backend"] = {}
    return out
