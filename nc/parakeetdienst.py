"""nc.parakeetdienst — v5.16-W4: Live-Transkript ueber Parakeet (bot-frei).

DER TAUSCH
  Das Live-Transkript (`_whisper_transcribe`, 12-s-Stuecke fuer AZRAELs
  Reaktionen) fragt zuerst diesen Dienst. Antwortet er nicht — nicht
  installiert, startet noch, Startsperre, gestorben —, arbeitet faster-whisper
  wie bisher. Die Archiv-Transkripte mit Zeitstempeln bleiben bei Whisper:
  dort zaehlen die Segmentgrenzen, und die liefert onnx-asr in dieser Form
  nicht.

DIE SCHALTER (als Funktionen gelesen, nie als Modul-Konstante)
  TRANSKRIPT_ENGINE   auto | parakeet | whisper   (Vorgabe auto)
      auto      Parakeet, wenn onnx-asr installiert ist — sonst still Whisper.
                Ein nicht installiertes Paket ist der Normalfall und kein
                Alarm (Begruendung aus W85).
      parakeet  immer fragen; scheitert der Start, sagt das Log laut warum.
      whisper   nie fragen.
  PARAKEET_MODELL       nemo-parakeet-tdt-0.6b-v3 (onnx-asr-Name)
  PARAKEET_MODELL_DIR   leer = Hugging-Face-Cache (rund 600 MB beim ersten Start)
  PARAKEET_QUANT        int8 (leer = volle Genauigkeit)
  PARAKEET_THREADS      Vorgabe: halbe Kernzahl, hoechstens 4
  PARAKEET_NICE         10 — das Sendebild hat Vorrang
  PARAKEET_ZEITLIMIT_S  60
"""

import importlib.util
import os

from nc import arbeiterdienst

_SKRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parakeetarbeiter.py")
ENGINES = ("auto", "parakeet", "whisper")


def engine() -> str:
    w = os.getenv("TRANSKRIPT_ENGINE", "auto").strip().lower()
    return w if w in ENGINES else "auto"


def installiert() -> bool:
    return importlib.util.find_spec("onnx_asr") is not None


def an() -> bool:
    e = engine()
    return e == "parakeet" or (e == "auto" and installiert())


_zahl = arbeiterdienst.zahl_aus_env       # Unsinn in der .env wird gemeldet, nicht geschluckt


def threads() -> int:
    vorgabe = max(1, min(4, (os.cpu_count() or 2) // 2))
    return int(_zahl("PARAKEET_THREADS", vorgabe, 1, 64))


def zeitlimit() -> float:
    return _zahl("PARAKEET_ZEITLIMIT_S", 60, 5, 600)


def argumente() -> list:
    aus = ["--modell", os.getenv("PARAKEET_MODELL", "").strip() or "nemo-parakeet-tdt-0.6b-v3",
           "--quant", os.getenv("PARAKEET_QUANT", "int8").strip(),
           "--threads", str(threads())]
    pfad = os.getenv("PARAKEET_MODELL_DIR", "").strip()
    if pfad:
        aus += ["--pfad", os.path.abspath(pfad)]
    return aus


DIENST = arbeiterdienst.Dienst(
    "Parakeet", _SKRIPT, an=an, argumente=argumente,
    nice=lambda: int(_zahl("PARAKEET_NICE", 10, 0, 19)))


async def transkribieren(wav) -> dict:
    """-> {"ok", "ersatz", "grund", "text", "audio_s", "rechen_s"}."""
    return await DIENST.anfrage({"wav": os.path.abspath(wav)}, zeitlimit())


def folge(erg) -> str:
    """Was der Bot mit einer Antwort tut: "text" (Parakeet hat geliefert),
    "whisper" (der alte Weg uebernimmt: Paket fehlt, Start, Ausfall, eine Datei,
    die `wave` nicht liest, ffmpeg aber schon) oder "verwerfen" — nur beim
    Zeitlimit. Dann ist die Box ausgelastet, und Whisper zusaetzlich zu laden
    machte genau das schlimmer, was den Abschnitt gerade verzoegert hat."""
    if erg.get("ok"):
        return "text"
    if not erg.get("ersatz") and str(erg.get("grund") or "").startswith("Zeitlimit"):
        return "verwerfen"
    return "whisper"


def anzeige(stand, whisper_modell, whisper_threads) -> dict:
    """Welche Engine das Deck unter dem Transkript nennt: die, die zuletzt
    gerechnet hat (`engine` aus messen() bzw. Whispers Lauf). Fest „Whisper ·
    Modell base · 2 Threads" neben einem Echtzeitfaktor, den Parakeet gemessen
    hat, waere eine Fehlanzeige — dem falschen Modell zugeschrieben."""
    if stand.get("engine") == "parakeet":
        k = DIENST.kopf
        return {"engine": "parakeet", "modell": k.get("modell") or argumente()[1],
                "threads": k.get("threads") or threads()}
    return {"engine": "whisper", "modell": whisper_modell, "threads": whisper_threads}


def messen(stand, erg) -> float:
    """Echtzeitfaktor wie bei Whisper (B127-PERF) in DASSELBE Zustandsfeld —
    sonst zeigte das Deck nach dem Wechsel weiter die alten Whisper-Zahlen
    und niemand saehe, ob Parakeet mit dem Audio mithaelt. -> RTF."""
    rechen = float(erg.get("rechen_s") or 0.0)
    audio = float(erg.get("audio_s") or 0.0)
    rtf = rechen / audio if audio > 0 else 0.0
    stand["engine"] = "parakeet"
    stand["last_ms"] = round(rechen * 1000)
    stand["last_rtf"] = round(rtf, 2)
    stand["rtf_avg"] = round(rtf if not stand.get("rtf_avg")
                             else stand["rtf_avg"] * 0.8 + rtf * 0.2, 2)
    stand["parakeet_runs"] = stand.get("parakeet_runs", 0) + 1
    return rtf


def lage() -> dict:
    return dict(DIENST.lage(), engine=engine(), installiert=installiert())
