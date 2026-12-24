#!/usr/bin/env python3
"""i18n_extract — die uebersetzbaren Zeichenketten einsammeln und den Katalog pflegen.

    python3 tools/i18n_extract.py                 # Bericht: was ist da, was fehlt
    python3 tools/i18n_extract.py --write en      # locales/en.json ergaenzen (nie ueberschreiben)
    python3 tools/i18n_extract.py --check en      # Vertrag: fehlende + verwaiste Eintraege

Warum die deutsche Zeichenkette der Schluessel ist, steht in nc/i18n.py. Hier
steht die andere Haelfte: **wie man merkt, dass der Katalog auseinanderlaeuft.**
Ohne diese Pruefung waere der Preis des Verfahrens unsichtbar — ein geaenderter
deutscher Satz faellt still auf Deutsch zurueck, und niemand sieht es.

`--write` ergaenzt nur; eine bestehende Uebersetzung wird NIE angefasst. Sonst
wuerde ein Lauf des Werkzeugs geleistete Arbeit ueberschreiben.
"""

import argparse
import ast
import html as _html
import glob
import io
import json
import os
import re
import sys
from html.parser import HTMLParser as _HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCALES = os.path.join(ROOT, "locales")

HTML_DATEIEN = ["templates/dashboard.html", "templates/brain.html",
                "templates/overlay.html", "website/lafap_index.html",
                "website/impressum.html", "website/datenschutz.html"]
# v4.2-W15: discordbot.py steht hier gleichberechtigt neben bot.py. Der
# Discord-Teil ist herausgeloest, und mit ihm die Beschreibungen der 45
# Slash-Commands — die sind BENUTZERTEXT und stehen im Katalog. Ohne diesen
# Eintrag haette der --check-Lauf sie als 61 verwaiste Eintraege gemeldet und
# der naechste Aufraeumlauf haette sie geloescht.
# v4.2-W19: telegramversand.py kam dazu. Es traegt die Fehlermeldungen des
# Upload-Wegs — "UPLOAD FEHLGESCHLAGEN", "ÜBERSPRUNGEN" — und die liest der
# Betreiber. Ohne den Eintrag haette der naechste --check sie als verwaist
# gemeldet und der naechste Aufraeumlauf sie geloescht.
PY_DATEIEN = ["bot.py", "discordbot.py", "telegramversand.py"]

# v4.1-W19: Was aus bot.py in einen Blueprint zieht, verschwand bisher aus dem
# Katalog — der Extraktor kannte nur den Monolithen. Bei 225 Routen in
# nc/routes/ heisst das: die Fehlertexte der halben API waren ausser Reichweite,
# ohne dass die Abdeckungszahl es zeigte.
#
# Eingesammelt wird hier NUR, was ausdruecklich in t(...) steht. Das ist der
# Unterschied zur Heuristik in den HTML-Dateien und der Grund, warum es keine
# toten Eintraege geben kann: ein Fehlertext einer API erreicht das DOM meist
# verkettet ("Fehler: " + error), ein Eintrag fuer den blossen Text traefe dort
# nie. Er trifft, weil im Blueprint schon uebersetzt wurde.
BP_GLOB = "nc/routes/*.py"

# v4.2-W109: Module ausserhalb der Blueprints, deren Benutzertext mit _t(...)
# markiert ist. nc/befehle.py traegt die Beschreibungen aller Befehle — die
# zeigen Telegram-Menue, Discord und /help. Ohne diesen Eintrag waeren sie in
# der englischen Oberflaeche still deutsch geblieben.
MARKIERT = ["nc/befehle.py",
            # v5.36-W24: was der Bot im Chat zu einem Verstoss sagt.
            "nc/hausrecht.py",
            # v5.31-W19: was an einer Suchanfrage nicht stimmt.
            "nc/volltext.py",
            # v5.32-W20: warum es zu einer Fundstelle keinen Clip gibt.
            "nc/ausschnitt.py", "nc/fundclip.py",
            # v5.33-W21: was /update sagt, und was gegen einen Stand spricht.
            "nc/updatetext.py", "nc/updater.py", "nc/probestart.py",
            # v5.34-W22: was ein Neustart gerade unterbricht.
            "nc/neustart.py",
            # v4.2-W144: die Gruende der Beobachtungs-Lage im Deck.
            "nc/beobachtungslage.py",
            # v4.2-W145: Schutz- und Ablehnungsgruende der Einstellungen.
            "nc/einstellungen.py",
            # v4.2-W148: die Gruende der beiden Beobachtungs-Waechter.
            "nc/beobachtungsdienst.py",
            # v4.2-W172: die Antwort auf /spenden.
            "nc/spendeninfo.py",
            # v4.2-W178: die Abweisung fremder Schreibanfragen ans Deck.
            "nc/herkunft.py",
            # v5.6-W198: Ablehnungen, Testgruende und Abhilfe der MCP-Verwaltung.
            # Die Route uebersetzt die Vorlage und fuellt sie erst danach.
            "nc/mcpdienste.py",
            # v5.13: warum ein hochgeladenes Pausenbild abgelehnt wird.
            "nc/pausenbild.py",
            # v5.20: Koerper kein Objekt, Feld vom falschen Typ (400).
            "nc/koerper.py",
            # v5.29: Ablehnungen des DB-Imports und des Restore-Knopfs im Deck.
            "nc/dbexport.py", "nc/dbrestore.py"]

# Ein Text ist uebersetzbar, wenn er ueberhaupt Sprache enthaelt. Reine Zahlen,
# Symbole, CSS-Werte und Platzhalter fliegen raus.
_WORT = re.compile(r"[A-Za-zÄÖÜäöüß]{3}")
# Deutsche Marker: Umlaute oder Funktionswoerter. Englische Fachbegriffe wie
# "Restream" oder "Dashboard" sind in beiden Sprachen gleich und brauchen
# keinen Eintrag — sie werden hier bewusst NICHT eingesammelt.
_DEUTSCH = re.compile(
    r"[ÄÖÜäöüß]|\b(?:der|die|das|den|dem|des|ein|eine|einen|einem|und|oder|nicht|"
    r"kein|keine|keinen|wird|wurde|werden|ist|sind|war|waren|hat|haben|kann|"
    r"koennen|muss|muessen|soll|bitte|noch|schon|nur|auch|mehr|alle|jede|jeder|"
    r"beim|vom|zum|zur|fuer|mit|ohne|nach|vor|ueber|unter|seit|Fehler|Datei|"
    r"Ziel|Quelle|Zeit|Datum|Name|Anzahl|Grund|Stand|Wert|Seite|Sprache|"
    r"gespeichert|geladen|gestartet|gestoppt|laeuft|fehlt|fehlen|unbekannt)\b")

_SKIP_ATTR_WERTE = re.compile(r"^[\d\s.,:%#/+-]*$")


