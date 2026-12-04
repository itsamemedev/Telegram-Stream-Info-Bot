#!/usr/bin/env python3
"""tools/modellmessung.py — v5.16-W4: misst die getauschten Modelle auf DIESER Box.

W4 bringt drei Tausche mit Rueckweg: Parakeet statt Whisper (Transkript),
Kokoro statt Piper (Stimme), Qwen3.5-35B-A3B statt Qwen3-14B (Sprachmodell).
Jeder ist mit „schneller" begruendet — und keine dieser Zahlen ist auf der
Box des Betreibers gemessen. W108 hat die Regel aufgeschrieben: „Wer eine
Ersparnis in die Kostentabelle schreibt, misst sie vorher." Dieses Werkzeug
misst; es entscheidet nichts und stellt nichts um.

    python3 tools/modellmessung.py llm                      Einlesen/Erzeugen in Token/s
    python3 tools/modellmessung.py transkript aufnahme.wav  Parakeet gegen Whisper
    python3 tools/modellmessung.py stimme "Ein Satz."       Kokoro gegen Piper
    --runden N (Vorgabe 3)   --json   (Maschinenlesbar, eine Zeile)

Gemessen wird der Median ueber die Runden — die erste Runde laedt Caches und
waere allein ein Zerrbild. Der Echtzeitfaktor (RTF) ist Rechenzeit durch
Audiolaenge: unter 1 haelt der Weg mit, darueber staut sich der Rueckstand.
Die QUALITAET misst das Werkzeug nicht: es druckt die erkannten Texte
nebeneinander, das Urteil bleibt beim Ohr und Auge des Betreibers.

Exitcodes: 0 gemessen, 1 ein Weg war nicht messbar (Grund steht da),
2 Aufruffehler.
"""

import argparse
import asyncio
import json
import os
import statistics
import sys
import tempfile
import time
import urllib.error
import urllib.request
import wave

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if WURZEL not in sys.path:
    sys.path.insert(0, WURZEL)

PROMPT = ("Fasse in drei Saetzen zusammen, warum ein Livestream-Moderator "
          "ruhig bleiben sollte, wenn der Chat eskaliert.")


def median(werte):
    w = [x for x in werte if isinstance(x, (int, float))]
    return round(statistics.median(w), 2) if w else None


def rtf(rechen_s, audio_s):
    """Echtzeitfaktor; None, wenn eine der beiden Zahlen fehlt."""
    if not rechen_s or not audio_s:
        return None
    return round(float(rechen_s) / float(audio_s), 3)


def wav_dauer(pfad):
    with wave.open(pfad, "rb") as w:
        return w.getnframes() / float(w.getframerate() or 1)


# ── Sprachmodell ───────────────────────────────────────────────────────────

