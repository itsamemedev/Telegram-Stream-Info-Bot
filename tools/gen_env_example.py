#!/usr/bin/env python3
"""v4.0-W100: erzeugt .env.example aus dem Code — vollständig & immer aktuell.

Warum generiert statt handgepflegt: der Bot liest ~470 Umgebungsvariablen. Eine
handgeschriebene Vorlage veraltet sofort und übersieht Variablen — genau die
Lücke, an der leere .env-Zeilen den Brain gekillt haben (W81/W82). Dieses Skript
scannt bot.py, brain/, brain_bridge.py und nc/ nach env-Zugriffen, zieht Name
+ Default und schreibt sie gruppiert heraus. Erneut ausführbar:

    python tools/gen_env_example.py        # schreibt .env.example
    python tools/gen_env_example.py --check # nur prüfen, ob aktuell (Exit 1 wenn nicht)
"""
import ast
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, ".env.example")

# env_int/env_float/env_int_range/clamp_*("NAME", default …) → numerischer Default
_NUM = re.compile(r'env_(?:int|float)(?:_range)?\(\s*["\']([A-Z][A-Z0-9_]+)["\']\s*,\s*([0-9.]+)')
# v4.2-W54: dieselbe Form, aber mit BERECHNETER Vorgabe statt einer Zahl —
# z.B. _env_int("RESTREAM_CHAT_WIDTH", _nc_ff.chat_umbruch_w(...)). _NUM
# verlangt eine Ziffer und liess solche Variablen lautlos aus der Vorlage
# fallen; genau so verschwanden RESTREAM_CHAT_LINES und RESTREAM_CHAT_WIDTH,
# als ihre Vorgabe aus der Panel-Geometrie kam. Eine Variable, die es gibt,
# gehoert in die Vorlage — auch wenn ihre Vorgabe erst zur Laufzeit feststeht.
_BERECHNET = re.compile(
    r'env_(?:int|float)(?:_range)?\(\s*["\']([A-Z][A-Z0-9_]+)["\']\s*,\s*(?![0-9.\'"])')
# os.getenv("NAME"[, "default"]) → String-Default (oder leer)
_STR = re.compile(r'os\.getenv\(\s*["\']([A-Z][A-Z0-9_]+)["\']\s*(?:,\s*["\']((?:[^"\'\\]|\\.)*)["\'])?')

# Namen, die Geheimnisse/Zugangsdaten sind → NIE mit Wert vorbelegen
_SECRET = re.compile(r'(TOKEN|KEY|SECRET|PASSWORD|_PIN|WEBHOOK|CLIENT_SECRET|ACCESS)')
# ohne die kann der Bot nicht sinnvoll starten
_REQUIRED = {"BOT_TOKEN", "TELEGRAM_TOKEN", "TELEGRAM_CHAT_ID"}


def _ohne_kommentar(zeile: str) -> str:
    """Kommentar abschneiden, aber nur ein '#' AUSSERHALB von Anfuehrungszeichen.

    Vorher: zeile.split("#", 1)[0]. Damit haette ein Default, der selbst ein
    '#' enthaelt — eine Farbe wie os.getenv("UI_ACCENT", "#e8c86a") — die Zeile
    mittendrin zerschnitten, das Muster nicht mehr gepasst und die Variable
    waere lautlos aus .env.example gefallen. Genau die Luecke, gegen die dieses
    Skript ueberhaupt geschrieben wurde. Heute trifft es keine Lesestelle
    (nachgezaehlt: null) — es ist eine Falle fuer die naechste.
    """
    quote = ""
    for i, c in enumerate(zeile):
        if quote:
            if c == "\\":
                continue
            if c == quote:
                quote = ""
        elif c in "\"'":
            quote = c
        elif c == "#":
            return zeile[:i]
    return zeile


