"""nc.kokorodienst — v5.16-W4: AZRAELs Stimme ueber Kokoro (bot-frei).

DER TAUSCH
  `_piper_say` fragt zuerst diesen Dienst. Antwortet er nicht — keine
  Modelldatei, startet noch, Startsperre, gestorben —, spricht Piper wie
  bisher. Ausgabe ist dieselbe WAV-Form (16 bit, mono) im selben Ordner;
  Overlay und Restream-Ton merken keinen Unterschied.

EHRLICH ZUR SPRACHE
  Das offizielle Kokoro v1.0 bringt KEINE deutsche Stimme mit (Englisch,
  Spanisch, Franzoesisch, Hindi, Italienisch, Japanisch, Portugiesisch,
  Chinesisch). Deutscher Text mit einer englischen Stimme klingt nach Akzent.
  Deshalb waehlt `auto` Kokoro nur, wenn die Modelldateien DA sind — wer sie
  ablegt, hat sich dafuer entschieden, und KOKORO_STIMME nennt die Stimme
  (eine deutsche aus einem Community-Modell oder bewusst eine andere).

DIE SCHALTER (als Funktionen gelesen)
  TTS_ENGINE            auto | kokoro | piper   (Vorgabe auto)
  KOKORO_MODELL_PATH    leer = erste vorhandene in modelle/kokoro/ (sonst dort erwartet)
  KOKORO_STIMMEN_PATH   leer = erste vorhandene in modelle/kokoro/ (sonst dort erwartet)
  KOKORO_STIMME         leer = erste Stimme der Datei
  KOKORO_SPRACHE        de (espeak-ng-Kennung fuer die Aussprache)
  KOKORO_THREADS        2
  KOKORO_NICE           5
  KOKORO_ZEITLIMIT_S    30
"""

import importlib.util
import os

from nc import arbeiterdienst

_SKRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kokoroarbeiter.py")
ENGINES = ("auto", "kokoro", "piper")
ORDNER = os.path.join("modelle", "kokoro")
# Die Dateinamen der kokoro-onnx-Veroeffentlichung — wer sie unveraendert
# ablegt, muss nichts einstellen. int8 zuerst: ein Viertel des Speichers.
MODELL_NAMEN = ("kokoro-v1.0.int8.onnx", "kokoro-v1.0.fp16.onnx", "kokoro-v1.0.onnx",
                "kokoro.onnx")
STIMMEN_NAMEN = ("voices-v1.0.bin", "voices.bin")


def engine() -> str:
    w = os.getenv("TTS_ENGINE", "auto").strip().lower()
    return w if w in ENGINES else "auto"


def _datei(env, namen) -> str:
    """Gesetzter Pfad (auch wenn er fehlt — der Start sagt dann laut, welche
    Datei fehlt), sonst die erste vorhandene im Ordner, sonst der Ort, an dem
    die erste erwartet wird. So nennen lage() und jede Startmeldung den Pfad,
    an den die Datei gehoert, statt eines leeren Feldes."""
    gesetzt = os.getenv(env, "").strip()
    if gesetzt:
        return os.path.abspath(gesetzt)
    kandidaten = [os.path.abspath(os.path.join(ORDNER, n)) for n in namen]
    return next((p for p in kandidaten if os.path.isfile(p)), kandidaten[0])


def modell_pfad() -> str:
    return _datei("KOKORO_MODELL_PATH", MODELL_NAMEN)


def stimmen_pfad() -> str:
    return _datei("KOKORO_STIMMEN_PATH", STIMMEN_NAMEN)


def installiert() -> bool:
    return importlib.util.find_spec("kokoro_onnx") is not None


def dateien_da() -> bool:
    return os.path.isfile(modell_pfad()) and os.path.isfile(stimmen_pfad())


def an() -> bool:
    e = engine()
    return e == "kokoro" or (e == "auto" and installiert() and dateien_da())


_zahl = arbeiterdienst.zahl_aus_env       # Unsinn in der .env wird gemeldet, nicht geschluckt


def argumente() -> list:
    return ["--modell", modell_pfad(), "--stimmen", stimmen_pfad(),
            "--threads", str(int(_zahl("KOKORO_THREADS", 2, 1, 64)))]


DIENST = arbeiterdienst.Dienst(
    "Kokoro", _SKRIPT, an=an, argumente=argumente, start_frist_s=180.0,
    nice=lambda: int(_zahl("KOKORO_NICE", 5, 0, 19)))


def tempo_aus_laenge(laenge) -> float:
    """Piper rechnet mit length_scale (groesser = langsamer), Kokoro mit
    speed (groesser = schneller). Der Regie-Faktor aus F100 wirkt damit
    auf beide gleich. Der Bot reicht immer eine Zahl (_stimme_laenge);
    alles andere ist ein Fehler im Aufrufer und soll als solcher auffallen."""
    return max(0.5, min(2.0, 1.0 / max(0.5, min(2.0, float(laenge)))))


async def sprechen(text, aus, laenge=1.0) -> dict:
    """-> {"ok", "ersatz", "grund", "audio_s", "rechen_s"}."""
    return await DIENST.anfrage(
        {"text": text, "aus": os.path.abspath(aus),
         "stimme": os.getenv("KOKORO_STIMME", "").strip(),
         "sprache": os.getenv("KOKORO_SPRACHE", "de").strip() or "de",
         "tempo": tempo_aus_laenge(laenge)},
        _zahl("KOKORO_ZEITLIMIT_S", 30, 5, 300))


def lage() -> dict:
    return dict(DIENST.lage(), engine=engine(), installiert=installiert(),
                dateien=dateien_da())
