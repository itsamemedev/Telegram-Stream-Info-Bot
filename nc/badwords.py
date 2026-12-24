"""nc.badwords — v4.1-W18: Bannwortliste und Lern-Warteschlange als Datei.

════════════════════════════════════════════════════════════════════════
WARUM DIESES MODUL
════════════════════════════════════════════════════════════════════════
Die neun Routen unter `/api/kickmod` sind zur Haelfte Dateiarbeit: Liste
lesen, Liste schreiben, Basisliste holen, gelernte Kandidaten annehmen oder
verwerfen. Genau diese Haelfte haette als Blueprint fuenf Eintraege in
nc/ctx.py gekostet — bei 24 von 25 belegten Plaetzen ist das der ganze Rest.

Dieselbe Reihenfolge wie in W117: erst die Datenschicht aufloesen, dann sind
die Routen umsonst. Hier steht deshalb alles, was mit den beiden JSON-Dateien
unter RECORDINGS_DIR zu tun hat — ohne Flask, ohne Bot, ohne Netzzwang.

Zwei Dinge, die absichtlich so sind:

* **Geschrieben wird ueber eine Zwischendatei und `os.replace`.** Ein Absturz
  mitten im Schreiben darf die Bannwortliste nicht halbieren: danach
  moderiert der Bot still schwaecher, und niemand sieht es.
* **Gelernte Woerter werden NIE automatisch gebannt.** Was die KI als toxisch
  flaggt, ist ein Kandidat. Eine Fehleinschaetzung des Modells wuerde sonst
  Unschuldige sperren — die Uebernahme ist eine bewusste Handlung im
  Dashboard.

Der Ablageort kommt per `configure(...)`, nicht als Modul-Konstante: `.env`
ist beim Import teils noch nicht geladen (CLAUDE.md, "Modul-Konstanten
frieren .env ein").
"""

import functools
import json
import os
import re

from nc.shield import _shield_normalize as _entarnt

# LDNOOBW ist eine freie Basisliste. Zusammensetzungen sind fuer Deutsch
# gewollt ("arsch" -> "Arschgeige") — aber am WORTANFANG, siehe treffer().
# Bis v5.35 zaehlte jede Fundstelle irgendwo im Satz: "ische" traf
# "zwischen", "arsch" traf "marschieren". Jeder Treffer ist eine Auszeit.
LDNOOBW_DE_URL = ("https://raw.githubusercontent.com/LDNOOBW/"
                  "List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words/master/de")
CAP = 300

FALLBACK_DE = [
    "analritter", "arsch", "arschficker", "arschlecker", "arschloch", "bimbo", "bratze",
    "bumsen", "bonze", "dödel", "fick", "ficken", "flittchen", "fotze", "fratze",
    "hackfresse", "hure", "hurensohn", "ische", "kackbratze", "kacke", "kacken",
    "kackwurst", "kampflesbe", "kanake", "kimme", "lümmel", "milf", "möpse",
    "morgenlatte", "möse", "mufti", "muschi", "nackt", "neger", "nigger", "nippel",
    "nutte", "onanieren", "orgasmus", "penis", "pimmel", "pimpern", "pinkeln", "pissen",
    "pisser", "popel", "poppen", "porno", "reudig", "rosette", "schabracke", "schlampe",
    "scheiße", "scheisser", "schiesser", "schnackeln", "schwanzlutscher", "schwuchtel",
    "tittchen", "titten", "vögeln", "vollpfosten", "wichse", "wichsen", "wichser",
]

# v5.36-W24: Alltagswoerter der Basisliste. Als Sperrwort trifft jedes davon
# harmlose Saetze („nackt im wind", „die rosette im fenster"), und ein Treffer
# ist sofort eine Auszeit. Der Import laesst sie weg; wer eines selbst
# eintraegt, bekommt es — das Deck nennt dann nur, dass es Alltag trifft.
ALLTAG = frozenset(
    "ische nackt rosette popel poppen fratze bratze bonze kimme lümmel mufti möpse nippel "
    "orgasmus penis pinkeln schiesser schnackeln vollpfosten milf morgenlatte kackwurst "
    # „scheiße war das knapp": im Spiele-Chat ein Ausruf, keine Beleidigung.
    "scheiße kacke kacken".split())

_CONF = {"recordings_dir": "."}


def configure(*, recordings_dir):
    """Ablageort setzen. Der Bot ruft das beim Start, die Tests direkt."""
    _CONF["recordings_dir"] = str(recordings_dir or ".")


def banned_path() -> str:
    return os.path.join(_CONF["recordings_dir"], "banned_words.json")


def learned_path() -> str:
    return os.path.join(_CONF["recordings_dir"], "learned_badwords.json")