# ══════════════════════════════════════════════════════════════════════
# v4.2-W99: env-Namen, die NICHT woertlich im Aufruf stehen
# ══════════════════════════════════════════════════════════════════════
# Die drei Muster oben verlangen einen String IM Aufruf. Wer die Namen aus
# einer Liste liest, ist damit unsichtbar:
#
#     for coin, label, env in _COINS:          # nc/crypto.py
#         a = os.getenv(env, "")
#
# Gemessen am 30.09.: acht Variablen fehlten so in der Vorlage, darunter
# ALLE SECHS Krypto-Spendenadressen (DONATION_<COIN>_ADDRESS). Der Betreiber
# baute seine .env aus dieser Vorlage neu und verlor damit saemtliche
# Wallet-Adressen — die oeffentliche Seite versteckte den Block danach still.
#
# Es ist der dritte Fall derselben Klasse: `_BERECHNET` kam, weil eine
# gerechnete Vorgabe die Variable fallen liess, `_ohne_kommentar`, weil ein
# '#' im Default die Zeile zerschnitt. Diesmal wird deshalb nicht nur der
# Fall behoben, sondern die KLASSE gesperrt — `dynamische_luecken()` findet
# jede Lesestelle, die keiner der Wege erreicht, und `--check` faellt darauf.
#
# Eine Lesestelle, die den Namen als PARAMETER bekommt, ist keine Luecke:
# dort steht das Literal beim Aufrufer und die Muster oben sehen es
# (nc/envnum, nc/cfgnorm, nc/dashauth und die Routen-Helfer, 15 Stellen).

# Praefix-Familien: der Name entsteht erst zur Laufzeit
# (BRAIN_ACT_<REGEL>, BRAIN_AGENT_<NAME>). Die lassen sich nicht aufzaehlen,
# nur dokumentieren — beide stehen als Muster in der Vorlage. Der Eintrag
# hier ist die bewusste Ausnahme, nicht ein vergessener Fall.
# (datei, praefix) -> (Platzhalter, Vorgabe, Begruendung). Aus DIESEM Dict
# schreibt render() auch den Muster-Abschnitt der Vorlage: Ausnahme und
# Dokumentation sind damit dieselbe Tatsache und koennen nicht auseinander
# laufen. Beim ersten Anlauf von W99 taten sie genau das — BRAIN_ACT_ war
# (durch zwei konkrete Regeln) sichtbar, BRAIN_AGENT_ gar nicht, und der
# Betreiber konnte von den Agent-Schaltern nichts wissen.
DYNAMISCH_ERLAUBT = {
    ("brain_bridge.py", "BRAIN_ACT_"): (
        "<REGEL>", "0",
        "Aktions-Gate je Brain-Regel. Default AUS — Autonomie wird pro Regel "
        "verdient, nachdem das Entscheidungslog sie bestaetigt hat."),
    ("brain/agents.py", "BRAIN_AGENT_"): (
        "<AGENT>", "1",
        "Ein Sentinel-Agent einzeln abschalten. Der Wert in der Tabelle "
        "agent_config schlaegt diese Variable."),
}

_ENVNAME = re.compile(r"^[A-Z][A-Z0-9_]{2,}$")

# Gesammelt waehrend collect(); von main() geprueft.
LUECKEN = []


def _parameter_namen(fn):
    a = fn.args
    raus = {x.arg for gruppe in (a.posonlyargs, a.args, a.kwonlyargs)
            for x in gruppe}
    if a.vararg:
        raus.add(a.vararg.arg)
    if a.kwarg:
        raus.add(a.kwarg.arg)
    return raus


def _texte_aus(knoten):
    """Alle env-taugliche Zeichenketten in einem Literal-Baum. Auch aus
       Tupeln in Listen — `_COINS` traegt (coin, label, ENV) je Zeile."""
    raus = []
    for n in ast.walk(knoten):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) \
                and _ENVNAME.match(n.value):
            raus.append(n.value)
    return raus


def _modulweite_literale(baum):
    """name -> Literal-Knoten fuer Zuweisungen auf Modul-Ebene."""
    raus = {}
    for st in baum.body:
        if isinstance(st, ast.Assign) and isinstance(st.value, (ast.Tuple, ast.List, ast.Set)):
            for ziel in st.targets:
                if isinstance(ziel, ast.Name):
                    raus[ziel.id] = st.value
    return raus


def _schleifen_quelle(knoten, name, literale):
    """Woraus laeuft `name` in dieser Schleife/Comprehension? -> Literal oder None."""
    if isinstance(knoten, (ast.For, ast.AsyncFor)):
        ziele = [knoten.target]
        quelle = knoten.iter
    elif isinstance(knoten, ast.comprehension):
        ziele = [knoten.target]
        quelle = knoten.iter
    else:
        return None
    gebunden = set()
    for z in ziele:
        gebunden |= {n.id for n in ast.walk(z) if isinstance(n, ast.Name)}
    if name not in gebunden:
        return None
    if isinstance(quelle, (ast.Tuple, ast.List, ast.Set)):
        return quelle
    if isinstance(quelle, ast.Name):
        return literale.get(quelle.id)
    return None


