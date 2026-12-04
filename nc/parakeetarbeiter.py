"""nc.parakeetarbeiter — v5.16-W4: ein dauerhafter Parakeet-Prozess (eigenes Programm).

Wird von nc/parakeetdienst.py als eigener Prozess gestartet (`python -I
nc/parakeetarbeiter.py --modell ...`), nie importiert. Er laedt onnx-asr und
das Modell EINMAL und schreibt je Anfrage den erkannten Text.

Warum Parakeet neben Whisper: nvidia/parakeet-tdt-0.6b-v3 erkennt 25
europaeische Sprachen, Deutsch eingeschlossen, und ist als int8-ONNX fuer die
CPU gebaut. OB es auf dieser Box schneller und besser ist als faster-whisper,
sagt tools/modellmessung.py auf dem Server — hier steht es nicht als Tatsache.

Warum ein eigener Prozess: dieselbe Regel wie bei Piper (v5.3-W193). Ein
haengendes onnxruntime laesst sich als Prozess beenden, als Thread nicht.

Protokoll (eine JSON-Zeile je Richtung):
    Start:    -> {"bereit": true, "version": "0.12.0", "modell": "...", "quant": "int8"}
              -> {"bereit": false, "grund": "..."}
    Anfrage:  <- {"wav": "/pfad/x.wav"}
    Antwort:  -> {"ok": true, "text": "...", "audio_s": 12.0, "rechen_s": 0.8}
              -> {"ok": false, "fehler": "..."}
Endet bei EOF auf stdin.
"""

import argparse
import json
import os
import sys
import tempfile
import time
import wave

# onnx-asr rechnet ein Stueck in EINEM Durchgang; Speicher und Rechenzeit
# wachsen mit seiner Laenge. Das Live-Transkript schickt 12-s-Stuecke
# (WHISPER_CHUNK_SECS); wer das hochdreht, bekommt hier Fenster statt eines
# Speichersprungs.
FENSTER_S = 20.0
# Ein Rest unter 0,3 s traegt kein Wort, erzeugt aber gern ein Fuellwort.
REST_MIN_S = 0.3


def _antwort_melden(ausgabe, daten):
    """Eine Protokollzeile an den Bot — auch fuer jeden Fehler die Meldung."""
    ausgabe.write(json.dumps(daten) + "\n")
    ausgabe.flush()


def fenster(laenge, rate):
    """Grenzen (anfang, ende) in Frames; ein zu kurzer Rest entfaellt."""
    schritt = max(1, int(FENSTER_S * rate))
    rest_min = int(REST_MIN_S * rate)
    aus = []
    for anfang in range(0, laenge, schritt):
        ende = min(laenge, anfang + schritt)
        if ende - anfang >= rest_min or not aus:
            aus.append((anfang, ende))
    return aus


def stuecke(pfad, ordner):
    """-> (Liste von WAV-Pfaden, Audiolaenge in s). Bis FENSTER_S die Datei
    selbst; darueber Fenster als eigene WAV-Dateien in `ordner` — ueber
    `wave`, ohne numpy, damit die Vertraege auch dort laufen, wo nur die
    Standardbibliothek liegt."""
    with wave.open(pfad, "rb") as w:
        rate, frames = w.getframerate(), w.getnframes()
        audio_s = frames / float(rate or 1)
        if frames <= FENSTER_S * rate:
            return ([pfad] if frames else []), audio_s
        param = w.getparams()
        aus = []
        for i, (anfang, ende) in enumerate(fenster(frames, rate)):
            w.setpos(anfang)
            teil = os.path.join(ordner, "fenster_%03d.wav" % i)
            z = wave.open(teil, "wb")
            try:
                z.setparams(param)
                z.writeframes(w.readframes(ende - anfang))
            finally:
                z.close()
            aus.append(teil)
    return aus, audio_s


def _erkennen(modell, anfrage):
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="nc-parakeet-") as ordner:
        teile, audio_s = stuecke(anfrage["wav"], ordner)
        texte = modell.recognize(teile) if teile else []
    text = " ".join(t.strip() for t in texte if t and t.strip())
    return {"ok": True, "text": text, "audio_s": round(audio_s, 2),
            "rechen_s": round(time.monotonic() - t0, 3)}


def _laden(argv):
    """-> (modell, kopf). Jede Ausnahme ist ein Startgrund."""
    p = argparse.ArgumentParser()
    p.add_argument("--modell", default="nemo-parakeet-tdt-0.6b-v3")
    p.add_argument("--pfad", default="")
    p.add_argument("--quant", default="int8")
    p.add_argument("--threads", type=int, default=0)
    a = p.parse_args(argv)
    import importlib.metadata as _md

    try:
        import onnx_asr
        import onnxruntime as rt
    except ImportError as e:
        # Optional (W68): ohne Paket transkribiert Whisper. Der Startgrund nennt
        # den Befehl; `hub` laedt das Modell beim ersten Start von Hugging Face.
        raise ImportError('%s — Abhilfe: pip install "onnx-asr[cpu,hub]" (im venv des Bots)'
                          % e) from None
    optionen = rt.SessionOptions()
    if a.threads > 0:
        # Ohne Grenze nimmt onnxruntime jeden Kern — auf derselben Box, auf
        # der der Restream transkodiert (dieselbe Abwaegung wie WHISPER_THREADS).
        optionen.intra_op_num_threads = a.threads
        optionen.inter_op_num_threads = 1
    modell = onnx_asr.load_model(a.modell, a.pfad or None,
                                 quantization=(a.quant or None), sess_options=optionen)
    kopf = {"bereit": True, "version": _md.version("onnx-asr"), "modell": a.modell,
            "quant": a.quant or "fp32", "threads": a.threads}
    return modell, kopf


def main(argv=None):
    ausgabe = sys.__stdout__
    # Bibliotheken, die auf stdout schreiben (Fortschrittsbalken, Hinweise),
    # braechten das Zeilenprotokoll aus dem Takt (Befund v5.6-W197 bei Piper).
    sys.stdout = sys.stderr
    try:
        modell, kopf = _laden(sys.argv[1:] if argv is None else argv)
    except Exception as e:      # Import, Download, Modelldatei: alles ein Startgrund
        _antwort_melden(ausgabe, {"bereit": False, "grund": "%s: %s" % (type(e).__name__, e)})
        raise SystemExit(3) from None
    _antwort_melden(ausgabe, kopf)
    for zeile in sys.stdin:
        try:
            antwort = _erkennen(modell, json.loads(zeile))
        except Exception as e:                       # jeder Fehler ist eine Antwort an den Bot
            _antwort_melden(ausgabe, {"ok": False, "fehler": "%s: %s" % (type(e).__name__, e)})
            continue
        _antwort_melden(ausgabe, antwort)


if __name__ == "__main__":
    main()
