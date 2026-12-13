# brain/test_m6.py — M6-Integrationstest
# Mock-HTTP-Server simuliert llama-server (OpenAI-API). V37: ollama-frei.
# Prüft: Backend-Wahl, Kette llamacpp → freeai (B120) und ihre
# Einschränkung (W177), Stundenbudget, Router-Tier llm inkl. Unhandled bei
# Budget-Ende.
# Ausführung: python3 -m brain.test_m6
#
# v5.26: die Cloud-Reserve (nc.freeai) ist eine Attrappe. Bis dahin fragte
# der Test die echten Basen und erwartete, dass sie NICHT antworten — „kein
# stiller Zweit-Backend-Sprung mehr". Das war seit B120 falsch: die Vorgabe
# `auto` faellt absichtlich auf freeai zurueck, wenn lokal nichts antwortet.
# Gruen war der Test nur ohne Netz; die CI nahm ihn deshalb aus („schlaegt
# fehl, sobald der Runner ins Netz darf"). Ein Vertrag, der uebersprungen
# wird, prueft nichts — und dieser hatte die Kette nie geprueft, nur ihr
# Gegenteil behauptet.

import json
import os
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

os.environ["BRAIN_DB"] = os.path.join(tempfile.mkdtemp(), "brain_m6.db")
os.environ["BRAIN_LLM_MAX_CALLS_H"] = "3"
os.environ["BRAIN_LLM_BACKEND"] = "auto"


def _mk_server(handler_cls):
    srv = HTTPServer(("127.0.0.1", 0), handler_cls)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


class LlamaCppMock(BaseHTTPRequestHandler):
    up = True

    def do_GET(self):                      # /health
        self.send_response(200 if self.up else 503)
        self.end_headers()
        self.wfile.write(b'{"status":"ok"}')

    def do_POST(self):                     # /v1/chat/completions
        if not LlamaCppMock.up:
            self.send_response(503)
            self.end_headers()
            return
        n = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(n))
        user = body["messages"][-1]["content"]
        out = {"choices": [{"message": {
            "content": f"[llamacpp] {user[:40]}"}}]}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


class FreeaiMock:
    """Attrappe der Cloud-Reserve: zaehlt jeden Aufruf. Kein Netz — sonst
    haengt das Ergebnis davon ab, ob der Rechner gerade ins Internet darf."""
    up = True
    calls = 0


def _freeai_attrappe():
    from nc import freeai

    def chat_sync(messages, model=None, timeout=None):
        FreeaiMock.calls += 1
        if not FreeaiMock.up:
            return (None, "net")
        return ("[freeai] " + messages[-1]["content"][:40], None)

    freeai.chat_sync = chat_sync
    freeai.alive_sync = lambda timeout=3.0: FreeaiMock.up
    freeai.bases_status = lambda: []


