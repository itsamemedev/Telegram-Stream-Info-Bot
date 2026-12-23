"""Unit-Tests für nc.intel (Transkript-Substrat + semantisches Archiv).
Läuft ohne den Bot — Embedding-Backend wird gefaked. `python nc/intel/test_intel.py`."""
import math
import sqlite3
import sys

from nc.intel import library as L
from nc.intel import transcripts as T

P = 0


def ok(m):
    global P
    P += 1
    print("  \u2713", m)


class FakeSem:
    """Bag-of-words + Cosinus — spiegelt die SemanticMemory-API."""
    def __init__(self):
        self.rows = []

    def _v(self, t):
        d = {}
        for w in t.lower().replace(".", " ").split():
            d[w] = d.get(w, 0) + 1
        return d

    def index_text(self, kind, user, text, ref="", ts=None):
        self.rows.append((kind, user, ref, text, self._v(text)))
        return True

    def search(self, q, k=8, username=None):
        qv = self._v(q)
        hits = []
        for kind, u, ref, text, v in self.rows:
            keys = set(qv) | set(v)
            dot = sum(qv.get(x, 0) * v.get(x, 0) for x in keys)
            na = math.sqrt(sum(x * x for x in qv.values()))
            nb = math.sqrt(sum(x * x for x in v.values()))
            hits.append({"kind": kind, "username": u, "ref": ref, "text": text,
                         "score": round(dot / (na * nb) if na and nb else 0, 4)})
        hits.sort(key=lambda h: h["score"], reverse=True)
        return {"ok": True, "hits": hits[:k]}

    def stats(self):
        return {"vectors": len(self.rows)}


def main():
    conn = sqlite3.connect(":memory:")
    T.ensure_schema(conn)
    ok("Schema angelegt (idempotent)")
    T.ensure_schema(conn)  # zweimal → kein Fehler

    segs = [
        {"start": 0, "end": 5, "text": "Willkommen, heute kochen wir ein Rezept mit Nudeln."},
        {"start": 5, "end": 9, "text": "ja"},   # zu kurz zum Indexieren
        {"start": 9, "end": 15, "text": "Danach geht es um Politik und Nachrichten."},
    ]
    n = T.save_segments(conn, 7, segs, lang="de")
    assert n == 3, n
    ok("save_segments speichert 3 Segmente")
    assert "Nudeln" in T.full_text(conn, 7)
    ok("full_text zusammengesetzt")
    m = T.get_meta(conn, 7)
    assert m["status"] == T.DONE and m["seg_count"] == 3 and not m["indexed"]
    ok("Meta: status=done, seg_count=3, indexed=false")
    assert sorted(T.pending_ids(conn, [6, 7, 8])) == [6, 8]
    ok("pending_ids: nur nicht-transkribierte (6,8)")

    be = FakeSem()
    ix = L.index_recording(conn, be, 7, username="chef")
    assert ix["ok"] and ix["indexed"] == 2, ix   # 'ja' übersprungen
    ok("index_recording: 2 von 3 Segmenten (Kurz-Segment übersprungen)")
    assert T.get_meta(conn, 7)["indexed"] is True
    ok("Meta indexed-Flag gesetzt")
    assert L.unindexed_ids(conn, [7]) == []
    ok("unindexed_ids leer nach Index")

    r = L.search(conn, be, "Kochen Rezept Nudeln", k=3)
    assert r["ok"] and r["hits"], r
    top = r["hits"][0]
    assert top["recording_id"] == 7 and top["t_start"] == 0, top
    ok("search: Treffer → recording_id + t_start (Rezept @0)")
    assert top.get("context")
    ok("search: Kontext-Snippet vorhanden")

    r2 = L.search(conn, be, "Politik Nachrichten", k=2)
    assert r2["hits"][0]["t_start"] == 9, r2["hits"][0]
    ok("search: 'Politik' → t_start 9")

    assert L.parse_ref("rec:12:345") == (12, 345)
    assert L.parse_ref("kaputt") is None
    ok("parse_ref robust")

    r3 = L.search(conn, be, "", k=3)
    assert not r3["ok"]
    ok("search: leere Anfrage sauber abgelehnt")

    class Kaputt:
        def search(self, *a, **k):
            raise OSError("/home/x/brain.db: unable to open")
    r4 = L.search(conn, Kaputt(), "x")
    assert not r4["ok"] and r4["hits"] == [] and "OSError" in r4["error"], r4
    assert "/home/x" not in r4["error"], r4
    ok("search: Ausfall nennt die Art, nicht den Pfad")

    cov = L.coverage(conn, be)
    assert cov["transcribed"] == 1 and cov["indexed"] == 1 and cov["segments"] == 3
    ok("coverage-Kennzahlen korrekt")

    # transcribe_and_store mit injizierter Segment-Funktion (kein echtes Whisper)
    res = T.transcribe_and_store(conn, 9, "/tmp/fake.mp4",
                                 segment_fn=lambda p: [{"start": 0, "end": 2, "text": "Testlauf."}])
    assert res["ok"] and res["segments"] == 1
    ok("transcribe_and_store (DI) speichert Segmente")
    bad = T.transcribe_and_store(conn, 10, "/x",
                                 segment_fn=lambda p: (_ for _ in ()).throw(RuntimeError("boom")))
    assert not bad["ok"] and T.get_meta(conn, 10)["status"] == T.FAILED
    ok("transcribe_and_store: Fehler → Status FAILED, wirft nicht")


    print(f"test_intel OK — {P} Checks grün")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as e:
        print("FAIL:", e)
        sys.exit(1)