def _post(url, daten, zeitlimit):
    anfrage = urllib.request.Request(url, data=json.dumps(daten).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(anfrage, timeout=zeitlimit) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def _modellname(url):
    try:
        with urllib.request.urlopen(url + "/v1/models", timeout=10) as r:
            daten = json.loads(r.read().decode("utf-8", "replace"))
        return ((daten.get("data") or [{}])[0].get("id")) or "?"
    except (OSError, ValueError) as e:
        return "? (%s)" % type(e).__name__


def llm_messen(url, runden, token, zeitlimit=600):
    """-> dict. cache_prompt ist AUS: sonst misst Runde zwei den Cache, nicht
    das Einlesen (der Bot nutzt den Cache — W196 —, aber die Frage hier ist,
    was das Modell kann)."""
    url = url.rstrip("/")
    erg = {"weg": "llm", "url": url, "modell": _modellname(url), "runden": []}
    for _ in range(runden):
        t0 = time.monotonic()
        try:
            j = _post(url + "/v1/chat/completions",
                      {"messages": [{"role": "user", "content": PROMPT}],
                       "max_tokens": token, "temperature": 0, "stream": False,
                       "cache_prompt": False,
                       "chat_template_kwargs": {"enable_thinking": False}}, zeitlimit)
        except (OSError, ValueError) as e:
            erg["fehler"] = "%s: %s" % (type(e).__name__, e)
            return erg
        t = j.get("timings") if isinstance(j.get("timings"), dict) else {}
        erg["runden"].append({"einlesen_tps": t.get("prompt_per_second"),
                              "erzeugen_tps": t.get("predicted_per_second"),
                              "erzeugt": t.get("predicted_n"),
                              "gesamt_s": round(time.monotonic() - t0, 2)})
    for k in ("einlesen_tps", "erzeugen_tps", "gesamt_s"):
        erg[k] = median(r[k] for r in erg["runden"])
    if erg["erzeugen_tps"] is None:
        erg["fehler"] = "der Server liefert keine `timings` (kein llama-server?)"
    return erg


# ── Transkript ─────────────────────────────────────────────────────────────

async def _parakeet(wav, runden):
    from nc import parakeetdienst as pd
    erg = {"weg": "parakeet", "runden": []}
    if not await pd.DIENST.bereit_machen():
        erg["fehler"] = pd.DIENST.grund or "startet nicht"
        return erg
    erg["kopf"] = {k: v for k, v in pd.DIENST.kopf.items() if k != "bereit"}
    try:
        for _ in range(runden):
            a = await pd.transkribieren(wav)
            if not a.get("ok"):
                erg["fehler"] = a.get("grund") or a.get("fehler") or "?"
                break
            erg["runden"].append({"rtf": rtf(a.get("rechen_s"), a.get("audio_s")),
                                  "rechen_s": a.get("rechen_s")})
            erg["text"] = a.get("text", "")
    finally:
        await pd.DIENST.beenden()
    erg["rtf"] = median(r["rtf"] for r in erg["runden"])
    return erg


def _whisper(wav, runden):
    erg = {"weg": "whisper", "runden": []}
    name = os.getenv("WHISPER_MODEL", "").strip() or "base"
    try:
        from faster_whisper import WhisperModel
        modell = WhisperModel(name, device="cpu", compute_type="int8",
                              cpu_threads=int(os.getenv("WHISPER_CPU_THREADS", "2") or 2))
    except Exception as e:      # nicht installiert, Download, CTranslate2
        erg["fehler"] = "%s: %s" % (type(e).__name__, e)
        return erg
    erg["kopf"] = {"modell": name}
    audio = wav_dauer(wav)
    for _ in range(runden):
        t0 = time.monotonic()
        segs, _info = modell.transcribe(wav, language=os.getenv("WHISPER_LANG", "de") or None,
                                        beam_size=1, vad_filter=True)
        text = " ".join(s.text.strip() for s in segs).strip()
        rechen = time.monotonic() - t0
        erg["runden"].append({"rtf": rtf(rechen, audio), "rechen_s": round(rechen, 3)})
        erg["text"] = text
    erg["rtf"] = median(r["rtf"] for r in erg["runden"])
    return erg


def transkript_messen(wav, runden):
    return [asyncio.run(_parakeet(wav, runden)), _whisper(wav, runden)]


# ── Stimme ─────────────────────────────────────────────────────────────────

async def _kokoro(text, runden, ordner):
    from nc import kokorodienst as kd
    erg = {"weg": "kokoro", "runden": []}
    if not await kd.DIENST.bereit_machen():
        erg["fehler"] = kd.DIENST.grund or "startet nicht"
        return erg
    erg["kopf"] = {k: v for k, v in kd.DIENST.kopf.items() if k not in ("bereit", "stimmen")}
    try:
        for i in range(runden):
            a = await kd.sprechen(text, os.path.join(ordner, "kokoro_%d.wav" % i))
            if not a.get("ok"):
                erg["fehler"] = a.get("grund") or a.get("fehler") or "?"
                break
            erg["runden"].append({"rtf": rtf(a.get("rechen_s"), a.get("audio_s")),
                                  "rechen_s": a.get("rechen_s")})
    finally:
        await kd.DIENST.beenden()
    erg["rtf"] = median(r["rtf"] for r in erg["runden"])
    return erg


async def _piper(text, runden, ordner, modell):
    from nc import piperdienst as pdi
    erg = {"weg": "piper", "runden": []}
    if not modell or not os.path.isfile(modell):
        erg["fehler"] = "kein Piper-Modell (--piper-modell /pfad/stimme.onnx)"
        return erg
    erg["kopf"] = {"modell": os.path.basename(modell)}
    try:
        for i in range(runden):
            aus = os.path.join(ordner, "piper_%d.wav" % i)
            t0 = time.monotonic()
            ok = await pdi.sprechen(modell, text, aus, 1.0)
            rechen = time.monotonic() - t0
            if not ok or not os.path.isfile(aus):
                erg["fehler"] = pdi.lage().get("grund") or "Piper-Arbeiter nicht nutzbar"
                break
            erg["runden"].append({"rtf": rtf(rechen, wav_dauer(aus)), "rechen_s": round(rechen, 3)})
    finally:
        await pdi.beenden()
    # Runde 1 enthaelt den Start des Arbeiters — der Median fängt das ab.
    erg["rtf"] = median(r["rtf"] for r in erg["runden"])
    return erg


def stimme_messen(text, runden, piper_modell):
    with tempfile.TemporaryDirectory(prefix="nc-messung-") as ordner:
        return [asyncio.run(_kokoro(text, runden, ordner)),
                asyncio.run(_piper(text, runden, ordner, piper_modell))]


# ── Ausgabe ────────────────────────────────────────────────────────────────

def zeile(e) -> str:
    if e.get("fehler"):
        return "  %-9s nicht messbar: %s" % (e["weg"], e["fehler"])
    if e["weg"] == "llm":
        return "  %-9s %s — einlesen %s Token/s, erzeugen %s Token/s, je Antwort %s s" % (
            "llm", e["modell"], e["einlesen_tps"], e["erzeugen_tps"], e["gesamt_s"])
    kopf = ", ".join("%s=%s" % kv for kv in sorted((e.get("kopf") or {}).items()))
    aus = "  %-9s RTF %s (%s)" % (e["weg"], e["rtf"], kopf or "-")
    if "text" in e:
        aus += "\n            „%s“" % (e["text"][:200] or "(kein Text)")
    return aus


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("was", choices=("llm", "transkript", "stimme"))
    p.add_argument("eingabe", nargs="?", default="")
    p.add_argument("--runden", type=int, default=3)
    p.add_argument("--token", type=int, default=128)
    p.add_argument("--url", default="")
    p.add_argument("--piper-modell", default="")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if a.runden < 1 or a.runden > 50:
        p.error("--runden zwischen 1 und 50")
    if a.was == "llm":
        url = a.url or os.getenv("BRAIN_LLAMACPP_URL", "") or "http://127.0.0.1:8080"
        ergebnisse = [llm_messen(url, a.runden, a.token)]
    elif a.was == "transkript":
        if not a.eingabe or not os.path.isfile(a.eingabe):
            p.error("transkript braucht eine WAV-Datei (16 bit PCM)")
        ergebnisse = transkript_messen(a.eingabe, a.runden)
    else:
        text = a.eingabe or "Willkommen im Stream. Ich bin AZRAEL, und ich sehe alles."
        ergebnisse = stimme_messen(text, a.runden,
                                   a.piper_modell or os.getenv("PIPER_MODEL", ""))
    if a.json:
        print(json.dumps(ergebnisse, ensure_ascii=False))
    else:
        print("Modellmessung (%s, %d Runden, Median):" % (a.was, a.runden))
        for e in ergebnisse:
            print(zeile(e))
    return 1 if any(e.get("fehler") for e in ergebnisse) else 0


if __name__ == "__main__":
    sys.exit(main())