# Ein Schluessel muss im DOM als GANZER Textknoten auftauchen koennen, sonst
# trifft er nie. Diese Muster erkennen die Bruchstuecke, die entstehen, wenn das
# Dashboard sein HTML per String-Verkettung baut.
_MARKUP = re.compile(r'[<>]|\w+\s*=\s*["\']|\$\{|`')
_BRUCHSTUECK_ANFANG = re.compile(r'^[)\],;:%.\u2014\u2013+*/|=&#-]')
_BRUCHSTUECK_ENDE = re.compile(r'[(\[{=]$|\b(?:und|oder|der|die|das|von|mit|im|in|am|auf|zu|bei)$')


# v4.1-W28: Was KEIN uebersetzbarer Text ist, obwohl es wie einer aussieht.
#
# Diese Liste steht ausdruecklich und namentlich hier, nicht als Heuristik:
# eine Regel wie "alles in Grossbuchstaben ist ein Name" wuerde spaeter still
# echte Beschriftungen verschlucken. Wer etwas hinzufuegt, muss es begruenden
# koennen.
#
# Die Alternative waere ein Identitaets-Eintrag im Katalog ("Kick" -> "Kick").
# Genau das verbietet der Vertrag aus W6, und zu Recht: ein Eintrag, der
# nichts tut, zaehlt trotzdem als erledigt und schoent die Abdeckung.
#
# Drei Gruppen:
#   * PRODUKT- UND MARKENNAMEN. "Kick" heisst auf Englisch "Kick". Wer sie
#     uebersetzt, erfindet ein Produkt, das es nicht gibt.
#   * TECHNISCHE BEZEICHNER, die woertlich stimmen muessen — Formatnamen,
#     Modellkuerzel, Versionsangaben.
#   * BEWUSST ENGLISCHE GESTALTUNG. Das "surveillance grid"-Motiv ist eine
#     Gestaltungsentscheidung des Betreibers, keine vergessene Uebersetzung.
#     Sie einzudeutschen ist eine Produktfrage, keine Aufgabe des Extraktors.
_KEIN_TEXT = frozenset({
    # Produkt- und Markennamen
    "NIGHTCRAWLER", "LAFAP", "LAF", "Azrael", "Sentinel", "Azrael Sentinel",
    "Kick", "Twitch", "YouTube", "Discord", "PayPal:", "· lafap.de",
    "NIGHTCRAWLER // AI-MOD", "NIGHTCRAWLER · Stream Overlay",
    "NIGHTCRAWLER — AI BRAIN", "NIGHTCRAWLER ▚ TIKTOK SURVEILLANCE GRID",
    "SENTINEL\u00a0CORE", "AI-MOD", "AI-STREAM", "bot.py-SNAPSHOTS",
    # Technische Bezeichner, die woertlich stimmen muessen
    "CSV", "JSON", "LLM", "SYS", "CORE", "BUILD", "NEXT", "TICK", "TRACK",
    "REC", "●REC", "LIVE", "OFF AIR", "Esc", "Control", "Changelog",
    "Python 3.13", "4-Bit (INT4, Q4_K_M)", "ffmpeg · Voice Activity Detection",
    # Deutsch und Englisch sind hier WORTGLEICH. Ein Katalogeintrag waere
    # reines Rauschen — und genau den verbietet der Vertrag aus W6, weil ein
    # Eintrag, der nichts tut, trotzdem als erledigt zaehlt.
    "BACKUP & EXPORT", "Kick · Discord · TikTok", "[kontakt@lafap.de]",
    "· Logik Absolut Fehl am Platz", "▚ AZRAEL BRAIN",
    "🧠 Logik Absolut Fehl am Platz",
    # Bewusst englische Gestaltung
    "click to skip", "standby", "live · surveillance grid",
    "surveillance & capture grid", "tiktok surveillance & capture grid",
    "[ / ] focus · [esc] clear",
    # v5.25: dieselben drei Gruppen in den Ansichten, die als mehrzeiliges
    # Template-Literal entstehen — der Extraktor sieht sie erst seit dieser
    # Welle. Namen und Befehle:
    "Cookie-Editor", "▚ Prometheus & Grafana", "kick · twitch · youtube",
    "kick.com · discord.gg", "ik_llama.cpp · Ø ms", "pip install piper-tts",
    # wortgleich:
    "Clips offline", "⬇ Trackings (CSV)", "⬇ Watchlist (JSON)",
    # und die kleinen englischen Kopf-Etiketten der Panels, dieselbe
    # Gestaltung wie "live · surveillance grid" oben:
    "LIVE CHAT ▸ TIKTOK · ● KICK", "TIMELINE & LABELS", "community · bot",
    "community · level", "community · xp", "composite score",
    "cpu · ram · disk", "disk · forecast", "tunnel · pull",
    "watchdog · disk · sign · story", "▚ NEURAL LINK", "📺 MONITOR WALL",
})


def _ist_uebersetzbar(text, deutsch_noetig=True, bezeichner_moeglich=True):
    """deutsch_noetig=False fuer Stellen, die per Definition Benutzertext sind.

    Der Deutsch-Marker ist eine Heuristik gegen Bezeichner und CSS-Werte. Bei
    einer Slash-Befehl-Beschreibung braucht es sie nicht: dort steht IMMER Text
    fuer Menschen, auch wenn er zufaellig ohne Umlaut auskommt ("Status",
    "Tracklist"). Ohne diese Ausnahme fielen 22 der 46 Beschreibungen aus dem
    Katalog — und die Befehlsliste im Discord waere halb deutsch geblieben.

    bezeichner_moeglich=False fuer Stellen, an denen ein einzelnes Wort KEIN
    Bezeichner sein kann, weil es zwischen zwei Tags steht (v4.1-W18). Ein
    `<th>Datei</th>` ist im DOM ein vollstaendiger Textknoten und niemals eine
    CSS-Klasse; die Bezeichner-Heuristik hat dort nichts zu entscheiden.
    """
    t = (text or "").strip()
    if len(t) < 3 or not _WORT.search(t):
        return False
    if t in _KEIN_TEXT:
        return False
    if t.startswith("{{") or t.startswith("${") or t.startswith("&"):
        return False
    # Reine Bezeichner (CSS-Klassen, IDs, Dateinamen, URLs) sind kein Text —
    # ausser an Stellen, die per Definition Benutzertext sind. "Restream-Status"
    # sieht fuer diese Pruefung aus wie ein Bezeichner und ist doch die
    # Beschreibung eines Slash-Befehls.
    # v4.1-W28: Die Bezeichner-Pruefung haengt NICHT mehr an deutsch_noetig.
    # Vorher war sie daran gekoppelt — wer die Deutsch-Heuristik abschaltete
    # (weil an einer Stelle per Definition Benutzertext steht), verlor damit
    # zugleich den Schutz vor Dateinamen und CSS-Werten. Beides sind getrennte
    # Fragen: "ist das ueberhaupt Text?" und "ist das DEUTSCHER Text?".
    if bezeichner_moeglich and re.fullmatch(r"[\w./#:-]+", t):
        return False
    # v4.1-W28: URLs und Befehle sind Daten, kein Text — auch mitten im Satz.
    # Ein `git clone https://…` im Dashboard ist zum Abtippen da; uebersetzt
    # waere er falsch, und ein Katalogeintrag dafuer wuerde ihn irgendwann
    # kaputtmachen.
    if t.startswith("http://") or t.startswith("https://"):
        return False
    # Ein Befehl zum Abtippen ist kein Satz. Nur wenn er wirklich mit einem
    # Kommando beginnt — "Die Adresse muss mit https:// beginnen." ist ein
    # deutscher Satz, der eine URL bloss ERWAEHNT, und der gehoert uebersetzt.
    if re.match(r"(git|curl|wget|ssh|scp|sudo|python3?|pip3?|systemctl|docker)\s",
                t) and ("://" in t or "/" in t.split()[-1]):
        return False
    # Pfade, Dateinamen und Optionen. Sie fallen sonst durch, wo die
    # Bezeichner-Pruefung ausgesetzt ist (bezeichner_moeglich=False, also
    # zwischen zwei Tags). "docs/DEPLOY.md" uebersetzt man nicht — wer es
    # taete, schickte den Betreiber zu einer Datei, die es nicht gibt, und
    # "onfail=ignore" ist eine ffmpeg-Option, die woertlich stimmen muss.
    # Ein blosser Schraegstrich reicht NICHT als Merkmal: "laeuft/vorbei" ist
    # eine Beschriftung, kein Pfad. Es braucht eine Dateiendung oder ein
    # Gleichheitszeichen.
    if " " not in t and re.fullmatch(r"[\w./#:=+-]+", t) and (
            "=" in t or re.search(r"\.[A-Za-z0-9]{1,5}$", t)):
        return False
    # v4.1-W6: Bruchstuecke aussortieren. Der Uebersetzer im Browser vergleicht
    # GANZE Textknoten; ein Stueck wie ") — bitte durchsehen" oder
    # '<span class="btn" onclick="x(' steht dort nie fuer sich. Ein Eintrag
    # dafuer waere tot und wuerde den Katalog nur aufblaehen — schlimmer noch,
    # er wuerde als "uebersetzt" zaehlen, obwohl die Stelle deutsch bleibt.
    if _MARKUP.search(t):
        return False
    if _BRUCHSTUECK_ANFANG.match(t) or _BRUCHSTUECK_ENDE.search(t):
        return False
    return bool(_DEUTSCH.search(t)) if deutsch_noetig else True