def dynamische_namen(pfad, quelltext):
    """(namen, luecken) fuer eine Datei.

    `namen` sind env-Namen, die nur ueber eine Liste erreichbar sind —
    aufgeloest aus der Schleife, ueber die die Lesestelle laeuft.
    `luecken` sind Lesestellen, die weder Parameter noch aufloesbar sind:
    sie muessen in DYNAMISCH_ERLAUBT stehen, sonst faellt die Sperre.
    """
    try:
        baum = ast.parse(quelltext)
    except SyntaxError:
        return set(), []
    for n in ast.walk(baum):
        for k in ast.iter_child_nodes(n):
            k._eltern = n
    literale = _modulweite_literale(baum)
    namen, luecken = set(), []
    for n in ast.walk(baum):
        if not isinstance(n, ast.Call) or not n.args:
            continue
        f = n.func
        if not (isinstance(f, ast.Attribute) and f.attr == "getenv"):
            continue
        erst = n.args[0]
        if isinstance(erst, ast.Constant):
            continue                        # woertlich — die Muster oben sehen es

        # (1) Praefix-Familie: f"BRAIN_ACT_{...}"
        if isinstance(erst, ast.JoinedStr):
            teile = [t.value for t in erst.values
                     if isinstance(t, ast.Constant) and isinstance(t.value, str)]
            praefix = teile[0] if teile else ""
            if (pfad, praefix) in DYNAMISCH_ERLAUBT:
                continue
            luecken.append((n.lineno, "f-String %r" % praefix))
            continue

        if not isinstance(erst, ast.Name):
            luecken.append((n.lineno, type(erst).__name__))
            continue

        # (2) Parameter: das Literal steht beim Aufrufer
        o, fn = n, None
        while hasattr(o, "_eltern"):
            o = o._eltern
            if isinstance(o, (ast.FunctionDef, ast.AsyncFunctionDef)):
                fn = o
                break
        if fn is not None and erst.id in _parameter_namen(fn):
            continue

        # (3) Schleifenvariable: die Liste aufloesen
        o, gefunden = n, None
        while hasattr(o, "_eltern"):
            o = o._eltern
            gefunden = _schleifen_quelle(o, erst.id, literale)
            if gefunden is not None:
                break
            for kind in ast.iter_child_nodes(o):
                if isinstance(kind, ast.comprehension):
                    gefunden = _schleifen_quelle(kind, erst.id, literale)
                    if gefunden is not None:
                        break
            if gefunden is not None:
                break
        if gefunden is not None:
            namen |= set(_texte_aus(gefunden))
            continue

        luecken.append((n.lineno, "Name %r nicht aufloesbar" % erst.id))
    return namen, luecken


# ══════════════════════════════════════════════════════════════════════
# v4.2-W128: Durchleiter — Helfer, die ihren Parameter an os.getenv reichen
# ══════════════════════════════════════════════════════════════════════
# Fall (2) in dynamische_namen() nahm an, das Literal stehe beim Aufrufer und
# "die Muster oben sehen es". Das stimmt nur, wenn der Helfer zufaellig so
# heisst, dass ein Muster ihn trifft (env_int, getenv). Gemessen am 30.10.:
# elf Durchleiter, und bei drei davon traf keins — `_env` (brain/semantic.py),
# `_f`/`_i` (nc/cfgnorm.py), `_b` (nc/news.py). SECHZEHN Variablen fehlten so
# in der Vorlage, darunter AZRAELs Antwortbremsen, die Highlight-Schwellen und
# die Wahl des Embedding-Backends.
#
# Aufgeloest wird nach Sichtbarkeit, nicht nach Namen: in nc/cfgnorm.py heissen
# vier verschachtelte Helfer `_f` bzw. `_i`, zwei reichen einen env-Namen
# durch, zwei bekommen nur einen Zahlwert. Ein Abgleich am Namen allein haette
# deren Aufrufe als Luecken gemeldet — und der Vorgaenger hat genau so am
# Namen geraten.

def _gilt_fuer(baum):
    """Elternzeiger setzen (einmal je Baum)."""
    for n in ast.walk(baum):
        for k in ast.iter_child_nodes(n):
            k._eltern = n


