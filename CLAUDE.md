# NIGHTCRAWLER v37 — Arbeitsgrundlage

> 🌐 **Deutsch** (maßgeblich) · [English](CLAUDE.en.md)

TikTok-Live-Überwachung, Aufnahme, Multi-Ziel-Restream und KI-Moderation
(AZRAEL). Ein Python-Monolith plus zwei bot-freie Bibliotheken, betrieben als
systemd-Dienst auf einer 8-Kern-Ubuntu-Box.

**Es gibt ZWEI Wege, wie Code auf den Server kommt** — dieser Absatz nannte bis
v4.2-W104 nur einen und hat damit eine ganze Welle lang falsch beraten:

1. **Die Update-Funktion** (`nc/updater.py`), bedient aus dem Deck oder per
   Telegram. Sie holt den Stand aus dem GitHub-Repo, startet ihn zur Probe
   (`nc/probestart.py`, seit v5.33) und spielt ihn Datei für Datei ein. **Das ist
   der Weg, den der Betreiber benutzt.** Zurück: Deck, `/update zurueck` oder ohne
   Bot `tools/zurueck.py`. Sie schreibt die
   Dateien und **startet nichts neu** — ein laufender Python-Prozess behält
   seinen Bytecode, also wirkt ein Update erst nach `systemctl restart`. Seit
   W104 meldet `nc/laufstand.py` das (in `/healthz` als `laufstand` und
   gedrosselt auf `error`), statt es dem Zufall zu überlassen.
2. **ZIP über den Bestand** (`tools/deploy.sh`, `tools/build_release.py`),
   siehe `.claude/skills/nc-betrieb`. Nicht per `git pull`.

Hier stand „Das GitHub-Repo trägt Historie, CI und Issues — es ist nicht der
Deploy-Weg." Für Weg 2 stimmt das; die Update-Funktion macht das Repo aber
genau dazu. **Wer eine ZIP anbietet, wo der Betreiber die Update-Funktion
benutzt, berät an der Lage vorbei.**

## Die eine Regel

`bot.py` hat **30.765 Zeilen / 1,4 MB ≈ 290.000 Token**. Diese Datei wird
**nie** ganz gelesen und **nie** blind durchsucht. Erst fragen wo etwas steht,
dann den Ausschnitt holen:

    python tools/ncpatch.py find "donations"               # wo ist X? (~100 Token)
    python tools/ncpatch.py sym  bot.py api_brain      # Zeilenbereich eines Symbols
    python tools/ncpatch.py show bot.py 24750 24810    # nur diesen Ausschnitt
    python tools/ncpatch.py grep "tree.command" bot.py -C 3
    python tools/ncpatch.py map                            # Karte neu bauen
    python tools/ncpatch.py map --check                    # ist die Karte aktuell?
    python tools/ncpatch.py verify patches/x.json          # Trockenlauf
    python tools/ncpatch.py apply  patches/x.json          # alles-oder-nichts, legt .bak an
    python tools/ncpatch.py check                          # Templates: doppelte IDs, CSS-Bilanz
    python tools/ncpatch.py docs                           # Doku-Zahlen gegen den Quelltext

`find` antwortet aus `.claude/INDEX.md` — 411 Routen (34 in `bot.py`, 377 in
`nc/routes/`), 68 Slash-Commands, 819 Funktionen mit Zeilennummern. Nach Änderungen an Routen, Commands oder
Top-Level-Funktionen `map` neu laufen lassen. Details: Skill `nc-navigation`.

Für „wer ruft das auf?" und „was ist der Typ?" ist der Sprachserver billiger als
jede Suche: `findReferences`, `incomingCalls`, `goToDefinition`, `hover`.

Auf diesem Windows-Rechner heißt der Interpreter **`python`** (3.13.12);
`python3` existiert nicht. Auf dem Server ist es `python3`.

## Aufbau

    bot.py               Monolith: Telegram, Flask-Dashboard (34 eigene
                         Routen), Scraper, Recorder, Restream, Schema (init_db).
                         Hiess bis v4.0-W119 bot_v37.py — beim Suchen in
                         alten Notizen und Patch-Dateien daran denken.
    discordbot.py        Der Discord-Teil (68 Slash-Commands, davon 24 aus
                         dem Verzeichnis nc/befehle.py), seit v4.2-W15
                         heraus. Bot-seitig, weil er discord.py importiert und
                         ein Gateway aufmacht — nicht nach nc/, das bot-frei
                         bleibt. Bekommt alles per starte(ctx), importiert
                         NIE aus bot.py.
    nc/botctx.py         Der eine Kanal dorthin: BotKontext (eingefroren).
    telegramversand.py   Der Versandweg der Aufnahmen (split_and_send_video),
                         seit v4.2-W19 heraus. Ebenfalls bot-seitig: er braucht
                         telegram.error zur Laufzeit. Bekommt fuenf Helfer per
                         konfiguriere(), importiert NIE aus bot.py.
    brain_bridge.py      Adapter Bot ↔ brain/ (M2)
    brain/               KI-Kern: state, rules, router, agents, memory,
                         semantic, knowledge, scheduler, llm, report
    nc/                  275 Fachmodule: db, scraping, restream, oauth, ledger,
                         i18n, …
    nc/routes/           43 Flask-Blueprints mit 377 weiteren API-Routen
    locales/             de.json, en.json, es.json — der Übersetzungskatalog
    templates/           dashboard.html, brain.html, overlay.html, PWA
    website/             lafap_index.html (öffentliche Seite)
    tools/ncpatch.py     Patch- und Prüfwerkzeug
    docs/                Sämtliche Anleitungen und Historie — DEPLOY,
                         START_HIER, CONTRIBUTING, SECURITY, CHANGELOG,
                         README_V37, die SETUP_*-Anleitungen. In der Wurzel
                         liegt an Text nur noch README.md (Einstieg),
                         CLAUDE.md (diese Datei, muss dort liegen, sonst
                         findet Claude Code sie nicht) und LICENSE.
    .claude/skills/      Arbeitsanweisungen — hier und nur hier findet Claude
                         Code sie. Gehören mit ins Auslieferungs-Archiv
                         (früher lagen sie unter skills/, dort wurden sie nie
                         geladen).

**Architektur-Grenze, die gilt:** `nc/*`, `brain/*` und `discordbot.py`
importieren **nie** aus `bot.py`. Konfiguration kommt per `configure(...)`-Injection. Das hält beides
isoliert testbar und verhindert Zirkularimporte. `brain/` ist thread-basiert und
stdlib-only (`urllib`, kein `aiohttp`).

## Pflicht-Prüfkette — vor JEDER Auslieferung

    python -m py_compile <geänderte .py>
    python -m pyflakes   <geänderte .py>        # 0 Befunde
    python -m ruff check --select F,E9,B --ignore B905 <geänderte .py>
    python tools/ncpatch.py check
    python tools/ncpatch.py docs
    python tools/ncpatch.py map --check
    python tools/stillecheck.py --sperre
    python tools/vertragscheck.py --sperre
    python tools/importzeit.py    --sperre   # braucht requirements-smoke.txt
    python tools/abhaengigkeiten.py --sperre
    python tools/monolith.py      --sperre
    python tools/blindstellen.py  --sperre
    python tools/loopblocker.py   --sperre   # kein neuer Sync-Aufruf in async def
    python tools/testmuell.py     --sperre   # die Suiten lassen nichts liegen
    python tools/ueberdeckung.py  --sperre   # braucht coverage + die Suiten
    python tools/i18n_extract.py --check en
    python tools/i18n_extract.py --check es
    python test_smoke.py ; python test_nc_modules.py ; python test_restream.py
    NC_TEST_MARIADB=host:port:nutzer:passwort python test_mariadb.py   # nach jeder SQL-Aenderung

**Auf diesem Windows-Rechner gilt vorher `$env:PYTHONUTF8="1"`.** Die Tests
öffnen `bot.py` ohne `encoding=`; ohne UTF-8-Modus greift cp1252 und sie
sterben mit `UnicodeDecodeError` statt zu prüfen. Auf dem Server ist UTF-8
Default, dort ist nichts zu setzen.