# v5.25: Was zwischen zwei Tags steht und trotzdem kein Text ist. Seit dort
# kein deutsches Merkmal mehr verlangt wird, kaemen sonst Env-Namen
# („KICK_CLIENT_ID“, „MARIADB_*“, „TIKTOK_SIGN_API_KEY=…“), OAuth-Scopes
# („chat:write“) und Hostnamen („dev.twitch.tv/console“) in den Katalog — sie
# muessen woertlich stimmen, eine Uebersetzung waere ein Fehler.
_RE_TECHNISCH = re.compile(
    r"[A-Z][A-Z0-9]*_[A-Z0-9_]*(?:\*|=.*)?"          # Env-Name, auch mit =…
    r"|[a-z_]+:[a-z_:]+"                              # OAuth-Scope
    r"|[\w-]+(?:\.[\w-]+)+(?::\d+)?(?:/\S*)?")       # Host, Host/Pfad


def _technisch(text):
    return bool(_RE_TECHNISCH.fullmatch(text))


# v5.25: Elemente ohne Schlusstag — sie duerfen nicht auf den Stapel, sonst
# stuende alles danach scheinbar unter einem <br>.
_LEER_TAGS = frozenset({"area", "base", "br", "col", "embed", "hr", "img",
                        "input", "link", "meta", "source", "track", "wbr"})


def _unter_skip(tags):
    """v5.25: Je Grenze — steht der Text DANACH unter `data-i18n-skip`?

    Der Uebersetzer im Browser laesst jeden Textknoten aus, der unter einem
    Element mit `data-i18n-skip` steht (`closest('[data-i18n-skip]')`, also
    jeder Vorfahr, nicht nur der direkte). Der Extraktor kannte das Attribut
    nur fuer Muster: 31 Namen und Kennungen — Browsernamen in einer
    Auswahlliste, Log-Stufen, Stimmen, `ffmpeg` — landeten im Katalog und
    standen dort mit einer „Uebersetzung“, die dem Schluessel gleicht. Der
    W139-Vertrag fiel daran (Spanisch = Englisch), und sie in `_KEIN_TEXT`
    zu schreiben haette den W28-Vertrag gebrochen (die Liste waechst zur
    Muellhalde). Die Markierung gehoert an die Quelle, wo der Browser sie
    ohnehin liest.

    Gezaehlt wird nur innerhalb des Literals: was ausserhalb offen ist, sieht
    der Zerleger nicht. Das ist die vorsichtige Richtung — im Zweifel wird
    ein Text eingesammelt, nicht verschluckt.
    """
    stapel = []
    raus = []
    for t in tags:
        m = re.match(r"<\s*(/?)\s*([A-Za-z][A-Za-z0-9-]*)", t) if t != "\x00" else None
        if m:
            name = m.group(2).lower()
            if m.group(1):
                for j in range(len(stapel) - 1, -1, -1):
                    if stapel[j][0] == name:
                        del stapel[j:]
                        break
            elif name not in _LEER_TAGS and not t[:-1].rstrip().endswith("/"):
                stapel.append((name, "data-i18n-skip" in t))
        raus.append(any(skip for _, skip in stapel))
    return raus