def _umschliessend(n):
    """Die naechste umschliessende Funktion oder das Modul."""
    o = n
    while hasattr(o, "_eltern"):
        o = o._eltern
        if isinstance(o, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Module)):
            return o
    return None


def _positionen(fn):
    return [x.arg for x in fn.args.posonlyargs + fn.args.args]


def _modul_von(rel):
    """'nc/envnum.py' -> 'nc.envnum'."""
    return rel[:-3].replace("/", ".")


def _importe(baum):
    """(alias -> modul, name -> (modul, original)) fuer die Datei."""
    module, namen = {}, {}
    for n in ast.walk(baum):
        if isinstance(n, ast.Import):
            for a in n.names:
                module[a.asname or a.name] = a.name
        elif isinstance(n, ast.ImportFrom) and n.module:
            for a in n.names:
                module[a.asname or a.name] = n.module + "." + a.name
                namen[a.asname or a.name] = (n.module, a.name)
    # v5.16-W4: `_zahl = arbeiterdienst.zahl_aus_env` auf Modul-Ebene ist ein
    # Import unter anderem Namen. Ohne das sah der Generator keinen einzigen
    # `_zahl("PARAKEET_THREADS", ...)` — und meldete auch keine Luecke, weil der
    # Aufruf gar nicht als Aufruf eines Durchleiters erkannt wurde. Sechs
    # Variablen fehlten so in der Vorlage, ohne dass etwas rot wurde.
    for n in baum.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 \
                and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Attribute) \
                and isinstance(n.value.value, ast.Name) and n.value.value.id in module:
            namen[n.targets[0].id] = (module[n.value.value.id], n.value.attr)
    return module, namen


def durchleiter_namen(quellen):
    """(namen, luecken) ueber ALLE Dateien. quellen: {rel: quelltext}.

    namen: {ENV_NAME: vorgabe} von den Aufrufern der Durchleiter.
    luecken: [(rel, zeile, was)] — Aufrufe, die keinen woertlichen Namen
    hereinreichen und selbst kein Durchleiter sind.
    """
    baeume = {}
    for rel, txt in quellen.items():
        try:
            baeume[rel] = ast.parse(txt)
        except SyntaxError:
            continue
        _gilt_fuer(baeume[rel])
    # Durchleiter: (rel, funktion) -> Index des Parameters, der an getenv geht.
    durch = {}
    for rel, baum in baeume.items():
        for n in ast.walk(baum):
            if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                    and n.func.attr == "getenv" and n.args and isinstance(n.args[0], ast.Name)):
                continue
            fn = _umschliessend(n)
            if isinstance(fn, ast.Module) or fn is None:
                continue
            pos = _positionen(fn)
            if n.args[0].id in pos:
                durch[(rel, id(fn))] = (fn, pos.index(n.args[0].id))
                # Steht die Vorgabe im Helfer selbst (os.getenv(name, "0")),
                # gilt sie fuer jeden Aufrufer, der keine eigene mitgibt.
                if len(n.args) > 1 and isinstance(n.args[1], ast.Constant) \
                        and isinstance(n.args[1].value, (str, int, float)):
                    fn._nc_vorgabe = str(n.args[1].value)
    namen, luecken = {}, []
    erledigt = set()
    while True:
        neu = {k: v for k, v in durch.items() if k not in erledigt}
        if not neu:
            break
        for (rel_d, _fid), (fn_d, idx) in neu.items():
            erledigt.add((rel_d, _fid))
            modul_d = _modul_von(rel_d)
            definiert_in = getattr(fn_d, "_eltern", None)
            versatz = 1 if _positionen(fn_d)[:1] in (["self"], ["cls"]) else 0
            for rel, baum in baeume.items():
                mod_alias, imp_namen = _importe(baum)
                for c in ast.walk(baum):
                    if not isinstance(c, ast.Call):
                        continue
                    f = c.func
                    trifft = False
                    if isinstance(f, ast.Name) and rel != rel_d:
                        # Importiert, auch umbenannt (from nc.a import _flag as
                        # schalter): entschieden am Import, nicht am Namen.
                        trifft = isinstance(definiert_in, ast.Module) and \
                            imp_namen.get(f.id) == (modul_d, fn_d.name)
                    elif isinstance(f, ast.Name) and f.id == fn_d.name:
                        if rel == rel_d:
                            # Gleiche Datei: nur, wenn DIESE Definition dort gilt —
                            # der Aufruf liegt im Rumpf, in dem sie steht.
                            o = c
                            while hasattr(o, "_eltern"):
                                o = o._eltern
                                if o is definiert_in:
                                    trifft = True
                                    break
                                if isinstance(o, (ast.FunctionDef, ast.AsyncFunctionDef)) and any(
                                        isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))
                                        and x.name == fn_d.name and x is not fn_d for x in o.body):
                                    break        # dort gilt eine gleichnamige andere
                    elif (isinstance(f, ast.Attribute) and f.attr == fn_d.name
                          and isinstance(f.value, ast.Name) and isinstance(definiert_in, ast.Module)):
                        trifft = mod_alias.get(f.value.id) == modul_d
                    if not trifft:
                        continue
                    i = idx - versatz
                    arg = c.args[i] if len(c.args) > i else None
                    if arg is None:
                        pname = _positionen(fn_d)[idx]
                        arg = next((k.value for k in c.keywords if k.arg == pname), None)
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str) \
                            and _ENVNAME.match(arg.value):
                        vor = c.args[i + 1] if len(c.args) > i + 1 else None
                        vorgabe = str(vor.value) if isinstance(vor, ast.Constant) \
                            and isinstance(vor.value, (str, int, float)) \
                            else getattr(fn_d, "_nc_vorgabe", "")
                        namen.setdefault(arg.value, vorgabe)
                        continue
                    # Ein Parameter des Aufrufers: der ist dann selbst Durchleiter.
                    um = _umschliessend(c)
                    if isinstance(arg, ast.Name) and um is not None and not isinstance(um, ast.Module) \
                            and arg.id in _positionen(um):
                        durch.setdefault((rel, id(um)), (um, _positionen(um).index(arg.id)))
                        continue
                    luecken.append((rel, c.lineno, "Aufruf von %s ohne woertlichen env-Namen" % fn_d.name))
    return namen, luecken