def main():
    _, llama_url = _mk_server(LlamaCppMock)
    os.environ["BRAIN_LLAMACPP_URL"] = llama_url
    _freeai_attrappe()

    # Import NACH dem Env-Setzen (Modul-Konstanten)
    from brain import get_brain
    from brain.llm import BudgetExhausted

    b = get_brain()

    # --- Primär-Backend antwortet ---------------------------------------
    r = b.llm.chat([{"role": "user", "content": "status?"}])
    assert r["ok"] and r["backend"] == "llamacpp" and "[llamacpp]" in r["text"]
    assert FreeaiMock.calls == 0, "lokal antwortet — die Cloud bleibt ungefragt"
    h = b.llm.health()
    assert h["llamacpp"]["up"] and "ollama" not in h   # V37: ollama-frei
    assert h["freeai"]["up"], h          # B120: die Reserve steht im Health

    # --- llamacpp down, Vorgabe auto → die Reserve antwortet (B120) ------
    LlamaCppMock.up = False
    b.llm._health_cache = None          # Cache invalidieren für frischen Probe
    r = b.llm.chat([{"role": "user", "content": "x"}])
    assert r["ok"] and r["backend"] == "freeai" and r["text"] == "[freeai] x", r
    assert FreeaiMock.calls == 1
    # W177: die Cloud kostet die Box nichts und zaehlt nicht ins Budget
    assert b.llm.budget()["used_h"] == 1, b.llm.budget()

    # --- eingeschraenkte Kette (so ruft bot.py) → KEIN Sprung in die Cloud.
    # bot.py hat fuer Chat, AZRAEL und Reaktionen einen eigenen Rueckfall;
    # spraenge chat() hier weiter, fragte der Aufrufer die Cloud zweimal.
    r = b.llm.chat([{"role": "user", "content": "x"}], backends=["llamacpp"])
    assert not r["ok"] and r["backend"] is None, r
    assert FreeaiMock.calls == 1, "backends=['llamacpp'] hat die Cloud gefragt"

    # --- beide tot → ok=False, und der Fehler nennt BEIDE Gruende ---------
    FreeaiMock.up = False
    r = b.llm.chat([{"role": "user", "content": "x"}])
    assert not r["ok"] and "llamacpp" in r["error"] and "freeai" in r["error"], r
    assert FreeaiMock.calls == 2

    # --- BRAIN_LLM_BACKEND=llamacpp erzwingt rein lokal -------------------
    os.environ["BRAIN_LLM_BACKEND"] = "llamacpp"
    FreeaiMock.up = True
    try:
        r = b.llm.chat([{"role": "user", "content": "x"}])
        assert not r["ok"], r
        assert FreeaiMock.calls == 2, "BRAIN_LLM_BACKEND=llamacpp fragte die Cloud"
    finally:
        os.environ["BRAIN_LLM_BACKEND"] = "auto"
    LlamaCppMock.up = True

    # --- Budget: Fehl-Calls zählen NICHT (V37); 2 weitere ok-Calls füllen
    # das 3er-Budget (Call 1 war der erste), der nächste wirft BudgetExhausted.
    r = b.llm.chat([{"role": "user", "content": "y"}])
    assert r["ok"] and b.llm.budget()["remaining"] == 1
    r = b.llm.chat([{"role": "user", "content": "y2"}])
    assert r["ok"] and b.llm.budget()["remaining"] == 0
    # v4.2-W177: das Budget sperrt nur den llamacpp-Schritt. Mit reiner
    # Lokal-Kette (so ruft bot.py) bleibt BudgetExhausted das Ergebnis.
    try:
        b.llm.chat([{"role": "user", "content": "z"}], backends=["llamacpp"])
        raise AssertionError("Budget nicht durchgesetzt")
    except BudgetExhausted:
        pass
    assert b.llm.stats()["budget_denied"] == 1
    # Mit der vollen Kette faellt nur der llamacpp-Schritt aus — die Reserve
    # antwortet, statt dass „Budget verbraucht" ohne eine Cloud-Frage kommt.
    vorher = FreeaiMock.calls
    r = b.llm.chat([{"role": "user", "content": "z"}])
    assert r["ok"] and r["backend"] == "freeai", r
    assert FreeaiMock.calls == vorher + 1 and b.llm.budget()["remaining"] == 0

    # --- Router-Tier llm: Budget-Ende → sauberes Unhandled im Trace --------
    import contextlib
    import sqlite3
    import brain_bridge
    TMP2 = tempfile.mkdtemp()
    bot_db = os.path.join(TMP2, "bot.db")
    c = sqlite3.connect(bot_db)
    c.executescript(
        "CREATE TABLE trackings(id INTEGER PRIMARY KEY, group_id INT, "
        "username TEXT, added_by INT, created_at TEXT, last_live INT, "
        "recording INT, output_file TEXT, pid INT, paused INT DEFAULT 0);"
        "CREATE TABLE restreams(id INTEGER PRIMARY KEY, created_at TEXT, "
        "label TEXT, source_username TEXT, ingest_url TEXT, stream_key "
        "TEXT, transcode INT, enabled INT DEFAULT 1, status TEXT, pid INT, "
        "started_at TEXT, last_error TEXT);"
        "CREATE TABLE recordings(id INTEGER PRIMARY KEY, username TEXT, "
        "filepath TEXT, created_at TEXT);")
    c.commit()
    c.close()

    @contextlib.contextmanager
    def db_conn():
        conn = sqlite3.connect(bot_db)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    brain_bridge.init_bridge(db_conn=db_conn, start_tick=False)

    # Reserve aus: sonst antwortet sie (s. o.), und der Router-Pfad fuer
    # „Budget verbraucht" waere gar nicht erreicht.
    FreeaiMock.up = False
    res = b.router.route("ask", {"prompt": "hi"})
    FreeaiMock.up = True
    assert not res["ok"], res                      # Budget ist verbraucht
    assert any("budget" in str(t.get("skip", "")).lower()
               for t in res["trace"]), res["trace"]

    # Budget künstlich freigeben → Tier llm antwortet
    b.llm._calls.clear()
    res = b.router.route("ask", {"prompt": "status bitte"})
    assert res["ok"] and res["tier"] == "llm"
    assert "[llamacpp]" in res["result"]["text"]

    # unbekanntes Topic OHNE Catchall → fällt komplett durch (kein Budget-Burn)
    used_before = b.llm.budget()["used_h"]
    res = b.router.route("voellig_unbekannt", {})
    assert not res["ok"] and b.llm.budget()["used_h"] == used_before

    print("test_m6 OK — Backend/Fallback/Budget/Slot/Router-Tier-4 grün")


if __name__ == "__main__":
    main()