def _js_textstuecke(literal):
    """Aus einem JS-Literal die Stuecke holen, die spaeter als TEXT im DOM stehen.

    Der Uebersetzer im Browser sieht Textknoten, keine Quelltext-Literale. Ein
    Literal wie `<div class="empty">Noch keine Aufnahmen.</div>` erscheint dort
    als der blosse Satz — das rohe Literal als Schluessel zu nehmen waere ein
    Eintrag, der NIE trifft. Deshalb: Markup abziehen, an ${...} trennen (was
    dort steht, sind Daten und wechselt zur Laufzeit), und nur die festen
    Stuecke behalten.

    Bruchstuecke wie "Fuer @" fliegen raus: sie stehen im DOM nie allein,
    sondern verschmelzen mit dem eingesetzten Wert zu einem Textknoten. Ein
    Eintrag dafuer waere ebenfalls tot — solche Saetze brauchen ein T() an der
    Quelle und kommen in einer eigenen Welle.
    """
    if not literal:
        return []
    # ${...} und Markup entfernen; beides ist im DOM kein uebersetzbarer Text.
    ohne_var = re.sub(r"\$\{[^}]*\}", "\x00", literal)
    # v4.1-W18: Ein Stueck zwischen zwei TAGS ist im DOM ein vollstaendiger
    # Textknoten und darf deshalb auch ein einzelnes Wort sein. Genau daran
    # fielen bisher die Tabellenkoepfe aus dem Katalog — 'Datei', 'Datum',
    # 'Grund', 'Groesse', 'Geloescht' stehen als <th>…</th> voellig fuer sich,
    # zaehlten aber als "weniger als zwei Woerter" und flogen mit den echten
    # Bruchstuecken zusammen raus. Ergebnis: der Kopf einer Tabelle blieb
    # deutsch, waehrend ihr Inhalt uebersetzt war.
    raus = []
    # \x00 = ${...}, \x01 = Tag. Der Unterschied entscheidet, ob ein Stueck im
    # DOM allein steht: an einem Tag endet ein Textknoten, an einem Platzhalter
    # verschmilzt er mit dem eingesetzten Wert.
    teile = re.split(r"(<[^>]{0,200}>|\x00)", ohne_var)
    stuecke = teile[::2]
    tags = teile[1::2]
    grenzen = ["\x00" if g == "\x00" else "\x01" for g in tags]
    unter_skip = _unter_skip(tags)
    for i, stueck in enumerate(stuecke):
        if i > 0 and unter_skip[i - 1]:
            continue
        links = grenzen[i - 1] if i > 0 else None
        rechts = grenzen[i] if i < len(grenzen) else None
        # v5.25: Was in <code>, <pre>, <kbd> … steht, uebersetzt der Browser
        # nie (TABU) — ein Eintrag dafuer waere tot. Bisher fiel das nicht auf,
        # weil dort fast nur Bezeichner ohne deutsches Merkmal stehen.
        offen = re.match(r"<\s*([A-Za-z][A-Za-z0-9]*)", tags[i - 1]) if i > 0 else None
        if offen and offen.group(1).lower() in _TABU_TAGS:
            continue
        # v5.25: Innere Umbrueche zu einem Leerzeichen — seit der Zerleger
        # mehrzeilige Literale liefert, stehen sie im Stueck. Der Nachschlag
        # im Browser normalisiert genauso (kern.replace(/\s+/g, ' ')).
        stueck = " ".join(stueck.replace("&nbsp;", " ").replace("&amp;", "&").split())
        # Ein Knoten steht fuer sich, wenn ihn auf beiden Seiten ein Tag oder
        # das Literalende begrenzt UND mindestens eine Seite wirklich ein Tag
        # ist. Die zweite Bedingung ist der Punkt: ein blankes Literal wie
        # 'läuft' kann genauso gut ein Vergleichswert sein (`x === 'läuft'`)
        # oder ein Objektschluessel. Dafuer einen Eintrag anzulegen waere ein
        # TOTER Eintrag — er zaehlte als uebersetzt, waehrend die Stelle
        # deutsch bleibt, und verdeckte damit genau das, was die Pruefung
        # sichtbar machen soll. Ein Tag daneben ist dagegen ein Beleg: so
        # schreibt niemand einen Vergleich.
        allein = (links in (None, "\x01") and rechts in (None, "\x01")
                  and "\x01" in (links, rechts))
        # v5.25: Zwischen ZWEI Tags steht Benutzertext — dieselbe Regel wie im
        # statischen HTML seit W28. Bis hierher verlangte das JS ein deutsches
        # Merkmal (Umlaut, Funktionswort), und „Keine Aufnahmen.“, „Aktionen“
        # oder „Kontoauswahl“ blieben in der englischen Oberflaeche deutsch.
        # Beide Seiten muessen Tags sein: ein Literalende ist oft ein `+`, und
        # aus `'('+n+' bisher).</div>'` wird zur Laufzeit EIN Knoten — ein
        # Eintrag „bisher).“ traefe nie.
        eingefasst = links == "\x01" and rechts == "\x01"
        if not _ist_uebersetzbar(stueck, deutsch_noetig=not eingefasst,
                                 bezeichner_moeglich=not allein):
            continue
        if eingefasst and _technisch(stueck):
            continue
        # Sonst: mindestens zwei Woerter ODER ein abgeschlossener Satz — alles
        # andere ist ein Bruchstueck um einen Platzhalter herum und stuende im
        # DOM nie fuer sich.
        if not allein and len(stueck.split()) < 2 and not stueck.endswith((".", "!", "?", ":")):
            continue
        raus.append(stueck)
    return raus


# ────────────────────────────────────────────────────────────────────────
# v5.25: Template-Literale werden ZERLEGT, nicht per Regex gefunden.
# ────────────────────────────────────────────────────────────────────────
# Bis hierher fand ein Ausdruck `([^`\\\n]{4,})` die Template-Literale — nur
# einzeilige, nur ohne Backslash. Die Ansichten des Decks entstehen aber als
# mehrzeiliges `root.innerHTML=`…``: 72 mehrzeilige Literale in Deck und
# Brain-Seite, und keines kam je in den Katalog. Gemessen beim Umbau: 647
# Textstuecke mehr (2142 -> 2789 Eintraege je Sprache). Die englische
# Oberflaeche blieb dort deutsch, und `--check en` meldete „fehlend: 0“, weil
# es nur zaehlt, was es gesehen hat.
#
# Den Ausdruck bloss mehrzeilig zu machen waere schlimmer gewesen: ein Literal
# mit `${a?`<b>x</b>`:''}` darin paart die Backticks falsch, und ueber mehrere
# Zeilen wird dann JS-Code zwischen zwei Literalen zum „Text“. Deshalb ein
# kleiner Zerleger, der Kommentare, Zeichenketten, Regex-Literale und
# verschachtelte `${…}` kennt. Er liefert je Literal den festen Text, `${…}`
# als \x00 — dieselbe Marke, die `_js_textstuecke` als Platzhalter liest —,
# und loest die Escapes auf, denn im DOM steht `ü`, nicht `\u00fc`.
_VOR_REGEX = frozenset("(,=:[!&|?{};+-*%<>~^")
_WORT_VOR_REGEX = frozenset({
    "return", "typeof", "case", "in", "of", "new", "delete", "void", "throw",
    "else", "do", "instanceof", "yield", "await"})
_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v",
            "0": "\0"}


def _escape(js, i):
    """Escape ab js[i] == '\\' -> (Zeichen, Index dahinter)."""
    c = js[i + 1:i + 2]
    if c == "u" and js[i + 2:i + 3] == "{":
        ende = js.find("}", i + 3)
        if ende > 0:
            try:
                return chr(int(js[i + 3:ende], 16)), ende + 1
            except ValueError:
                pass
    elif c == "u":
        try:
            return chr(int(js[i + 2:i + 6], 16)), i + 6
        except ValueError:
            pass
    elif c == "x":
        try:
            return chr(int(js[i + 2:i + 4], 16)), i + 4
        except ValueError:
            pass
    elif c == "\n":                       # Zeilenfortsetzung
        return "", i + 2
    return _ESCAPES.get(c, c), i + 2


def _regex_erlaubt(js, i):
    """Darf an js[i] == '/' ein Regex-Literal beginnen (statt einer Division)?"""
    j = i - 1
    while j >= 0 and js[j] in " \t\r\n":
        j -= 1
    if j < 0 or js[j] in _VOR_REGEX:
        return True
    if js[j].isalnum() or js[j] in "_$":
        k = j
        while k >= 0 and (js[k].isalnum() or js[k] in "_$"):
            k -= 1
        return js[k + 1:j + 1] in _WORT_VOR_REGEX
    return False