def collect():
    # v4.2-W128: discordbot.py, telegramversand.py und nc/intel/ gehoeren
    # dazu — sie liegen im Produktionscode, und eine Lesestelle, die nur dort
    # steht, fehlte sonst lautlos in der Vorlage.
    files = ["bot.py", "brain_bridge.py", "discordbot.py", "telegramversand.py"] + \
        sorted(glob.glob(os.path.join(ROOT, "brain", "*.py"))) + \
        sorted(glob.glob(os.path.join(ROOT, "nc", "*.py"))) + \
        sorted(glob.glob(os.path.join(ROOT, "nc", "routes", "*.py"))) + \
        sorted(glob.glob(os.path.join(ROOT, "nc", "intel", "*.py")))
    quellen = {}
    # v4.0-W117: nc/routes/ gehoert dazu. Ohne das verschwindet jede Variable
    # aus der Beispieldatei, sobald ihre einzige Lesestelle in ein Blueprint
    # wandert (zuerst passiert bei DASHBOARD_TRACK_GROUP_ID) — der Betreiber
    # haette einen Schalter verloren, den es weiterhin gibt.
    seen = {}
    for f in files:
        p = f if os.path.isabs(f) else os.path.join(ROOT, f)
        try:
            with open(p, encoding="utf-8") as _fh:
                txt = _fh.read()
        except OSError:
            continue
        # v4.1-W22: die kommentarfreien Zeilen wieder ZUSAMMENSETZEN und erst
        # dann suchen. Vorher lief die Suche je Zeile — ein umbrochener Aufruf
        #
        #     os.getenv(
        #         "TWITCH_INGEST_URL",
        #         "rtmp://ingest.global-contribute...").strip()
        #
        # passte auf keine einzelne Zeile und fiel still aus der Vorlage. Genau
        # die Luecke, gegen die dieses Skript geschrieben wurde; sie kostete
        # beim ersten Anlauf von W22 prompt eine Variable. Kommentare werden
        # weiterhin ZEILENWEISE entfernt — sonst verschluckte ein '#' in einem
        # Default den Rest der Datei.
        ohne = "\n".join(_ohne_kommentar(z) for z in txt.splitlines())
        for m in _NUM.finditer(ohne):
            seen.setdefault(m.group(1), m.group(2))
        for m in _BERECHNET.finditer(ohne):
            # Leerer Wert: der Default steht nicht als Zahl im Quelltext,
            # sondern wird gerechnet. Leer ist hier korrekt und sicher — die
            # Zeile ist ohnehin auskommentiert, und ein leerer Wert laesst
            # laut Kopf der Vorlage den Default greifen.
            seen.setdefault(m.group(1), "")
        for m in _STR.finditer(ohne):
            seen.setdefault(m.group(1), (m.group(2) or ""))
        # v4.2-W99: die Namen, die nur ueber eine Liste erreichbar sind.
        # Gegen den ROHEN Text geparst, nicht gegen `ohne` — das Entfernen
        # der Kommentare erhaelt die Zeilennummern nicht zwingend, und die
        # Sperre nennt eine Zeile.
        rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
        quellen[rel] = txt
        namen, luecken = dynamische_namen(rel, txt)
        for name in namen:
            seen.setdefault(name, "")
        for zeile, was in luecken:
            LUECKEN.append((rel, zeile, was))
    namen, luecken = durchleiter_namen(quellen)
    for name, vorgabe in namen.items():
        seen.setdefault(name, vorgabe)
    LUECKEN.extend(luecken)
    return seen


