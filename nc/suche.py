"""nc.suche — v4.1-W26: die bestandsweite Suche.

Aus dem Monolithen geloest: sie liest nur die Datenbank und haengt an keinem
Bot-Zustand. Die Route unter /api/search war ihr einziger Aufrufer, und ein
Blueprint mit einer eingebauten 60-Zeilen-Suche waere ein Blueprint mit
Fachlogik gewesen.
"""

import os

from nc.dbwrap import db_conn
from nc.volltext import falten, muster


def _passende(zeilen, q, felder, limit):
    """Die ersten `limit` Zeilen, in denen `q` (gefaltet) vorkommt.

    In Python, weil LOWER() in SQLite nur ASCII kennt: „ärger" fand dort kein
    „Ärger", unter MariaDB schon. Trackings, Archiv und Tags sind kleine
    Tabellen; die Aufnahmen fragt SQL, ihre Namen und Pfade sind ASCII."""
    aus = []
    for r in zeilen:
        if any(q in falten(r[f]) for f in felder):
            aus.append(r)
            if len(aus) >= limit:
                break
    return aus


def universal_search(query: str, limit: int = 30) -> dict:
    """Sucht über Trackings, Aufnahmen, Archiv und Tags.
       Returns kategorisierte Treffer.

    v5.31-W19: `_` und `%` in der Frage sind Zeichen, keine Platzhalter —
    TikTok-Namen tragen staendig Unterstriche, und „dj_max" fand „djxmax".
    Und ein Datenbankfehler fliegt: bis hierher gab er zurueck, was bis dahin
    gefunden war, und die Befehlsleiste zeigte „NO MATCHES"."""
    q = (query or "").strip().lower()
    if not q or len(q) < 2:
        return {"query": q, "results": {}}
    like, wort = muster(q), falten(q)
    results = {"trackings": [], "recordings": [], "archive": [], "tags": []}
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT id, username, group_id, COALESCE(notes, '') AS notes, "
            "  last_live, recording, COALESCE(paused, 0) AS paused "
            "FROM trackings ORDER BY id DESC").fetchall()
        results["trackings"] = [{
            "id": r["id"], "username": r["username"],
            "group_id": r["group_id"], "notes": r["notes"],
            "live": bool(r["last_live"]), "recording": bool(r["recording"]),
            "paused": bool(r["paused"]),
        } for r in _passende(rows, wort, ("username", "notes"), limit)]
        rows = conn.execute(
            "SELECT id, username, filepath, file_size, created_at "
            "FROM recordings WHERE deleted_at IS NULL "
            "  AND (LOWER(username) LIKE ? ESCAPE '!' OR LOWER(filepath) LIKE ? ESCAPE '!') "
            "ORDER BY id DESC LIMIT ?",
            (like, like, limit)).fetchall()
        results["recordings"] = [{
            "id": r["id"], "username": r["username"],
            "filename": os.path.basename(r["filepath"] or ""),
            "size_mb": round((r["file_size"] or 0)/1024/1024, 1),
            "created_at": r["created_at"],
        } for r in rows]
        rows = conn.execute(
            "SELECT id, filename, title, COALESCE(notes, '') AS notes, "
            "  size_bytes, created_at FROM archive ORDER BY id DESC").fetchall()
        results["archive"] = [{
            "id": r["id"], "filename": r["filename"],
            "title": r["title"], "notes": r["notes"],
            "size_mb": round((r["size_bytes"] or 0)/1024/1024, 1),
            "created_at": r["created_at"],
        } for r in _passende(rows, wort, ("filename", "title", "notes"), limit)]
        rows = conn.execute("SELECT tag, COUNT(*) AS c FROM tracking_tags "
                            "GROUP BY tag ORDER BY tag").fetchall()
        results["tags"] = [{"tag": r["tag"], "count": r["c"]}
                           for r in _passende(rows, wort, ("tag",), limit)]
    return {"query": q, "results": results,
            "total": sum(len(v) for v in results.values())}
