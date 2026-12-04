"""nc.kokoroarbeiter — v5.16-W4: ein dauerhafter Kokoro-Prozess (eigenes Programm).

Wird von nc/kokorodienst.py als eigener Prozess gestartet (`python -I
nc/kokoroarbeiter.py --modell ... --stimmen ...`), nie importiert. Er laedt
kokoro-onnx, das Modell (rund 310 MB, int8 rund 90 MB) und die Stimmen EINMAL
und schreibt je Anfrage eine WAV — dieselbe Form, die Piper schreibt
(16 bit PCM, mono), damit alles dahinter unveraendert bleibt.

Protokoll (eine JSON-Zeile je Richtung):
    Start:    -> {"bereit": true, "version": "0.6.1", "stimmen": ["..."], "rate": 24000}
              -> {"bereit": false, "grund": "..."}
    Anfrage:  <- {"text": "...", "aus": "/pfad/y.wav", "stimme": "...",
                  "sprache": "de", "tempo": 1.0}
    Antwort:  -> {"ok": true, "audio_s": 2.4, "rechen_s": 0.6}
              -> {"ok": false, "fehler": "..."}
Endet bei EOF auf stdin.
"""

import argparse
import array
import json
import sys
import time
import wave

# kokoro-onnx klemmt das Tempo selbst auf 0,5–2,0 und wirft darueber hinaus.
TEMPO_MIN, TEMPO_MAX = 0.5, 2.0


def _antwort_melden(ausgabe, daten):
    """Eine Protokollzeile an den Bot — auch fuer jeden Fehler die Meldung."""
    ausgabe.write(json.dumps(daten) + "\n")
    ausgabe.flush()


def tempo(wert):
    """Tempo aus der Anfrage, geklemmt; fehlt es, gilt 1,0. Der Bot schickt
    immer eine Zahl — Muell ist ein Fehler im Aufrufer, und der soll als
    Fehlerantwort beim Bot ankommen (dort laut, und Piper spricht), statt hier
    still zu 1,0 zu werden."""
    t = 1.0 if wert is None else float(wert)
    if t != t:                                       # NaN
        raise ValueError("Tempo ist NaN")
    return min(TEMPO_MAX, max(TEMPO_MIN, t))


def pcm16(proben) -> bytes:
    """float [-1, 1] -> 16 bit PCM, little endian. Geklemmt: ein Ueberschwinger
    ueber 1,0 wuerde sonst als Knacken umbrechen (int16-Ueberlauf). Ohne
    numpy — gemessen 20 ms fuer 5 s Audio bei 24 kHz —, und der Vertrag laeuft auch dort, wo nur die Standardbibliothek liegt."""
    pcm = array.array("h", (int(max(-1.0, min(1.0, float(x))) * 32767) for x in proben))
    if sys.byteorder == "big":
        pcm.byteswap()
    return pcm.tobytes()


def wav_schreiben(pfad, proben, rate):
    """-> Laenge in s. Mono, 16 bit — dieselbe Form wie Piper."""
    daten = pcm16(proben)
    w = wave.open(pfad, "wb")
    try:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(rate))
        w.writeframes(daten)
    finally:
        w.close()
    return len(daten) / 2.0 / float(rate)


def _sprechen(kokoro, stimmen, anfrage):
    t0 = time.monotonic()
    stimme = anfrage.get("stimme") or stimmen[0]
    if stimme not in stimmen:
        raise ValueError("Stimme %r fehlt in der Stimmen-Datei (vorhanden: %s)"
                         % (stimme, ", ".join(stimmen[:12])))
    proben, rate = kokoro.create(anfrage["text"], voice=stimme,
                                 speed=tempo(anfrage.get("tempo")),
                                 lang=anfrage.get("sprache") or "de")
    if proben is None or len(proben) == 0:
        raise ValueError("Kokoro lieferte keine Proben")
    audio_s = wav_schreiben(anfrage["aus"], proben, rate)
    return {"ok": True, "audio_s": round(audio_s, 2),
            "rechen_s": round(time.monotonic() - t0, 3)}


def _laden(argv):
    """-> (kokoro, stimmen, kopf). Jede Ausnahme ist ein Startgrund."""
    p = argparse.ArgumentParser()
    p.add_argument("--modell", required=True)
    p.add_argument("--stimmen", required=True)
    p.add_argument("--threads", type=int, default=0)
    a = p.parse_args(argv)
    import importlib.metadata as _md

    try:
        import onnxruntime as rt
        from kokoro_onnx import Kokoro
    except ImportError as e:
        # Optional (W68): ohne Paket spricht Piper. Der Startgrund nennt den
        # Befehl — „No module named kokoro_onnx" allein sagt nicht, was zu tun ist.
        raise ImportError("%s — Abhilfe: pip install kokoro-onnx (im venv des Bots)" % e) from None
    optionen = rt.SessionOptions()
    if a.threads > 0:
        optionen.intra_op_num_threads = a.threads
        optionen.inter_op_num_threads = 1
    sitzung = rt.InferenceSession(a.modell, sess_options=optionen,
                                  providers=["CPUExecutionProvider"])
    kokoro = Kokoro.from_session(sitzung, a.stimmen)
    stimmen = list(kokoro.get_voices())
    if not stimmen:
        raise ValueError("die Stimmen-Datei enthaelt keine Stimme")
    kopf = {"bereit": True, "version": _md.version("kokoro-onnx"), "stimmen": stimmen,
            "threads": a.threads}
    return kokoro, stimmen, kopf


def main(argv=None):
    ausgabe = sys.__stdout__
    sys.stdout = sys.stderr          # Protokoll nur auf dem echten stdout (W197)
    try:
        kokoro, stimmen, kopf = _laden(sys.argv[1:] if argv is None else argv)
    except Exception as e:      # Import, Modelldatei, Stimmen: alles ein Startgrund
        _antwort_melden(ausgabe, {"bereit": False, "grund": "%s: %s" % (type(e).__name__, e)})
        raise SystemExit(3) from None
    _antwort_melden(ausgabe, kopf)
    for zeile in sys.stdin:
        try:
            antwort = _sprechen(kokoro, stimmen, json.loads(zeile))
        except Exception as e:                       # jeder Fehler ist eine Antwort an den Bot
            _antwort_melden(ausgabe, {"ok": False, "fehler": "%s: %s" % (type(e).__name__, e)})
            continue
        _antwort_melden(ausgabe, antwort)


if __name__ == "__main__":
    main()