def _umbruch(text, breite):
    """Kommentar auf `breite` Zeichen umbrechen — eine Vorlage, die man in
       einem 80-Spalten-Terminal liest, soll dort auch lesbar sein."""
    worte, zeilen, jetzt = text.split(), [], ""
    for w in worte:
        if jetzt and len(jetzt) + 1 + len(w) > breite:
            zeilen.append(jetzt)
            jetzt = "# " + w
        else:
            jetzt = (jetzt + " " + w) if jetzt else w
    if jetzt:
        zeilen.append(jetzt)
    return zeilen


# v4.2-W107: Erklaerung je Variable, eine Zeile ueber dem Namen. Nur dort,
# wo der Name allein in die Irre fuehrt — eine Vorlage, in der jede Zeile
# einen Absatz traegt, liest niemand. Ein Eintrag fuer einen Namen, den der
# Quelltext nicht mehr liest, bricht den Generator ab (siehe main): sonst
# erklaert die Vorlage still einen Schalter, den es nicht gibt.
ERKLAERUNG = {
    "DISCORD_BEREICHE":
        "v5.11-W209: je getracktem Nutzer ein Discord-Bereich (🎯 name mit -aufnahmen, "
        "-chat, -hype); ganze Aufnahmen und Hype-Clips gehen dorthin, /setup_community "
        "legt sie an, nichts wird automatisch geloescht. 0 = alles in DISCORD_CLIP_CHANNEL.",
    "CLIP_HIGHLIGHT_TO_TG":
        "⭐-Highlights aus Discord nach Telegram pushen. Seit v5.11-W209 Vorgabe 0 "
        "(der Betreiber wollte Hype-Videos nicht ungefragt in Telegram).",
    "RESTREAM_TRACKINGS":
        "v5.9-W204: getrackte Nutzer (Telegram, Discord, Deck) automatisch in die "
        "Restream-Auto-Liste — Keys aus der .env, im Deck geloeschte bleiben draussen. "
        "0 = nur von Hand angelegte Ziele.",
    "RESTREAM_CHAT_BILD":
        "v5.9-W205: den Chat im Studio-Sendebild zeichnet Chromium (Emoji farbig, "
        "braucht fonts-noto-color-emoji) statt ffmpeg-drawtext. Rund 0,08 CPU-s je "
        "Bild, ein Bild je Sekunde. 0 = Text-Chat (Emoji dort herausgefiltert).",
    "RESTREAM_OVERLAY_HTML_URL":
        "Leer (Vorgabe) = das eigene Deck, Schema und Host wie es wirklich laeuft "
        "(v5.11.2: bei TLS am Deck https — das feste http://127.0.0.1:8050 brachte "
        "Chromiums Fehlerseite ins Sendebild). Nur fuer eine FREMDE Overlay-Seite setzen.",
    "BRAIN_LLM_MAX_CALLS_H":
        "v5.9-W202: Stundendeckel fuer lokale Antworten. 0 (Vorgabe) = keiner — "
        "die Inferenz-Plaetze und die Unit (Nice/CPUWeight) schuetzen die "
        "Kerne. Der alte Deckel 30 schaltete die KI bei vielen Mitgliedern ab.",
    "BRAIN_LLM_PLAETZE":
        "v5.9-W202: wie viele Antworten das lokale Modell gleichzeitig rechnet. "
        "auto (Vorgabe) = so viele, wie llama-server meldet (sein --parallel, "
        "von tools/ikllama.sh aus LLM_PLAETZE gesetzt); eine Zahl erzwingt sie.",
    "BRAIN_LLM_DENKEN":
        "v5.1-W181: darf das lokale Modell (Qwen3) vor der Antwort denken? "
        "0 (Vorgabe) schickt enable_thinking=false und /no_think mit — auf "
        "8 CPU-Kernen kostet ein Denkblock hunderte Token vor dem ersten Wort. "
        "Ein <think>-Block wird in jedem Fall aus der Antwort entfernt.",
    "KENNZAHLEN_LOG_MIN":
        "Alle so viele Minuten eine Lagezeile im Log (W122): Loop-p99, "
        "Aufnahmen gegen Deckel, Restreams, Chats, fds, RSS, Cache-Quote, "
        "Hilfsprozesse. Der billigste Verlauf ohne Monitoring-Stack — "
        "journalctl -u <dienst> | grep 'Lage:'. 0 = aus.",
    "MAX_PARALLEL_AUFNAHMEN":
        "Hoechstens so viele Aufnahmen gleichzeitig (W118). 0 = automatisch: "
        "vier je CPU-Kern, mindestens acht — ein Riegel gegen den Ausreisser, "
        "keine Drossel. Eine abgewiesene Aufnahme startet beim naechsten "
        "Live-Check (30 s), sobald ein Platz frei ist; gemeldet wird das "
        "gedrosselt auf ERROR, Zahlen in /healthz unter gegendruck.",
    "LOOP_TAKT_MS":
        "Schrittweite der Loop-Feinmessung (W117). Jede Verspaetung gegen "
        "diesen Schlaf ist Zeit, in der der Event-Loop stand. Zu sehen in "
        "/healthz unter loop_lag (p50/p99/max ueber 5 Minuten).",
    "LOOP_BUDGET_MS":
        "Ab hier zaehlt ein Messschritt als 'ueber Budget' (loop_lag."
        "ueber_budget). Reine Zaehlung, kein Alarm.",
    "LOOP_SPAEHER_MS":
        "Steht der Loop laenger als das, liest ein eigener Thread die Zeile, "
        "an der er steht, und meldet sie gedrosselt (ab 1 s auf ERROR). "
        "Liste: /api/debug/threads -> loop_bremser. 0 = aus.",
    "AI_PROVIDER":
        "Wer antwortet: auto (Vorgabe) = lokales ik_llama.cpp, sobald es auf "
        "BRAIN_LLAMACPP_URL antwortet, sonst die keyless Cloud; lokal = immer "
        "zuerst lokal; cloud = nie lokal. Ein Anthropic-Key geht immer vor.",
    "REACTION_AI_PROVIDER":
        "Dieselbe Regel fuer AZRAELs Live-Reaktionen. Vorgabe seit W110 auto "
        "(vorher pollinations = lokal nie). pollinations/cloud = nur Cloud.",
    "COOKIE_AUTO_FETCH":
        "Holt die rotierenden Anti-Bot-Cookies (ttwid, msToken, "
        "tt_chain_token) selbst per Gast-Aufruf bei TikTok: beim Start, alle "
        "COOKIE_AUTO_FETCH_INTERVAL_H Stunden und nach einem 403 (fruehestens "
        "alle 15 min). Laeuft seit W107 unabhaengig vom Telegram-Alarm. "
        "Einen Login (sessionid) erzeugt er NIE — den liefert nur ein Browser.",
    "COOKIE_AUTO_FETCH_INTERVAL_H":
        "Stunden zwischen zwei planmaessigen Bezuegen (mind. 0.25). Nach "
        "einem Fehlschlag wird nach 30 min neu versucht.",
    "COOKIE_FETCH_TIMEOUT":
        "Sekunden je Gast-Aufruf; es sind zwei Aufrufe je Bezug.",
}