def _lade(pfad, kappen=False):
    try:
        with open(pfad, "r", encoding="utf-8") as f:
            d = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, OSError, ValueError):
        return []
    if not isinstance(d, list):
        return []
    if not kappen:
        return d
    return [str(w)[:40] for w in d if str(w).strip()][:CAP]


def _schreibe(pfad, daten):
    """Atomar: erst daneben, dann ueber. Ein Abbruch mitten im Schreiben
       darf keine halbe Bannwortliste hinterlassen."""
    try:
        os.makedirs(_CONF["recordings_dir"], exist_ok=True)
        tmp = pfad + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(list(daten), f, ensure_ascii=False)
        os.replace(tmp, pfad)
        return True
    except OSError:
        return False


def load_banned():
    return _lade(banned_path(), kappen=True)


def save_banned(words):
    return _schreibe(banned_path(), words)


def load_learned():
    return _lade(learned_path())


def save_learned(items):
    return _schreibe(learned_path(), items)


def fetch_ldnoobw_de(opener=None):
    """Die deutsche Basisliste holen. -> (woerter, quelle).

    `opener` ist nur fuer die Tests da: ohne Einspeisung wird wirklich
    geladen, und ein Netzfehler landet im eingebauten Fallback. Ein leeres
    Ergebnis zaehlt als Fehlschlag — eine geleerte Liste waere ein still
    entwaffneter Moderator.
    """
    try:
        if opener is None:
            import urllib.request

            req = urllib.request.Request(
                LDNOOBW_DE_URL, headers={"User-Agent": "nightcrawler-bot/1.0"})
            with urllib.request.urlopen(req, timeout=12) as r:
                roh = r.read().decode("utf-8", "replace")
        else:
            roh = opener(LDNOOBW_DE_URL)
        words = [ln.strip() for ln in roh.splitlines()
                 if ln.strip() and not ln.lstrip().startswith("#")]
        if words:
            return words, "online"
    except Exception:
        pass
    return list(FALLBACK_DE), "fallback"


# ── v5.36-W24: der Vergleich ─────────────────────────────────────────────
_WORT_RE = re.compile(r"[^\W_]+", re.UNICODE)
_EMOTE_RE = re.compile(r"\[emote:\d+:[^\]]*\]")
# Beugungen eines kurzen Sperrworts: „fick" trifft „fickt" und „ficken", nicht
# „Fickfehler"; „anal" trifft nicht „Analyse".
_BEUGUNG = ("", "e", "n", "s", "t", "en", "er", "es", "em", "st", "te", "ten", "ern")
_FALTEN = str.maketrans("äöü", "aou")
_KURZ, _LANG = 4, 8


@functools.lru_cache(maxsize=4)
def _zerlegt(woerter):
    """Die Liste einmal in Vergleichsform: (anzeige, wort, gefaltet, mehrteilig)."""
    aus = []
    for w in woerter:
        roh = " ".join(str(w or "").lower().split())
        if roh:
            aus.append((str(w), roh, roh.translate(_FALTEN) if len(roh) >= _LANG else None,
                        " " in roh))
    return tuple(aus)


def _passt(token, wort, gefaltet):
    if len(wort) <= _KURZ:
        return token.startswith(wort) and token[len(wort):] in _BEUGUNG
    if token.startswith(wort) or (len(wort) > 5 and token.endswith(wort)):
        return True
    # „arschlöcher", „hurensöhne": der Umlaut der Mehrzahl. Nur bei langen
    # Woertern — aus „vögeln" wuerde sonst „Vogelnest".
    return bool(gefaltet) and token.translate(_FALTEN).startswith(gefaltet)


def treffer(text, woerter):
    """-> das getroffene Sperrwort (wie eingetragen) oder None.

    Verglichen wird Wort fuer Wort, am Rohtext und an der enttarnten Form
    („f1ck", kyrillische Buchstaben, „w.i.c.h.s.e.r"). Mehrteilige Eintraege
    gelten als ganze Wortfolge."""
    if not woerter or not text:
        return None
    klar = _EMOTE_RE.sub(" ", str(text))
    formen = {klar.lower(), _entarnt(klar, umlaute=True)}
    listen = [(_WORT_RE.findall(f), " %s " % " ".join(_WORT_RE.findall(f))) for f in formen]
    for anzeige, wort, gefaltet, mehrteilig in _zerlegt(tuple(woerter)):
        for tokens, folge in listen:
            if (" %s " % wort in folge) if mehrteilig else \
                    any(_passt(t, wort, gefaltet) for t in tokens):
                return anzeige
    return None


def alltag(woerter) -> list:
    """Welche eingetragenen Sperrwoerter treffen Alltagssprache?"""
    return sorted({str(w).lower() for w in woerter or ()} & ALLTAG)