def template_literale(js):
    """Alle Template-Literale eines Skripts, je als fester Text (`${…}` = \\x00)."""
    raus = []
    n = len(js)

    def zeichenkette(i, q):
        i += 1
        while i < n and js[i] != q and js[i] != "\n":
            i += 2 if js[i] == "\\" else 1
        return i + 1

    def regex(i):
        j, klasse = i + 1, False
        while j < n and js[j] != "\n":
            if js[j] == "\\":
                j += 2
                continue
            if js[j] == "[":
                klasse = True
            elif js[j] == "]":
                klasse = False
            elif js[j] == "/" and not klasse:
                return j + 1
            j += 1
        return i + 1                      # kein Regex — es war eine Division

    def template(i):
        teile = []
        i += 1
        while i < n:
            c = js[i]
            if c == "\\":
                z, i = _escape(js, i)
                teile.append(z)
            elif c == "`":
                raus.append("".join(teile))
                return i + 1
            elif c == "$" and js[i + 1:i + 2] == "{":
                teile.append("\x00")
                i = code(i + 2, im_platzhalter=True)
            else:
                teile.append(c)
                i += 1
        raus.append("".join(teile))       # nicht geschlossen: bis Dateiende
        return n

    def code(i, im_platzhalter=False):
        tiefe = 0
        while i < n:
            c = js[i]
            if c in "'\"":
                i = zeichenkette(i, c)
            elif c == "`":
                i = template(i)
            elif js.startswith("//", i):
                i = js.find("\n", i)
                i = n if i < 0 else i
            elif js.startswith("/*", i):
                i = js.find("*/", i + 2)
                i = n if i < 0 else i + 2
            elif c == "/" and _regex_erlaubt(js, i):
                i = regex(i)
            elif c == "{":
                tiefe += 1
                i += 1
            elif c == "}":
                if im_platzhalter and tiefe == 0:
                    return i + 1
                tiefe -= 1
                i += 1
            else:
                i += 1
        return n

    code(0)
    return raus


# v4.2-W2: die Tag-Muster als benannte Konstanten. Vorher standen sie
# woertlich an ihren Fundstellen — und der Vertrag, der sie absichert, musste
# sie als Zeichenkette im Quelltext wiederfinden. Am 04.09. haben zwei
# automatische CodeQL-Fixes (#43, #47) genau diese Zeichenketten umformuliert:
# die Absicht blieb erhalten, der Vertrag kippte trotzdem. Ein Muster, das man
# absichern will, gehoert an EINE Stelle und wird ueber sein VERHALTEN
# geprueft, nicht ueber seine Schreibweise.
#
# Was sie leisten muessen (v4.1-W10, CodeQL py/bad-tag-filter): `</script>`
# ist nicht die einzige Schreibweise, die ein Browser als Ende akzeptiert —
# `</script >` und `</SCRIPT\n>` sind es auch. Ein Muster, das dort nicht
# anhaelt, verschluckt den Rest der Datei; im Extraktor heisst das: alle
# folgenden Textknoten fehlen im Katalog, ohne dass es auffaellt.
RE_BLOECKE_WEG = re.compile(
    r"<script\b.*?</script\s*[^>]*>|<style\b.*?</style\s*[^>]*>|<!--.*?-->",
    re.S | re.I)
RE_JS_INHALT = re.compile(r"<script\b[^>]*>(.*?)</script\s*[^>]*>", re.S | re.I)


# ────────────────────────────────────────────────────────────────────────
# v4.2-W6: Saetze, die ein Inline-Tag zerschneidet.
# ────────────────────────────────────────────────────────────────────────
# Der Uebersetzer im Browser vergleicht GANZE Textknoten. Ein Satz wie
#
#     Gebucht wird der <b>Zufluss</b> — der Tag der Gutschrift ...
#
# ist im DOM aber drei Knoten, und keiner davon ist ein Satz: "Gebucht wird
# der" endet auf einem Artikel, "— der Tag ..." beginnt mit einem Gedanken-
# strich. Beide fliegen zu Recht als Bruchstueck raus (_BRUCHSTUECK_*) — und
# damit blieb der ganze Absatz deutsch, ohne dass die Abdeckungszahl es zeigte.
#
# Die Loesung ist ein PLATZHALTER-Schluessel: jedes Inline-Kind wird zu {0},
# {1}, … Der Schluessel traegt damit den vollstaendigen Satz und trotzdem kein
# Markup — der Katalog bleibt frei von HTML, es gibt also keine Stelle, an der
# eine Uebersetzung Tags einschleusen koennte. Der Browser setzt die
# VORHANDENEN Kind-Elemente wieder ein, er baut keine neuen.
#
# Nur wo es klemmt: traegt jedes Textstueck des Elements fuer sich schon als
# Knoten, bleibt es beim normalen Weg. Sonst wuerde eine funktionierende
# Uebersetzung durch einen laengeren Schluessel ersetzt — Arbeit vernichtet,
# ohne Gewinn.
_INLINE_TAGS = frozenset({
    "b", "strong", "i", "em", "u", "code", "kbd", "samp", "span", "a", "small",
    "mark", "abbr", "br", "sub", "sup", "big", "tt", "var", "q", "cite"})
# Tags ohne Endtag. Der Parser darf sie nicht auf den Stapel legen, sonst
# verschluckt ein <br> den Rest des Absatzes.
_LEERE_TAGS = frozenset({
    "br", "img", "input", "hr", "meta", "link", "source", "wbr", "col",
    "embed", "area", "base", "param", "track"})
# Gleiche Liste wie TABU im Browser-Uebersetzer: was dort Daten ist, darf hier
# gar nicht erst zum Schluessel werden.
_TABU_TAGS = frozenset({"script", "style", "code", "pre", "textarea", "kbd", "samp"})
# Ein Absatz mit einem Dutzend Tags ist ein Layout, kein Satz.
_MAX_PLATZHALTER = 6
# Kuerzer ist im Zweifel eine Beschriftung mit Symbol davor, kein Satz.
_MIN_MUSTER = 25


def muster_schluessel(text_stuecke_und_tags):
    """Aus der Kinderliste eines Elements den Platzhalter-Schluessel bauen.

    Getrennte Funktion, weil der Vertrag sie direkt aufruft: das Verfahren
    steht und faellt damit, dass Extraktor und Browser DIESELBE Zeichenkette
    erzeugen. Ein Test, der nur die Ausgabe des ganzen Extraktors prueft,
    haette diesen Gleichlauf nicht in der Hand.
    """
    teile, i = [], 0
    for art, wert in text_stuecke_und_tags:
        if art == "t":
            # Innere Umbrueche zu EINEM Leerzeichen — dieselbe Regel wie bei
            # den einfachen Knoten (W28). Nicht je Stueck trimmen: das
            # Leerzeichen VOR und NACH einem Tag gehoert zum Satz.
            teile.append(re.sub(r"\s+", " ", wert))
        else:
            teile.append("{%d}" % i)
            i += 1
    return "".join(teile).strip()