def render(seen):
    from collections import defaultdict
    groups = defaultdict(list)
    for name in sorted(seen):
        groups[name.split("_", 1)[0]].append(name)

    out = []
    out.append("# ==========================================================================")
    out.append("# NIGHTCRAWLER v37 · .env.example  —  AUTO-GENERIERT")
    out.append("# Erzeugt von tools/gen_env_example.py aus dem Quellcode.")
    out.append("# NICHT von Hand pflegen — neu generieren: python tools/gen_env_example.py")
    out.append("#")
    out.append("# Kopiere nach .env und passe an. Zeilen sind AUSKOMMENTIERT = Default aktiv.")
    out.append("# Leere Werte (NAME=) sind seit W81/W82 sicher — der Default greift, kein Crash.")
    out.append("# Mit [PFLICHT] markierte Variablen musst du setzen.")
    out.append("# ==========================================================================")
    out.append("")
    # v4.2-W99: die Praefix-Familien. Ihre Namen entstehen erst zur Laufzeit,
    # aufzaehlen laesst sich das nicht — verschweigen aber auch nicht: der
    # Betreiber wuesste sonst nicht, dass es diese Schalter gibt.
    if DYNAMISCH_ERLAUBT:
        out.append("# ── MUSTER (Name entsteht zur Laufzeit) ───────────")
        for (_datei, praefix), (platz, vorgabe, grund) in sorted(
                DYNAMISCH_ERLAUBT.items(), key=lambda kv: kv[0][1]):
            for zeile in _umbruch("# " + grund, 74):
                out.append(zeile)
            out.append("# %s%s=%s" % (praefix, platz, vorgabe))
            out.append("")
    for pre in sorted(groups):
        out.append("# ── %s ─────────────────────────────────────────────" % pre)
        for name in groups[pre]:
            val = seen[name]
            if name in ERKLAERUNG:
                out.extend(_umbruch("# " + ERKLAERUNG[name], 74))
            secret = bool(_SECRET.search(name))
            req = name in _REQUIRED
            if secret or req:
                # Der Hinweis gehoert in eine EIGENE Zeile. "NAME=   # Hinweis"
                # sieht wie ein Kommentar aus, ist aber keiner: python-dotenv
                # liest bei einem unquotierten Wert den Rest der Zeile als WERT.
                # Aus `cp .env.example .env` wurden so rund 40 Variablen mit dem
                # Inhalt "# (Geheimnis — hier eintragen)" — der Bot hielt damit
                # Discord, Twitch, YouTube und Anthropic fuer konfiguriert und
                # meldete "Token abgelehnt" statt "kein Token".
                out.append("# [PFLICHT] setzen" if req else "# (Geheimnis — hier eintragen)")
                out.append("%s=" % name)
            else:
                # Default informativ, auskommentiert (Bot nutzt ohnehin den Default)
                shown = str(val).replace("\n", " ")
                out.append("# %s=%s" % (name, shown))
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def main():
    seen = collect()
    # v4.2-W99: eine Lesestelle, die kein Weg erreicht, bricht ab — statt
    # eine Variable lautlos aus der Vorlage fallen zu lassen. Das ist der
    # Unterschied zu den beiden Vorgaengern derselben Klasse: dort wurde je
    # der Einzelfall behoben, hier wird gemeldet, wenn ein neuer entsteht.
    if LUECKEN:
        print("env-LUECKE — diese Lesestellen erreicht kein Muster, die "
              "Variablen fehlen damit in der Vorlage:")
        for pfad, zeile, was in LUECKEN:
            print("  %s:%d  %s" % (pfad, zeile, was))
        print()
        print("  Abhilfe: entweder den Namen woertlich in den Aufruf schreiben,")
        print("  oder die Liste so, dass dynamische_namen() sie aufloest (ein")
        print("  Tupel/eine Liste auf Modul-Ebene), oder — wenn der Name erst")
        print("  zur Laufzeit entsteht — als Praefix-Familie in")
        print("  DYNAMISCH_ERLAUBT eintragen UND als Muster in die Vorlage.")
        sys.exit(2)
    tot = sorted(set(ERKLAERUNG) - set(seen))
    if tot:
        print("ERKLAERUNG fuer Variablen, die der Quelltext nicht liest: %s"
              % ", ".join(tot))
        sys.exit(2)
    content = render(seen)
    if "--check" in sys.argv:
        if os.path.exists(OUT):
            with open(OUT, encoding="utf-8") as _fh:
                cur = _fh.read()
        else:
            cur = ""
        if cur != content:
            print("VERALTET — bitte `python tools/gen_env_example.py` ausführen. "
                  "(%d Variablen erkannt)" % len(seen))
            sys.exit(1)
        print(".env.example aktuell (%d Variablen)" % len(seen))
        return
    with open(OUT, "w", encoding="utf-8") as _fh:
        _fh.write(content)
    print("geschrieben: .env.example  (%d Variablen, %d Gruppen)" %
          (len(seen), len({n.split('_', 1)[0] for n in seen})))


if __name__ == "__main__":
    main()