**`test_smoke.py` läuft seit v4.1-W31 in der CI** — Job `Rauchtest (bot.py
laeuft wirklich)`. Die alte Begründung („braucht den vollen Serverbestand")
war falsch: TikTokLive und python-telegram-bot stubbt der Test selbst, alles
andere wird erst in Funktionen importiert. Übrig bleiben fünf Pakete in
`requirements-smoke.txt`, Installation rund 20 Sekunden. Lokal:

    python -m pip install -r requirements-smoke.txt
    python test_smoke.py

`requirements-smoke.txt` ist die **einzige** Stelle, an der ein neues
Fremdpaket für den Rauchtest einzutragen ist. Der Vertrag
`_test_w31_rauchtest_laeuft_in_der_ci` vergleicht die Modul-Ebene von
`bot.py`, `nc/` und `brain/` gegen diese Liste und meldet jedes fehlende
Paket mit Datei und Namen — statt den CI-Job an einem nackten `ImportError`
sterben zu lassen. Er meldet auch tote Einträge: eine Liste, die still
wächst, macht den Job wieder teuer.

**Die Suiten sind seit v4.2-W86 auch einzeln fahrbar.** Bis dahin gab es genau
einen Weg hinein — `python test_nc_modules.py`, alles oder nichts, rund eine
Minute je Lauf. Der Grund war kein Vorsatz: der Aufbau der Testdatenbank stand
mitten in `main()`, also bekam ein einzeln aufgerufener Vertrag keine
konfigurierte Datenbank, `db_conn()` fiel auf den Vorgabepfad zurück und legte
ein `tiktok_bot.db` **im Arbeitsverzeichnis** an. Beim zweiten Lauf starb
`_test_dbexport` an „table dbx_t already exists".

    python -m pytest                                    alle 344 einzeln (~47 s)
    python -m pytest -k w83                             nur eine Welle
    python -m pytest "test_nc_modules.py::_test_dbexport"   genau einer (0,06 s)

`conftest.py` ruft denselben `richte_testdatenbank_ein()` auf wie `main()`.
**Beide Wege bleiben** — `python test_nc_modules.py` ist und bleibt das, was
die Prüfkette fährt und was die Sperre ist; pytest kommt daneben, für die
Arbeit am einzelnen Befund.

**Die Überdeckung ist seit v4.2-W86 gemessen: 52,5 %** von `nc/` und `brain/`
(20.287 Anweisungen, 9.633 davon ungeprüft). Das ist die Zahl, die den 558
Verträgen erst ihren Maßstab gibt — „alles grün" sagt sonst nichts darüber,
wie viel Bestand dabei angefasst wurde. Gesperrt wird wie bei W65/W66 nur der
Zuwachs, und zwar die **Anzahl** ungeprüfter Anweisungen, nicht der
Prozentsatz: ein Prozentsatz springt auch dann, wenn nichts schlechter wurde.

**Sieben Module standen auf null bis 16 %** und sind seit v4.2-W87 bei 92 bis
100 %: `director`, `scraper`, `scoring`, `preflight`, `tiktokcheck`,
`archiverules`, `storage`. In `director.py` lag dabei eine Geldregel aus
diesem Dokument ungesichert — TikTok-Gifts gehen an den **getrackten
Streamer**, nicht an eigene Kanäle; AZRAEL hat sich dafür einmal bedankt
(V37-P4a, „peinlich und irreführend"), der Vorgabewert wurde umgedreht, und
seither hielt ihn nichts. In `scraper.py` waren es die beiden
`resp.release()`, ohne die jeder Wiederholungsversuch eine Verbindung leckt.

**Die 14 Verdachtsstellen aus W87 sind seit v4.2-W89 behoben.** Acht
Korrekturen, jede mit Vertrag und Mutationsprobe. Drei davon sind die Klasse
Fehler, die dieses Dokument meint:

`nc/preflight.py` hatte `except Exception: return u` **in** der
Kandidatenschleife. Ein Timeout auf der zweiten URL-Variante beendete die
Suche und gab das Original zurück, das zwei Zeilen vorher schon 404 war.
Schlimmer war die Gegenrichtung: `None` heißt „tot", „tot" füttert
`_PREFLIGHT_DEAD_STREAK`, und daran hängt die Brain-Regel
`source_chronically_dead` mit „Untracken erwägen". Ein Netzhänger auf dem
eigenen Server durfte damit einen **lebenden Account zum Entfernen
vorschlagen**. Der Störfall zählt jetzt auf `_PREFLIGHT_STATS["gestoert"]` und
lässt die Tot-Strähne unberührt.

`nc/storage.py` teilte die Bytes der letzten sieben Tage durch die Zahl der
Tage **mit** Aufnahmen — `GROUP BY` liefert nur solche. Im Vertrag gemessen:
aus „Platte voll in 10 Tagen" wird 35. Stumpf durch sieben zu teilen wäre die
gefährlichere Hälfte desselben Fehlers (ein junger Bestand hat strukturell
leere Tage, und dann ist die Prognose zu optimistisch). Entschieden wird an
einer Ja/Nein-Frage: gibt es Aufnahmen vor dem Fenster?

`nc/archiverules.py` ließ eine Kopie ohne Datenbankzeile liegen, wenn der
INSERT fiel — und `os.path.exists` sperrte die Aufnahme danach **für immer**
vom Archiv aus. Es fiel nichts, es wurde nur nichts mehr.

**Jede gesicherte Aussage ist per Mutationsprobe gegengeprüft** — die Stelle
im Produktionscode gezielt brechen und nachsehen, ob der Vertrag fällt. Ein
Vertrag, der auf gesundem Code grün ist, aber die Regression nicht fängt, ist
wertlos. In W89 entwischten beim ersten Durchgang zwei von 17: der
Erfolgspfad, der die Meldedrossel zurücksetzt, war von keinem Vertrag gedeckt,
und eine Pfad-Riegel-Probe lief ins Leere, weil die Attrappen-Quelldatei unter
dem bösen Namen gar nicht existierte und `copy2` schon vorher scheiterte.
**Eine Probe, die entwischt, ist ein Befund am Vertrag, nicht am Code.**

Dasselbe gilt für die Überdeckungssperre. W89 hat 49 Anweisungen hinzugefügt
und fünf davon zunächst ungeprüft gelassen — alle fünf waren die neuen
Fehlerpfade. Die Sperre lässt sich mit `--neu-grundlinie` heben; richtig war,
nachzusehen, welche fünf es sind, und sie zu decken. Die Grundlinie steht
deshalb unverändert bei **9695**, obwohl der Bestand gewachsen ist. Eine
Grundlinie, die bei jeder Welle mitwächst, ist keine.

**Dabei die Falle, die diese Proben selbst wertlos macht:** Python prüft den
Bytecode-Cache über **(mtime, Größe)**. Eine Mutation wie `404` → `410` ist
größengleich; wird sie innerhalb derselben mtime-Sekunde zurückgeschrieben,
hält Python die `.pyc` für gültig und führt **weiter den mutierten Code aus**.
Genau so ist hier ein grüner Vertrag nachträglich „gefallen", obwohl `git
status` sauber war. Vor jeder Mutationsreihe deshalb
`find . -name __pycache__ -exec rm -rf {} +` und mit
`PYTHONDONTWRITEBYTECODE=1` fahren.

Die statischen Verträge in `test_restream.py` verankern sich an **wörtlichem
Quelltext** von `bot.py`. Ändert sich eine Signatur, kippt der Vertrag,
obwohl der Code stimmt — dreimal passiert (`stop(self, rid)` wurde
`stop(self, rid, _keep_desired=False)`). Ebenso die Fenster der Form
`src[i:i + 3000]`: wächst die Funktion darüber hinaus, meldet der Test etwas
als fehlend, das zwei Zeilen weiter unten steht.

Seit v4.2-W66 ist auch das gemessen: **34 solche Fenster** im Code der beiden
Suiten (`tools/vertragscheck.py`). Die elf, die randvoll waren, laufen jetzt
über `rumpf_ab(quelle, ab)` — von der Fundstelle bis zur nächsten
Top-Level-Definition, also mitwachsend. Die übrigen haben gemessen Luft
(`--spielraum` verkleinert jedes Fenster einzeln und fährt die Suite); sie
anzufassen wäre Risiko ohne Nutzen gewesen. `--sperre` verhindert neue. **Vor jedem Fix am Code erst
prüfen, ob der Vertrag oder nur sein Anker gebrochen ist.**

Bei JS in `templates/*.html` zusätzlich Script-Blöcke extrahieren und
`node --check` fahren (JSON-LD als JSON prüfen, nicht als JS).

Zusätzlich immer: keine doppelten Top-Level-Defs (`ast.parse` → `module.body`),
keine doppelten Flask-Routen **inklusive `methods=`** (gleicher Pfad mit
GET und POST ist kein Duplikat — ein naiver Regex meldet Fehlalarm).

## Fallstricke, die schon zugeschlagen haben

**Stille `except`-Blöcke sind der Hauptfeind.** Seit v4.2-W65 ist das keine
Behauptung mehr, sondern gemessen: **1746 `except`-Blöcke, davon 1085 ohne
jede Meldung** (`python tools/stillecheck.py`). Jede Welle der Reihe W51–W64
kam aus dieser Klasse. Der Bestand darf bleiben, er darf nur nicht *wachsen* —
`stillecheck.py --sperre` fällt in der CI, sobald irgendwo ein stiller Block
dazukommt. Legitim still sind Aufräumpfade, der Fehlerkanal und
Abbruch-Signale (`CancelledError`); die erkennt der Klassierer selbst.

Der Bot fängt großflächig ab und
loggt auf `warning`/`debug`. Ein `log.warning` erscheint in einem ERROR-Log
**nie** — so blieb der Discord-Gateway-Tod monatelang unsichtbar. Wenn etwas
„nicht mehr geht", suche zuerst das `except`, das den Grund frisst.

Für periodische Schleifen gibt es dafür **`_loop_fehler(name, exc)`**: erste
Meldung sofort auf `error` mit Traceback, danach höchstens alle 15 Minuten eine
— mit der Zahl der unterdrückten Fälle. Jeder Dauerläufer-Wächter gehört
dorthin, nie auf `log.debug` und nie auf `pass`. Legitim still bleiben nur
Aufräumpfade, deren Fehlschlag bedeutungslos ist (`proc.terminate()` auf einen
toten Prozess, `os.remove()` auf eine bereits gelöschte Datei) und der
Fehlerkanal selbst — dort erzeugt Loggen eine Rekursion.

**Stille `except`-Blöcke sind nur die halbe Blindheit.** Die andere Hälfte
hat der Betreiber am 13.09. gemeldet: „whisper/transkript funktioniert immer
noch nicht" und „Chats können von online tiktok Usern geladen werden aber
keine gültigen streams". Beide Wege scheitern **ohne Absturz** — sie kehren
ordentlich zurück, nur mit leerem Ergebnis. `stillecheck` fällt dort nicht:
es gibt keinen stillen `except`, sondern ein **stilles `return`**.

`_resolve_via_webcast_api_v2` hatte elf solche Ausgänge, acht auf `log.debug`
und drei ganz ohne Zeile; `_whisper_transcribe` verschluckte jeden Fehler auf
`debug`. Ein `log.debug` erscheint in einem INFO- oder ERROR-Log **nie** —
für den Betreiber ist ein Fehlerpfad auf `debug` dasselbe wie `pass`.
`tools/blindstellen.py` misst diese Klasse, Bestand **566** (v5.6-W197: drei
verschwanden mit totem Code; v5.8-W200: sechs begründet dazu; v5.9-W202: vier;
v5.11-W209: eine, s. u.; v5.11.4: eine weniger — die Upload-Schlange liest
streng statt still `[]` zu liefern; v5.12.1: zwei, s. u.; v5.14: zwölf, s. u.;
v5.17: zehn, s. u.; v5.20: vier, s. u.; v5.23: zwei, s. u.; v5.24: eine
weniger — der orjson-Provider mit seinem `return False` ist weg; v5.27:
eine, s. u.; v5.28: sechs weniger, s. u.; v5.33: sieben, s. u.; v5.35: zwei, s. u.; v5.36: drei, s. u.; v5.39: vier, s. u.; v5.40: zwei, s. u.; v5.41: acht, s. u.; v5.42: vier, s. u.; v5.43: fünf, s. u.; v5.44: eine, s. u.; v5.45: fünf, s. u.), und wie bei
W65/W66 wird nur das Wachstum gesperrt. Die zehn aus v4.2-W130 sind keine
Fehlerpfade, sondern der TS-Paketleser der Sendebrücke: `None` heißt dort
„dieses Paket trägt keinen Zeitstempel", rund 4000-mal je Sekunde. Eine
Meldung je Paket wäre die Log-Flut aus W97; die Grundlinie ist deshalb
begründet gehoben, nicht mitgewachsen. Dasselbe gilt für die fünf aus
v4.2-W138 in `nc/profildetail.py`: `None` heißt dort „TikTok hat dieses Feld
nicht geliefert", und die Oberfläche lässt die Zeile weg — eine Meldung je
fehlendem Feld je Popup-Klick wäre Rauschen, kein Befund. Ebenso die eine
aus v4.2-W148: `nc.durchreicher.werkzeug()` → `None` heißt „weder yt-dlp noch
streamlink installiert", und **beide** Aufrufer sagen das laut — der Bot
gedrosselt mit Abhilfe, das Programm auf stderr mit Exitcode 3.
Ebenso die vier aus v5.2-W191 in `nc/dbwrap.py`: `_vorrat_nehmen()` → `None`
heißt „Vorrat leer, neu öffnen", `_kennung()` → `None` „Datei gibt es (noch)
nicht" — der Normalweg je `db_conn()`, kein Fehlerpfad.
Und die drei aus v5.2-W193: `return 0` am Ende von `nc/ytdlparbeiter.py` und
`nc/piperarbeiter.py` ist das saubere Programmende bei EOF auf stdin, und
`piperdienst.sprechen()` → `None` bei `PIPER_ARBEITER=0` heisst „vom Betreiber
abgeschaltet, Einzelaufruf" — jeder andere Grund geht durch `_grund_melden`.
Und die eine aus v5.3.1 in `nc/overlaybrowser.py`: `_gruppe_lebend()` → `[]`
ohne `/proc` heisst „kein Linux, nichts zu warten", und der stille
`continue` daneben (der einzige neue stille `except`) ist ein Prozess, der
zwischen `listdir` und `open` endet — genau der Zustand, auf den gewartet wird.
Und die elf aus v5.4-W195: `nc/cookies._header_paare()` → `[]` heisst „kein
Header-String", und der Parser probiert das naechste Format (dreimal);
`nc/raumsperre.text()` → `""` heisst „kein Befund" (zweimal); in
`nc/werkzeugpfad.py` heissen `voranstellen()` → `""` „nichts voranzustellen",
`alter_tage()` → `None` „keine Datumsfassung", `nachahmen_aus()` → `None` „keine
Tabelle in der Ausgabe" und `befund()` → `""` „alles in Ordnung" (sechsmal).
Jeder echte Fehler dort geht durch: ein haengendes yt-dlp an die Schleife
(`_loop_fehler`), ein fehlender Login als Grund mit Namen an Deck und Telegram.
Und die sechs aus v5.8-W200 in `nc/tgantwort.py`: `echte_antwort()` → `None`
heisst „keine Antwort" (auch der Themen-Kopf), `entscheiden()` → `None`
„AZRAEL antwortet hier nicht" — Befehl, Live-Meldung ohne Ansprache,
fremde Gruppenzeile. Eine Meldung je ignorierter Gruppennachricht waere die
Log-Flut aus W97; der Fehler, den die Welle behoben hat, war das Gegenteil
(legitime Antworten still verworfen).
Und die vier aus v5.9-W201/W202: `bot._ki_nach_deckwahl()` → `None` heisst
„die KI-Wahl im Deck entscheidet nicht, die bisherige Kette gilt",
`LLMRuntime._deckel_grund()` → `None` „lokal darf gefragt werden" (ohne
Stundendeckel immer), `_plaetze_messen()` → `None` „der Server nennt keine
Zahl, es gilt 1" (jede gescheiterte Abfrage steht schon als INFO im Log) und
`nc.freeai.abhilfe()` → `""` „kein Handgriff zu diesem Fehler".
Und die eine aus v5.11-W209: `nc.discordziele.einsortieren()` → `(None, None)`
heisst „diese Nachricht in #clips traegt keinen @Namen" — sie bleibt, wo sie
ist, und `/setup_targets` zaehlt sie als „ohne Nutzer" im Bericht.
Und die zwei aus v5.12.1: `nc.videoteil._ton_kaputt()` → `False` heisst „keine
Tonspur, also nichts zu ersetzen", und `nc.aufnahmechat.kopf_masse()` →
`(0, 0, 0.0, None)` heisst „ffmpeg nennt keinen Stream" — der Aufrufer sagt
das laut (`_aufnahme_chat_einarbeiten`: „ist nicht lesbar", warning).
Und die zwölf aus v5.14: sieben `return []` in den drei neuen Wächtern
(`LastAgent`, `AntwortAgent`, `PlattformAgent`) heissen „kein Befund" — wie
bei den neunzehn davor; `nc.lastzuordnung` → `None`/`""` heisst „ohne /proc
unbekannt", „keine frische Messung" und „nichts anzufügen"; `_zuschauer_holen()`
→ `(None, "")` heisst „dort nicht eingerichtet" — wäre das ein Befund, stünde
er auf jeder Installation ohne Twitch dauerrot (W85); `nc.youtube_api._text_von()`
→ `""` heisst „Systemzeile, kein Zuschauertext". Jeder echte Ausfall geht durch
`nc/plattformlage.py` (ab drei in Folge, mit Abhilfe). Dazu zwei stille
`except` in `nc/lastzuordnung.py`, beide der Zustand, der gemessen wird: ein
Prozess endet zwischen `listdir` und `open`, und ein Load, den das System
nicht nennt, heisst „unbekannt".
Und die zwei stillen `except` aus v5.16 in `nc/ytchatstrom.py` (Grundlinie
`stillecheck` 1023 → 1025, `blindstellen` unverändert): ein
`JSONDecodeError` im Zerleger heisst „das nächste Objekt ist erst halb da" —
der Normalfall eines Stroms; Müll, der nie fertig wird, fängt die
Puffergrenze laut. Und ein `StromFehler` wird zum Ergebnis „kaputt", das
`bot._yt_chat_lesen` mitsamt Folge laut nennt — eine zweite Zeile im Modul
sagte dasselbe ohne Folge.
Und die zehn aus v5.17 in `nc/mundpegel.py` und `nc/avatarloop.py` — alles
reine Rechnung je Sendebild, zehnmal je Sekunde: `huellkurve()` → `()` heisst
„leeres Stueck", `stufe()` → `0` „Stille", `Pegel.lage()` → `None` „kein
frischer Pegel, also keine Stimme im Mix" und `(False, 0)` „spricht gerade
nicht", `_takt()` → `None` „Zeichen ohne Laut", `text_lage()` → `(False, 0)`
„Text ist zu Ende", `juengste()` → `("", None)` „keine Aeusserung" und
`mund_pruefen()` → `""` „das Blatt passt". Eine Meldung je stummem Bild waere
die Log-Flut aus W97. Was wirklich schiefgeht — Blatt fehlt, passt nicht oder
laesst sich nicht dekodieren — meldet `_avatar_mund_laden` beim Start mit dem
Befehl zum Neuerzeugen, und welche Quelle den Mund gerade fuehrt, steht bei
jedem Wechsel als INFO im Log.
Und die vier aus v5.20 in `nc/koerper.py` und `nc/archive.py` — reine
Prüfprädikate des Eingangsriegels: `_endlich()` → `False` heisst „NaN oder
Infinity gefunden", `_ziffern()` → `False` „kein Ganzzahltext",
`textliste()` → `[]` „Feld fehlt" und `_ganze_zahl()` → `0` „kein Alter
gesetzt". Jeder Aufrufer sagt laut, was folgt — 400 mit Grund und Feldname,
und eine Regel, die mit `0` ganz ohne Filter dastünde, lehnt
`retention_regel()` ab. Dieselbe Welle senkte `stillecheck` 1025 → 1023: es
entfielen genau die zwei stillen Fänge in `nc/archive.py`, die „abc" zu
0 Tagen machten (s. „Kein Wert ist kein 0" unten).
Und die zwei aus v5.23 in `nc/discordeingabe.py`: `farbe("")` → `None` heißt
„keine Farbe angegeben, Discord-Vorgabe“ — eine *falsche* Farbe wirft
`Ungueltig`, und `/create_role` sagt das, statt die Rolle anzulegen; und
`clip_gehoert()` → `False` bei leerem Namen heißt „kein Name, kein Clip“ (der
einzige Aufrufer, `/clips`, prüft den Namen vorher laut). Dieselbe Welle
senkte `stillecheck` 1020 → 1017: das stille `pass` in `/create_role` (falsche
Farbe), das in `/warn` (Timeout ohne Recht) und eine Formatschleife, die je
Fehlversuch still fing — jetzt ein strenges Muster.
Und die eine aus v5.27 in `nc/tghtml.py`: `pruefen()` → `""` heißt
„Telegram nimmt den Text an" — der Normalfall je Nachricht, kein Fehlerpfad.
Daneben ihr einziger stiller `except` (`stillecheck` 1016 → 1015, weil das
Einfrieren die zwei Senkungen aus v5.26 mitnahm): er macht aus `Abgelehnt` den
Rückgabewert, und `bot._safe_send` meldet ihn laut, gedrosselt und mit
Textanfang — dort zu loggen hieße jede Ablehnung zweimal. Den zweiten Fang,
`int()` auf die Emoji-Kennung, ersetzt ein strenges Muster nach tdlibs
`to_integer_safe`: `int()` nahm „007“ und „+5“, Telegram nicht.
v5.28 senkte beide: `blindstellen` 531 → 525 und `stillecheck` 1015 → 999,
weil Kick, Twitch und News den Grund jetzt weitergeben. Dazugekommen ist genau
ein stiller Fang, `nc/fremdantwort._koerper()`: „kein JSON“ ist dort das
Ergebnis, und beide Aufrufer machen einen Grund daraus.
v5.29 senkte `stillecheck` 999 → 996: der Datenbank-Export fing ein Zählen, das
nicht ging, als leere Tabelle, und schrieb ein DELETE dazu.
v5.32 senkte es auf 995: der Ausschnitt nennt seinen Grund als Ausnahme
(`nc.ausschnitt.GehtNicht`) statt als leeren Rückgabewert.
Und die sieben aus v5.33: `nc.updater._sperre()` → `None` heißt „nichts spricht
gegen das Einspielen", `rueckweg()` → `""` „kein Weg zurück" (alle vier Aufrufer
sagen das), `aenderungen()` → `None` zweimal „lässt sich nicht sagen" (die Liste
fehlt dann, die Abfrage steht als INFO im Log), und in `nc/updatetext.py` heißen
`_ci()`, `_probe()` und `_pakete()` leer „dazu gibt es nichts zu melden".
`stillecheck` fiel auf 993: drei stille Fänge im Updater sind weg, einer kam dazu,
`nc/probearbeiter.laden()` — dort ist die Ausnahme das Ergebnis, das der
Elternprozess als Befund liest.
v5.34 ließ die Summe bei 993 stehen: das `kill()` je Aufnahme und das stille `pass`
am Ende einer Deck-Aufnahme sind weg, dazu kam `nc.neustart._befehl()` — kein
Prozess unter dieser Kennung heißt „nichts zu beenden".
Und die zwei aus v5.35: `nc.tcpmessung.zerlegen()` → `None` heißt „ein Socket ohne
TCP-Angaben", im Schnappschuss der Alltag, und `nc.zielleitung.Zeilenfilter` →
`None` „Plauderei des fifo-Muxers, nichts fürs Log". Was wirklich fehlt (kein
sock_diag, ein Kernel ohne bestätigte Bytes), wirft und wird gedrosselt gemeldet.
`stillecheck` fiel auf 989.
Und die drei mehr aus v5.36 (elf neue in `nc/chatweg.py` und `nc/hausrecht.py`, acht
alte weg): `hausrecht.pruefen()` und `ki_verstoss()` → `None` heißt „nichts zu
beanstanden", also der Normalfall je Chatzeile, `Chatweg.frisch()` → `""` „diese
Zeile zählt", `_loeschen()` → `False` „nichts zu löschen", `epoche()` → `0.0`
„Zeitangabe unbekannt". Was eine Plattform ablehnt, geht durch `Haken.melden`.
`stillecheck` fiel auf 974, dazu kamen drei, die das Ergebnis selbst sind:
`epoche()`, `modspeicher.laden()` (der unbrauchbare Schalter steht in der Rückgabe,
der Bot nennt ihn) und `twitchereignisse.laufen()` (reicht den Fehler an `verloren`).
v5.38 senkte es auf 970; die drei in `nc/ortszeit.py` heißen „kein lesbarer Zeitpunkt",
und jede Anzeige macht daraus Text.
Und die vier aus v5.39: `nc.staffel.plan()` → Grund `""` heißt „diese Datei reicht bis
zum Schluss", `nc.naht.stelle()` und `ende()` → `None` „keine eindeutige gemeinsame Stelle, die
Datei bleibt ganz", und `versuch()` in `bot._manuell_uebergeben` → `False` „gesperrt" — das sagt
`_start_gesperrt` selbst, und bleibt die Nachfolgerin aus, steht es als Warnung im Log.
`stillecheck` fiel auf 967.
Und die zwei aus v5.40 in `nc/tgprofil.py`: `seite_lesen()` und `seite_laden()` → `None`
heißt „diesen Namen gibt es bei Telegram nicht", belegt durch Telegrams eigene Seite; alles
Unbekannte wirft. `stillecheck` stieg um den einen Fang in `_oder()` auf 968: Telegrams Nein
ist dort die Antwort.
Und die acht aus v5.41: `nc.liveabfrage.lesen()` → `None` heißt „kein JSON" (daraus macht `deuten()`
die Art der Antwort), in `nc/tgdetails.py` heißen `alter()` → `""` und `rechenzentrum()` → `None` je
zweimal „steht in dieser Kennung nicht", und in `bot.py` haben `_webcast_holen` und
`_live_status_aufloesen` den Grund schon durch `_resolver_stumm` gemeldet; `_ende_belegt()` → `None`
heißt „kein zweiter Beleg". `stillecheck` fiel auf 966.
Und die vier aus v5.42: `nc.raumsperre.nur_zugelassene()` → `None` heißt „wer zusehen darf, steht nicht
in der Antwort" und `False` „ein Abo-Live, das ist nicht privat"; `_resolve_via_html` → `unknown` heißt
„privates Konto, die Seite sagt nichts über jetzt", und in `_wirklich_offline` hat `_konto_fragen` den
Ausfall des Raum-Servers schon gemeldet, gedrosselt und mit Folge.
Und die fünf aus v5.43: `aufnahmesitzung.zeitbasis()` → `""` heißt „kein Bild", `discordaufnahme.vorab()`
→ `("", "")` und `telegramversand._Versand.erreichbar()` → `""` „nichts spricht gegen den Versand",
`uploadschlange._fehlt()` → `None` „noch kein Stand je Teil" und `telegramversand._wartezeit()` → `None`
„diese Ablehnung ist keine Drossel". `stillecheck` fiel auf 960.
Und die eine aus v5.44: `discordbot._ensure_error_channel()` → `None` heißt „vor weniger als 30 Minuten
gescheitert, noch nicht wieder dran". `stillecheck` stieg auf 961: fünf Fänge in Routen geben den Grund als
Antwort weiter statt ins Log, vier stille fielen weg.
Und die fünf aus v5.45 in `nc/tgmeldung.py`: `titel()`, `titelbild()`, `_live_seit()` und `_bisher()` → `""`
heißt „dazu sagt TikTok nichts", und `_bilanz()` → `[]` „nichts aufgenommen". Die Zeile fehlt dann in der Meldung.
`stillecheck` fiel auf 955.

**ffprobe öffnet jeden Decoder — und gibt auf, wenn einer nicht aufgeht.**
Am 26./27.11. scheiterten Discord- und Telegram-Uploads in Serie: „Alle Teile
vom Split waren ungueltig (ffprobe-failed)", danach „Error while opening
decoder: Invalid data found", nachdem das Neukodieren bis zu 40 min in der
Encode-Warteschlange gewartet hatte. Die Aufnahmen trugen eine Tonspur
(„aac (HE-AAC), 192000 Hz"), deren Decoder nicht aufgeht; ffprobe endet dann
mit rc=1 **ohne jede Ausgabe**, auch mit `-select_streams v:0`. Das Bild war
in Ordnung. `ffmpeg -i` öffnet keinen Decoder und nennt Laufzeit und Streams
trotzdem — seit v5.12.1 der Rückfall in `nc/videoteil.dauer()` und in
`_ffprobe_masse`, und die Upload-Teile bekommen Stille statt des Tons
(`messen()`), das Original bleibt unangetastet. **Wer „ffprobe sagt nichts"
als „Datei kaputt" liest, wirft gesunde Teile weg.**

Dieselbe Welle fand zwei Gründe für „Teil bleibt 10.9 MB > 9 MB": maxrate
1,2× mit 2 s Puffer (die Rechnung ging nur im Mittel auf), und ein
Segment-Muxer, der den ersten erzwungenen Keyframe durch Rundung verpasste —
erster Teil 23 s statt 15 s. Dafür nennt die ffmpeg-Doku `-segment_time_delta`.
Gemessen, nicht vermutet: alter Stand 9,91 MB bei 9 MB Ziel, neuer 7,5 MB.

**Was zwei Minuten hält, ist noch nicht dauerhaft.** Das Pausenbild der
Sendebrücke stand bis v5.12 höchstens `RESTREAM_BRUECKE_OFFLINE_S` (120 s), und
ein abgestürzter Füller wurde nie neu gestartet — aufgefallen ist das nie. Mit
der 24/7-Sendung (v5.13) steht es Stunden: ohne Füller verhungert der Sender,
und der Stillstands-Wächter beendet die Sendung. Seither eine eigene
Füller-Wache. Ein neuer Prozess beginnt seine Zeitstempel bei null; läuft das
Pausenbild gerade, muss deshalb ein **neuer Abschnitt** beginnen, sonst
verwirft `TsUmschreiber` jedes Paket als „rückwärts" — so lange, wie der alte
Prozess lief. Die Mutationsprobe hat genau das gezeigt. **Wer eine Haltezeit
auf unendlich setzt, prüft jeden Teil, der bis dahin nur kurz leben musste.**

Auf `warning` heben allein genügt aber nicht: der Resolver läuft pro Poll und
pro verfolgtem Nutzer, ungedrosselt wäre das Log nach einer Stunde unlesbar —
und eine unlesbare Warnung ist so gut wie keine. Deshalb geht jede dieser
Meldungen durch **`nc/meldetakt.py`**: erste Meldung sofort, ein *Wechsel des
Grundes* sofort (dass aus einem Timeout ein 403 geworden ist, ist die
eigentliche Nachricht), sonst höchstens alle 15 Minuten mit der Zahl der
unterdrückten Fälle. Der Schlüssel ist der **Kanal**, nicht der Nutzer — bei
200 Trackings drosselt ein Schlüssel je Nutzer gar nichts. Und der Erfolgspfad
setzt die Drossel zurück, sonst bleibt ein wiederkehrender Ausfall bis zu 15
Minuten unsichtbar. Die Klartexte stehen in `nc/resolvergrund.py`, jeder **mit
Abhilfe**: „HTTP 403" allein hat schon einmal wochenlang niemandem geholfen.

**Ein stiller `except` machte aus „räum die Reste weg" ein „lösche alle
Aufnahmen".** `_find_orphans()` in `nc/routes/recordings.py` liest die Liste
der bekannten Dateien aus der Datenbank und meldet jede Datei im
Aufnahmeverzeichnis, die nicht darin steht. Um die Abfrage stand bis v4.2-W91:

    except Exception:
        known = set()

Mit leerem `known` ist `full not in known` für **jede** Datei wahr — jede
`.mp4` bekommt den Grund „kein-db-eintrag", und `/api/rec/orphans/clean`
löscht alles, was die Funktion liefert. Ein gesperrtes SQLite genügte, und
das ist bei laufendem Recorder Alltag.

Der gefährliche Ablauf brauchte nicht einmal Pech: das Deck lädt erst
`/api/rec/orphans` (Datenbank in Ordnung, drei Reste) und schickt dann den
Knopf mit `confirm=true`. Fällt die Datenbank zwischen diesen beiden
Aufrufen, hat der Betreiber das Löschen von drei Dateien bestätigt und alle
verloren. **Es gibt hier keine sichere Annahme:** „ich weiß nicht, was in der
Datenbank steht" heißt „ich kann nicht entscheiden, was verwaist ist" — also
abbrechen (`BestandUnbekannt`, HTTP 503), nicht raten.

Dieselbe Welle: `/api/rec/retention/apply` löschte den Datenbank-Eintrag auch
dann, wenn `os.remove` scheiterte. Die Aufnahme belegte weiter Platz, tauchte
in keiner Liste mehr auf, und das Deck meldete den Platz als frei — die
Umkehrung des W89-Befunds in `archiverules.py`. **Wer die Datei nicht löschen
kann, darf auch ihre Spur nicht löschen.**

**Die Meldung selbst hielt den Event-Loop an.** Der Voll-Stack-Dump vom
18.09. 22:15 endet nicht in einer Netzoperation, sondern hier:

    File "httpx/_client.py", line 1740, in _send_single_request
        logger.info(
    File "logging/__init__.py", line 1026, in handle
        with self.lock:                     <<< hier stand der Event-Loop

Drei synchrone Handler am Wurzel-Logger — Konsole (unter systemd eine Pipe
nach journald) und zwei `RotatingFileHandler` — teilen ihre Sperren mit 21
Threads. Auf einer Platte unter Volllast dauert ein Schreibvorgang Sekunden,
und **jeder** `log.info` im Loop wartet mit. Gemessen: bis 176,5 s
eingefrorener Loop, Bridge-Tick 182 s tot, Restream 225 s ohne Bild,
`disk-guard` 444 s ohne Lebenszeichen, Discord-Heartbeat blockiert, am Ende
`database is locked`. Nichts stürzt ab, nichts meldet sich — dieselbe Klasse
wie die stillen `return`s aus W81, nur ist die Ursache diesmal das Logging.

Seit v4.2-W97 hängt am Wurzel-Logger nur noch ein `QueueHandler`
(`nc/logschleuse.py`), die echten Handler bedient ein Thread. Gemessen an
einem Handler mit 20 ms je Logzeile: 1,006 s → 0,001 s für zwanzig
Ausgaben. Die
Schlange ist **begrenzt** — eine unbegrenzte tauscht den eingefrorenen Loop
gegen einen OOM-Kill —, sie wartet nie, und jeder Verlust wird gemeldet.
`/healthz` trägt `log_wartend` und `log_verloren`; ohne Schleuse ist
`log_wartend` **−1**, nicht 0: eine 0 liest sich wie Normalbetrieb.
**Wer eine Logzeile schreibt, darf dafür nie auf die Platte warten.**

**Eine Drossel, die jeden Grundwechsel sofort durchlässt, drosselt nichts.**
`nc/meldetakt.py` meldete bis W97 jeden Grund sofort, der sich vom *vorigen*
unterschied. Das setzt voraus, dass ein Kanal zu einer Zeit EINEN
vorherrschenden Grund hat. Der Resolver-Kanal tut das nicht — er läuft pro
Poll über 40 verfolgte Nutzer, und jeder erzeugt der Reihe nach
`status_code`, dann `html_kein_tag`. Damit war jeder Aufruf ein Wechsel:
**13675 Warnungen in 22 Stunden**, 5315 davon mit Unterdrückt-Zähler.

Die Ruhezeit hängt seither am Paar (Kanal, Grund). Ein wirklich neuer Grund
meldet weiter sofort, ein zurückkehrender erst nach 15 Minuten; aus 200
abwechselnden Aufrufen werden zwei laute Zeilen. Es ist derselbe Fehler, vor
dem der Docstring des Moduls seit W81 warnt (Schlüssel = Kanal, nicht
Nutzer), nur eine Ebene tiefer.

**Ein Kommentar über die Eingabe ist kein Beweis über die Eingabe.**
`concat_cmd` begründet sein `-safe 0` seit W44 damit, dass „die Liste
absolute Pfade trägt". Die Liste trug relative — `RECORDINGS_DIR` ist ein
relativer Name, also steht `recordings/xyz.mp4` in der Datenbank. Der
concat-Demuxer löst einen relativen Eintrag gegen das Verzeichnis der
**Listendatei** auf, und die liegt in `recordings/`:

    Impossible to open 'recordings/recordings/tiktok_live_….mp4'

Damit scheiterte **jedes** Zusammenfügen einer Sitzung, dreimal am 19.09.
gemessen. Grün geblieben ist der W44-Vertrag, weil er ausschliesslich Pfade
ab `/rec/…` hereinreichte — die Eingabe der Produktion hat er nie gesehen.
Ein Vertrag, der nur die bequeme Eingabe prüft, prüft nichts.

**Ein Bestand hat zwei Richtungen, und das Archiv kannte nur eine.**
`/api/archive/check` prüft die Datenbank gegen die Platte (Einträge ohne
Datei). Die Gegenrichtung — Dateien ohne Eintrag — gab es bis v4.2-W98
nicht, und damit war eine von Hand hineinkopierte Aufnahme im Deck schlicht
nicht vorhanden. Nach einem Neuaufbau der Datenbank betrifft das den
kompletten Bestand. Seither: `/api/archive/scan` (lesend) und
`/api/archive/scan/adopt` (trägt ein, verschiebt und löscht nichts), im Deck
der Knopf „Ordner prüfen". **Bei jedem Abgleich zwischen Datenbank und
Dateisystem beide Richtungen prüfen — eine davon fehlt sonst jahrelang
unbemerkt.**

Dabei zweimal dieselben Lehren wie eine Welle vorher. Die Pfade werden auf
**beiden** Seiten mit `abspath` verglichen: in der Datenbank kann ein
relativer stehen (`ARCHIVE_DIR` darf relativ sein, die Vorgabe ist
`"archive"`), im Scan entsteht ein absoluter — ohne Normalisierung sieht
jeder bestehende Eintrag wie ein neuer aus und der Knopf bietet an, das
Archiv doppelt aufzunehmen. Und fällt die Datenbankabfrage aus, bricht der
Scan ab (`BestandUnbekannt`, HTTP 503) statt zu raten, genau wie
`_find_orphans` seit W91 — hier mit umgekehrtem Vorzeichen: dort hätte
Raten alles gelöscht, hier würde es alles doppelt eintragen.

**Ein nachweislich dichter Riegel ist für CodeQL kein Riegel.** Der
Ordner-Scan aus W98 nahm zuerst die Pfade aus der Anfrage und prüfte sie mit
`nc.sicherpfad.unter()`. Dicht — der Vertrag fing den `../`-Ausbruch — und
trotzdem zwei High-Severity-Befunde „Uncontrolled data used in path
expression" auf `os.path.isfile` und `os.path.getsize`: die
Datenflussanalyse sieht die Barriere nicht. Dasselbe war bei
`api_recording_session_join` schon einmal der Fall.

Die Antwort ist beide Male dieselbe und steht schon dort: die Abfrage blind
zu entschärfen hieße, eine Prüfung abzuschalten, die sich nicht nachprüfen
lässt — **den Pfad gar nicht erst aus Fremdeingabe bauen.** `uebernehmen`
scannt deshalb selbst und nimmt nur Pfade aus `os.walk` über den
serverseitigen Ordner; aus der Anfrage kommt eine Liste relativer Namen, die
als Filter per Zeichenketten-Vergleich wirkt. Der `sicherpfad`-Import ist
dabei entfallen: ein Riegel gegen Fremdeingabe, wo keine mehr ankommt, ist
toter Code, der Sicherheit suggeriert. Der Vertrag prüft seither die
stärkere Aussage — kein Name bringt eine Datei von außerhalb ins Archiv.

**Eine Sperre, die fällt, will nicht immer eine neue Grundlinie.** In W98
fiel der Vertrag, der die rohen Env-Lesepfade in `nc/routes/archive.py`
zählt, weil die neue Scan-Route die Ordner-Auflösung aus
`api_archive_duplicates` kopiert hatte. Richtig war nicht, von eins auf zwei
zu gehen, sondern die Dublette aufzulösen: beide Ordner-Knöpfe rufen jetzt
dieselbe Funktion und sehen damit nachweislich denselben Ordner — was der
Kommentar ohnehin behauptete.

**Ein Datenbank-Tausch ohne das WAL ist lautlos wertlos.** SQLite laeuft hier
im WAL-Modus. Wer nur `tiktok_bot.db` ersetzt und `-wal` liegen laesst,
bekommt nach dem Neustart den **alten** Stand zurueck — mit sauberem
`integrity_check`, also ohne einen einzigen Hinweis. Gemessen in v4.2-W96,
bevor `nc/dbrestore.einsetzen()` existierte. Hauptdatei **und** `-wal`/`-shm`
gehoeren zur Seite, sonst spielt SQLite das alte Journal auf die neue Datei.
Und der laufende Prozess haelt die alte Datei am **inode** fest: was er bis
zum Neustart schreibt, ist danach weg. Das laesst sich nicht wegprogrammieren,
nur sagen.

**Backup und Import passten nicht zueinander.** Der Betreiber am 18.09.:
„Über die Backup Funktion im dashboard lassen sich keine SQL Dateien
importieren da sämtliche Tabellen schon existieren." Zwei Formate:
`nc/dbexport.py` schreibt **nur Daten** (Kopf `-- NIGHTCRAWLER-DB-EXPORT`,
gebaut für den Umzug SQLite ↔ MariaDB), `_system_backup()` schreibt
`sqlite3 .iterdump()` — **Schema und Daten**. Die Sicherung erzeugt also
genau das, was der Importer nicht lesen kann.

Schlimmer: er lehnte nicht ab, sondern lief **halb** durch. Die `CREATE TABLE`
fielen, die `INSERT` liefen, und `db_conn` committet beim *sauberen*
Verlassen — ein abgefangener Fehler ist für den Kontextmanager sauber.
Gemessen: `angewandt: 7` von 9. Seit v4.2-W95 greift der Riegel **vor** dem
ersten Schreibzugriff, und ein Teilfehler rollt zurück. Wiederhergestellt wird
mit `tools/dbwiederher.py`, und zwar **ohne Bot**: ist die Datenbank unlesbar,
gibt es kein Dashboard (W92, Exitcode 3) — ein Rettungsweg, der den laufenden
Bot voraussetzt, fehlt genau dann, wenn man ihn braucht.

**Und die Diagnose aus W92 riet dann falsch.** Am 18.09. brach der Start
korrekt ab, nannte Datei, Größe und Hex und warnte vor dem Löschen — und
endete mit „STRUKTURIERTE Daten. Diese Datei aufzugeben wäre verfrüht",
**ohne einen Weg zu nennen**. Dieselbe Art Meldung wie ein blankes „HTTP 403",
eine Ebene tiefer.

Die Antwort stand im Log: **401408 = 4096 × 98**, exakt 98 SQLite-Seiten. Der
TLS-Record ist 5 + 0x2d = 50 Bytes. Zerstört war der 100-Byte-**Kopf**, nicht
die Datenbank — die Datei wurde angeschrieben, nicht ersetzt.

Schlimmer war der aktive Fehlrat: die Diagnose fand `CREATE TABLE`, hielt die
Datei für einen SQL-Dump und empfahl `sqlite3 neu.db < datei`. Das **kann**
nicht laufen. `CREATE TABLE` steht in **jeder** SQLite-Datei, weil das Schema
wörtlich in `sqlite_master` liegt; gemessen an einer echten Datei: `CREATE
TABLE` 1 Treffer, `INSERT INTO` **0**. Der Dump-Verdacht hängt seit v4.2-W94
an `INSERT INTO`/`BEGIN TRANSACTION`, und `tools/dbkopf.py` setzt den Kopf neu
— Seitengröße durchprobiert, **`PRAGMA integrity_check` entscheidet**, wörtlich
`ok` und nichts sonst. „Keine Ausnahme" als Kriterium hätte eine zu 85 % leere
Datenbank als Rettung ausgegeben (gemessen: 308 von 2000 Datensätzen bei falscher
Seitengröße). Die Eingabedatei wird nur mit `"rb"` geöffnet.

**Der Bot schreibt das nicht.** Nachgesehen wurde vor dem Bauen: alle
`DB_PATH`-Stellen, Restore-Routen, der Backup-Pfad, rohe
Netz-nach-Datei-Schreibvorgänge, `close_fds`/`pass_fds`, jedes Öffnen ohne
Truncate. Außer `sqlite3.connect` fasst nichts den Pfad an.

**Ein zwölfzeiliger Traceback sagte so wenig wie ein blankes „HTTP 403".**
Das Log vom 18.09. trägt sechsmal denselben Block aus elf fremden
Bibliotheksrahmen und endet jedes Mal auf `telegram.error.Conflict:
terminated by other getUpdates request`. Kein Rahmen davon liegt in unserem
Code — es gibt darin nichts nachzusehen. Das ist die **Umkehrung von W92**:
dort war die Meldung zu kurz, hier ist sie zu lang, und beide sagen dem
Betreiber nichts.

Der Laut war aber nicht der eigentliche Befund. Ein `Conflict` hat zwei
Bedeutungen, und im Log sehen sie **wortgleich** aus: beim Neustart hält die
alte Instanz ihren Long-Poll noch (am 18.09. 57 Sekunden lang, dann wieder
HTTP 200) — völlig harmlos. Läuft dagegen wirklich eine zweite Instanz mit
demselben `BOT_TOKEN`, hört es nie auf, und dann gehen die Updates **dorthin**:
dieser Bot nimmt weiter auf, sendet weiter und moderiert weiter, er bekommt
nur keinen Telegram-Befehl mehr. Nichts stürzt ab, nichts meldet sich — es
geht bloß nichts. Dieselbe Klasse wie die stillen `return`s aus W81, nur
eine Schicht höher.

Unterscheidbar sind die beiden allein an der **Dauer**. Die misst seit
v4.2-W93 `nc/telegramfehler.py`, und `start_polling(error_callback=…)` hängt
den eigenen Kanal ein — `add_error_handler` taugt dafür **nicht**, der fängt
Fehler beim *Verarbeiten* eines Updates, nicht beim Abholen. Innerhalb der
Gnadenfrist eine Warnzeile mit dem Hinweis, dass ein Neustart genau so
aussieht; darüber hinaus ein ERROR mit Dauer, Folge und Abhilfe. Weil dabei
der Grund-Schlüssel wechselt, lässt `nc/meldetakt.py` die Eskalation sofort
durch statt sie in die 15-Minuten-Drossel zu stecken.

**Das Log nannte die Adresse des Decks mit dem falschen Schema.** Zwei Zeilen
im Abstand von 19 Millisekunden, dasselbe Log: `Dashboard-TLS aktiv:
https://<host>:8050` und `Dashboard: http://0.0.0.0:8050`. Die zweite ist die
mit der vollständigen Adresse, also die, die man kopiert — und sie war falsch.
Es ist derselbe Befund wie bei der Bindung in W84 („die WIRKLICHE Adresse
nennen, nicht die gewünschte"), eine Zeile weiter: dort war es der Host, hier
das Schema. Die Ursache war beide Male dieselbe — die Antwort stand nur in
`run_flask()`, und `main()` riet. Seit v4.2-W93 beantwortet
`nc/webserver.tls_lage()` die Frage einmal für beide, und `_dashboard_adresse()`
baut die Zeile als **ein** benannter Schritt.

Dabei fiel die Sperre aus W74 zu Recht: `main()` stand genau auf der
300er-Stufe, und fünf zusätzliche Zeilen hätten sie darüber gehoben. Die Zeile
herauszulösen war deshalb nicht Kosmetik, sondern die Arbeit.

**Und zum dritten Mal: die Adresse, die sich der Bot SELBST gibt.** Der
Betreiber am 19.11., Screenshot: im Studio-Sendebild stand statt des Chats
Chromiums Fehlerseite „This site can't be reached — The connection was
reset.“ Der Chat-Kasten (W205) und das HTML-Overlay riefen fest
`http://127.0.0.1:<port>` auf; beim Betreiber hängt TLS direkt am Deck. Dass
HTTP gegen den TLS-Socket genau diese Seite ergibt, ist gemessen, nicht
vermutet. Seit v5.11.2-W211 beantwortet `nc/webserver.intern_basis()` die
Frage neben `schema()` und `bindung()`, und Chromium nimmt das
Domain-Zertifikat mit `--allow-insecure-localhost` an, das **nur** auf Loopback
wirkt. `--ignore-certificate-errors` hätte die Prüfung auch für eine fremde
Overlay-Seite abgeschaltet.

Die schlimmere Hälfte war eine Schicht tiefer: `Page.navigate` meldet einen
Netzfehler im Feld `errorText`, und der Dauerbrowser warf das Ergebnis weg.
**Eine Fehlerseite ist für einen Browser eine Seite** — `readyState` wird
`complete`, der Screenshot hat 6 KB, und jede Prüfung auf „Bild leer?“ ist
grün. Der Rückfall auf den Text-Chat griff deshalb nie. Seither ist
`SeiteNichtErreichbar` (errorText oder HTTP ≥ 400) ein Fehler, der Tab geht zu,
der nächste Versuch wartet `NEUSTART_RUHE_S`, und der Rückfall steht auf
ERROR. Für das HTML-Overlay heißt das: kein Einzelschuss bei toter Seite, der
fotografierte dieselbe Fehlerseite nur teurer. **Wer ein Bild aus einem
Browser holt, prüft, ob die Seite kam — nicht, ob das Bild Bytes hat.**

**Ein Release-Build machte die Suite rot.** `tools/build_release.py` schreibt
`AUSLIEFERUNG.json` in den Arbeitsbaum, damit der Stempel ins Archiv wandert —
und räumte ihn dort nie weg. Die Datei steht in `.gitignore`, fällt bei `git
status` also nicht auf; `nc/auslieferung.py` bevorzugt sie aber vor `git`.
Nach einem einzigen Build meldeten `/healthz` und `/api/version` auf dem
Entwicklungsrechner dauerhaft den eingefrorenen Stand, und der W85-Vertrag
fiel mit „aus einem git-Arbeitsbaum heraus darf die Herkunft nicht unbekannt
sein" — eine rote Suite ohne Codefehler, deren Meldung auf die Herkunft zeigt
statt auf den liegengebliebenen Stempel. Seit v4.2-W91 entfernt der Bauer ihn
wieder, aber nur, wenn er ihn selbst angelegt hat: in einem entpackten Archiv
gehört er dorthin.

**Die teuerste Fehlermeldung des Bestands war die kuerzeste.** Am 17.09. lag
statt der Datenbank ein 108-MB-Blob im Arbeitsverzeichnis, und der Start endete
so:

    File "nc/dbwrap.py", line 370, in db_conn
      conn.execute("PRAGMA synchronous=NORMAL")
    sqlite3.DatabaseError: file is not a database

Drei Dateien Traceback, und keine Angabe, die weiterhilft: welche Datei, wie
gross, was steht stattdessen drin, was ist zu tun. In der gefaehrlichsten Lage
des Systems ist das dieselbe Art Meldung wie ein blankes „HTTP 403" — richtig
und nutzlos. Die naheliegende Reaktion, die Datei zu loeschen, damit es wieder
laeuft, kostet Trackings, Aufnahme-Eintraege und den Ledger; SQLite legt bei
**fehlender** Datei eine neue an, und der Verlust waere still.

Seit v4.2-W92 nennt `nc/dbwrap.datei_diagnose()` Pfad, Groesse, die ersten
Bytes als Hex, eine Deutung und die Abhilfe. `DatenbankUnlesbar` erbt von
`sqlite3.DatabaseError`, damit die rund 208 Aufrufstellen von `db_conn()`
unveraendert weiter fangen; der Start bricht mit Exitcode 3 ab, statt eine
leere Datenbank anzulegen.

**Und die erste Fassung dieser Diagnose beriet falsch.** Sie sah nur die
ersten 16 Bytes, erkannte dort einen TLS-Record und riet „aus ihr ist nichts
zu holen". Beim Betreiber steckten dahinter **33.444 Treffer** mit
CREATE-TABLE- und INSERT-Vokabular, 10 MB komprimierten auf 2 MB — ein
SQL-Dump, also seine vollstaendigen Daten. Der Kopf allein entscheidet nichts;
`_inhalt_befund()` probt deshalb Anfang, **Mitte und Ende** und prueft drei
Dinge: liegt irgendwo ein SQLite-Header (dann `dd skip=`), gibt es
Dump-Vokabular (dann `sqlite3 neu.db < datei`), und laesst sich der Inhalt
komprimieren — verschluesselte Daten tun das nicht. **Ein falscher Rat ist in
dieser Lage teurer als gar keiner.**

**Die Sperren waren selbst blind.** Vier der Zählwerkzeuge — `monolith`,
`stillecheck`, `blindstellen`, `importzeit` — hatten dieselbe Schleife, und
jede endete mit `except (OSError, SyntaxError): continue`. Das ist der stille
`except`-Block, gegen den sie gebaut wurden, an der Stelle, an der er am
teuersten ist: `bot.py` ist rund die Hälfte des Produktionscodes. Fällt die
Datei aus der Messung, meldet die Sperre nicht „ich konnte nicht nachsehen",
sondern einen **Fortschritt** — auf Python 3.11 gemessen `stillecheck: OK —
733 stille Blöcke, –352 seit der Grundlinie` bei tatsächlich 1085, und
`monolith:` meldete auf der 100er-Stufe 22 statt 63. Beides mit Exitcode 0.

Seit v4.2-W83 parst alles über **`tools/quelle.py`**, und eine unlesbare Datei
bricht ab: Exitcode **2**, getrennt von der 1, die „der Bestand ist gewachsen"
bedeutet. Dazu `pflicht_erfuellt` gegen den Fall, den keine Ausnahme meldet —
ein Glob, der ins Leere zeigt, nimmt `bot.py` genauso lautlos aus der Zählung.
`vertragscheck` hatte den Fehler nie; es liest ungefangen.

**Die Suiten füllten die Platte des Entwicklers.** 35 `tempfile.mkdtemp()`,
drei `shutil.rmtree` — der Rest blieb liegen, pro Lauf. Auf der Maschine, auf
der W89 entstand, waren nach einem Tag Arbeit **5093 Verzeichnisse mit rund
30 GB** aufgelaufen, und die Prüfkette brach mitten im Lauf ab: `df` meldete
1,1 MB frei bei 38 GB belegt, `OSError: [Errno 28] No space left on device`.
Kein Vertrag war rot, keine Sperre fiel — es ging nur nichts mehr. In der CI
fällt das nie auf: ein Lauf, frischer Container, danach ist die Maschine weg.
Genau deshalb konnte es wachsen, und genau deshalb prüft die CI es seit
v4.2-W90 **für** die Entwicklungsrechner mit (`tools/testmuell.py`, Grenze
null).

Der Kostentreiber war dabei nicht die Zahl der Verzeichnisse, sondern **eine
Zeile**:

    f.write(b"\0" * (300 * 1024 * 1024))    # 300 MB (sparse)

Der Kommentar sagt „sparse", der Code ist das Gegenteil — erst ein 300-MB-
Objekt im RAM, dann 300 MB echte Nullen auf die Platte, je Lauf, für eine
Zahl, die `os.path.getsize()` auch von einer Datei mit bloß gesetzter Größe
liefert. `pruefhilfen.attrappe()` nutzt `truncate()`: gemessen 0,000 s statt
0,31 s und 0 statt 614.400 belegten Blöcken. Das ist erlaubt, **solange** der
geprüfte Code die Größe aus den Metadaten liest; ein Vertrag hält
`nc/videoteil`, `nc/storage` und `nc/archiverules` darauf fest und fällt,
sobald dort `st_blocks` auftaucht.

**Dasselbe Muster zweimal an einem Tag:** auch die neue Sperre trug im ersten
Entwurf einen Kommentar über die Falle („`300 * 1024 * 1024` steht als
verschachtelter BinOp im Baum") und benutzte dann `ast.literal_eval`, das
Multiplikation ablehnt — sie hätte genau die 300-MB-Zeile nicht gefunden, für
die sie gebaut wurde. Gefangen hat das die Mutationsprobe, nicht das
Nachdenken. **Ein Kommentar, der die Absicht beschreibt, ist kein Beweis, dass
der Code sie erfüllt.**

**Die Navigationskarte wurde von nichts geprüft.** `.claude/INDEX.md` trägt die
„eine Regel" dieses Projekts und war am 13.09. in **483 Einträgen** veraltet —
`/healthz` stand auf 17805 und lag auf 17839. Ein Index, dessen
Zeilennummern um 34 danebenliegen, ist schlimmer als keiner: er schickt jedes
`ncpatch show` an die falsche Stelle. `ncpatch map --check` steht seit v4.2-W83 in der Prüfkette und
in der CI.

**Vorwärts-Migration beantwortet die Rollback-Frage nicht.** Das Schema wird
bei jedem Start idempotent nachgezogen — das ist richtig und bleibt. Es sagt
nur nichts über den einzigen wirklich gefährlichen Fall: Ausgeliefert wird per
ZIP direkt gegen Produktion, der Rollback ist „die vorige ZIP wieder
drüberlegen", und die **Datenbank rollt nicht mit zurück**. Neue Spalten und
Tabellen stören alten Code nicht; gefährlich ist eine Spalte, deren
*Bedeutung* sich geändert hat, und die sieht man erst an falschen Zahlen.

Seit v4.2-W85 trägt die Datenbank einen Zähler (`nc/schemastand.py`,
`ERWARTET`). Gleichstand ist **still**, ein niedrigerer Stand eine INFO-Zeile,
ein **höherer** ein ERROR mit beiden Zahlen — und er wird *nicht*
heruntergeschrieben, sonst wäre die Spur nach einem Start weg. Hochzählen nur,
wenn sich die Bedeutung bestehender Daten ändert; für eine neue Tabelle oder
eine neue Spalte mit Vorgabewert **nicht** — ein Zähler, der bei jeder
Kleinigkeit springt, meldet nur Rauschen.

**Der laufende Bestand ließ sich keinem Commit zuordnen.** `tools/deploy.sh`
liefert sauber aus, aber nichts prüfte hinterher die Herkunft: ein Handgriff
direkt auf dem Server war unsichtbar und wurde beim nächsten Deploy wortlos
überschrieben. Seit v4.2-W85 schreibt `build_release.py` eine
`AUSLIEFERUNG.json` ins Archiv, und `nc/auslieferung.py` meldet sie beim Start,
in `/healthz` und in `/api/version` — aus dem Archiv, ersatzweise aus `git`,
sonst ehrlich „unbekannt".

**Die Vorlage kannte sechs Variablen selbst nicht.** `.env.example` wird als
Vorlage **aller** Variablen geführt — und enthielt keine der sechs
`DONATION_<COIN>_ADDRESS`. `tools/gen_env_example.py` sucht wörtliches
`os.getenv("NAME")`; `nc/crypto.py` liest `os.getenv(env)` mit `env` aus einer
Schleife über `_COINS`. Wer seine `.env` aus der Vorlage neu aufbaute, verlor
damit sämtliche Spendenadressen, und die öffentliche Seite versteckte den Block
still. Gemeldet am 30.09.: „es fehlen sämtliche krypto wallet Adressen".

Seit v4.2-W99 löst `dynamische_namen()` den Namen aus der Liste auf, und eine
Lesestelle, die **kein** Weg erreicht, bricht den Generator ab (Exitcode 2).
Gezählt beim Trennen: 21 dynamische Lesestellen, **15 davon Durchleitung** —
dort steht das Literal beim Aufrufer, und sie als Lücke zu melden hätte 15
Fehlalarme ergeben. Es ist der dritte Fall dieser Klasse in derselben Datei;
die beiden Vorgänger (`_BERECHNET`, `_ohne_kommentar`) haben je den Einzelfall
behoben. **Beim dritten Mal gehört die Klasse gesperrt, nicht der Fall
behoben.**

Und eine Lücke in der Sperre selbst, gefunden in v5.16: ein Aufruf, den der
Generator gar nicht als Aufruf eines Durchleiters **erkennt**, meldet auch
keine Lücke. `_zahl = arbeiterdienst.zahl_aus_env` auf Modul-Ebene war so
ein Fall — sechs Variablen fehlten in der Vorlage, nichts wurde rot. Eine
solche Zuweisung gilt seither wie ein Import (`_importe()`), und ein Vertrag
hält es fest. **Eine Sperre, die nur meldet, was sie erkennt, ist für das
Unerkannte keine.**

**Ein leerer Block ist keine Auskunft.** Dieselbe Welle, drei stille Schichten
übereinander: `except Exception: stats["crypto"] = {"addresses": []}` im
Server, `catch(e){}` in der Seite, und ein `hidden`-Block, der nur bei Treffern
sichtbar wird. „Nichts konfiguriert" und „Ausfall" sahen identisch aus.
`snapshot()` nennt jetzt einen Grund **und die gesuchten env-Namen**, der Bot
meldet den leeren Fall gedrosselt mit diesen Namen, und die Seite sagt bei
einem Ausfall einen Satz statt zu verschwinden. Bei jeder Anzeige, die etwas
weglässt: **unterscheiden, ob nichts da ist oder nichts geladen wurde.**

**`stats.json` darf nie ins Archiv.** Sie entsteht zur Laufzeit im Ordner der
Seite und fuhr bis v4.2-W99 mit. Ein Deploy hätte damit das Live-Lagebild des
Servers mit dem Stand des Entwicklungsrechners überschrieben — eingefrorene
Zahlen, und `git status` fällt dabei nicht auf. Dieselbe Falle wie
`AUSLIEFERUNG.json` in W91. `news.json` fährt weiter mit: Inhalt, keine Messung.

**Exitcode 0 nach einem fatalen Fehler macht die Totmann-Meldung wertlos.**
Stirbt `run_bot`, gilt der Task für `asyncio.wait(..., FIRST_COMPLETED)` als
„completed"; `main()` fuhr ordentlich herunter und der Prozess endete mit
**0**. Der Installer verdrahtet `OnFailure=nightcrawler-notify@%n.service`,
und `tools/notify_failure.sh` ist genau dafür gebaut, dass ein ganz
gestorbener Bot nicht stundenlang unbemerkt bleibt — bei 0 feuert sie nicht.
Mit `Restart=always` lief der Dienst alle zehn Sekunden im Kreis, ohne dass
jemand etwas erfuhr. Reproduziert mit dem Zustand, in dem **jede frische
Installation steht**: `BOT_TOKEN` ist leer, weil der Installer ihn nicht
erfinden kann.

Seit v4.2-W100 bleiben Signal und Abbruch 0; ein gestorbener Telegram-Teil
endet mit **4** (1 und 2 belegt der Selbsttest, 3 die unlesbare Datenbank).
Die Abschiedszeile sagt dazu, warum. **Ein Prozess, der seine Arbeit nicht
tun kann, muss das dem Dienstverwalter sagen — sonst ist jede Alarmierung
daran wirkungslos.**

**Ein Selbsttest, der die Startbedingung nicht kennt, sagt „STARTKLAR" und
liegt falsch.** `_selfcheck` hatte 21 Prüfungen, den
`DISCORD_BOT_TOKEN` darunter — `BOT_TOKEN` nicht. Gemessen an einer frischen
Installation: „STARTKLAR · 13 ok · 7 Warnungen · 0 Fehler", und eine Sekunde
später starb der Start. Seit v4.2-W100 geprüft, und als **Fehler**: eine
Warnung meldet weiter STARTKLAR, und genau diese Auskunft war falsch.

**Zwei Listen für denselben Zweck, zum dritten Mal.** Der Installer kopierte
den Quelltext mit einer eigenen Ausschlussliste — zweimal hingeschrieben
(rsync und tar) und abweichend von der des Auslieferungsarchivs. Mitgewandert
sind `.coverage`, `.pytest_cache/`, `.ruff_cache/` und ein 4-MB-Release-ZIP
(gemessen: 21 MB statt 14 MB). Jetzt eine Liste für beide Wege. Dazu lag eine
Streudatei `-- No entries --` im Git, die der Installer in jede Installation
kopierte.

**Und der Bericht druckte einen Befehl, der nicht laufen kann:**
`…/.venv/bin/python/bot.py --selfcheck` — ein Schrägstrich statt eines
Leerzeichens, in genau der Zeile, die man kopiert. Dieselbe Klasse wie die
Dashboard-Adresse in W93.

**Eine Konfigurationsdatei, die die Umgebung überstimmt.** `tools/motd.sh`
sagt im Kopf „per `/etc/nightcrawler/motd.conf` **oder** Umgebung
überschreibbar" und lud die Datei **nach** den Vorgaben — sie gewann damit
immer. Aufgefallen ist es daran, dass zwei MOTD-Verträge rot wurden, sobald
auf derselben Maschine eine Installation gelaufen war: **eine Suite, die vom
Systemzustand abhängt, prüft nicht mehr nur den Code.** In der CI fällt das
nie auf — frischer Container, kein `/etc`-Zustand. Beide fahren jetzt mit
`CONF=/dev/null`, und die Reihenfolge ist Umgebung > Datei > Vorgabe.

Der erste Entwurf dieser Reparatur war wirkungslos und entwertete die Datei
vollständig: die Momentaufnahme der gesetzten Variablen stand **hinter** dem
Vorgabenblock, und `WIDTH="${WIDTH:-54}"` *setzt* WIDTH — eine Prüfung auf
„ist gesetzt" ist danach für jede Variable wahr. Gefangen hat das der eigene
Vertrag, nicht das Nachdenken. **Wer in einer Shell die Umgebung von den
Vorgaben unterscheiden will, muss das vor der ersten Zuweisung tun.**

**Eine installierte Kopie ist ein Schnappschuss.** `motd.sh --install` kopiert
nach `/etc/update-motd.d/99-nightcrawler`; die Update-Funktion schreibt
`tools/motd.sh` und erreicht diese Kopie nie. Seit v5.11.1-W210 meldet sie eine
abweichende Fassung im Bestand. Sie führt die neue bewusst **nicht** aus:
eine Datei, die der Bot-Nutzer schreiben darf, bei jedem Login als root zu
starten, wäre ein Weg vom Bot zu root. Und „zweimal gezeigt" heißt nicht
„zweimal gelaufen" — der Betreiber sah das Statusbild doppelt, und dafür gibt
es fünf Wege außerhalb des Skripts (Verweis `/etc/motd` →
`/run/motd.dynamic`, statische Kopie, zweites Stück, Shell-Startdatei,
`pam_motd` zweimal). `doppelt_befunde` erkennt jeden einzeln; PAM und fremde
Startdateien werden nur genannt, nie geändert — eine falsche PAM-Zeile sperrt
den SSH-Zugang.

**Ein Update, das nicht neu startet, wirkt nicht — und sagt es nur einmal.**
Die Update-Funktion schreibt die Dateien, und der laufende Prozess behält
seinen Bytecode. Der Neustart selbst ist gut gebaut und bleibt: das Deck zeigt
den Knopf „Dienst neu starten", `/api/update/restart` führt
`UPDATE_RESTART_CMD` aus oder nennt den Befehl zum Selbst-Absetzen. Das Opt-in
ist eine **Sicherheitsentscheidung** (ein Neustart-Kommando, das der Bot selbst
kennt, ist ein Fernsteuer-Knopf auf das System) — v4.2-W104 hat dort kurz eine
Vorgabe eingesetzt und sie wieder zurückgenommen. **Eine Vorgabe, die ein
dokumentiertes Opt-in aushebelt, ist keine Verbesserung.**

Die Lücke war die Zeit danach: der Hinweis erschien einmal als Toast, und
`/healthz` wie `/api/version` kannten den Update-Weg gar nicht — sie lasen
`AUSLIEFERUNG.json` beziehungsweise `git` und meldeten unverändert den Stand
von vorher. Seit W104 liest `nc/auslieferung.py` auch `.nc_update.json` (und
bevorzugt es, weil es das Jüngste auf der Platte ist), `nc/laufstand.py`
vergleicht den beim Start gemerkten Stand gegen den jetzigen, und eine eigene
Schleife meldet `veraltet` gedrosselt auf `error` mit dem Neustart-Befehl.

Zwei Feinheiten, die dabei zählen: der Startstand wird auf **Modul-Ebene**
gemerkt — in einer Funktion gemessen folgt er der Platte, und der Vergleich
wäre immer „aktuell". Und „Stand auf der Platte unbekannt" ist **kein Alarm**:
eine Meldung, die auf jeder Entwicklungsmaschine rot ist, erzieht dazu, sie
auch auf dem Server zu übersehen (Begründung aus W85, gilt hier genauso).

**Ein Vertrag darf seine eigene Begründung nicht als Befund lesen.** In W102
bis W104 ist dieselbe Falle viermal zugeschlagen: eine Zusicherung suchte
`return` und traf den eigenen Docstring, eine suchte die alten irreführenden
Sätze und traf die Kommentare, die sie zitieren, eine suchte `DISK_AUTOCLEAN`
und traf die Erklärung, warum die Schleife *nicht* daran hängt, und eine prüfte
`_spawn(...) in src` und traf die auskommentierte Zeile. Gemessen wird deshalb
im **Syntaxbaum** (`ast.Return`, `ast.Name`), in **Zeichenketten-Tokens** oder
an einer Zeile, die mit dem Aufruf *beginnt* — nie im rohen Dateitext.

**Ein Cache, der einmal geprueft wird, dedupliziert nichts.** Der Betreiber
hat am 01.10. das Log mitgeschnitten, und der Befund stand in den
Zeitstempeln: `live-ohne-URL @name` um 10:55:53,944 **und** um 10:55:53,961 —
17 Millisekunden Abstand, rund siebzig Mal in achtzehn Minuten. Zwei
vollständige Auflösungen für denselben Nutzer. `_LIVE_STATUS_CACHE` ist genau
dagegen gebaut; sein Kommentar nennt als Zweck wörtlich „Multi-Chat-Dedup".

Er wurde EINMAL geprüft, **vor** der Semaphore, und nach der Auflösung
geschrieben. Zwei Aufrufer passieren damit beide die Prüfung, bevor einer
schreibt. Die Semaphore fängt das nicht: sie ist `RESOLVE_CONCURRENCY` (2)
groß, lässt also genau zwei gleichzeitig durch — **sie serialisiert alles
außer dem Fall, der auftritt.** Seit v4.2-W103 steht die Prüfung zweimal:
billig davor, verbindlich innerhalb (`nc/livecache.py`).

Dazu der Zeitstempel: `now + TTL` rechnete mit dem `now` von **vor** der
Auflösung. TTL 15 s, und seit W102 im häufigsten Fall ein yt-dlp-Lauf mit bis
zu 20 s Timeout — im Vertrag gemessen eine Restgültigkeit von **minus fünf
Sekunden**. Der Eintrag war beim Schreiben schon abgelaufen, der Cache also
genau dann wirkungslos, wenn er gebraucht wird. **Wer eine Gültigkeitsdauer
setzt, nimmt die Uhr beim Schreiben, nicht beim Beginn.**

**Und dieselbe Messung zeigte die Log-Flut.** Siebzig gleiche Zeilen für EINEN
Nutzer; bei 40 Trackings ist das Log nach einer Stunde unlesbar. Die
`live-ohne-URL`-Zeilen aus W51 sind nie durch `nc/meldetakt.py` gegangen, und
W102 hat eine dritte dazugelegt. Jetzt ein Kanal, Grund = Ausgang (`html`,
`ytdlp`, `keiner`), Schlüssel bewusst der **Kanal** und nicht der Nutzer — bei
40 Trackings in derselben Lage drosselt ein Schlüssel je Nutzer gar nichts.
Erfolgspfad setzt zurück.

Die Monolith-Sperre fiel dabei zu Recht: der Nachschlag-Block ist in W51
entstanden, in W102 gewachsen und in W103 wieder — `get_live_status` stand
damit über der 200er-Stufe. **Drei Wellen in derselben Verzweigung sind der
Punkt, an dem sie einen Namen braucht:**

    210 Z  get_live_status            vor W103 (über der Stufe)
     95 Z  _url_nachschlag            herausgelöst
    132 Z  get_live_status            danach

**Der Chat braucht keine Stream-Adresse, der Restream schon.** Der Betreiber
am 01.10.: „wird selten ein live restreamt, aber dennoch läuft der Chat von
getrackten usern durchs transkript". Beide Hälften gehören zusammen:
TikTokLive signiert seine Webcast-Anfragen selbst, der Raum lebt, das
Transkript füllt sich — für den Restream muss aber eine pullbare URL vorliegen.
Gemessen (W51, steht seit damals im Quelltext): **71 % der Auflösungen melden
„live" ohne Adresse.** Gast-Cookies ändern daran nichts, sie erneuern nur die
Anti-Bot-Tokens.

Der Weg, der in dieser Lage noch durchkommt, lief nie: die yt-dlp-Stufe hing an
`status == "unknown"`, und der Status ist hier „live". Und als sie lief, warf
sie die Adresse weg — `_resolve_via_ytdlp` las `manifest_url`, `url` und
`formats` als **Ja/Nein-Frage** und gab `info=None` zurück. Dazu stand an zwei
Stellen als Tatsache „Nur der HTML-Weg trägt eine URL": eine Aussage über die
eigene Hülle, nicht über yt-dlp, und **selbsterfüllend**. Seit v4.2-W102 liest
`nc/ytdlpurl.py` die Adresse aus demselben JSON, frischegeprüft, und der
yt-dlp-Weg läuft als zweiter Nachschlag. **Ein Kommentar über die Eingabe ist
kein Beweis über die Eingabe — und ein Kommentar über die eigene Funktion ist
kein Beweis über das Werkzeug, das sie aufruft.**

Die Zuordnung ist gegen `yt_dlp/extractor/tiktok.py` geprüft, nicht gegen eine
bequeme Eingabe: HLS trägt `ext=mp4` mit `protocol=m3u8_native`, `rtmp_pull_url`
trägt `ext=flv` mit `protocol=https`, und `flv_pull_url` trägt **gar kein**
`protocol`. Eine Erkennung allein am `protocol` hätte beide FLV-Formen
verworfen; ein `endswith(".flv")` jede signierte Adresse, denn die Endung steht
vor dem Query-Teil.

**`src_live = not _err` machte aus fünf Lagen zwei.** „offline" (sendet nicht)
und „keine spielbare Quell-URL" (sendet, wir kommen nicht ran) sind
verschiedene Nachrichten mit verschiedener Abhilfe. Der Wächter sah beide als
`source_live=False` und antwortete „Quelle nicht live — kein Start" — und das
ist `ACT_NONE`, das die Schleife **nie** loggt. Ein Restream, der nie anlief,
erzeugte keine einzige Zeile. `nc/resolvergrund.quelle_lage` trennt sie jetzt,
`quelle_laut` hält „offline" still (Alltag, sonst Log-Flut), und die Meldung
nennt die Abhilfe. Drei Texte behaupteten dabei eine Aussage über TikTok
(„aktuell keine weitere Live-Quelle verfügbar") — der dritte, „offline → still
überspringen", war wörtlich wahr und genau das Problem.

Dabei die Warnung aus W51 eingelöst, nicht gelöscht: ein yt-dlp-Subprozess im
häufigsten Pfad kostet bis 20 s je Poll und Nutzer, und
`_get_resolve_semaphore()` lässt nur zwei Auflösungen gleichzeitig. Deshalb
`YTDLP_NACHSCHLAG_RUHE_S` (60 s je Nutzer), und der Zeitstempel steht **vor**
dem Aufruf — ein yt-dlp im Timeout hätte die Ruhezeit sonst nie gesetzt.
**Ein Vertrag, der eine Welle vorhersieht, hinterlässt auch deren Kosten; wer
die Zusicherung anpasst, muss die Warnung daneben mitlesen.**

**Ein Meldeweg, den man sehen muss, meldet nachts nichts.** Das Deck hatte
drei — Toast (nur sichtbar, wenn man hinsieht), Benachrichtigungs-Center (nur
aufgeklappt), Browser-Push (nur bei verstecktem Tab) — und keinen hörbaren.
Seit v4.2-W101 gibt es den Signalton, und er **muss** per Knopf eingeschaltet
werden: Browser blockieren WebAudio ohne Nutzergeste. Ein automatisch
bewaffneter Ton wäre das Schlimmste von beidem — das Deck hielte sich für
alarmierend, und es käme nichts heraus. Deshalb prüft `ncTonUmschalten()` den
`ctx.state` **nach** dem `resume()`, und der Probe-Piep ist die Bestätigung.
**Wer eine Wirkung zusagt, muss sie nachsehen, nicht nur auslösen.**

Dabei zwei Lehren aus früheren Wellen, eine Schicht weiter: die Ruhezeit hängt
am Paar (Schwere, Zeit), nicht am Kanal — eine Drossel für alles verschluckt
bei einem Ereignissturm genau den Fehler-Piep, auf den es ankommt (W97). Und
die Zustandsprüfung steht **vor** dem Stempeln der Drossel: ein Piep, den
niemand gehört hat, darf die nächste echte Meldung nicht stumm machen.

**Eine Anzeige, die ganz verschwindet, ist keine Auskunft.** W99 hat den
*Ausfall* des Krypto-Spendenblocks sichtbar gemacht und den leeren Fall weiter
still versteckt — für den Betreiber sah eine zugeklappte Seite damit immer noch
aus wie ein Fehler, und der Unterschied liegt in einer Zeile `.env`. Seit
v4.2-W101 steht der Block in jedem Zustand und sagt in drei verschiedenen
Sätzen, welcher es ist; der Vertrag prüft die stärkere Aussage, dass im ganzen
Abschnitt kein `hidden=true` mehr vorkommt. Eine einzelne fehlende Adresse
kostete immer nur ihre Zeile — `nc.crypto.addresses()` nimmt die gesetzten.

Dazu der dritte Zustand, der bis dahin gar keinen hatte: `gesucht` war bei
einem Treffer leer („bei Treffern braucht niemand die Namen"). Eine
**Teilkonfiguration** ist aber der Normalfall — wer nur Bitcoin annimmt, hat
fünf leere Namen —, und eine von sechs Adressen sah damit genauso aus wie alle
sechs. `fehlend` nennt sie jetzt, und der Bot meldet das einmal gedrosselt.

**Benutzertext, der nie im Katalog landet, bleibt still deutsch.** Drei neue
Texte aus W101 wären so durchgefallen, und keiner davon hätte sich gemeldet:
eine über zwei Zeilen zusammengesetzte Toast-Meldung (zwei Bruchstücke im
Quelltext, ein ganzer Satz zur Laufzeit), ein vollständiger Satz, der auf „zu"
endet und deshalb `_BRUCHSTUECK_ENDE` traf, und ein JS-Literal mit
`\uXXXX`-Escapes — `tools/i18n_extract.py` sammelt nur Literale **ohne**
Backslash ein. Ebenso Markup im selben Literal (`'<p class="note">…'`). Nach
Änderungen an Benutzertext deshalb nicht nur auf „fehlend: 0" sehen, sondern
nachzählen, ob der neue Text überhaupt **gefunden** wurde. **Ein Schalter, der
in der englischen Oberfläche halb deutsch ist, ist eine Fehlanzeige, kein
Schönheitsfehler.**

**Modul-Konstanten frieren `.env` ein.** `.env` wird teils erst nach den ersten
Imports geladen. Konfiguration als Funktion lesen (`_backend_conf()`), nie als
Modul-Konstante.

Dieser Satz stand hier jahrelang ungeprüft, und der Bestand hat ihn an der
teuersten Stelle gebrochen: `nc/freeai.py` baute seine Basen-Liste beim Import,
und weil `nc/news.py`, `nc/marketing.py` und `nc/routes/ai.py` das Modul in die
Import-Reihe ziehen, geschah das **vor** `load_dotenv()` (bot.py:696).
`POLLINATIONS_API_KEY` und `LLM7_TOKEN` standen in der `.env` und haben nie
einen Request erreicht. Seit v4.2-W67 misst das `tools/importzeit.py`, und die
Grenze ist **null** — anders als bei den Ratschen aus W65/W66 gibt es hier
keinen Bestand zu dulden.

Der Prüfer **startet den Bot**, statt den Quelltext zu lesen: ein AST-Lauf
findet nur das wörtliche `os.getenv` auf Modul-Ebene und fand damit einen von
fünf Fällen — die anderen vier standen in einer Funktion, die auf Modul-Ebene
*aufgerufen* wird. Die 178 Lesungen in `bot.py` sind in Ordnung; sie stehen
alle nach `load_dotenv()`. Es zählt die Reihenfolge, nicht die Menge.

**Riesenfunktionen — und wo sie wirklich stehen.** Der Plan wollte lange
`RestreamManager`, `handle_recording_finished` und `KickModerator` nach `nc/`
holen. v4.2-W70 hat nachgemessen: **das ist die falsche Arbeit.** Was sich
sauber herauslösen ließ, ist heraus (`bot.py` ruft 674-mal in `nc/`); übrig
blieb Orchestrierung mit Zustand — 58 bis 77 fremde Globals je Kandidat, und
zusammen kaum reine Logik (47 + 6 + 0). Ein Umzug hieße, bis zu 77 Namen per
`configure()` hineinzureichen: kein Zerlegen, sondern ein Parameterobjekt, an
der heikelsten Stelle des Bestands. **Bitte nicht neu aufrollen.**

**Lang ist nicht gleich schwer.** Seit v4.2-W74 misst `tools/monolith.py`
beide Achsen, und die Verzweigungen sind die Liste, an der man arbeitet:

    Zeilen  Zweige  Z/Zw   Funktion
       718      18  40.0   nc/schema.py:create_schema
       716     204   3.5   discordbot.py:_discord_run_once
       616     141   4.4   bot.py:handle_recording_finished

`create_schema` ist die längste Funktion des Bestands und die mit Abstand
einfachste: eine Liste aus 42 `CREATE TABLE`, 82 der 88 Anweisungen sind ein
schlichtes `conn.execute(...)`. **Sie wird nicht zerlegt** — das wäre Kosmetik
an Code, der gegen die Produktionsdatenbank läuft, und es bräche die Regel,
die sich das Modul selbst gegeben hat: beim Umzug aus `bot.py` wurde keine
Schema-Zeile geändert, und Platzhalter wie `{txt_idx}` stehen genau deshalb
unverändert in jeder Anweisung. Bitte nicht neu aufrollen.

Die größte Funktion steht ohnehin nicht in `bot.py`:

     718 Z  nc/schema.py   create_schema      (bewusst ganz, s.o.)
     482 Z  discordbot.py  _discord_run_once  (1730 vor W71)
     455 Z  bot.py         handle_recording_finished  (616 vor W78)

`discordbot.py` wurde in v4.2-W15 aus `bot.py` herausgelöst, genau gegen dieses
Problem. Die Masse zog um, statt zu schrumpfen. `tools/monolith.py` misst deshalb den **ganzen**
Produktionscode und zählt, wie viele Funktionen über einer Stufe liegen —
seit v5.43.1 sind das 48 über 100, 14 über 200, 7 über 300 und 1 über 500
Zeilen, dazu 14 über 50 und keine über 100 Verzweigungen (v5.22:
`nc/evolution.write_build` fiel von 52 auf 50, als das Schreiben nach
`json_atomar` zog). Gezählt
wird die Anzahl, nicht die Länge: eine Sperre, die jede zusätzliche
Zeile meldet, fällt bei jeder Fehlerbehebung und ist in einer Woche
abgeschaltet.

Die Zahlen stehen so auch in `.claude/monolith_grundlinie.json`, und ein
Vertrag hält beide gegeneinander — hier stand nach W75 kurz die alte Grundlinie
(9 und 4), weil das Senken der Datei den Fließtext nicht mitnimmt und
`ncpatch docs` diese Zahlen nicht kennt. Eine Riesenfunktion bloß in eine andere Datei zu verschieben
besteht die Sperre nicht.

**Fremdpakete ohne Untergrenze.** Bis v4.2-W68 trug keiner der 17 Einträge in
`requirements.txt` ein `>=`. Jede Grenze dort ist jetzt **nachgesehen**, nicht
geschätzt — für die sechs mit API-Zwang wurde das Paket der Fassung darunter
geladen und geprüft, dass die benutzte Schnittstelle fehlt. Wer eine Grenze
ändert, prüft sie genauso, statt sie zu erben.

Der zweite Teil ist die wichtigere Lücke: der Vertrag aus v4.1-W31 prüft nur
die **Modul-Ebene** und nur gegen `requirements-smoke.txt`. Die teuren Pakete
werden erst **in Funktionen** importiert (`boto3`, `redis`, `pymysql`,
`httpx`, `faster_whisper`) — dafür gab es keine Prüfung.
`tools/abhaengigkeiten.py` deckt beides ab, Grenze null. Drei Importe sind
ausgenommen und müssen es bleiben: `segno` (mitgeliefert unter `nc/_vendor/`),
`browser_cookie3` (optional mit `ImportError`-Auffang) und Pillow (nur
`tools/`, siehe W53).

**Die Pull-Adresse kam in drei Formen, wir lasen eine.** Der Betreiber am
01.10.: „da sich die tiktok streams ja in hls Pullen lassen. Das selbe in mp4."
Eine Einordnung zuerst, damit niemand am falschen Ende sucht: TikTok liefert
keinen separaten MP4-Pull. HLS **ist** der MP4-Weg (yt-dlp führt die m3u8 als
`ext=mp4, protocol=m3u8_native`), FLV ist die Alternative, und ein
`cmaf`/`dash`-Feld liest weder `nc/streamsel.py` noch yt-dlp.

Gefehlt haben dafür drei andere Quellen, gemessen gegen
`yt_dlp/extractor/tiktok.py` (TikTokLiveIE, Z1278–1356):

    stream_data.data.<q>.main.flv / .hls   hatten wir
    stream_url.hls_pull_url                hatten wir
    stream_url.rtmp_pull_url               NEIN  (yt-dlp nimmt sie als FLV)
    stream_url.flv_pull_url als WOERTERBUCH {Qualitaet: URL}   NEIN
    api/live/detail/ -> LiveRoomInfo.liveUrl                   NEIN, offen

Die zweite fehlende Form war die gefährliche. `nc.livefolge.hat_stream_url()`
ist eine reine Wahrheitsprüfung — **ein Wörterbuch ist wahr.** Damit galt „URL
vorhanden", und was in den ffmpeg-Aufruf ging, war keine. Seit v4.2-W105 geht
jede Adresse durch `_als_url()`, und das Wörterbuch wird codec-bewusst
ausgewählt wie B64 es für `stream_data` verlangt: der Codec steht dort in
`flv_pull_url_params[Qualitaet]`, und blind `origin` zu nehmen baut den
HEVC-Produktionsfehler vom 2026-05-29 nach (ffmpeg demuxt `bytevc1` im
FLV-Container nicht → 0-Byte-Datei).

**Die Erlaubnisliste für Adressen ist nicht erfunden, sondern abgeschrieben.**
`_als_url` benutzt die von yt-dlps `url_or_none`, und zwei Entscheidungen darin
wären beim Selberbauen falsch ausgefallen. `//host/pfad` **ohne** Schema gilt —
ein eigener Riegel auf `"://" in u` hätte so eine Adresse verworfen, und eine
verworfene Adresse ist genau das Fehlerbild dieser Welle. Und es ist eine
Erlaubnisliste, keine Prüfung auf „irgendein Schema": was durchkommt, landet
als Eingabe in ffmpeg/streamlink, und ein `file://` aus einer fremden API hat
dort nichts zu suchen.

**Gemessen statt behauptet (v5.25):** `bot.py:76` führt als Tatsache, die
Endpunkte `/api/live/detail/` und `/api/live/stream/` seien „not real public
TikTok endpoints and never returned anything useful". yt-dlp ruft
`https://www.tiktok.com/api/live/detail/` auf, mit `roomID` und dem Schlüssel
`LiveRoomInfo`, und zwar **genau dann**, wenn der Hauptendpunkt keine mp4-URL
trägt — unser gemessener 71-%-Fall. Hier stand bis v5.25 „offen und
ausdrücklich unbewiesen" und die Regel **erst gegen den Server messen, dann
einbauen**. Gemessen am 13.12.2026 mit `tools/livedetail_mess.py`:

    HTTP 400  {"statusCode":10201,"statusMsg":"live detail API is deprecated"}

Der Einbau ist damit vom Tisch, und die Behauptung in `bot.py` stimmt heute —
aus einem anderen Grund, als sie nennt. Der verbleibende Kandidat für „live,
aber keine Adresse" ist `webcast.tiktok.com/webcast/room/info/` (`room_id`,
Schlüssel `data`, `stream_url`): bei einem gemessenen Live trug er eine
HLS-Adresse, wo der Hauptweg FLV lieferte. Ob er im 71-%-Fall eine Adresse
trägt, sagt erst ein Lauf auf dem Server: `venv/bin/python
tools/livedetail_mess.py --trackings`. Das Werkzeug nimmt ohne `--proxy` keinen
Proxy aus der Umgebung (urllib täte es, aiohttp im Bot nicht) und öffnet eine
SQLite-Datenbank ohne Journal mit `immutable=1` — `mode=ro` legt sonst `-wal`
und `-shm` an und lässt sie liegen.

**Ein Vertrag, der eine unmögliche Eingabe prüft, prüft auch nichts.** Die
Umkehrung der `concat_cmd`-Lehre, und sie hat in W105 drei Verträge
umgeworfen: `test_v40_w29_streamsel`, `_w30_fixes_and_sysload` und
`_w31_find_stream_urls` speisten Marker wie `"F_SD"` und `"PLAIN"` als
Stream-Adressen ein. Ihre Aussage ist die **Auswahlreihenfolge**, nicht die
Adressform — als der Typriegel kam, fielen sie, obwohl der Code stimmte.
Richtig war, die Attrappe auf echte URLs zu heben, nicht den Riegel
aufzuweichen. Wer die Wahl hat zwischen „Vertrag anpassen" und „Prüfung
abschwächen", hat die Wahl zwischen einer Attrappe und einem Loch.

**Nichts hat den Polen-VPS beobachtet.** Der Betreiber am 01.10.: „anscheinend
gibt's Probleme das der bot nicht mehr automatisch mit den Polen vps
verbindet". Der Befund war nicht der Tunnel, sondern dass ihn nichts prüfte:
`_TUNNEL["last_test"]` wurde **ausschließlich** von der Dashboard-Route
`/api/tunnel/test` geschrieben, es gab keine Schleife. Ein toter VPS sah damit
aus wie ein gesunder — es ging nur nichts. Seit v4.2-W105 prüft
`_tunnel_wacht_loop()` alle `TUNNEL_WACHT_MIN` Minuten (Vorgabe 10) über
`nc/tunnelwacht.py`, schreibt in dasselbe `last_test`, das das Deck liest, und
`/healthz` trägt `tunnel`.

Vier Lagen, und **drei davon sind kein Alarm** — das ist der Teil, der die
Meldung brauchbar macht: `ok` still, `direkt` still (kein Proxy konfiguriert
ist der Normalfall; eine Meldung, die auf jeder zweiten Installation rot ist,
erzieht zum Wegsehen — Begründung aus W85), `aus` eine INFO (`forced_off` ist
die Erklärung und kein Defekt, aber „ich habe das vor drei Wochen
abgeschaltet" ist genau die Lage, die als Störung gemeldet wird), und nur
`fehler` ein ERROR mit Abhilfe. `unbekannt` vor der ersten Probe ist ebenfalls
kein Alarm: `lage()` liest ein leeres Ergebnis als Fehler, also steht der
Riegel davor.

Zwei Feinheiten, die dabei zählen. `/healthz` **messt nicht** — der Endpunkt
hängt an UptimeRobot, und eine Probe mit 14 s Timeout macht aus der
Gesundheitsauskunft einen Zeitfresser; es ist dieselbe Regel wie in W97 für
die Platte, eine Schicht weiter. Und der Heartbeat läuft in **Scheiben** von
120 s statt einmal je Runde: `WATCHDOG_STALL_S` ist 420 s, ein konfiguriertes
Intervall darüber wäre ein Watchdog-Fehlalarm — der Wächter würde den Wächter
melden. B81 löst das mit „Beat VOR dem Sleep", und das genügt nur, solange der
Sleep kürzer als die Schwelle ist.

**Der Chat konnte still direkt laufen, während alles andere tunnelt.**
`_start_chat_listener` übergibt `web_proxy=`/`ws_proxy=` und fällt bei einem
`TypeError` auf einen Client **ohne** Proxy zurück. Gesagt wurde das auf
`log.warning` — und das erscheint in einem ERROR-Log nie. `requirements.txt`
führt `TikTokLive >= 6.0` ohne obere Grenze, ein Update der Bibliothek genügt
also, und dann gehen Aufnahme und Resolver durch den Tunnel und der Chat über
die Server-IP. Seit W105 ist das ein `log.error` durch `nc/meldetakt.py`, mit
Befehl.

Eine obere Grenze `<7` wäre dagegen **ein falsches Versprechen** und steht
deshalb nicht in `requirements.txt`: der Bruch, den dieser Bestand kennt (B78,
die ws-Proxy-Konvertierung), lag **innerhalb** der 6er-Reihe, gegen 6.6.5
reproduziert. Was hilft, steht seit W68 in der Datei selbst — `pip freeze` vom
Server — und dass der Rückfall jetzt laut ist. Eingetragen ist der **zweite
API-Zwang**: die beiden Parameter, nicht nur `TikTokLive.events`.

**Eine Maske, die ein Schema verlangt, maskiert nicht.** `_tunnel_mask` ersetzte
`://([^@/]+)@` — und `RECORD_PROXY` darf schemalos sein, curl nimmt bei `-x
nutzer:pass@host:8118` http an. Das Passwort stand damit im Klartext im Log
**und** in der Antwort von `/api/tunnel/status`. Behoben in `nc/proxyutil.py`,
also an der Stelle, von der alle elf Aufrufer etwas haben.

Gefunden hat das eine **Mutationsprobe, die entwischt ist**, nicht das
Nachdenken: der erste Entwurf maskierte in `nc/tunnelwacht.py` zusätzlich die
Proxy-Zeichenkette wörtlich im Text, die Probe entfernte diese Zeile, und der
Vertrag blieb grün — weil `_tunnel_mask` denselben Fall schon abdeckte. Zwei
Riegel, von denen einer wirkt, sind ein Riegel und eine falsche Gewissheit
(W98). Die redundante Zeile ist weg, der Vertrag prüft beide Adressformen, und
die Lehre aus W89 gilt unverändert: **eine Probe, die entwischt, ist ein Befund
— manchmal am Vertrag, manchmal am Riegel darunter.**

**Ohne `-map` entscheidet ffmpeg — und bei tonloser Quelle entscheidet es
still für eine Datei ohne Ton.** Bis v4.2-W106 lief die Aufnahme mit `-c copy`
ohne `-map`, der Restream mappte dafür hart `0:a` und starb an „Stream map
'0:a' matches no streams" in einer Reconnect-Schleife, die nie etwas ändern
konnte. Seither mappt jeder Bauer ausdrücklich, der Restream sendet nach dem
ersten solchen Abbruch mit Stille (`nc/tonspur.py`), und die fertige Aufnahme
wird geprüft und notfalls nachgerüstet. **Wer einen ffmpeg-Bauer anfasst,
lässt `tonspur.hat_tonspur(cmd)` im Vertrag mitlaufen.**

**Ein Automat, der in einer fremden Schleife hängt, läuft nur, wenn die
fremde Schleife läuft.** Der Cookie-Auto-Bezug („Standard: an") stand bis
v4.2-W107 im Telegram-Cookie-Alarm — und der startet nur mit Alarm-Chat. Ohne
Chat lief der Standard nie, und nichts sagte es. Seither eigene Schleife,
Zeitplan in `nc/cookiebezug.py`, und **jeder** Bezugsweg geht durch
`holen()`. Wer einen Automaten baut: eigene Schleife, im Deck den nächsten
Lauf zeigen, und prüfen, unter welcher Bedingung er überhaupt gestartet wird.

**Pixelsalat lässt sich nicht wegfiltern, nur vermeiden.** Gemessen in
v4.2-W108 (ffmpeg 6.1): fehlen einer Live-Quelle Pakete mitten im GOP — was
ein CDN einem zu langsam lesenden Client antut —, zerfallen die Bilder bis
zum nächsten Keyframe, und kein Decoder-Schalter (`discardcorrupt`,
`-output_corrupt`) ändert daran ein Bild. Abriss-Resync und B-Frames unter
`+igndts` waren dagegen sauber. Deshalb wählt `nc/lastvorsorge.py` die
Drosselstufe schon beim Start. **Wer eine Ersparnis in die Kostentabelle
schreibt, misst sie vorher** — ungemessen steht dort 1,0.

**`globals()` in einem ausgelagerten Modul ist der Namensraum DIESES
Moduls.** W4 hat das für `bot.py` gefunden — und `discordbot.py` las den
Telegram-Bot seit W15 trotzdem so: der Stern-Highlight-Push nach Telegram
endete immer still. Was ein ausgelagerter Teil vom Bot braucht, kommt über
den Kontext, und ein Wert, der erst später entsteht, als **Getter**
(v4.2-W109, `bot_app_holen`). Ebenso: **Befehle stehen in `nc/befehle.py`**,
nirgends sonst — wer einen Befehl hinzufügt, trägt ihn dort ein, und Telegram,
Discord, `/help` und das Telegram-Menü folgen von selbst.

**Eine Bedingung, die per Vorgabe nie wahr ist, schaltet ein Feature ab —
lautlos.** Das installierte llama.cpp lief bis v4.2-W110 nie: der Bot fragte es
nur bei `AI_PROVIDER=brain`, und die Zeile stand in keiner `.env`. Dazu ein
`get_brain().llm.models()`, das es gar nicht gab (AttributeError still
gefangen), ein Brain-Panel, das `h.ollama.up` las und dadurch **immer**
abbrach, und eine mitgelieferte Unit mit `--embeddings`. Seither entscheidet
`nc/kiwahl.py` an einer Stelle. **Wer ein Feature hinter einen Schalter legt,
prüft, welchen Wert der Schalter auf einer frischen Installation hat.**

**Was die öffentliche Seite gelernt hat, galt nicht für das Deck.** Die Seite
lädt ihre Schriften seit W88 lokal; Deck, Brain-Seite und Overlay holten sie
bis v4.2-W111 weiter bei Google — das Overlay bei **jedem** Restream-Screenshot,
also vom Server aus im Sekundentakt. Seither liefert `nc/routes/schriften.py`
dieselben Dateien aus `website/fonts/`, Name gegen eine feste Liste, ohne
Token (OBS). Dazu zwei Kästen für **eine** Messung zusammengelegt („Host
Resources" neben „Ressourcen", die ✓-Reihe im Ops-Tab neben dem Preflight —
die ✗ bleiben dort, `event_loop` prüft nur dieser Endpunkt).
**Eine Regel, die an einer Oberfläche gilt, gegen alle Oberflächen prüfen.**

**Eine Animation ist eine Aussage, also gehört ihre Logik geprüft.** Das
Lagebild der Übersicht (v4.2-W112) bewegt Wächter und färbt Restreams — WAS
es zeigt, entscheidet `nc/lagebild.py`, nicht das JavaScript. Dabei zweimal
nachgesehen statt geraten: `sentinel` heißt nach Wache, ist aber der
CrowdSec-Wächter, und `uptime` prüft Chat-Verbindungen. Die Zuordnung steht
an den Docstrings, nicht an den Namen.

**Ein gemeinsames Stylesheet teilt auch die Klassennamen.** Beim Umzug der
Website auf ein Designsystem (`website/raum.css`, v4.2-W113) griff die
Kopfleisten-Regel `.bar` plötzlich auf jeden Diagrammbalken der Startseite —
gleicher Name, anderer Zweck — und drückte ihn auf 0 px. Kein Fehler, keine
Konsolenzeile, nur leere Diagramme. Gefunden hat es das Messen im Browser
(`getBoundingClientRect`), nicht das Lesen. Gemeinsame Regeln deshalb immer
mit Kontext (`header .bar`), und nach einem Umbau die Seite **mit echten
Daten** rendern — ohne `stats.json` war der Fehler unsichtbar.

**Eine id schlägt die Klasse — auch in der Media-Query für das Handy.** Seit
W208 trugen `#pnl_ov_update` und `#pnl_ov_stats` ihre Spaltenzahl per id, und
die einspaltige Regel `.ls-raster>.ls-feld` darunter verlor. Es entstanden
implizite Spalten, und jedes Panel danach war **2 px** breit: die Übersicht
war auf dem Handy ab dem Software-Stand leer, das Stream-Archiv inklusive.
Aufgefallen ist es erst in v5.15 beim Rendern bei 390 px, wieder über
`getBoundingClientRect` — kein Fehler, keine Konsolenzeile. Seither prüft der
v5.15-Vertrag, dass jede id mit Spaltenzahl in der schmalen Regel steht.
**Nach jeder Änderung an der Übersicht auch die schmale Breite rendern.**

**Der Betrieb läuft auf MariaDB** (`DB_BACKEND=mariadb`, seit 11/2026), und
seit v5.3.1 (W194) richtet der Installer sie bei **neuen** Installationen als
Vorgabe ein. Die Vorgabe **im Code** (`bot.py`: `DB_BACKEND=sqlite`) bleibt
bewusst: eine bestehende SQLite-Installation ohne Eintrag stünde nach einem
Update sonst vor einer leeren MariaDB — das sah in W143 aus wie verlorene
Daten. Umgestellt wird eine bestehende Installation nur durch `update.sh
--mariadb` mit Nachzählen. Wer am Datenbankpfad etwas verbessert, misst
zuerst unter MariaDB. v5.2.0 hat das
nicht getan: der Verbindungsvorrat sparte unter SQLite 178 µs je Zugriff und
unter MariaDB nichts, weil `db_conn()` dort einen eigenen Pool nimmt. Erst
v5.2.1 (W192) hat den MariaDB-Pfad gemessen (233 → ~130 µs) — gegen einen
echten Server, nicht gegen die Attrappe, die der Vertrag benutzt.

**Ein Vertrag, der übersprungen wird, prüft nichts — auch nicht lokal.** Der
W170-Vertrag fährt einen echten Chromium, aber nur, wenn `chromium` oder
`google-chrome` im PATH liegt; sonst druckt er eine Zeile und ist grün. Beim
Umbau auf den geteilten Browser (v5.3-W193) wäre er damit auf der
Arbeitsmaschine nie gelaufen. Vor einem Umbau an `nc/overlaybrowser.py`
deshalb nachsehen, ob die Zeile „kein Chromium — echter Lauf übersprungen"
erscheint. Auf den GitHub-Runnern ist Chrome installiert.

**„Vorübergehend“ ist eine Aussage — eine falsche verschluckt den Fehler.**
Das Deck zeigt eine 503 mit `transient:true` nicht an (B86), und für die
Sekunden, in denen der Bot-Loop hochfährt, ist das richtig. Restream- und
Kick-Start machten daraus aber **jeden** `RuntimeError`, und zwei Routen fingen
`RuntimeError` vor `Exception`: ein Programmfehler sah im Deck aus wie Warten.
Seit v5.26 steht `transient` nur unter `if _loop_not_ready(e)`, und
`_test_v526_transient_ehrlich` prüft das im Syntaxbaum an jeder 503 in
`bot.py` und `nc/routes/`. **Wer eine Antwort als vorübergehend markiert,
prüft den einen Grund, der es ist — nicht die Ausnahmeklasse, in der er
steckt.** Und `_log_5xx` schreibt transiente 503 auf INFO: ein ERROR-Log, das
nach jedem Neustart rot ist, erzieht zum Wegsehen (W85).

**Ein Test, der nur ohne Netz grün ist, prüft die Umgebung.**
`brain/test_m6.py` erwartete seit B120, dass bei totem llama.cpp nichts
antwortet — die Vorgabekette nimmt seither die Cloud-Reserve. Grün war er nur,
wenn `nc.freeai` keine Base erreichte, und weil die CI Netz hat, stand er dort
„bewusst außen vor“. Seit v5.26 ersetzt eine Attrappe die Reserve, die CI fährt
ihn, und ein Vertrag hält jede `brain/test_*.py` in `ci.yml` fest.

**Dauerhafte Arbeiter, nicht Bibliotheken im Bot.** yt-dlp und Piper laufen
seit v5.3-W193 als eigene Prozesse mit Zeilenprotokoll (`nc/ytdlpdienst.py`,
`nc/piperdienst.py`), nicht als Import im Bot: was hängt, muss abschießbar
bleiben, und einen Thread beendet man nicht. Jeder Arbeiter hat einen
Einzelaufruf als Rückweg, und der yt-dlp-Arbeiter läuft nur bei gleicher
Fassung wie das Programm im PATH — sonst hätte `yt-dlp -U` keine Wirkung.
Seit v5.16 teilen sich neue Arbeiter **eine** Hülle (`nc/arbeiterdienst.py`,
Parakeet und Kokoro): Start im Hintergrund, der erste Aufruf bekommt den
alten Weg statt zu warten; nur ein **Zeitlimit** ist kein Ersatz — dann ist
die Box voll, und den alten Weg zusätzlich zu laden machte es schlimmer.

**Ein Installer, den das Update aufruft, entscheidet bei jedem Update neu.**
`update.sh` ruft `tools/ikllama.sh` jedes Mal. Die erste Fassung der
Profilwahl (v5.16) entschied am RAM allein — mit 64 GB und dem 14B auf der
Platte hätte das nächste Update ungefragt 22 GB nachgeladen und den Dienst
umgestellt. Seither gewinnt, was schon liegt, vor dem RAM; ausdrücklich
gewählt gewinnt vor beidem. Und die RAM-Rechnung hängt an der Datei, die
**wirklich** geladen wird: der Quant-Rückfall tauscht die Datei, und die
MoE-Rechnung blieb stehen — gefangen hat das der W181-Vertrag (6G statt 7G).

**Eine Anzeige, die eine Messung einem Namen zuschreibt, muss den richtigen
nennen.** Das Deck zeigte den Echtzeitfaktor fest unter „Whisper · Modell
base" — mit Parakeet hätte es ihn dem Modell zugeschrieben, das gar nicht
lief. `nc.parakeetdienst.anzeige()` nennt die Engine, die zuletzt gerechnet
hat.

**Eine Kostenrechnung aus der Referenz ist keine Messung.** v5.16 stellte den
YouTube-Chat auf `streamList` um, „5 Einheiten je Verbindung, nicht je
Nachricht“, so steht es in der Referenz. Was dort nicht steht: YouTube schließt
jede Verbindung nach rund 10 s (Issue Tracker 476293143, von Google bestätigt).
Die erste Fassung hielt diesen Rhythmus für einen Defekt und fiel nach drei
ruhigen Verbindungen eine Stunde lang auf die Abfrage, also auf die teurere der
beiden. Gefunden hat das ein Review, kein Vertrag: der Vertrag rechnete mit 60 s
als gewöhnlicher Verbindungsdauer. Ungedrosselt sind es rund 1.800 Einheiten je
Stunde, bei 24/7 nach gut fünf Stunden leer. Seither verteilt `warte_s()` das
Restkontingent bis Mitternacht Pazifik. **Wer eine fremde Schnittstelle wegen
ihrer Kosten einbaut, sucht ihr Verhalten im Betrieb (Issue Tracker, Foren),
nicht nur in der Referenz.**

**Ein Kommentar über die Umgebung ist kein Beweis über die Umgebung.**
Installer und `update.sh` schrieben, `.venv/bin` stehe im PATH des Dienstes
vorn. Die Unit setzt keinen PATH, `bot.py` hat ihn nie angefasst, und beim
Betreiber hieß die venv `venv/` — es lief ein acht Monate altes yt-dlp aus dem
apt-Paket, und jedes Live hieß „not currently live" (v5.4-W195). Seither stellt
`nc/werkzeugpfad.py` das Verzeichnis von `sys.executable` vor, und eine
Schleife meldet Alter und fehlendes curl_cffi. Dieselbe Welle: der Bot liest
`tiktok_cookies.txt` (fest in `bot.py`), die erste Messung am Server ging gegen
ein liegengebliebenes `cookies.txt`. **Vor jeder Messung am Server nachsehen,
welche Datei und welches Programm der Dienst wirklich benutzt.**

**Ein Feature, das „bevorzugt" läuft, läuft vielleicht nie.** AZRAEL fragte
seit W110 „lokal zuerst" — und landete trotzdem fast immer in der Cloud:
Claude ging vor, der eine Rechenplatz wies jeden zweiten Aufrufer sofort ab,
die Zeitlimits (25/75 s) lagen unter dem Einlesen der Persona (gemessen 7,8
Token/s), und der Wechsel stand auf `log.debug`. Dazu fehlte die Persona im
Hauptweg ganz. Seit v5.5-W196 entscheidet `AZRAEL_LLM`, und `/healthz` zählt,
wer wirklich antwortet. **Wer eine Bevorzugung einbaut, zählt, wie oft sie
greift — sonst ist sie eine Behauptung.**

**Ein Schema, das nur SQLite gesehen hat, ist für MariaDB ungeprüft.**
`DB_BACKEND=mariadb` stand seit v4.0 in der Doku, und kein Start hätte es
überstanden: `lines` und `trigger` sind in MariaDB reserviert (1064), neun
indizierte Spalten waren TEXT (1071), zwei Upserts sprachen `ON CONFLICT`.
Aufgefallen ist es erst in v4.2-W143, beim ersten Umzug gegen einen echten
Server — der Installer hatte bis dahin auf eine **leere** MariaDB
umgeschaltet, und das sah aus wie verlorene Daten, nicht wie ein Fehler.
Seither schneidet ein Vertrag das MariaDB-Schema ohne Server mit, Upserts
gehen durch `nc/sqldialekt.py`, und umgezogen wird nur mit Nachzählen
(`nc/mariadbumzug.py`): die `.env` wird erst umgestellt, wenn jede Tabelle
stimmt.

**„Alles im Deck einstellbar" hat eine Grenze, und die steht im Code.** Seit
v4.2-W145 setzt das Deck Umgebungsvariablen über die Tabelle `einstellungen`
(`nc/einstellungen.py`), geladen direkt nach `load_dotenv()` — Deck › `.env` ›
Vorgabe. Nicht setzbar ist, was Code, Befehle, Pfade, den Deck-Zugang oder die
Datenbank-Verbindung bestimmt: `UPDATE_REPO` aus dem Deck hiesse fremden Code
einspielen, `TRUSTED_PROXIES` jede Anfrage als Loopback ohne Anmeldung. Ein
solcher Eintrag in der Tabelle wird ignoriert und gemeldet. **Wer eine neue
Variable dieser Art einführt, benennt sie nach den Schutzregeln** (`*_CMD`,
`*_BIN`, `*_DIR`, `*_PATH`, `UPDATE_*`) oder trägt sie in `SCHUTZ_EXAKT` ein.
Geheimes erkennt `geheim()` an Namensteilen, nicht an Teilzeichenketten — die
erste Fassung übersah `KICK_STREAM_KEY_BACKUP` und versteckte den Schalter
`COOKIE_AUTO_FETCH`.

**Eingerichtet ist nicht gelesen.** Bis v4.2-W144 richtete
`tools/observability.sh` Prometheus und Grafana ein — und dann sah niemand
hin: das Dashboard zeigte 32 von 52 Messwerten, `/metrics` kannte die Hälfte
dessen nicht, was `/healthz` wusste, Grafana blieb auf admin/admin, und wo
beides lauscht, stand in keiner `.env`. Seither hält ein Vertrag jeden
Messwert gegen ein Panel, Zustände gehen als 0/1 je Wert nach Prometheus
(`nc.kennzahlen.einwertig` — eine Reihe, die nur im Fehlerfall existiert,
sieht aus wie ein Bot, der nichts meldet), und das Deck fragt Prometheus
selbst, ob es den Bot abfragt. **`.env` schreibt nur `nc/envdatei.py`** —
Sicherung, Rechte, Besitzer, atomar, kein Zeilenumbruch im Wert.

**Lesen mit Vorgabe, dann zurückschreiben, ist bei gesperrter Datenbank ein
Löschbefehl.** `nc.cfgstore.get()` liefert bei einem Fehler die Vorgabe — für
eine Anzeige richtig. Wer damit eine Liste liest, einen Eintrag anhängt und
zurückschreibt, macht aus einem gesperrten SQLite (Alltag bei laufendem
Recorder) „alle anderen Einträge weg". W198 hat das für die MCP-Server
behoben; W199 fand sieben weitere Stellen daneben (Zeitpläne, Marketing,
News, Co-Host, Highlight-Radar, Signalton). Seither gibt es **eine** Stelle:
`nc/cfgstore.aendern()` — streng gelesen, Form geprüft, unter Sperre
geschrieben. Wer `app_config` ändert, geht darüber. **Ist eine Klasse an
einer Stelle behoben, steht sie meistens daneben — suchen, bevor die Welle
schließt.**

**Ein Upload aus dem Deck geht nicht über `apiPost()`.** Der Helfer verpackt
jeden Körper als JSON — ein `FormData` käme als `{}` an, und der Server lehnte
jedes Bild als „keine Datei" ab, ohne dass im Deck etwas falsch aussähe. Uploads
laufen über `fetch(…, {body: fd})` (Pausenbild, DB-Import). Und `send_file()`
löst einen **relativen** Pfad gegen den Ordner der App auf, nicht gegen das
Arbeitsverzeichnis: `RECORDINGS_DIR` ist relativ, die Vorschau wäre 404,
während der Füller dasselbe Bild sendet. Beides hält der v5.13-Vertrag fest
(`_test_v513_pausenbild_deck`); die erste Fassung der abspath-Prüfung ist dabei
entwischt, weil sie nur einen schon absoluten Ablageort sah.

**Was der Extraktor nicht findet, meldet `--check` auch nicht als fehlend.**
Die Ansichten des Decks entstehen als mehrzeiliges `` root.innerHTML=`…` ``,
und bis v5.25 las der Extraktor Template-Literale nur einzeilig: 647 Texte
blieben in der englischen Oberfläche deutsch, bei „fehlend: 0". Seither
zerlegt `template_literale()` sie vollständig (verschachtelte `${…}`, Regex,
Kommentare, Escapes), statischer Text mit Platzhalter wird zum Muster mit
`{0}`. Zwei Regeln bleiben: ein Textknoten, der zur Laufzeit aus Wert und
Wort entsteht (`${n} Läufe · ${m} Befunde`), ist für den Übersetzer im Browser
**ein** Knoten und braucht `${T('…')}` je Wort. Und Englisch mit Absicht
(Panel-Kennungen, Namen, Befehle) gehört in `_KEIN_TEXT` — eine Übersetzung,
die wörtlich dem Schlüssel gleicht, lässt der W6-Vertrag nicht durch. Die
Liste ist aber auf unter 80 gedeckelt (W28): eine Kennung im Markup
(Browsername, Log-Stufe, `ffmpeg`) bekommt deshalb `data-i18n-skip` an der
Quelle — der Browser lässt sie dann aus, und der Extraktor auch.

**Ein Register, das nie vergisst, meldet die Vergangenheit.** Der Selbsttest
stand am 03.12. auf „kaputt", weil `_LOOP_FEHLER` einen einzigen Kick-Timeout
von vor 18 Stunden hielt — kein Erfolgsweg setzte ihn zurück. Seit v5.13.1
zählt der letzte Fehler (`nc/schleifenlage.py`: frisch rot, bis 24 h gelb,
dann nichts). **Wer einen Fehlerzustand speichert, speichert auch, wann er
zuletzt zutraf.**

**Ein Vorrang, den die Quelle nicht setzt, gilt nicht.** W196 baute Vorrang und
Reserve für Gespräche — aber `react()` schickte jede Antwort als „reaktion",
auch die an den Zuschauer, der AZRAEL anspricht. Die Live-Kommentare (rund 140
je Stunde) brauchten den Deckel auf, und im Chat antwortete AZRAEL niemandem
mehr. Seit v5.13.1 sagt der Aufrufer, wofür er fragt (`react(..., zweck=)`).

**Eine Figur, die nur der Sender zeichnet, verschwindet mit der Drossel.** In
der Pause ist AZRAEL der Inhalt; der Sender nimmt ihn ab Drossel-Stufe 4 aus dem
Bild, und auf einer ausgelasteten Box startete jede Sendung auf Stufe 5. Seit
v5.13.1 zeichnet ihn der Füller selbst (`nc/restreamcmd.fueller`,
`nc/fifoschreiber.py`).

**Eine Haltezeit ist kein Ton.** Bis v5.16 lief AZRAELs Sprechschleife, solange
die Reaktion als frisch galt (`RESTREAM_REACT_HOLD`) — der Kiefer bewegte sich
auch in Pausen und nach dem letzten Wort. Seit v5.17 hängt der Mund am Pegel
dessen, was der TTS-Feeder wirklich in die FIFO schreibt (`nc/mundpegel.py`),
ohne Stimme am Text. Zwei Feinheiten: Signal- und Testton laufen durch dieselbe
Schlange und sind als `Signalton` markiert — die Markierung muss **vor** dem
ersten Schnitt gelesen werden, `buf[:n]` ist wieder schlichtes `bytes`. Und Ruhe
und Mund teilen sich die Zeitachse: ein Zähler, der bei jedem Wechsel auf null
springt, lässt die Figur bei jeder Silbe zucken. **Wer eine Bewegung an ein
Signal hängt, nimmt das Signal, das man hört — nicht die Uhr daneben.**

**Ein Unterschiedsbild ist kein Mundbild.** Das 3D-Mundblatt (v5.18) nahm
zuerst jeden Pixel als Mund, der sich zwischen offenem und geschlossenem Kiefer
um mehr als null unterschied. Beim 2D-Generator war das richtig, dort ändert
sich nur der Mund. Ein gerenderter Kopf wirft aber Schatten, und die
Schattenkarten tasten jede Änderung ab: Rechteck 350×345, Blatt 7 MB, im
Feeder rund 43 MB Kacheln. Kein Vertrag war rot, die Kacheln passten ja.
Seither kommt der Bereich aus der Geometrie (`_mund_kasten()`: die Ecken, die
das Morph-Ziel bewegt, durch dieselbe Projektion wie das Bild), nicht aus dem
Unterschied — 114×93 und 901 KB. **Wer eine Schwelle aus einem Werkzeug übernimmt, prüft, ob die
Eingabe dieselbe Art Bild ist.**

Dieselbe Welle: drei Meldungen des Feeders nannten als Abhilfe fest den
2D-Generator, auch die im Fehlerpfad, den die Durchsicht übersehen hatte —
gefunden hat sie der Vertrag, der den Funktionsrumpf nach dem festen Namen
absucht. **Eine Abhilfe ist eine Aussage über die Lage; ändert sich die Lage
per Schalter, muss die Abhilfe dem Schalter folgen.**

**Ein Pflichtkatalog aus der Ausgabe des Generators sperrt den Rückweg.** Der
Figur-Knopf (v5.19) prüfte in der ersten Fassung vor dem Wechsel alle fünf
Dateien, die ein Generator schreibt. Die ausgelieferte 2D-Figur hat aber keine
AFK-Schleife (W62: sie entsteht erst beim nächsten Generatorlauf) — von 3D
zurück nach 2D wäre also jeder Klick mit 409 abgelehnt worden. Gefunden hat
das der Vertrag gegen den **echten** Bestand, nicht gegen eine vollständige
Attrappe. Pflicht ist seither nur, was keinen Rückfall hat
(`nc.avatarfigur.PFLICHT`); der Rest wird genannt, nicht verlangt. **Wer eine
Vorbedingung prüft, prüft sie gegen das, was wirklich ausgeliefert wird.**

Dieselbe Welle: der Wechsel tauscht den **Inhalt**, nicht den Kanal. Der
Feeder schreibt rohes RGBA in eine FIFO, die der laufende ffmpeg liest — ein
Feeder-Neustart legt sie neu an und beendet die Sendung. Der neue Bildsatz
wird deshalb im laufenden Writer zwischen zwei Bildern eingesetzt
(`zug["neu"]`), und der Füller startet nur dort neu, wo kein getauschter
Pausen-Feeder die Figur schon trägt.

**`get_json(silent=True) or {}` lässt eine Liste durch.** Eine Liste ist wahr,
also bleibt sie stehen, und die Route stirbt an `.get`. Ein Fuzzer über alle
schreibenden Routen fand in v5.20 74 solche Fälle, je 500 mit ERROR-Zeile.
Dazu die leisere Hälfte: der schnelle JSON-Leser des Decks (bis v5.24 orjson,
seither `nc/jsonsicher.py`) verwirft `NaN`, `Infinity` und `1e400`;
`get_json(silent=True)` liefert dann `None`, `or {}` macht daraus `{}`, und die
Route läuft mit **leerem Körper** weiter — die Ruhezeiten speicherten so still
ihre Vorgaben. Seither steht ein Riegel vor jeder schreibenden Route
(`_koerper_guard`, `nc/koerper.py`): kein Objekt, kein lesbares JSON
(Rohdaten da, aber `None`) oder nicht endlich → 400 mit Grund. Felder liest
`nc.koerper.text/ganzzahl/zahl/textliste` streng, `FeldFalsch` ist 400 mit
Feldname, und ein Vertrag sperrt im Syntaxbaum jede str-Methode und jeden
Slice auf einem rohen Körperfeld. Die Lesestelle gehört **vor** das `try`:
ein `except Exception` darunter macht aus dem 400 ein 500. `TypeError` und
`AttributeError` bleiben absichtlich 500 — das sind Fehler im Code, nicht in
der Eingabe.

**Kein Wert ist kein 0.** Die Regel-Retention las `"abc"` und ein leeres Feld
als 0 Tage — „ohne Altersgrenze" —, und „Anwenden" hätte jede nicht markierte
Aufnahme gelöscht. Dazu rechnete apply die Regel neu und löschte, was sie
*jetzt* traf, nicht was die Vorschau gezeigt hatte. Seither liest
`nc.archive.retention_regel()` streng, eine Regel ohne Filter wird abgelehnt,
und apply verlangt die bestätigte Anzahl (`erwartet`): mehr Treffer → 409,
nichts gelöscht. Es ist W91 eine Ebene höher — bestätigt ist die Zahl, die
der Betreiber gesehen hat. Und `str.isdigit()` prüft keine Zahl:
`"²".isdigit()` ist wahr, `int("²")` wirft.

**Ein Vertrag, der eine Lücke im Riegel finden soll, darf nicht davon leben,
dass es keine gibt.** Die erste Fassung des v5.20-Rauchtests schickte
NaN-Körper an **jede echte** schreibende Route, in der Annahme, der Riegel
halte sie auf. Er hielt sie nicht — genau das war der Befund, orjson machte
daraus `{}` —, und `/api/update/start` lief mit leerem Körper: 22 Dateien im
Arbeitsbaum wurden durch den Stand von `main` ersetzt, `.nc_update.json` und
`backups/` angelegt. Gerettet aus der ZIP-Sicherung, die der Updater selbst
schreibt. Seither prüft der Rauchtest den Riegel über alle schreibenden Regeln
mit **Attrappen** an Stelle der Views (`view_functions`, im `finally`
zurückgesetzt) und belegt mit einem Gegentest, dass gültige Körper die
Attrappe erreichen. Wer eine Route wirklich aufruft, ruft sie einzeln und mit
Absicht auf.

**Nach dem Aufräumen schrieb ein später Thread ins Repo.**
`pruefhilfen.aufraeumen()` wechselte zurück ins Startverzeichnis, und die
Wächter-Threads aus dem Import von `bot.py` öffneten `tiktok_bot.db` relativ:
nach einem gefallenen Rauchtest lagen `-wal` und `-shm` neben der Datenbank im
Repo — auf dem Server wäre es die echte gewesen. Gefunden hat das eine
Mutationsprobe, die den Riegel abschaltete, kein Vertrag. Seither weicht das
cwd ins Temp-Verzeichnis aus (`_AUSWEICH`), und der Rauchtest führt die
Datenbank absolut. **Ein Prüflauf auf dem Server darf nie neben die echte
Datenbank fallen können.**

**Gelöscht wird nur, was die Vorschau gezeigt hat — an jeder Stelle.** W8
hat das an der Regel-Retention festgemacht (`erwartet`). Daneben standen drei
Löschknöpfe derselben Bauart — Wartungs-Retention, Speicher-Aufräumen,
verwaiste Dateien —, und alle drei rechneten beim Klick neu und nahmen, was
sie *jetzt* trafen. Seit v5.21 schickt das Deck die Liste zurück, die die
Vorschau gezeigt hat (`bestaetigt` als ids bzw. Dateinamen, `namen` bei den
Waisen); der Server löscht die Schnittmenge mit seinen eigenen Kandidaten und
meldet den Rest als `nicht_bestaetigt`. Ohne Liste 400, eine leere Liste
löscht nichts. Namen aus der Anfrage sind nur ein Filter per
Zeichenkettenvergleich, einen Pfad baut daraus niemand (W98). Die
Dauerschleifen rufen ohne Liste: sie folgen ihrer Einstellung, nicht einer
Vorschau. **Ist eine Klasse an einer Stelle behoben, steht sie meistens
daneben** (W199) — hier dreimal.

**Zwei Löschschleifen für dieselbe Tabelle laufen auseinander.** Die
Wartungs-Retention (`nc/retention.py`) und die Regel-Retention
(`_retention_loeschen`) löschten beide Aufnahmen, jede mit eigener Schleife.
Die Regel-Retention hatte alles, was AUF-6, W91 und W149 gelehrt haben:
Pfad-Riegel über `sicherpfad.unter()`, Datei vor Zeile, Commit je Datei,
Abbruch beim ersten Datenbankfehler. Die Wartungs-Retention hatte nichts
davon — `startswith(rec_root)` (ein Symlink nach draußen kam durch), ein
Commit am Ende (ein Fehler in der Mitte verwarf jede Zeile, während die
Dateien schon weg waren) und ein stiller `except`, der eine unlesbare
Datenbank als „0 Treffer“ meldete. Seither gibt es **eine** Schleife,
`nc.retention.loeschen()`, beide rufen sie, und eine unlesbare Datenbank ist
503. Es ist „zwei Listen für denselben Zweck“ (W100), eine Ebene tiefer.

**`<int:…>` hat keine Obergrenze, SQLite schon.** Werkzeugs Konverter nimmt
jede Ziffernfolge; `/download/100000000000000000000` passte auf die Regel und
starb an `WHERE id=?` mit `OverflowError: Python int too large to convert to
SQLite INTEGER` — gemessen bei 33 der 51 Regeln mit `<int:…>`, je 500 mit
ERROR-Zeile. Seit v5.21
setzt `bot.py` einen eigenen `int` (`nc.koerper.int_konverter()`, höchstens
2⁶³−1), und zwar **vor** der ersten Route: Werkzeug bindet den Konverter beim
Anlegen der Regel, danach gesetzt wäre er wirkungslos — der Rauchtest prüft
das über alle 51 Regeln mit `<int:…>`. Dieselbe Grenze gilt für Körperfelder
(`nc.koerper.ganzzahl`, `ganzzahlliste`) und für `clamp_int` ohne eigene
Grenzen. Am teuersten war der Co-Host: `per_15min: 2**64` stand danach in
`app_config`, und jede Antwort der Route starb an orjson („Integer exceeds
64-bit range“), bis jemand die Zeile von Hand löschte. **Wer eine Zahl
speichert, prüft sie vor dem Schreiben, nicht beim nächsten Lesen.** Zum
Testen: roh senden (`data=json.dumps(...)`) — der Testklient schrieb `json=` bis
v5.24 per orjson und konnte 2⁶⁴ gar nicht verschicken. Dieselbe Welle senkte
`stillecheck` 1023 → 1020: die drei stillen Fänge im Co-Host, die „abc“
übergingen.

**`str.isdigit()` ist gesperrt.** W8 hat festgehalten, dass `"²".isdigit()`
wahr ist und `int("²")` wirft; v5.21 fand 38 Aufrufe in 29 Dateien, einen
davon vor jeder Anmeldung: das PIN-Cookie `nc_auth=².x` machte aus jeder
Anfrage eines nicht angemeldeten Clients ein 500. `nc.envnum.ziffern(s,
hoechstens=19)` prüft ASCII-Ziffern, Länge und Wert — 19 Stellen, weil
Discord-Snowflakes und TikTok-Raumkennungen so lang sind und trotzdem unter
2⁶³ liegen. Eine Sperre im Syntaxbaum (`_test_v521_grenze`) hält fest, dass im
Produktionscode kein `isdigit`/`isnumeric`/`isdecimal` mehr steht: **beim
dritten Mal gehört die Klasse gesperrt** (W99).

**Ein Fuzz ohne Ausnahme ist kein Befund, dass alles stimmt.** v5.22 schickte
21 böse Argumentlisten an 29 Telegram-Befehle — 609 Aufrufe, keine Ausnahme,
kein stummer Befehl. Der Fehler lag in einer Antwort, die *freundlich* war:
`/track -1` meldete „TRACKING AKTIV“, `/bulkadd` nahm `x` und 40 Ziffern an.
Für einen Fuzzer ist eine Erfolgsmeldung grün. `clean_username` macht aus einer
URL einen Namen und prüft sonst nichts; ob ein Name ein TikTok-Handle sein
*kann*, sagt `is_valid_tiktok_username` (2–24 Zeichen aus `[A-Za-z0-9_.]`, kein
Punkt am Ende) — und das prüfte nur `/track_exact`. Die Regel steht seither an
der Stelle, die schreibt: `add_tracking` wirft `ValueError`,
`bulk_add_trackings` sortiert aus, und die drei Befehle sagen es vorher mit
derselben Meldung. **Wer einen Fuzzer auswertet, liest die Antworten, nicht
nur die Ausnahmen.**

Dieselbe Welle: eine Grenze, die die Gegenseite setzt, gehört in die Signatur.
Discord nimmt höchstens 28 Tage Timeout; `minutes: int` nahm jede Zahl, und der
Fehler kam erst nach dem Absenden. `app_commands.Range[int, 1, …]` lässt den
Discord-Client schon bei der Eingabe prüfen; die Klemme im Rumpf bleibt als
zweite Linie. (Hier stand bis v5.44 „Text mit Markup gehört außerhalb von `t()`“. Seit
v5.44.1 nimmt der Extraktor auch Literale mit `<code>`; s. „In `t()` steht der ganze Satz“.)

**Eine Attrappe, die alles annimmt, findet nichts.** Der erste Discord-Fuzz
(v5.23, 41 eigene Befehle, 1196 Aufrufe) war auf Attrappen gebaut, die jede
Nachricht, jeden Namen und jede Rolle nahmen — und meldete keine Ausnahme und
keinen stummen Befehl. Erst Attrappen, die ablehnen wie Discord (2000 Zeichen
je Nachricht, Embed-Titel 256, Feld 1024, gesamt 6000, Kanal- und Rollennamen
1–100, Audit-Grund 512, @everyone und Integrationsrollen nicht vergebbar),
zeigten siebzehn Befehle, die etwas Falsches sagten. Die teuerste Klasse war
**Tat vor Antwort**: `/kick`, `/ban` und `/warn` handelten, und erst die
Bestätigung scheiterte an den 2000 Zeichen — der Moderator las „Fehler“ und
hatte gerade jemanden gebannt. Die zweite war **Speichern vor Prüfen**: ein
langer `/warn`-Grund lag danach in der Datenbank, und `/warnings` war für
dieses Mitglied dauerhaft kaputt; `/event` schrieb erst, dann scheiterte der
Embed. Geprüft wird deshalb **vor** der ersten Wirkung
(`nc/discordeingabe.py`), und ein Vertrag hält jede dieser Grenzen gegen die
ablehnenden Attrappen. **Wer eine Gegenseite nachbaut, baut ihre Ablehnungen
mit — sonst prüft der Vertrag nur, dass Python läuft.**

Dieselbe Welle: drei Registrierfunktionen in `discordbot.py` rutschten mit den
Prüfungen über die 100er-Stufe (W72-Vertrag und Monolith-Sperre fielen zu
Recht).
Geteilt statt gehoben: `_reg_verwarnungen`, `_reg_folgen`, `_reg_events`.

**Wer einen strengeren Leser zurücknimmt, muss seine Strenge mitnehmen.** Am
10.12.2026 wurden drei Lücken in orjson öffentlich (PYSEC-2026-4403/-4405/-4406:
Use-after-free und ein prozessweiter Schlüsselcache in `loads()`, ein
Pufferüberlauf in `dumps()`), alle Fassungen bis 3.13.0, kein Fix. Das Deck las
damit jeden fremden Körper, und discord.py nahm orjson **von selbst**, sobald es
installiert war — jede Gateway-Nachricht. Seit v5.24 läuft beides über die
Standardbibliothek (`nc/jsonsicher.py`), auch wenn orjson installiert ist.

Der Tausch allein wäre eine stille Lockerung gewesen: orjson hat beim Lesen mehr
abgelehnt als `json`, und W8 und W9 haben sich darauf verlassen. Gemessen,
nicht vermutet: `json.loads` nimmt `NaN`, `1e400` (als `inf`), einzelne
Surrogate (`"\ud800"` — Text, der sich nicht als UTF-8 schreiben lässt, der 500
käme erst in der Datenbank) und an Bytes sogar UTF-16; zu tiefe Verschachtelung
ist bis 3.13 ein `RecursionError`, den `get_json(silent=True)` nicht fängt — und
**ab 3.14 gar kein Fehler mehr**: die Grenze hängt dort am C-Stack, nicht am
Rekursionslimit, und 30 000 Ebenen gehen durch. Gefunden hat das die CI unter
3.14, nicht der Lauf unter 3.13; seither gilt eine feste Grenze von 1024 Ebenen
wie bei orjson (`TIEFE_MAX`). Jede dieser
Ablehnungen steht jetzt in `loads()` und ist ein `ValueError`. **Wer eine
Grenze dem Interpreter überlässt, prüft sie unter jeder Fassung, die die CI
fährt.** Und in der
Gegenrichtung schrieb orjson `NaN` als `null` und `datetime` als ISO 8601 —
`json` schreibt `NaN` (kein JSON, der Browser bricht ab) und kennt `datetime`
gar nicht. Kosten: rund dreimal langsamer, eine Antwort mit 480 KB 3,7 statt
1,1 ms.

**Und die Update-Funktion führt kein pip aus.** Eine angehobene Grenze in
`requirements.txt` erreicht den Server damit nie — filelock 4.2.5 (30 Lücken)
wäre dort für immer liegen geblieben, und orjson ebenso, denn `pip install -r`
entfernt nichts. Seither meldet `nc/paketlage.py` beim Start (ERROR) und im
Selbsttest jedes installierte Paket unter seiner Grenze, mit Befehl, und
`update.sh` entfernt orjson, wenn nichts es verlangt. Eine Sicherheitsgrenze für
ein mitgezogenes Paket steht als `[transitiv]` in `requirements.txt` — ohne
diese Zeile hebt `pip install -r` es nie an. **Wer eine Grenze hebt, prüft, auf
welchem Weg sie den Server erreicht.**

**Und der Befehl dazu muss als der richtige Nutzer laufen.** Der Betreiber hat
die Abhilfe aus v5.24.0 wörtlich ausgeführt: „Permission denied" auf
`filelock-4.2.4.dist-info/` und `orjson-3.13.0.dist-info/`. In der venv des
Dienstnutzers lagen Pakete, die irgendwann als root installiert worden waren —
`update.sh` rief pip als der, der es startet, und `sudo bash tools/update.sh`
stand als Rat im CHANGELOG zu 4.6.1. Lesen geht danach weiter, ändern nur noch
als root, und kein Vertrag merkt es: in der CI gehört alles dem Prüfer. Seit
v5.24.1 läuft jeder pip-Aufruf in `update.sh` über `pip_lauf()` als Eigner des
venv-Ordners, Fremdes darin ist ein eigener Planschritt (`chown -hR`, vor jedem
pip), und die Abhilfe der Paketlage nennt `sudo -H -u <Dienstnutzer>` und den
chown — diesen nur für die venv, nie für `sys.prefix` eines System-Pythons
(`/usr`). **Wer einen Befehl als Abhilfe ausgibt, prüft, als welcher Nutzer er
laufen muss und wem die Dateien gehören, die er ändert.**

**Eine Antwort, die die Gegenseite ablehnt, ist keine Antwort.** Der
Befehls-Fuzz aus v5.22 meldete 609 Aufrufe ohne Befund — gegen eine Attrappe,
die jede Nachricht annahm. Telegram verwirft eine HTML-Nachricht mit einem
losen `<` ganz, und `_safe_send` sagte das auf `warning`: ein Live-Hinweis mit
„<3“ im Titel kam nie an. Seit v5.27 prüft `nc/tghtml.py` wie tdlib
(`parse_html`), und der Push-Weg schickt Abgelehntes als Klartext. Wer HTML an
Telegram baut, maskiert **vor** dem Messen und **nach** dem Schneiden — und
`pre_table` maskiert selbst, also Werte roh übergeben. W11 gilt eine Ebene
tiefer: die Attrappe muss ablehnen, was die Gegenseite ablehnt.

**Die Suiten sahen die Datenbank des Betriebs nie.** v5.28 hat dieselben Daten
in SQLite und MariaDB gelegt und jede Antwort verglichen. Der Export brach unter
MariaDB nach 608 Bytes ab (HTTP 200), weil der Hülle um PyMySQL zwei
Cursor-Namen fehlten, und `brain.db` fehlte in jeder Systemsicherung, weil der
Dump an `DB_BACKEND` hing — dabei ist sie immer SQLite. Eine Attrappe hätte
beides nicht gezeigt. **Wer am Cursor etwas Neues benutzt, ergänzt die Hülle in
`nc/dbwrap.py`; wer etwas an `DB_BACKEND` hängt, fragt, um welche der beiden
Datenbanken es geht;** und eine Zeitgrenze kommt aus `nc.sqlutil.seit_iso()`,
nie aus `datetime('now')` oder `NOW()`. Der erste Fix am Export war übrigens nur
halb — gefunden hat das der zweite Lauf gegen den echten Server.

**Ein Fehlerstatus ist keine Auskunft.** `(await r.json()).get("data") or []`
macht aus einer 429 „nicht live, 0 Zuschauer". Fremde Antworten gehen seit v5.28
durch `nc/fremdantwort.py`: `objekt()` wirft `ApiFehler` mit dem Grund der
Gegenseite, `lesen()` liefert immer ein Wörterbuch, `dauer()` nimmt `expires_in`
auch als `null`. Der Rat dazu hängt am Fehler, nicht an der Funktion: „Zugriff
entziehen und neu verbinden" bei falschem Client-Secret schickt den Betreiber im
Kreis.

**Ein stilles `except` verdeckt auch Code, der nie laufen konnte.** Eine Methode,
die es nicht gab (`llm.alive()`), eine Spalte, die es nicht gab (`detail`,
`tracking_id`), ein Paar, das als Text galt (`freeai.chat()`) — fünf Funktionen,
die seit Wochen „keine KI" oder 0 meldeten. Kein Vertrag fiel, weil jeder das
leere Ergebnis erwartete. Und als die News-Formulierung zum ersten Mal wirklich
erschien, standen ihre Regeln nur im Auftrag an die KI: **wer eine tote Funktion
zum Leben erweckt, prüft, was sie ab jetzt nach außen gibt.**

**Eine Sicherung, die niemand einspielen kann, ist keine.** Seit dem Umzug auf
MariaDB lag im täglichen Archiv ein mysqldump, und kein Werkzeug des Projekts
konnte ihn lesen: `dbwiederher.py` baute nur SQLite-Dateien und sagte „sieht
nicht nach einem Systemarchiv-Dump aus". Aufgefallen ist es beim Nachsehen, was
der Import annimmt — nicht im Betrieb, da wäre es zu spät gewesen. Seit v5.29
baut `nc/mariadbrestore.py` eine neue Datenbank neben der laufenden, und
`test_mariadb.py` fährt Sicherung **und** Rückweg bei jeder Änderung. **Wer den
Speicherort wechselt, prüft den Rückweg mit, nicht nur den Hinweg.** Dabei gilt:
ein Dump mit `USE` oder `CREATE DATABASE` sucht sich seine Datenbank selbst und
liefe in die laufende — er wird abgelehnt.

**Der Import kürzte still.** Der Export schrieb `SET sql_mode=''` in seinen
Kopf, der Import führte es aus: ein Wert über der Spaltenbreite wurde auf 255
Zeichen gekürzt, „ok: true". Und die Einstellung blieb an der Verbindung hängen,
die danach in den Pool ging — der nächste Schreiber war genauso blind. Seither
bestimmt der Import seine Sitzung selbst und stellt sie zurück. **Eine Datei, die
man einliest, darf nicht bestimmen, wie streng sie gelesen wird.**

**Ein Vergleich findet nicht, was auf beiden Seiten gleich falsch ist.** Der
Vergleichslauf in `test_mariadb.py` hält 284 GET-Antworten gegeneinander. Beim
Sortieren kam eine Spalte hinein, die es nicht gibt; ein stilles `except` machte
daraus in beiden Datenbanken dieselbe leere Liste, und der Vergleich war grün.
Seither zählt er jeden SQL-Fehler mit, auch den gefangenen. Rauschen (Uhr, Last)
findet er, indem er SQLite zweimal fährt: was schon dort abweicht, ist kein
Unterschied der Datenbank. Und zwei leere Antworten sind immer gleich: bis v5.38 lag jede
Aufnahme der Saat im Papierkorb (`deleted_at` endet auf `_at`), und Liste, Suche und Archiv
verglichen nichts. `NIE_LEER` nennt seither die Routen, die etwas sagen müssen.

**Was sich nie ändert, wird einmal gezeichnet.** v5.30 hat gemessen, wohin die
Rechenzeit geht, und drei Mal dasselbe gefunden: Arbeit für Bilder, die niemand
sieht. Der Sender zeichnete den festen Rahmen dreißigmal je Sekunde neu, das
Pausenbild lief unter jeder laufenden Quelle mit, und Chromium animierte die
Overlay-Seite durchgehend, obwohl ein Bild je Sekunde geholt wird. Dagegen waren
der Bot im Leerlauf (0,006 Kerne) und die Paketarbeit der Brücke (0,0035) nichts
— beide standen auf der Liste der Vermutungen. **Wer Rechenzeit sparen will,
misst zuerst alle Verbraucher, und zwar alt und neu im Wechsel**: dieselbe
Messung schwankt auf einer geteilten Maschine um 15 %.

**Wer etwas anhält, prüft, was beim Weiterlaufen herauskommt.** Das ruhende
Pausenbild hält an, indem die Brücke seine Leitung nicht mehr liest. Beim
Aufwachen standen dort 64 KB altes Bild, acht Sekunden, und kamen auf einen
Schlag: der Strom lief der Uhr voraus (33,3 s Bild in 30,6 s), und jeder Wechsel
legte nach. Seither wird der Rest verworfen (`REST_VERWERFEN_S`). Und `-re` holt
eine Pause in einem Schwall nach, der `realtime`-Filter nicht — deshalb trägt ihn
jeder Füller. Bemerkt hat das nur ein Lauf mit der echten Brücke.

**ffmpegs `scale` rechnet seine Zielgröße einmal.** Hinter der Sendebrücke läuft
der Sender mit `-reinit_filter 0` weiter, wenn die Quelle wechselt; ohne
`eval=frame` presst er ein Querformat in die Maße des Hochformats davor. Das war
in allen drei Layouts so, seit es die Brücke gibt, und kein Vertrag sah es: jeder
fuhr mit einer Quelle. Studio trägt seither `eval=frame`, HTML- und Text-Layout
eine feste Fläche (`nc.ffmpeg_filters.leinwand`). **Was wechseln kann, wird im
Vertrag gewechselt.**

**Ein Vertrag, der Zeit misst, nimmt die Uhr des Gemessenen.** Der Schrittbetrieb
des Overlay-Browsers war in v5.30 lokal immer grün und fiel in sechs CI-Jobs: der
Vertrag verglich die Bewegung mit `time.monotonic()` **nach** dem
Bild, und auf einem langsamen Rechner lagen 0,3 s dazwischen. Eine größere
Toleranz hätte nur weniger geprüft. Jetzt sagt die Seite selbst, wann sie weiterging;
Toleranz 1 statt 25 px, und die Last ist egal. Einen Lauf später dasselbe am
W170-Vertrag: „kein Neustart binnen 30 s" fiel, weil der Rechner länger brauchte. Dazu die zweite Lehre: **der Lauf auf
`main` nach dem Merge ist auch einer** — er war rot, und niemand sah hin.

**Suchtext wird vor dem Speichern gleich gemacht, nicht beim Vergleichen.** Beide
Datenbanken vergleichen bytegenau, und `LOWER()` kennt in SQLite nur ASCII:
„ärger“ fand dort kein „Ärger“, unter MariaDB schon. Seit v5.31 geht jeder Text
durch `nc.volltext.falten()` und jedes LIKE durch `muster()` mit `ESCAPE '!'` —
`_` steht in jedem zweiten TikTok-Namen und war ein Platzhalter. Gefunden hat den
Unterschied der Vergleichslauf in `test_mariadb.py`, sobald er Routen **mit
Frage** aufrief (`FRAGEN`); ohne Parameter war `/api/search` immer leer und damit
immer gleich. **Eine neue Route mit Parametern gehört dort hinein.** Einen
Volltextindex gibt es mit Absicht nicht: gemessen kostet er mehr, als er spart
(Kopf von `nc/volltext.py`).

**Wer Text zu einer Aufnahme speichert, löscht ihn mit ihr.** Die Transkripte des
Archivs überlebten ihre Aufnahme seit es sie gibt. Seither nimmt
`nc.volltext.entfernen()` alles mit, gerufen aus der einen Löschschleife
(`nc.retention.loeschen`); eine neue Tabelle je Aufnahme kommt dort dazu.

**Ein Browser springt in einer fragmentierten Datei nicht.** Frische Aufnahmen
sind fragmentiert (sie überstehen damit einen Absturz), und ihnen fehlt das
Verzeichnis: `/download/7#t=5400` lädt alles bis dorthin, bei 2 GB durch den
Tunnel minutenlang. `nc/ausschnitt.py` kopiert 90 Sekunden heraus (0,4 s).

**Hinter dem Ende einer Datei liefert ffmpeg trotzdem ein Bild.** `-ss 9000` auf
eine Aufnahme von zehn Minuten springt auf den letzten Keyframe und schreibt zwei
Sekunden Schluss, mit rc 0. Das Deck zeigte sie als die gesuchte Stelle, und als
Clip (v5.32) wären sie in die Gruppe gegangen. `duration_secs` hilft nicht, das ist
die Wanduhr, und die läuft auch, während der Stream steht. **Wer an einer Stelle
schneidet, fragt die Datei, wie lang sie ist** (`nc.ausschnitt._laenge`).

**`message_thread_id` ist kein Thema.** In einer Gruppe ohne Themen trägt sie jede
Antwort auf eine Nachricht, und beim Senden gilt der Parameter nur für Foren. Nur
mit `is_topic_message` ist es das Thema, in dem gefragt wurde.

**Eine grüne CI sagt nichts über den Rechner, auf dem es laufen soll.** Dort fehlt
ein Paket, oder es ist zu alt, und die Update-Funktion führt kein pip aus. Seit
v5.33 startet der neue Stand vor dem Einspielen zur Probe, mit dem Python des
laufenden Bots (`nc/probestart.py`). Nur ein **Beweis** hält auf: Zeitlimit,
fehlender Platz und ein Fehler, den auch der laufende Stand zeigt, tun es nicht,
sonst sperrte eine volle Box jedes Update aus. Und die Kehrseite: scheiterte die
Probe am gesunden Stand, prüfte sie nie wieder etwas, ohne es zu sagen. Deshalb
fährt die CI sie gegen sich selbst (Job „Produktionsstand"). **Wer dem Bot einen
neuen Import auf Modul-Ebene gibt, sieht dort, ob er ohne Netz und ohne `.env`
startet.**

**Schreiben und Einsetzen sind zwei Schritte.** Alles bereitlegen (`.ncnew`), den
Merker mit dem Rückweg setzen, dann umbenennen — umbenennen braucht keinen Platz.
Bis v5.32 ließ eine volle Platte einen gemischten Bestand zurück, und das halbe
Backup war das neueste, also das, was „Zurückrollen" nahm. **Der Rückweg ist nicht
„das neueste Backup", sondern das zum laufenden Stand** (`rueckweg()`).

**`OnFailure=` feuert bei jedem Versuch, nicht nur am Ende.** Mit `Restart=always`
ruft systemd 255 den Melder nach jedem gescheiterten Start (gemessen, nicht der
Doku entnommen): eine Nachricht alle zehn Sekunden. Ein Merker mit Uhrzeiten
drosselt das — und liest sich selbst streng: eine halbe Zeile oder eine Zeit aus
der Zukunft ist ein neuer Vorfall, sonst schwiege die Meldung. Vermerkt wird erst
nach der Zustellung: die erste Fassung tat es davor, und ein kurzer Netzausfall
hätte eine halbe Stunde Stille gekostet (gefunden in der Review). **Eine Drossel
zählt, was ankam, nicht was versucht wurde.**

**Beim Stopp entscheidet die Reihenfolge, was überlebt.** `run_bot` beendete im
`finally` jede Aufnahme per SIGKILL, bevor der geordnete Abschluss aus W121 an die
Reihe kam. Der W121-Vertrag war grün: er prüfte den Abschluss, nicht, ob ihm jemand
zuvorkommt. Seit v5.34 ruft `main()` zuerst `_stopp_einleiten()`; danach gilt
`nc.betriebslage.stoppt()`, und `_start_gesperrt` lässt nichts Neues beginnen.
Gefunden hat das nur ein Lauf mit dem echten Prozess (SIGTERM, SIGKILL,
nachgebaute Gegenseiten). **Wer am Start oder Stopp etwas ändert, fährt den
Prozess, nicht nur die Funktion.**

**Das Ende einer Aufnahme ist nicht das Ende des Streams.** Bis v5.33 meldete
jedes `handle_recording_finished` „OFFLINE", auch der geplante Schnitt vor Ablauf
der Adresse, alle 28 Minuten. Jetzt fragt `_stream_vorbei` TikTok, und jeder
Zweifel überlässt es dem Prüf-Worker mit seiner Gnadenfrist. Dieselbe Welle: zwei
Wege machen denselben Übergang geltend (`claim_live_transition`), und was am Nutzer
hing, stand nur am langsameren. **Hängt etwas an einem Übergang, hängt es am
Übergang, nicht an einem der Wege dorthin** (`_live_ende_global`).

**`onfail=ignore` schützt vor einem Fehler, nicht vor Schweigen.** Der `tee`-Muxer
schreibt seine Ziele nacheinander. Nimmt eines nichts mehr an, ohne die Verbindung
zu schließen (gekappte Leitung, kein RST), kommt kein Fehler: der Schreibaufruf
wartet, und mit ihm alle anderen. Gemessen: Twitch stumm, 29 s später war Kick weg.
Seit v5.35 steckt jedes Ziel in einem eigenen `fifo` (`nc/restream_targets.py`), und
`rw_timeout` steht **in den Klammern des Ziels**: außen gesetzt überschreibt `tee`
die `format_opts`. Das hat eine Kehrseite: der Sender läuft jetzt in Echtzeit
weiter, während eine Plattform nichts bekommt, und jede Anzeige, die nur ihn
ansieht, meldet grün. Deshalb misst `nc/tcpmessung.py`, was der Kernel als
**bestätigt** meldet. **Wer etwas ausfallsicher macht, baut dazu, woran man den
Ausfall noch erkennt.**

**„Weiß ich nicht" ist kein „weg".** Kick und Twitch liegen teils hinter denselben
Adressen, und DNS dreht sich. Ein Socket, der sich keinem Ziel zuordnen lässt, wird
nicht geraten; die Lage heißt dann „steht" ohne Zahl. An „weg" hängen Meldung,
Selbsttest und Ersatz-Ingest, ein geratenes „weg" wäre ein Fehlalarm bei laufender
Sendung.

**Eine Meldung, die zugestellt werden muss, hält nichts auf und verfällt.** Die
Aufnahme wartete auf die LIVE-Meldung, und nach zwei Fehlversuchen war die Meldung
weg. `_live_melden` stößt nur an und liefert nach, solange der Zustand in der
Datenbank noch zu ihr passt; eine LIVE-Meldung zu einem beendeten Stream wäre
schlimmer als keine. Nachgeliefert wird nur bei „netz": `BadRequest` erbt in
python-telegram-bot von `NetworkError` und heilt nicht von selbst.

**Eine Frist, die niemand durchsetzt, ist eine Behauptung.** Das Deck zeigte fünf
Aufbewahrungsfristen, durchgesetzt hat sie nur `/cleanup`. Und der Zeilendeckel
lief unter MariaDB nie: `DELETE … WHERE id IN (SELECT … LIMIT n)` ist dort
Fehler 1235, und weil beides in einer Transaktion stand, verwarf er auch die
Löschung nach Alter. Seither `nc/protokollpflege.py`: eine Regel je Tabelle, eigene
Schleife, 900 Sätze je Stück mit Commit und Pause (ein großes DELETE hielt andere
Schreiber 0,97 s auf, so sind es 0,06 s). **Eine neue Protokolltabelle braucht dort
eine Regel** — ein Vertrag liest das Schema und fällt sonst.

**Ein Index macht nicht jede Abfrage schneller.** `idx_rec_attempts_user` brachte
die Beobachtungsliste von 2 s auf 0,03 s und machte `GROUP BY username` über die
ganze Tabelle langsamer: SQLite und MariaDB laufen dann den Index entlang und holen
jede Zeile einzeln. `nc.stats.JE_NUTZER` gruppiert deshalb über einen Ausdruck, den
der Index nicht trägt. **Wer einen Index anlegt, misst auch die Abfragen, die ihn
nicht brauchen.**

**Ein Satz mit einem Wert darin übersetzt sich nicht im Browser.** `T()` schlägt
den ganzen Text nach, und „3 Aufnahme(n): @anna" steht in keinem Katalog. Eine
Route, die so einen Satz liefert, reicht `aktive_sprache()` an die Quelle
(`nc.neustart.laufend`). `--check en` meldet das nicht: der Schlüssel ist ja da.

**„Noch nie" ist kein Zeitpunkt.** `monotonic()` zählt ab dem Hochfahren des
Rechners, und `_ALERT_STATE.get(key, 0)` heißt in der ersten Stunde danach „gerade
eben": „Platte voll" (Abstand 3600 s) schwieg genau nach einem Neustart des Servers.
Zehnmal war das einzeln behoben (`-99999`, `-1e9`), 25-mal stand es daneben.
Gefunden hat es ein CI-Rechner, der seit unter 75 s lief — im Pull Request grün, auf
`main` rot. Seit v5.37.1 heißt „nie" `nc.meldetakt.NIE`, ein Vertrag sucht im
Syntaxbaum nach der 0, und der Rauchtest stellt die Uhr auf 0
(`pruefhilfen.frische_uhr`). Im Browser dasselbe: `performance.now()` zählt ab dem
Laden der Seite. **Eine rote CI, die beim zweiten Mal grün wäre, ist erst dann ein
Ausrutscher, wenn man weiß, warum.** `-inf` ist wahr — wer den Wert auch als „gesetzt?"
liest, prüft das vorher.

**Gespeichert wird UTC, gezeigt wird Ortszeit, und umgerechnet wird an einer Stelle.** Rund
35 Antworten schnitten den Stempel auf 19 Zeichen, also den Versatz ab. `new Date()` hält
ihn dann für Ortszeit: das Deck ging eine Stunde nach, im Sommer zwei, und „vor 5 min" hieß „vor
1 h". Auf dem Entwicklungsrechner ist das unsichtbar, denn dort ist UTC Ortszeit. Seit v5.38 gibt
es `nc/ortszeit.py` (`iso()` für den Browser, `text()` für Menschen, `tag()`/`grenze()`/`danach()`
für Tage) und im Deck `wann()`. Eine Sperre im Syntaxbaum fällt bei jedem abgeschnittenen Stempel,
und `test_mariadb.py` lehnt jede Antwort mit einer Zeit ohne Versatz ab. Der CI-Job
„Produktionsstand“ läuft deshalb in Berliner Zeit, alle anderen in UTC. **Wer etwas mit Zeit
baut, fährt es mit `TZ=Europe/Berlin`.**

**Ein Tag hat nicht immer 24 Stunden, und ein Termin ist keine Uhrzeit.** „Bis morgen um vier" als
Differenz zweier nackter Uhrzeiten wachte am 25.10. um drei auf und lief zweimal. Gerechnet wird
mit Zeitpunkten (`nc.zeitplan.termin`), und **ob** ein Lauf schon war, steht in der Datenbank,
nicht im Schlaf der Schleife: sonst fällt er aus, wenn der Bot genau dann neu startet. Neue
tägliche Aufgaben gehen durch `bot._taeglich()`.

**Gespeichert ist nicht ausgeführt.** Das Deck nahm geplante Aufnahmefenster an, bestätigte sie
und listete sie, seit v37; gelesen hat sie nie jemand. **Bei jeder Einstellung nachsehen, wer sie
liest** (`grep` auf den Schlüssel), nicht nur, ob sie ankommt.

**Wer etwas ersetzt, das läuft, startet das Neue zuerst.** Die Adresse eines Streams gilt 30
Minuten, und an jeder Grenze beendete der Bot die Aufnahme und startete danach die nächste. Gemessen
mit einer Wanduhr im Bild fehlten 4 bis 5 s, in geplanten Fenstern bis zu 60, und eine Aufnahme aus
dem Deck hörte dort auf. Seit v5.39 läuft die Nachfolgerin an, solange die alte noch aufnimmt
(`nc/staffel.py`), und übernimmt erst, wenn ihre Datei **wächst**: ein laufender ffmpeg wartet auch
auf eine Quelle, die nie etwas schickt. Der Platz in der Datenbank wechselt in einem `UPDATE … AND
pid=?`, und `clear_recording(tid, pid)` gibt nur frei, was noch diesem Prozess gehört. Wird mitten im
Anlauf gestoppt, muss feststehen, ob es schon einen Prozess gibt (`asyncio.shield`), sonst nimmt er
herrenlos weiter auf.

**Ein Schalter an der falschen Stelle tut nichts, und ffmpeg sagt es nicht.** `-fflags
+flush_packets` stand vor `-i`; dort wirkt er nicht. ffmpeg sammelt dann 256 KB, bei ruhigem Bild 26 s,
und erst dann wächst die Datei. **Wer an der Dateigröße etwas abliest, misst, wann sie wächst.**

**Doppelte Sekunden schneidet man am Inhalt, nicht an der Uhr.** Zwei Aufnahmen desselben Stroms sind
Kopien, ihre Pakete also Byte für Byte gleich; `nc/naht.py` sucht die Folge, mit der die neue beginnt.
Nicht eindeutig (Standbild) oder schon am Anfang der alten (derselbe Vorspann): dann bleibt die Datei
ganz.

**„Gibt es nicht" braucht einen Beleg.** Die erste Fassung von `/userinfo` (v5.40) las jede
Seite von t.me ohne Profil als „diesen Namen gibt es nicht". Beim ersten Lauf gegen die echte Seite
kam das zu @BotFather und @telegram, danach nie wieder; die Attrappe war die ganze Zeit grün. Seither
zählt nur Telegrams eigene Kontaktseite als Nein, alles andere ist ein Ausfall. **Wer aus dem Fehlen
von etwas schließt, prüft zuerst, ob er die richtige Seite vor sich hat.** Und: eine Prüfliste, die
man von Hand pflegt, fehlt genau dort, wo man sie braucht — `i18n_extract` liest seither jedes Modul.

**Ein leeres 200 ist eine Drossel, kein Ergebnis.** TikTok lehnt zu schnelles Fragen nicht mit 429 ab,
sondern antwortet leer. Der Bot las „kein JSON", nahm zwei weitere Wege und yt-dlp dazu und machte es
damit schlimmer. Seit v5.41 deutet `nc/liveabfrage.py` jede Antwort an **einer** Stelle, und `Takt`
hält das Tempo (gemessen: 2/s ging fünf Minuten ohne eine leere Antwort, bei 4/s war jede dritte leer). Und
`user_not_found` hieß jahrelang „unbekannt", weil die Suche ein Leerzeichen erwartete. **Wer eine
fremde Schnittstelle abfragt, sammelt erst echte Antworten und schreibt dann die Deutung.**

**Ein Ende braucht zwei Belege, ein Anfang einen.** `check_alive` beantwortet bis zu 50 Räume auf
einmal, `room/info` nennt die Endzeit. Erst wenn beide Wege **denselben Raum** für zu erklären, gilt
das Ende ohne die lange Gnadenfrist, und auch dann wartet der Bot 40 s: drei von 40 Streamern machten
binnen 42 s einen neuen Raum auf. **Was am Raum hängt, wird mit dem Raum verglichen**, nicht mit dem
Namen: ein altes „zu" darf den neuen Raum nicht schließen.

**Ein Name ist kein Schlüssel.** TikTok-Namen wechseln, die Konto-ID nicht (`trackings.tiktok_id`).
Beim Umbenennen zieht alles mit, was am Namen hängt: Tracking, Restream, Sperrliste, Fenster. Die
Sperrliste **zuerst**, sonst sendet der Bot jemanden, den der Betreiber ausgeschlossen hat. **Wer etwas
Neues unter dem TikTok-Namen speichert, trägt es in `bot._konto_umgezogen` ein.**

**Zwei gleiche Antworten sind eine Frage, keine Auskunft.** Der Betreiber am 31.12.: „der bot findet
private tiktok streams der angelegten User nicht". Einem Fremden antwortet TikTok zu einem privaten
Konto immer dasselbe, `status:4` und kein Raum, ob es sendet oder nicht, und der Bot las „offline".
Verraten hat es `secret:true` in derselben Antwort. Seit v5.42 fragt `_wirklich_offline` den Raum-Server
(`room/info_by_user`), der dafür eigene Codes hat (`nc/raumsperre.py`). **Wer ein Nein liest, prüft, ob
die Gegenseite uns überhaupt Ja sagen würde.** Ein fremder Code bleibt „unbekannt": die Liste ist aus
TikToks Web-Player abgelesen, und ein laufendes privates Live hat hier noch niemand gemessen
(`tools/zugang_mess.py`).

**Was jemand nur Zugelassenen zeigt, bleibt drinnen.** Private Lives gehen weder in den Restream noch
nach Discord, auf die Website, zu YouTube oder Twitch, und aufgenommen wird nur mit dem Schalter im
Deck (Vorgabe aus, § 201 StGB). Der Vermerk `_privat` steht im **Dateinamen**: er überlebt Neustart und
Warteschlange. Die Ausgänge standen nicht dort, wo man sie sucht — `/recstatus` und `/clips` zeigen
Dateinamen, `/suche` Transkripte. Und nach einem Neustart wusste der Bot nichts mehr davon, während die
Datenbank „live" sagte: `private_lives_laufend` hält die Namen fest. **Wer einen neuen Ausgang baut, fragt
`privat()` oder `privat_datei()`.**

**Wer ein Ergebnis liefert, braucht jemanden, der es liest.** `split_and_send_video` schrieb seit W175
genau auf, was scheiterte. Gelesen hat das nur die Warteschlange; nach einer Aufnahme rief der Bot
denselben Versand auf und sah das Ergebnis nicht an. Ein Netzhänger von einer halben Minute kostete Teil 2
von 4 für immer. Seit v5.43 geht alles, was nicht ankam, mit dem Stand je Teil in die Schlange. **Wer eine
Absicherung baut, prüft, ob der Normalweg sie benutzt.**

**„2 gesendet, 0 Fehler" ist nicht fertig.** So sieht ein Upload auch mittendrin aus, und genau dort trifft
ihn der Neustart. `nc.uploadschlange.angekommen()` verlangt seither, dass nichts fehlt, und der Stand
beginnt **voll** und schrumpft: eine Liste, die mit jedem Fehler wächst, ist beim Abbruch leer. **Ein
Zustand, der einen Abbruch überleben soll, muss in jedem Augenblick stimmen, nicht erst am Ende.**

**Ein Netzausfall ist kein Versuch.** Gezählt wird, was an der Sache scheitert. Woran die Leitung schuld
ist, bekommt Zeit (48 h), und verlangt Telegram eine Pause, gilt dessen Frist. Vor dem Zerlegen fragt der
Bot, ob die Gegenseite überhaupt annimmt: sonst kodiert die Box nachts jede Stunde dieselbe Aufnahme.

**Gleicher Codec heißt nicht gleiche Datei.** Der concat-Demuxer nimmt Tonformat **und Zeitbasis** des ersten
Stücks für alle. W125 hatte den Ton behoben; beim Bild lief alles nach einem eingebrannten Chat (1/15360
statt 1/90000) sechsmal zu langsam, mit rc 0. **Ist eine Eigenschaft geprüft, sind es die daneben noch
nicht.** Und wer eine Datei ersetzt (`_aufnahme_chat_nachtrag`), fragt vorher `_upload_unterwegs()`.

**python-telegram-bot liest eine Datei ganz ein, bevor es sendet**, auf dem Event-Loop. Jeder Versand geht
durch `telegramversand.strom()`, und mehrere Gruppen bekommen die `file_id` des ersten Uploads. Über rund
10 MB sieht sich Telegram ein Video nicht an: ohne `nc/videosteckbrief.py` ist es eine leere Kachel.

**Ein Text fürs Log ist kein Text fürs Deck.** Die Abhilfen in `nc/resolvergrund.py` sind lang und
deutsch; in der Beobachtungsliste zogen sie die Spalte am Handy auf 1176 px. Dort steht `kurz()`.

**Auf dem Handy misst man, man schaut nicht nur.** 480 px Mindestbreite an **jeder** `table`, 9-px-Schrift
in Klassen, deren Daten im Testlauf fehlten, Eingaben unter 16 px (iOS zoomt hinein und nicht zurück):
auf dem Schreibtisch sieht man nichts davon. Gemessen wird bei 360, 390, 844×390 und 820 px, mit echten
Daten, und **ohne** Bildschirmfoto davor: Playwrights `fullPage` schaltet den Finger-Zeiger ab. Eine neue
kleine Schrift braucht ihren Eintrag im Block „AUF DEM HANDY", sonst fällt `_test_v539_deck_auf_dem_handy`.

**`hidden` verliert gegen jedes `display`.** `.btn` setzt `inline-flex`; „Zurück-
rollen" und „Dienst neu starten" standen damit immer im Deck. v5.19
hatte genau das bemerkt und nur für seinen eigenen Knopf behoben. Jetzt gilt
`.btn[hidden]{display:none}` für alle. **Was man versteckt, sieht man im Browser
nach — am Attribut erkennt man es nicht.**

**Was unter einem Kasten hängt, stirbt an dessen `overflow`.** Die Trefferliste
der Befehlsleiste war seit W138 unsichtbar: die Suche lief, der Server
antwortete, das HTML stand im Dokument. Gefunden hat es ein Bild, nicht der Code.
**Nach einer Änderung an einem Rahmen alles ansehen, was aus ihm herausragt.**

**Drei Chats, drei Abschriften, drei verschiedene Regeln.** Kick, Twitch und YouTube
hatten jeder ihre Fassung von „prüfen, anzeigen, antworten, bestrafen". Kick kannte
Fremdwerbung und Sofortstrafen, die anderen nicht; behoben wurde immer nur an der
Stelle, an der es auffiel. Seit v5.36 gibt es **einen** Weg (`nc/chatweg.py`), und
eine Plattform bringt nur mit, was sie kann (`Kanal(senden, auszeit, loeschen)`).
**Eine neue Regel für den Chat gehört dorthin, nie in einen der drei Leser.**

**Wer liest, darf nicht warten.** Twitch und YouTube riefen die KI in der
Leseschleife; so lange sie rechnete (bis 50 s), las niemand mit, und Twitch trennte
wegen des unbeantworteten PING. Der Leser stößt nur an (`Haken.starten`).

**Ein Filter wird an harmlosen Zeilen gemessen, nicht nur an bösen.** Der Shield galt
als „null Fehlalarme", weil seine Verträge nur die bösen Zeilen prüften und ein paar
bekannte Ausnahmen. An 144 gewöhnlichen Chatzeilen schlug er bei 64 an. Seither
stehen beide Listen im Vertrag. **Wer eine Regel verschärft, fährt zuerst die
harmlosen.**

**Verwarnen heißt, Zeit zu lassen.** Ein Zuschauer, der fünf Zeilen auf einmal
einfügt, bekam die Verwarnung und 0,12 s später die Auszeit für dieselbe Tat. Eine
Leiter braucht eine Frist (`FRIST_S`), sie gilt ab der Verwarnung und zählt, wann die
Zeile **geschrieben** wurde, nicht, wann sie ankam. Hartes wartet nicht.

**Abgeschickt ist nicht angenommen.** Kick antwortet 200 mit `is_sent:false`, Twitch
mit einem NOTICE auf der Leseseite, und beides stand als „gesendet" im Log. Ebenso
die Auszeit mit 403. **Bei jedem Aufruf nach außen fragen, woran man das Nein
erkennt — der Statuscode allein ist es oft nicht.**

**Wer dieselbe Leitung liest und beschreibt, hört sich selbst.** Kick und YouTube
liefern die eigenen Zeilen zurück, und AZRAEL antwortete auf AZRAEL. Erkannt wird die
eigene Zeile an der Kennung und, bis die da ist, am Text (`hausrecht.Echo`); gemerkt
wird sie **vor** dem Senden, denn das Echo ist manchmal schneller als die Antwort.

**Ein Thema prüft man am Bild, nicht an den Tokens.** Die Farben der Blaupause waren
nachgerechnet, und trotzdem standen 901 Texte unter 3:1: rund zwanzig Flächen trugen
fest dunkle Gründe, die Schrift kam aus dem Thema. Dazu zwei Regeln, die weiter unten
im Stylesheet eine frühere aushebelten: `.wrap` auf Ebene 1 legte die Bildschirmzeilen
über den Inhalt, und `.dot, .led{width:8px}` machte aus den Zahlen oben rechts Ovale,
sieben Wochen lang. Gemessen wird am gerenderten Bild (Schrift durchsichtig, Grund
ablesen); `_test_v536_deck_ist_lesbar` verlangt für jede fest dunkle Fläche ein
Gegenstück in der Blaupause.

**„Nichts gesprochen" und „nicht hingehört" sind zwei Ergebnisse.** Der
Archiv-Indexer hielt `[]` von Whisper für „fertig, stumm" und versuchte es nie
wieder; dabei fehlte Whisper. Und eine Aufnahme ohne Datei blieb für immer die
erste seiner Schlange. **Eine Arbeitsliste muss an einem Eintrag vorbeikommen, der
nie gelingt.**

**Ein Filter am Eingang prüft nicht, was hinausgeht.** v5.36 moderierte die Chatzeilen,
und im selben Prozess schrieb und sprach AZRAEL „heil hitler" im Namen des Kanals: es
stand im **Anzeigenamen** des Zuschauers, und der Name stand im Auftrag an das Modell.
Ein Modell lässt sich überreden, das ist kein Fehler im Auftrag, den man wegformuliert.
Seit v5.37 entscheidet `nc/ausspruch.py`, was der eigene Kanal sagt und zeigt, und
`_test_v537_kein_ausgang_ohne_pruefung` verlangt es im Syntaxbaum von jeder Funktion,
die `ai_chat` ruft. **Wer KI-Text oder einen fremden Namen irgendwo hinschickt, fragt
`_aussprechen()` bzw. `anzeigename()`.** Fremdtext steht in der Nachricht des Nutzers,
nie im Auftrag; dann bleibt der Auftrag auch gleich, und der lokale Server rechnet ihn
nur einmal.

Dabei zwei Fallen in der eigenen Prüfung (Review #262): sie las die ersten 600 Zeichen
und gab den ganzen Text frei. Und den ganzen Text am Stück zu lesen wäre der nächste
Fehler gewesen: die Muster kosten quadratisch, 20.000 Zeichen ohne Leerraum halten den
Loop vier Sekunden an. **Wer eine Eingabe kürzt, um zu prüfen, kürzt auch, was er
freigibt — oder prüft in Stücken** (`ausspruch._stuecke`).

Gemessen wurde das mit einem Modell, das gehorcht: eine Attrappe, die nachspricht, was
man ihr vorsagt. **Wer prüft, ob sich eine KI missbrauchen lässt, nimmt die
schwächste, nicht die brave** — sonst prüft er, wie gut das Modell von heute ist.

**`esc()` in einem `on…`-Attribut maskiert nichts.** Der Browser wandelt `&#39;` im
Attribut zurück, bevor er den Code liest. Im Text gilt `esc()`, in einer Zeichenkette
im Code `escJs()`; ein Vertrag sperrt den Rest. Und seit v5.37 trägt jede HTML-Antwort
eine Content-Security-Policy (`_SEITENREGEL`): **ein Skript oder `fetch` zu einem
fremden Server läuft im Deck nicht**, und das meldet nur die Browserkonsole.

**Was das Deck anzeigt und was der Bot benutzt, muss derselbe Lesevorgang sein.** CrowdSec „trotz Key
nicht erkannt" (v5.43.1): das Deck las den Schlüssel live, der Bot benutzte eine Konstante aus dem Start.
Ein Wert, den das Deck setzen kann, wird dort gelesen, wo er gebraucht wird, und die Anzeige nennt den Weg,
der **gegangen wurde** (`via`), nicht den, der eingestellt ist.

**Scheitert der gewollte Weg, ist sein Fehler die Auskunft, nicht der des Ersatzwegs.** Ein falscher Port
hieß im Deck „CrowdSec ist nicht installiert", weil nach der LAPI auch `cscli` scheiterte. Und 200 heißt
nicht „die richtige Gegenseite": auf 8080 sitzt hier `llama-server`. Ein Schlüssel geht erst hinaus, wenn
sie sich ausgewiesen hat.

**Ein Fuzzer sieht nur Routen, die es beim Lauf gibt.** Die 25 Brain-Routen entstehen erst in `main()`; vier
Durchläufe haben sie nie gesehen, und `?hours=10^20` nahm Speicher bis zum Kill. Zahlen aus der Adresse
lesen `clamp_int`/`clamp_float` mit **beiden** Grenzen, Zahlen aus der Umgebung `nc.envnum`; beides sperrt
ein Vertrag. Was im Deck einstellbar ist, darf den nächsten Start nicht verhindern: ohne Bot gibt es kein
Deck, in dem man es zurücknimmt.

**Was als root läuft, rechnet nicht mit fremdem Text.** In `$(( x ))` führt bash `a[$(befehl)0]` aus. Die MOTD
las so eine Datei aus `/var/tmp`, unter erratbarem Namen, bei jedem Login als root (v5.44). Zwischendateien
gehören in ein Verzeichnis, das nur der Eigner beschreibt, und Zahlen daraus werden erst auf Ziffern geprüft.
Die installierte Kopie erreicht kein Update: wer `tools/motd.sh` ändert, hebt `NC_MOTD_VERSION`.

**`fetch()` ohne Kopfzeile schickt `text/plain`, und `get_json(silent=True)` liest dann nichts.** Der
Claude-Schlüssel im Deck wurde so nie gespeichert, bei „Gespeichert.“. Der Riegel lehnt das seit v5.44 ab;
Anfragen im Deck gehen durch `api()`/`apiPost()`.

**In `t()` steht der ganze Satz mit `{name}`, auch mit `<code>` darin, ohne Leerzeichen am Rand, nie ein f-String und nie `+`.** Der zusammengesetzte Text steht in
keinem Katalog, und `--check` meldet es nicht. Der Vertrag liest den Syntaxbaum.

**Benachrichtigungen baut `nc/tgmeldung.py`, sonst niemand.** Ein Aufbau für alle, und dort wird maskiert. Was
Zeit kostet (ein Blick in die Datenbank), gehört in die Zustellung: `_live_melden` nimmt dafür eine Coroutine, denn
auf eine Meldung darf die Aufnahme nicht warten. Trägt die Meldung einen Link, geht `link_preview_options` mit,
sonst hängt Telegram die Seite dahinter an. Und ein Platzhalter in `t()` heißt nie `{text}` oder `{sprache}`, so
heißen schon die Parameter.

**Wer etwas aus der Prüfung nimmt, nimmt auch seinen Zustand zurück.** Notbremse und Brain pausierten Nutzer mit
totem Stream und ließen `last_live=1` stehen; einen Pausierten prüft niemand, er war für immer „live" (v5.45.1).
LIVE-3 hatte das am Knopf im Deck behoben, daneben stand es zweimal. Ein Vertrag verlangt `last_live=0` in jedem
UPDATE mit `paused=1`; pausiert wird über `nc/trackingdb.py`. Und die erste Erklärung (alte Adresse in der
Live-Seite) sah schlüssig aus und war falsch: gezeigt hat das erst der Lauf der echten Funktion gegen echte Seiten.

**Einmal-`await` ohne Supervisor.** Jeder Long-Running-Client braucht Reconnect
mit Backoff **und** ein Abbruchkriterium für deterministische Fehler.

**Guards als Objekt-Attribut.** `getattr(client, "_started", False)` bricht,
sobald das Objekt neu erzeugt wird → parallele Endlosschleifen. Modul-global
guarden.

**Vertragsbrüche zum `brain/`.** Bei Änderungen an `router.route(topic, payload)`
alle Callsites prüfen: `grep -n 'router.route('`. Ein Key-Drift (`prompt` vs.
`question`) fiel nur im Telegram-Pfad aus, weil die Flask-Route den richtigen
Key benutzte.

## Geld — nicht vermischen

`REVENUE_PLATFORMS = ("kick","twitch","youtube","manual")`. **TikTok gehört nie
dazu**: TikTok-Gifts gehen an den getrackten Streamer, nicht an eigene Kanäle.
Sie werden als `kind="gift"` gespeichert, nie als `donation`, und laufen in keine
Geldsumme.

`/api/donations/summary` ist Live-Telemetrie aus **Schätzwerten**.
`nc/ledger.py` sind gebuchte **Auszahlungen** für die Steuer. Niemals das eine
aus dem anderen ableiten — Anzeigewert ≠ Auszahlung ≠ Zuflusszeitpunkt.
Ledger-Einträge sind append-only mit Hash-Kette; Korrektur = Gegenbuchung.

## Sicherheit

`.env` hat rund 671 Variablen und enthält Cookies, OAuth-Tokens und Stream-Keys — sie
liegt nie im Archiv und wird nie ausgegeben. Beim Logging von
`streamlink`/`ffmpeg`-Kommandos werden Cookie-Header redacted (F4); dieser
Redact-Pfad darf bei Änderungen an der Kommandozeile nicht umgangen werden. Das
Dashboard bindet standardmäßig auf `127.0.0.1:8050`; Zugriff läuft über
SSH-Tunnel, nicht über Öffnen des Ports. Seit v4.2-W84 ist das **erzwungen**
statt empfohlen: ohne `DASHBOARD_TOKEN` und ohne `DASHBOARD_PIN` zieht
`nc/webserver.bindung()` die Adresse auf Loopback zurück, egal was in
`WEB_HOST` steht — `DASHBOARD_OFFEN_ERLAUBEN=1` ist der dokumentierte Ausweg.
**„Loopback" heisst seit v4.2-W149 Loopback *ohne* Weiterleitungskopf**
(`nc/clientip.py`): der Zugang „proxy" des Installers setzt nginx auf
denselben Rechner, und bis dahin kam jede Anfrage aus dem Internet als
`127.0.0.1` an und lief an Token und PIN vorbei. `X-Forwarded-For` wird von
**rechts** gelesen — der linke Eintrag gehört dem Client.
Getragen wird das Deck von **waitress** (fester Thread-Pool); der
Werkzeug-Entwicklungsserver bleibt nur, wo TLS direkt am Dashboard hängt, und
sagt dann warum. Der Token in `?token=…` setzt das Cookie und verschwindet
danach per Umleitung aus der Adresszeile.

## Sprache und Ton

Code-Kommentare und alle Ausgaben auf Deutsch. Kommentare erklären **warum**,
nicht was — bevorzugt mit dem konkreten Fehlerbild, das die Zeile verhindert.
Antworten an den Betreiber: knapp, entscheidungsfreudig, ohne Weichspüler.

**Benutzertexte sind seit v4.1-W6 mehrsprachig.** Der deutsche String ist der
Schlüssel, `locales/en.json` trägt das Englische. Ein fehlender Eintrag fällt
auf Deutsch zurück statt auf einen nackten Schlüsselnamen. Nach Änderungen an
Benutzertext `tools/i18n_extract.py --check en` **und** `--check es` laufen lassen — es meldet
fehlende **und** verwaiste Einträge. Logzeilen bleiben absichtlich deutsch: sie
sind für den Betreiber und laufen nie durch die Übersetzungsschicht.

## Arbeitsweise

In Wellen liefern, jede Welle validiert und abgeschlossen. Nach jeder Welle
Zwischenstand melden und auf „weiter" warten. Deploy läuft direkt gegen
Produktion mit anschließender Log- und Screenshot-Beobachtung — Änderungen
müssen deshalb einzeln verifizierbar und rückrollbar sein.

## Skills

| Skill | Wofür |
|---|---|
| `nc-navigation` | **Zuerst.** Etwas finden, ohne den Monolithen zu durchsuchen |
| `nightcrawler` | Änderungen an `bot.py`, `nc/`, `brain/` — Anker-Patching, Validierung |
| `html-templates` | `templates/*.html`, `website/*.html` — sechs Deck-Themen (Messing, Blaupause, Kontrast, Phosphor, Leitstand, Signal), Übersicht als Leitstand, Prüfkette |
| `nc-betrieb` | Deploy, systemd, Log-Lesen, Rollback, CrowdSec, Kick-Störungen |
| `nc-datenbank` | SQL und Schema unter SQLite **und** MariaDB |
| `nc-ki-backends` | `nc/freeai`, `brain/llm`, AZRAEL, Tier-Modell, Budget |
| `nc-sicherheit` | Secrets, Redact-Pfad, Pfad-Riegel, Dashboard-Zugang, CodeQL, Ledger |