class _MusterParser(_HTMLParser):
    """Sammelt Muster-Saetze und merkt sich, welche Textknoten dazu gehoeren.

    Ein eigener Parser statt eines Regex: die Frage "welche Kinder hat dieses
    Element?" ist genau die, an der ein Regex ueber HTML scheitert. Der
    Extraktor liest hier zum ersten Mal die Struktur statt nur die Zeichen.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self._zaehler = 0
        # [tag, attrs, kinder, id]
        self._stapel = [["#wurzel", {}, [], 0]]
        self.muster = []          # (schluessel, [stuecke])
        self._texte = []          # (element-id, normalisierter text)
        self._muster_ids = set()

    # --- Aufbau ---------------------------------------------------------
    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in _LEERE_TAGS:
            self._stapel[-1][2].append(("el", tag))
            return
        self._zaehler += 1
        self._stapel.append([tag, dict(attrs), [], self._zaehler])

    def handle_startendtag(self, tag, attrs):
        self._stapel[-1][2].append(("el", tag.lower()))

    def handle_data(self, daten):
        self._stapel[-1][2].append(("t", daten))
        if daten.strip():
            self._texte.append((self._stapel[-1][3], " ".join(daten.split())))

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in _LEERE_TAGS:
            return
        # Nicht geschlossene Kinder mit abraeumen. Ohne das bleibt ein
        # vergessenes </span> im Stapel und alle folgenden Absaetze landen
        # als seine Kinder — der Parser meldet dann nichts mehr.
        for i in range(len(self._stapel) - 1, 0, -1):
            if self._stapel[i][0] == tag:
                while len(self._stapel) > i:
                    knoten = self._stapel.pop()
                    self._pruefen(knoten)
                    self._stapel[-1][2].append(("el", knoten[0]))
                return

    # --- Bewertung ------------------------------------------------------
    def _pruefen(self, knoten):
        tag, attrs, kinder, nid = knoten
        if tag in _TABU_TAGS or "data-i18n-skip" in attrs:
            return
        elemente = [k for k in kinder if k[0] == "el"]
        texte = [k[1] for k in kinder if k[0] == "t" and k[1].strip()]
        if not elemente or not texte:
            return
        if not all(k[1] in _INLINE_TAGS for k in elemente):
            return
        if len(elemente) > _MAX_PLATZHALTER:
            return
        # Traegt jedes Stueck fuer sich? Dann macht der normale Knoten-Weg das
        # schon, und ein Muster wuerde nur eine vorhandene Uebersetzung
        # entwerten.
        if all(_ist_uebersetzbar(t.strip(), deutsch_noetig=False,
                                 bezeichner_moeglich=False) for t in texte):
            return
        schluessel = muster_schluessel(kinder)
        # v5.25: \x00 ist ein `${…}` aus einem Template-Literal — dort steht
        # zur Laufzeit ein Wert, und ein Schluessel mit Daten darin traefe nie.
        if len(schluessel) < _MIN_MUSTER or "\x00" in schluessel:
            return
        if not _ist_uebersetzbar(schluessel, deutsch_noetig=True,
                                 bezeichner_moeglich=False):
            return
        self.muster.append(schluessel)
        self._muster_ids.add(nid)

    # --- Ergebnis -------------------------------------------------------
    def verdraengt(self):
        """Textstuecke, die NUR noch innerhalb eines Musters vorkommen.

        Die muessen aus der einfachen Sammlung raus, sonst stehen sie als
        verwaist im Katalog: der Browser ersetzt beim Muster den ganzen
        Inhalt, den einzelnen Knoten gibt es danach nicht mehr. Steht
        derselbe Text ANDERSWO noch fuer sich, bleibt er drin — deshalb die
        Differenz und nicht einfach die Muster-Stuecke.
        """
        drin = {t for (i, t) in self._texte if i in self._muster_ids}
        draussen = {t for (i, t) in self._texte if i not in self._muster_ids}
        return drin - draussen


def _muster_strings(ohne_js):
    """(Muster-Schluessel, verdraengte Einzelstuecke) einer HTML-Datei."""
    p = _MusterParser()
    try:
        p.feed(ohne_js)
        p.close()
    except Exception as e:                      # kaputtes HTML soll den
        print("   Muster uebersprungen: %s" % e)   # Extraktor nicht toeten
        return set(), set()
    return set(p.muster), p.verdraengt()



def _muster_aus_literalen(literale):
    """v5.25: Muster-Saetze in Template-Literalen -> (Schluessel, verdraengte Stuecke).

    Der Browser setzt Muster auch in Markup ein, das das Deck zur Laufzeit
    baut (knoten() -> musterEinsetzen). Ohne diesen Schritt kaemen Saetze wie
    „<b>Ziel</b> eintragen, dann hier einmal verbinden.“ nur als Bruchstuecke
    in den Katalog — jedes fuer sich uebersetzt, zusammen kein Satz.

    Ein Parser je Literal: ein Literal ist oft nur ein Stueck Markup (das
    schliessende `</div>` steht im naechsten), und ueber Literalgrenzen
    hinweg zu verschachteln hiesse, Struktur zu erfinden.
    """
    muster, drin, draussen = set(), set(), set()
    for lit in literale:
        if "<" not in lit:
            continue
        p = _MusterParser()
        try:
            p.feed(lit)
            p.close()
        except Exception as e:                  # wie _muster_strings: laut,
            print("   Muster uebersprungen: %s" % e)   # aber nicht toedlich
            continue
        muster.update(p.muster)
        for nid, t in p._texte:
            (drin if nid in p._muster_ids else draussen).add(t)
    return muster, drin - draussen


def _html_strings(pfad):
    """Textknoten, uebersetzbare Attribute und deutschsprachige JS-Literale."""
    roh = io.open(os.path.join(ROOT, pfad), encoding="utf-8").read()
    # v4.1-W10 (CodeQL py/bad-tag-filter): `</script>` ist nicht die einzige
    # Schreibweise, die ein Browser als Ende akzeptiert — `</script >` und
    # `</SCRIPT\n>` sind es auch. Der alte Ausdruck haette dort weitergesucht
    # und den Rest der Datei als Skript verschluckt; im Extraktor heisst das:
    # alle folgenden Textknoten fehlen im Katalog, ohne dass es auffaellt.
    ohne_js = RE_BLOECKE_WEG.sub("", roh)
    raus = set()
    # v4.2-W6: erst die Muster. Was sie schlucken, darf unten nicht noch
    # einmal einzeln eingesammelt werden — sonst steht es als verwaist im
    # Katalog, weil der Browser den Knoten beim Muster ersetzt.
    muster, verdraengt = _muster_strings(ohne_js)
    raus |= muster
    # v4.1-W28: Ein Text ZWISCHEN zwei Tags ist per Definition Benutzertext.
    #
    # Vorher lief diese Stelle mit der Deutsch-Heuristik, die einen Umlaut oder
    # ein Funktionswort verlangt. Damit fielen "Aufnahmen", "Analysieren",
    # "BEFUNDE", "7-TAGE-TREND" und rund zweihundert weitere Beschriftungen
    # heraus — sie sahen fuer die Pruefung aus wie Bezeichner. Der Katalog
    # meldete trotzdem "0 fehlend", weil er nur zaehlt, was er eingesammelt
    # hat. Gemessen am Dashboard waren 82 % der Textknoten nie erfasst.
    #
    # Die Ausnahme, die W18 fuer <th>Datei</th> beschrieben hat, gilt hier
    # genauso und wird jetzt auch angewandt: was zwischen zwei Tags steht, ist
    # im DOM ein vollstaendiger Textknoten und niemals eine CSS-Klasse.
    for treffer in re.finditer(r">([^<>]+)<", ohne_js):
        t = treffer.group(1)
        # v5.25: `data-i18n-skip` am oeffnenden Tag direkt davor — der Browser
        # laesst den Knoten aus, also gehoert er nicht in den Katalog.
        if "data-i18n-skip" in ohne_js[ohne_js.rfind("<", 0, treffer.start()):treffer.start()]:
            continue
        # v4.1-W28: Entities AUFLOESEN. Der Browser sieht den dekodierten
        # Text: aus `BACKUP &amp; EXPORT` im Quelltext wird im DOM der Knoten
        # "BACKUP & EXPORT". Ein Katalogschluessel mit `&amp;` traefe ihn nie
        # — 22 solcher Eintraege waren auf einen Schlag tot, ohne dass die
        # Abdeckungszahl es gezeigt haette.
        t = _html.unescape(t)
        if " ".join(t.split()) in verdraengt:
            continue
        if _ist_uebersetzbar(t, deutsch_noetig=False, bezeichner_moeglich=False):
            # v4.1-W28: Innere Umbrueche zu EINEM Leerzeichen. Der Quelltext
            # bricht Hilfetexte um und rueckt sie ein; haenge der Schluessel
            # daran, wuerde jede Umformatierung des HTML ihn stillschweigend
            # toeten. Der Nachschlag im Browser normalisiert genauso — beide
            # Seiten muessen dieselbe Regel benutzen, sonst trifft nichts.
            raus.add(" ".join(t.split()))
    for a in re.findall(r'(?:placeholder|title|aria-label|alt)="([^"]{3,})"', ohne_js):
        a = _html.unescape(a)
        if _ist_uebersetzbar(a) and not _SKIP_ATTR_WERTE.match(a):
            raus.add(a.strip())
    js = "\n".join(RE_JS_INHALT.findall(roh))
    # v4.1-W21: was ausdruecklich mit T("...") umschlossen ist, kommt IMMER in
    # den Katalog — ohne Heuristik. Notwendig fuer die nativen Dialoge
    # (confirm/prompt): die oeffnet der Browser selbst, der DOM-Beobachter
    # sieht sie nie, und uebersetzt werden koennen sie nur VOR dem Aufruf.
    # Genau deshalb greift dort auch die Bruchstueck-Regel nicht: "Tage" ist
    # ein einzelnes Wort und trotzdem ein vollstaendiger uebersetzter Baustein,
    # weil der Aufrufer ihn selbst zusammensetzt.
    for a, b in re.findall(r"\bT\(\s*'([^'\\\n]+)'|\bT\(\s*\"([^\"\\\n]+)\"", js):
        stueck = (a or b).strip()
        if len(stueck) >= 3 and _WORT.search(stueck):
            raus.add(stueck)
    # v5.25: Template-Literale kommen aus dem Zerleger (mehrzeilig, mit
    # Escapes), Zeichenketten in ' und " weiter aus dem Ausdruck.
    zeichen = [a or b for a, b in
               re.findall(r"'([^'\\\n]{4,})'|\"([^\"\\\n]{4,})\"", js)]
    vorlagen = [t for t in template_literale(js) if len(t) >= 4]
    muster_js, verdraengt_js = _muster_aus_literalen(vorlagen)
    raus |= muster_js
    # v5.36: Attribute in Vorlagen eigens. Der Ausdruck oben paart die
    # Anfuehrungszeichen einer Zeile; ein kurzes class="chk" davor (unter vier
    # Zeichen) verschob die Paarung, und der title dahinter war fuer --check
    # nicht vorhanden. Mit einem Wert darin ist es kein ganzer Text.
    for v in vorlagen:
        for a in re.findall(r'(?:placeholder|title|aria-label|alt)="([^"$\x00]{3,})"', v):
            a = _html.unescape(a).strip()
            if _ist_uebersetzbar(a) and not _SKIP_ATTR_WERTE.match(a):
                raus.add(a)
    for lit, art in [(z, "z") for z in zeichen] + [(v, "v") for v in vorlagen]:
        # v4.1-W28: auch hier Entities aufloesen — was per innerHTML ins DOM
        # geht, steht dort dekodiert ("&mdash;" wird zu "—").
        for stueck in _js_textstuecke(_html.unescape(lit)):
            # Was nur noch IN einem Muster steht, ersetzt der Browser mit dem
            # ganzen Satz — ein Eintrag dafuer waere tot.
            if art == "v" and stueck in verdraengt_js:
                continue
            raus.add(stueck)
    return raus


# Wohin ein Text fliesst, entscheidet, ob er uebersetzt gehoert. Diese Aufrufe
# gehen an einen MENSCHEN — Telegram-Antworten, Discord-Nachrichten, die
# Beschreibungen der Slash-Befehle. Alles andere in bot.py ist Log und Diagnose
# fuer den Betreiber und hat im Katalog nichts verloren: 660 log.*-Aufrufe
# wuerden ihn um Hunderte Eintraege aufblaehen, die nie jemand liest und die
# faelschlich als "noch zu uebersetzen" zaehlen.
_SENKEN = {"reply_text", "send_message", "_safe_send", "send", "answer", "reply",
           "send_video", "send_photo", "send_document", "edit_text",
           "edit_message_text", "respond"}
# Schluesselwoerter, unter denen Text an dieselben Senken geht.
_SENKE_KW = {"text", "content", "caption", "description"}


def _py_strings(pfad):
    """Die Zeichenketten aus bot.py, die einen BENUTZER erreichen.

    Nicht jedes deutsche Literal gehoert in den Katalog. bot.py hat rund 870
    deutschsprachige Literale, davon sind die allermeisten Logzeilen: sie
    erreichen nie jemanden ausser dem Betreiber im Journal, und CLAUDE.md sagt
    ausdruecklich, dass die auf Deutsch bleiben. Ein Katalog, der sie
    einsammelt, zaehlt Hunderte Eintraege als "noch zu uebersetzen", die
    niemand je sehen wird — und verdeckt damit, was wirklich fehlt.

    Eingesammelt wird deshalb, was in eine Senke fliesst (siehe _SENKEN) oder
    als description= an einem Slash-Befehl haengt. Docstrings sind ohnehin
    ausgeschlossen; der AST unterscheidet sie zuverlaessig, ein Regex nicht.
    """
    quelle = io.open(os.path.join(ROOT, pfad), encoding="utf-8").read()
    baum = ast.parse(quelle)
    raus = set()

    def _aus_knoten(n, deutsch_noetig=True):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            # v4.1-W28: Wo die Deutsch-Heuristik ausgesetzt ist (Slash-
            # Beschreibungen), muss auch die Bezeichner-Pruefung aussetzen.
            # Seit beide entkoppelt sind, greift sie sonst zu: "Restream-Status"
            # ist die Beschreibung eines Befehls und sieht bloss aus wie ein
            # Bezeichner (der Fall, den W6 schon beschrieben hat). Der
            # Verwaisten-Melder hat genau das gemeldet.
            if _ist_uebersetzbar(n.value, deutsch_noetig,
                                 bezeichner_moeglich=deutsch_noetig):
                raus.add(n.value.strip())
        elif isinstance(n, ast.JoinedStr):
            for x in n.values:
                if isinstance(x, ast.Constant) and isinstance(x.value, str):
                    st = x.value.strip()
                    if _ist_uebersetzbar(st, deutsch_noetig) and len(st.split()) >= 3:
                        raus.add(st)
        elif isinstance(n, ast.BinOp):
            # "Text " + var + " Rest": beide Seiten pruefen.
            _aus_knoten(n.left, deutsch_noetig)
            _aus_knoten(n.right, deutsch_noetig)
        elif isinstance(n, ast.Call):
            # Bereits umschlossenes _nc_i18n.t("..."): das Argument ist der Text.
            for a in n.args[:1]:
                _aus_knoten(a, deutsch_noetig)

    for n in ast.walk(baum):
        if not isinstance(n, ast.Call):
            continue
        f = n.func
        name = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else None)
        # v5.4-W195: ein ausdrueckliches t("...") ist Benutzertext, egal wohin
        # es danach fliesst. Gesammelt wurde es nur, wenn es WOERTLICH in
        # einer Senke stand — `weg = t("…")` und spaeter send_message(weg)
        # fiel durch. Gemessen: 17 markierte Texte in bot.py und
        # discordbot.py, die in der englischen Oberflaeche immer deutsch
        # waren (44 mit den f-String-Bruchstuecken, die hier bewusst nicht
        # zaehlen). Dieselbe Regel wie _bp_strings fuer die Blueprints.
        # Nur ein festes Literal: ein f-String ist erst zur Laufzeit ein
        # Schluessel, seine Bruchstuecke im Katalog waeren wertlos.
        if (name in ("t", "_t") and n.args and isinstance(n.args[0], ast.Constant)
                and isinstance(n.args[0].value, str)):
            _aus_knoten(n.args[0], deutsch_noetig=False)
        treffer = name in _SENKEN
        for arg in (n.args if treffer else []):
            _aus_knoten(arg)
        for kw in n.keywords:
            if kw.arg in _SENKE_KW and (treffer or kw.arg == "description"):
                _aus_knoten(kw.value, deutsch_noetig=(kw.arg != "description"))
    return raus


def _bp_strings(pfad):
    """Aus einem Blueprint die Texte holen, die ausdruecklich uebersetzt werden.

    Gesucht wird der Aufruf `t("...")` bzw. `_nc_i18n.t("...")` mit einem
    festen ersten Argument. Kein Heuristik-Raten: was hier steht, hat jemand
    bewusst als Benutzertext markiert. Ein f-String faellt raus — sein Wert
    steht erst zur Laufzeit fest und waere als Schluessel wertlos.
    """
    baum = ast.parse(io.open(pfad, encoding="utf-8").read())
    raus = set()
    for n in ast.walk(baum):
        if not isinstance(n, ast.Call) or not n.args:
            continue
        f = n.func
        name = f.attr if isinstance(f, ast.Attribute) else (
            f.id if isinstance(f, ast.Name) else None)
        if name not in ("t", "_t"):
            continue
        a0 = n.args[0]
        if isinstance(a0, ast.Constant) and isinstance(a0.value, str):
            txt = a0.value.strip()
            if len(txt) >= 3 and _WORT.search(txt):
                raus.add(txt)
    return raus


def sammeln():
    gefunden = {}
    for p in HTML_DATEIEN:
        if os.path.exists(os.path.join(ROOT, p)):
            for s in _html_strings(p):
                gefunden.setdefault(s, set()).add(p)
    for p in PY_DATEIEN:
        if os.path.exists(os.path.join(ROOT, p)):
            for s in _py_strings(p):
                gefunden.setdefault(s, set()).add(p)
    for p in sorted(glob.glob(os.path.join(ROOT, BP_GLOB))) + \
            [os.path.join(ROOT, m) for m in MARKIERT]:
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        for s in _bp_strings(p):
            gefunden.setdefault(s, set()).add(rel)
    return gefunden


def _laden(sprache):
    pfad = os.path.join(LOCALES, "%s.json" % sprache)
    if not os.path.exists(pfad):
        return {"sprache": sprache, "strings": {}}
    with io.open(pfad, encoding="utf-8") as f:
        return json.load(f)


def _speichern(sprache, daten):
    os.makedirs(LOCALES, exist_ok=True)
    daten["strings"] = dict(sorted(daten.get("strings", {}).items()))
    with io.open(os.path.join(LOCALES, "%s.json" % sprache), "w", encoding="utf-8") as f:
        json.dump(daten, f, ensure_ascii=False, indent=2, sort_keys=False)
        f.write("\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", metavar="SPRACHE", help="fehlende Schluessel ergaenzen (leer)")
    ap.add_argument("--check", metavar="SPRACHE", help="Vertrag: fehlend + verwaist melden")
    ap.add_argument("--liste", metavar="SPRACHE", help="fehlende Schluessel ausgeben, einer je Zeile")
    a = ap.parse_args()

    gefunden = sammeln()
    print("gefunden: %d uebersetzbare Zeichenketten in %d Dateien"
          % (len(gefunden),
             len(HTML_DATEIEN) + len(PY_DATEIEN)
             + len(glob.glob(os.path.join(ROOT, BP_GLOB)))))

    sprache = a.write or a.check or a.liste
    if not sprache:
        je_datei = {}
        for _text, dateien in gefunden.items():
            for d in dateien:
                je_datei[d] = je_datei.get(d, 0) + 1
        for d, n in sorted(je_datei.items(), key=lambda x: -x[1]):
            print("   %-34s %4d" % (d, n))
        return 0

    daten = _laden(sprache)
    vorhanden = daten.get("strings", {})
    fehlend = sorted(s for s in gefunden if s not in vorhanden)
    verwaist = sorted(k for k in vorhanden if k not in gefunden)

    if a.liste:
        for s in fehlend:
            print(json.dumps(s, ensure_ascii=False))
        return 0

    print("Katalog %s: %d Eintraege | fehlend: %d | verwaist: %d"
          % (sprache, len(vorhanden), len(fehlend), len(verwaist)))

    if a.check:
        if verwaist:
            print("\nVERWAIST — im Quelltext nicht mehr gefunden (Text geaendert?):")
            for k in verwaist[:20]:
                print("   %s" % k[:100])
            if len(verwaist) > 20:
                print("   ... und %d weitere" % (len(verwaist) - 20))
        if fehlend:
            print("\nFEHLEND — ohne Uebersetzung, faellt auf Deutsch zurueck:")
            for k in fehlend[:20]:
                print("   %s" % k[:100])
            if len(fehlend) > 20:
                print("   ... und %d weitere" % (len(fehlend) - 20))
        return 1 if (fehlend or verwaist) else 0

    for s in fehlend:
        vorhanden[s] = ""
    daten["strings"] = vorhanden
    daten.setdefault("sprache", sprache)
    _speichern(sprache, daten)
    print("geschrieben: locales/%s.json (%d neue leere Eintraege)" % (sprache, len(fehlend)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
