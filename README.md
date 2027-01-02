<div align="center">

<img src="docs/assets/banner.svg" alt="NIGHTCRAWLER — v5.0.0 Gleichtakt" width="100%">

### Der Kontrollraum für Live-Streaming
#### Überwachung · Aufnahme · Multi-Ziel-Restream · KI-Moderation

🌐 **Deutsch** · [English](README.en.md) · [Español](README.es.md)

[![Lizenz: GPL v3](https://img.shields.io/badge/Lizenz-GPLv3-blue.svg?style=for-the-badge&logo=gnu)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![CI](https://img.shields.io/github/actions/workflow/status/itsamemedev/Telegram-Stream-Info-Bot/ci.yml?branch=main&style=for-the-badge&label=CI&logo=githubactions&logoColor=white)](../../actions/workflows/ci.yml)
[![CodeQL](https://img.shields.io/github/actions/workflow/status/itsamemedev/Telegram-Stream-Info-Bot/codeql.yml?branch=main&style=for-the-badge&label=CodeQL&logo=github&logoColor=white)](../../actions/workflows/codeql.yml)
[![Release](https://img.shields.io/github/v/release/itsamemedev/Telegram-Stream-Info-Bot?style=for-the-badge&label=Release&logo=github&color=E8C86A&labelColor=0C0B09)](https://github.com/itsamemedev/Telegram-Stream-Info-Bot/releases/latest)

[![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=flat-square&logo=telegram&logoColor=white)](#️-bedienung)
[![Discord](https://img.shields.io/badge/Discord-67%20Slash--Commands-5865F2?style=flat-square&logo=discord&logoColor=white)](#️-bedienung)
[![Kick · Twitch · YouTube](https://img.shields.io/badge/Restream-Kick%20%C2%B7%20Twitch%20%C2%B7%20YouTube-53FC18?style=flat-square)](#-restream)
[![SQLite · MariaDB](https://img.shields.io/badge/Datenbank-SQLite%20%C2%B7%20MariaDB-003545?style=flat-square&logo=mariadb&logoColor=white)](#️-datenbank)
[![Prometheus · Grafana](https://img.shields.io/badge/Beobachtung-Prometheus%20%C2%B7%20Grafana-E6522C?style=flat-square&logo=prometheus&logoColor=white)](#-beobachtung)
[![Sprachen](https://img.shields.io/badge/Sprachen-DE%20%C2%B7%20EN%20%C2%B7%20ES-4B8BBE?style=flat-square&logo=googletranslate&logoColor=white)](#️-dashboard)

[![Website: lafap.de](https://img.shields.io/badge/Website-lafap.de-E8C86A?style=for-the-badge&logo=firefoxbrowser&logoColor=0C0B09&labelColor=0C0B09)](https://lafap.de)
[![Discord beitreten](https://img.shields.io/badge/Discord-Community%20beitreten-5865F2?style=for-the-badge&logo=discord&logoColor=white&labelColor=0C0B09)](https://discord.gg/psvnxm7tSV)

<br>

> **Ein TikTok-Stream geht live → wird erkannt, mitgeschnitten, nach Kick, Twitch
> und YouTube weitergesendet, in allen drei Chats moderiert und kommentiert —
> vollautomatisch, auf einem einzigen Server, ohne Cloud-Abo.**

</div>

### Auf einen Blick

| | |
|---|---|
| **Wofür** | Live-Überwachung, Aufnahme und Multi-Ziel-Restream von TikTok-Streams, mit KI-Moderation in Kick, Twitch und YouTube |
| **Für wen** | Betreiber, die das auf **eigener** Hardware wollen — ein Linux-Server, kein SaaS, keine Fremdplattform zwischen Stream und Zielen |
| **Läuft auf** | Ubuntu/Debian mit systemd, Python 3.12–3.14, ffmpeg, streamlink, yt-dlp — Datenbank SQLite oder MariaDB |
| **Bedienung** | Telegram, Discord (68 Slash-Commands) und ein Web-Deck mit sechs Themen auf Deutsch, Englisch und Spanisch — Einstellungen direkt im Deck |
| **Beobachtung** | 19 Wächter-Agenten, Lagebild in Echtzeit, Prometheus und Grafana mit Alarmregeln |
| **Qualität** | über tausend Verträge, CI auf drei Python-Fassungen und gegen den eingefrorenen Produktionsstand, `pip-audit`, CodeQL |
| **Lizenz** | GPL-3.0-or-later |

---

## 📋 Inhalt

- [✨ Was NIGHTCRAWLER macht](#-was-nightcrawler-macht) · [🏗️ Architektur](#️-architektur)
- [📦 Installation](#-installation) · [🔄 Aktualisieren und erweitern](#-aktualisieren-und-erweitern)
- [⚙️ Einstellungen](#️-einstellungen) · [🗄️ Datenbank](#️-datenbank)
- [🕹️ Bedienung](#️-bedienung) · [📡 Restream](#-restream) · [🧠 AZRAEL und die Wächter](#-azrael-und-die-wächter)
- [🖥️ Dashboard](#️-dashboard) · [📈 Beobachtung](#-beobachtung) · [🚀 Betrieb](#-betrieb)
- [🛡️ Sicherheit](#️-sicherheit) · [🩺 Fehlersuche](#-fehlersuche) · [🧪 Entwicklung](#-entwicklung)
- [🆕 Neu in v5.3](#-neu-in-v53) · [Neu in v5.2](#neu-in-v52) · [Neu in v5.1](#-neu-in-v51) · [Neu in v5.0](#-neu-in-v50) · [Neu in v4.6](#-neu-in-v46) · [📊 Projektstatus](#-projektstatus) · [💸 Unterstützen](#-unterstützen) · [🤝 Mitwirken](#-mitwirken) · [📄 Lizenz](#-lizenz)

---

## ✨ Was NIGHTCRAWLER macht

| | | |
|---|---|---|
| **🔍 Erkennen** — adaptives Polling mit Anti-Flap-Hysterese; jede Zeile im Deck sagt, wann sie zuletzt geprüft wurde | **⏺️ Aufnehmen** — dreistufiger Recorder (ffmpeg → streamlink → yt-dlp) mit Preflight, Tonspur-Prüfung und Hänger-Erkennung | **📡 Weitersenden** — Kick, Twitch und YouTube gleichzeitig, Ziel-Verifikation gegen die Plattform-APIs |
| **🛡️ Moderieren** — SENTINEL-SHIELD gegen Doxxing und Hass, deterministisch und **vor** jeder KI | **🤖 Mitreden** — AZRAEL antwortet in drei Chats, reagiert aufs Sendebild und steht als Figur im Bild | **📊 Auswerten** — Deck mit 411 API-Routen, Wissensgraph, Einnahmen-Journal mit Hash-Kette, PWA |

<details>
<summary><b>🔎 Vollständige Funktionsliste</b></summary>

<br>

| Bereich | Funktion |
|---|---|
| **Live-Erkennung** | Adaptives Polling · Anti-Flap-Hysterese · Abo-Stream-Erkennung · Proxy-/SOCKS-Support · Cookie-Rotation |
| **Aufnahme** | Dreistufiger Recorder-Fallback · Preflight-GET vor Spawn · Suffix-Fallback für CDN-Quirks · Recording-Wächter gegen eingefrorene Mitschnitte · S3-Backup (optional) |
| **Restream** | Kick / Twitch / YouTube parallel · `tee`, jedes Ziel mit eigenem Puffer und eigenem Neuverbinden · erzwungener Transcode bei Multi-Ziel · Ziel-Verifikation über Plattform-APIs · Wiederanlauf nach Neustart · sicherer Test-Push ohne Broadcast-Risiko · Deckel für gleichzeitige Restreams |
| **Chat & Moderation** | SENTINEL-SHIELD (Doxxing / Hate / Drohung) · geteilte Moderations-Heuristik über Kick, Twitch, YouTube · Fremdwerbungs-Erkennung mit Eigen-Allowlist · Banned-Words · Timeout-Eskalation |
| **KI (AZRAEL)** | Chat-Antworten auf Ansprache · Live-Reaktionen aufs Sendebild · Sprachausgabe (Piper) · Persona-System · Multi-Backend: Anthropic (mit Key) → lokales ik_llama.cpp mit Qwen3-14B-Uncensored (bevorzugt, sobald es läuft) → freie APIs · Budget- und Tier-Steuerung |
| **Gehirn (`brain/`)** | Zustandsmaschine · regelbasierte Tier-1-Entscheidungen mit Warum-Log · Langzeitgedächtnis · Wissensgraph (Triple-Store) · semantische Suche · Prognosen · Wochenreport |
| **Sentinel-Flotte** | 19 Wächter-Agenten (health, recovery, scout, analytics, learning, sentinel, disk, swap, restream, toxicity, uptime, recording, proxy, datenbank, prometheus, grafana, last, antwort, plattform) mit Telegram-Alarm, einzeln abschaltbar |
| **Community** | Wiedererkennung von Stammzuschauern · Loyalty-Punkte & Ränge · Discord-XP, Level, Daily-Streak · Live-Ping · Highlight-Share · Community-Events |
| **Geld** | Spenden-Telemetrie (Schätzwerte) · getrenntes Einnahmen-Journal (`nc/ledger.py`) mit Hash-Kette und CSV-Export fürs Finanzamt |
| **Dashboard** | 411 Flask-Routen · Live-Panels · Gehirn-Visualisierung mit Lernkurve · Overlay für OBS · installierbare PWA (Android) · QR-Login |
| **Betrieb** | systemd-Dienst · Deploy-Skript mit Vorabprüfung und Auto-Rollback · Selbsttest-Route · Totmann-Meldung bei Prozesstod · CrowdSec-Anbindung · Log-Redaction für Cookies und Stream-Keys |
| **Datenbank** | SQLite **oder** MariaDB · Umzug per `update.sh --mariadb` mit Nachzählen · zentrales Schema-Modul · Export-Werkzeug · Datenbank-Wächter |
| **Einstellungen** | Reiter „Einstellungen“ im Deck: alle ~671 Variablen durchsuchbar, gespeichert in der Datenbank, geschützte Schlüssel nur aus der `.env` |
| **Beobachtung** | `/metrics` für Prometheus · Grafana-Dashboard mit jedem Messwert · 16 Alarmregeln mit Tests · Einrichtung per `tools/observability.sh` |

</details>

### Der Lebenszyklus eines Streams

```mermaid
flowchart TD
    START(("Start")):::edge --> BEO["Beobachtet"]:::phase
    BEO -->|"adaptives Polling"| PRUEF["Geprüft"]:::phase
    PRUEF -->|"offline"| BEO
    PRUEF -->|"live erkannt · Anti-Flap-Hysterese"| LIVE["Live"]:::phase
    LIVE -->|"Quelle auflösen"| PRE["Preflight"]:::phase
    PRE -->|"alles 404 · kein Spawn"| BEO
    PRE -->|"Ziel antwortet"| AUF["Aufnahme"]:::aktiv
    AUF -->|"auto_start_due · Deckel beachten"| RES["Restream"]:::aktiv
    RES -->|"Ziel tot · neu aufbauen"| AUF
    AUF -->|"Stream endet"| NACH["Nachbereitung"]:::phase
    RES -->|"Stream endet"| NACH
    NACH -->|"Clips, Highlights, Archiv, Statistik"| BEO
    NACH --> ENDE(("Ende")):::edge

    classDef phase fill:#1a2430,stroke:#7fe7d4,color:#e6edf3
    classDef aktiv fill:#3a2415,stroke:#ff8c42,color:#ffd9a0
    classDef edge fill:#14202c,stroke:#8fd3f4,color:#e6edf3
```

---

## 🏗️ Architektur

```mermaid
flowchart TB
    TG["📨 Telegram"]:::ein --> BOT
    DC["🎮 Discord<br/>68 Slash-Commands"]:::ein --> BOT
    TT["🎥 TikTok<br/>Live-Erkennung + Chat"]:::ein --> BOT
    BOT["bot.py<br/>Monolith · 30.765 Zeilen<br/>Scraper · Recorder · Restream<br/>Flask-Deck · 34 eigene Routen"]:::core
    BOT -->|configure| NC["nc/ — 275 Fachmodule<br/>43 Blueprints"]:::lib
    BOT --> BR["brain_bridge.py"]:::lib
    BR --> BRAIN["brain/ — eigene brain.db<br/>Regeln · Gedächtnis · Wissensgraph<br/>19 Wächter-Agenten"]:::brain
    BOT --> DB[("SQLite oder MariaDB<br/>+ Einstellungen")]:::db
    BOT --> PROM["/metrics → Prometheus → Grafana"]:::lib
    BOT --> OUT["🟢 Kick · 🟣 Twitch · 🔴 YouTube"]:::out
    classDef ein fill:#1c2b3a,stroke:#2de1c2,color:#e6edf3
    classDef core fill:#3a2415,stroke:#ff8c42,stroke-width:2px,color:#ffd9a0
    classDef lib fill:#1a2430,stroke:#7fe7d4,color:#e6edf3
    classDef brain fill:#241c3a,stroke:#a78bfa,color:#e6edf3
    classDef db fill:#14202c,stroke:#8fd3f4,color:#e6edf3
    classDef out fill:#1c2b1e,stroke:#53fc18,color:#e6edf3
```

> [!IMPORTANT]
> `nc/*`, `brain/*` und `discordbot.py` importieren **nie** aus `bot.py`.
> Konfiguration kommt per `configure(...)`-Injection — das hält die Bibliotheken
> isoliert testbar und verhindert Zirkularimporte.

---

## 📦 Installation

### Geführt — ein Befehl

```bash
git clone https://github.com/itsamemedev/Telegram-Stream-Info-Bot.git ~/nightcrawler
bash ~/nightcrawler/tools/installer.sh        # --express = weniger Fragen, --unattended = keine
```

Unter Windows: `tools\install.bat`. Das Skript erklärt jeden Schritt, fragt vor
jedem Eingriff, legt venv und `.env` an, installiert die Systempakete, prüft mit
`bot.py --selfcheck` nach und richtet auf Wunsch den Autostart ein (systemd mit
Totmann-Meldung, launchd, Aufgabenplanung). Ein zweiter Lauf gleicht eine
bestehende Installation an, statt sie zu überschreiben.

### Von Hand

```bash
git clone https://github.com/itsamemedev/Telegram-Stream-Info-Bot.git && cd Telegram-Stream-Info-Bot
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
sudo apt install -y ffmpeg streamlink yt-dlp
cp .env.example .env && nano .env      # mindestens BOT_TOKEN
python3 bot.py
```

Schritt für Schritt, mit OAuth und lokalem LLM: **[`docs/INSTALL.md`](docs/INSTALL.md)**.

| | Mindestens | Empfohlen |
|---|---|---|
| **System** | Linux mit systemd | Ubuntu 22.04 / 24.04 LTS |
| **Python** | 3.12 (PEP 701 — unter 3.11 parst `bot.py` nicht) | 3.13 / 3.14 |
| **CPU · RAM** | 4 Kerne · 4 GB | 8 Kerne · 16 GB (Transcode, lokales LLM) |
| **Platte · Upload** | 20 GB · 10 Mbit | 200 GB+ · 50 Mbit+ |

---

## 🔄 Aktualisieren und erweitern

**Code einspielen** geht über die Update-Funktion — im Deck (Übersicht →
Software-Stand) oder per Telegram `/update`. Sie holt den Stand aus diesem
Repository, startet ihn in einem eigenen Ordner zur Probe und spielt ihn erst
dann ein; danach den Dienst neu starten (Knopf im Deck). Bis dahin meldet
`/healthz` den Stand als `veraltet`.

**Zurück** geht es im Deck, mit `/update zurueck` oder, wenn der Bot nicht mehr
startet, auf dem Server:

```bash
python3 tools/zurueck.py             # zeigen, wohin es zurückgeht, und fragen
sudo systemctl restart tiktok-bot
```

**Fehlendes nachinstallieren** macht `tools/update.sh`:

```bash
bash tools/update.sh                 # geführt: prüft, zeigt den Plan, fragt nach Zusatzfunktionen
bash tools/update.sh --check         # nur prüfen, Exitcode 1, wenn etwas fehlt
bash tools/update.sh --dry-run       # zeigen, was liefe
bash tools/update.sh --mariadb       # Datenbank von SQLite nach MariaDB umziehen
```

Im geführten Modus fragt es nach allem, was noch fehlt: **Prometheus** (samt
**Grafana**), optionale Python-Pakete und — liegt die Datenbank noch in SQLite —
den Umzug nach **MariaDB**. Unbeaufsichtigt und mit `--check` fragt es nichts und
löst nichts aus; ein Zeitplan zieht nie still eine Datenbank um.

---

## ⚙️ Einstellungen

**Im Deck, Reiter „Einstellungen“.** Alle rund 671 Variablen aus `.env.example`
mit Gruppe, Vorgabe und Beschreibung, durchsuchbar. Je Zeile steht, woher der
Wert kommt — *vom Deck gesetzt*, *aus der .env* oder *Vorgabe*. Gespeichert wird
in der Datenbank (SQLite oder MariaDB); die Werte gelten beim nächsten Start
**vor** der `.env`:

```
Deck (Datenbank)   ›   .env   ›   Vorgabe im Code
```

- **„Aus der .env übernehmen“** kopiert die `.env` einmal in die Datenbank —
  ein Knopf, kein Automat: liefe es still beim Start, wirkte danach keine
  Änderung an der `.env` mehr.
- **„Zur .env zurück“** löscht einen Eintrag; es gilt wieder die Datei.
- Viele Werte liest der Bot nur beim Start — nach dem Speichern den Dienst neu
  starten (Knopf im Reiter).
- **Geheimnisse** (Tokens, Schlüssel, Passwörter) sind nur schreibbar; das Deck
  zeigt, *ob* sie gesetzt sind, nie welcher Wert.

> [!IMPORTANT]
> **Nur in der `.env`** — aus dem Deck wären sie ein Fernsteuer-Knopf auf den
> Server: die Datenbank-Verbindung (`DB_*`, `MARIADB_*`), der Deck-Zugang
> (`DASHBOARD_TOKEN`, `DASHBOARD_PIN`, `WEB_HOST`, Port, TLS, `TRUSTED_PROXIES`)
> und alles, was Code, Programme oder Pfade bestimmt (`UPDATE_*`, `*_CMD`,
> `*_BIN`, `*_DIR`, `*_PATH`). Ein solcher Eintrag in der Datenbank wird beim
> Start ignoriert und gemeldet.

**Das Minimum in der `.env`:**

```ini
BOT_TOKEN=123456:ABC-DEF…            # Telegram-Bot von @BotFather
ADMIN_CHAT_ID=123456789              # deine Telegram-ID (Alarme, Admin-Befehle)
```

OAuth: **[Twitch](docs/SETUP_TWITCH_OAUTH.md)** · **[YouTube](docs/SETUP_YT_OAUTH.md)** · Kick direkt im Deck.

> [!WARNING]
> **`.env` gehört nie ins Repository.** Sie enthält Cookies, OAuth-Tokens und
> Stream-Keys; ein einmal committetes Geheimnis steht für immer in der Historie.

---

## 🗄️ Datenbank

| | MariaDB (Vorgabe seit v5.3.1) | SQLite |
|---|---|---|
| **Wofür** | eigener Server, mit dem C-Treiber am wenigsten CPU je Abfrage, eigene Sicherung | eine Datei, kein Dienst — wo schon Daten in SQLite liegen, ohne Paketmanager oder unter 1 GB RAM |
| **Einrichten** | neue Installation: der Installer; bestehende: `bash tools/update.sh --mariadb` | nichts |

Der Installer richtet bei einer **neuen** Installation MariaDB ein — Server,
Datenbank, Nutzer, C-Treiber und Einstellungen. Lässt sich der Server nicht
einrichten, bleibt die Installation bei SQLite und sagt es. Eine **bestehende**
SQLite-Installation wird nie still umgestellt: `update.sh` empfiehlt den Umzug
und macht ihn nur auf Nachfrage oder mit `--mariadb`.

**Der Umzug** (`--mariadb`, `tools/zu_mariadb.py`) installiert den Server, legt
Datenbank und Nutzer an (Passwort nie in einer Befehlszeile), stoppt den Bot
kurz, zieht **jede Tabelle** um, **zählt nach** und stellt erst dann
`DB_BACKEND=mariadb` in die `.env` — vorher entsteht `.env.vor-mariadb-<zeit>`.
Ein nicht leeres Ziel wird nicht überschrieben, der Bot startet danach in jedem
Fall wieder. Vorher prüfen: `venv/bin/python tools/zu_mariadb.py --dry-run`.

> [!TIP]
> **Rückweg:** die SQLite-Datei bleibt unverändert liegen. `DB_BACKEND=sqlite` in
> der `.env` und neu starten — fertig.

Der **Datenbank-Wächter** misst alle fünf Minuten Antwortzeit, Größe, Zuwachs,
bei SQLite das Journal (`-wal`) und ob das Schema zum Code passt.

---

## 🕹️ Bedienung

### Telegram

Seit v4.2-W109 stehen alle Befehle in **einem** Verzeichnis
([`nc/befehle.py`](nc/befehle.py)) — Telegram und Discord registrieren daraus,
und `/help` baut auf beiden Plattformen die Liste daraus. Die 31 gemeinsamen
Befehle heißen **auf beiden Plattformen gleich**; die früheren
`sys_`-Namen auf Discord gibt es nicht mehr.

| Befehl | Wirkung |
|---|---|
| `/tiktok` `‹name›` | Profil-Analyse eines TikTok-Accounts |
| `/live` `@user` | Live-Status sofort pruefen |
| `/quelle` `‹name›` | Stream-Quellen eines Live-Nutzers messen — jeder Weg, ffprobe, mit Abhilfe |
| `/track_exact` `‹name›` | Exakten Usernamen tracken (ohne Korrektur) |
| `/pause` `@user` | Tracking pausieren |
| `/resume` `@user` | Tracking fortsetzen |
| `/unpause` `@user` | Auto-pausierte Quelle wieder aktivieren |
| `/bulkadd` `a b c` | Mehrere User auf einmal tracken |
| `/stoprec` `@user` | Laufende Aufnahme sauber beenden |
| `/cleanup` | Alte Aufnahmen aufraeumen |
| `/quota` | Speicher-Quota |
| `/teststream` `@user` | Recorder-Selbsttest |
| `/suche` `‹worte› [@name]` | In allen Aufnahmen suchen: Gesagtes, Chat, Notizen; ein Knopf schickt die Stelle als Clip |
| `/topusers` | Top-Streamer nach Aufnahmen |
| `/summary` | Tageszusammenfassung |
| `/aireset` | KI-Kontext zuruecksetzen |
| `/brain` | Brain-Lage: Regeln, Agenten, Empfehlungen |
| `/report` | Azrael-Sentinel-Wochenreport |
| `/cookies` `[holen]` | Cookie-Status — mit 'holen' selbst beziehen |
| `/sysres` | System-Ressourcen |
| `/logs` | Letzte Fehler aus dem Log |
| `/diag` | Vollstaendige Diagnose |
| `/einnahmen` | Einnahmen und Spenden |
| `/about` | Ueber diesen Bot |
| `/tracklist` | Getrackte Accounts anzeigen |
| `/track` `‹name›` | TikTok-User tracken |
| `/untrack` `‹name›` | TikTok-User nicht mehr tracken |
| `/recstatus` | Laufende Aufnahmen |
| `/stats` | Statistik |
| `/ai` `‹frage›` | AZRAEL fragen |
| `/help` | Alle Befehle anzeigen |
| `/spenden` | Projekt unterstützen: PayPal und Krypto-Adressen |
| `/start` | Einstieg und Kurzuebersicht (nur Telegram) |
| `/userinfo` `[@name \| ID]` | Telegram-Profil einer Person: Name, ID, Bio, Bild (nur Telegram) |
| `/update` | Update vom Repo einspielen (nur Telegram) |

<details>
<summary><h3>Discord — 68 Slash-Commands</h3></summary>

<br>

**Gemeinsam mit Telegram** *(gleicher Name, gleiche Wirkung)*
`/tiktok` · `/live` · `/quelle` · `/track_exact` · `/pause` · `/resume` · `/unpause` · `/bulkadd` · `/stoprec` · `/cleanup` · `/quota` · `/teststream` · `/suche` · `/topusers` · `/summary` · `/aireset` · `/brain` · `/report` · `/cookies` · `/sysres` · `/logs` · `/diag` · `/einnahmen` · `/about` · `/tracklist` · `/track` · `/untrack` · `/recstatus` · `/stats` · `/ai` · `/help` · `/spenden`

**Analyse**
`/status` · `/streaminfo`

**Tracking**
`/livenow` · `/restream_status` · `/follow` · `/unfollow`

**Aufnahmen**
`/topstreamers` · `/clips` · `/clip` · `/clipoftheweek`

**KI**
`/ask`

**System** *(Admin-Rolle nötig)*
`/botstats` · `/post_test`

**Community**
`/rank` · `/leaderboard` · `/daily` · `/profile` · `/event` · `/events`

**Moderation**
`/warn` · `/warnings` · `/clearwarns` · `/purge` · `/kick` · `/ban` · `/timeout`

**Server** *(Admin-Rolle nötig)*
`/setup_community` · `/setup_targets` · `/create_channel` · `/create_voice` · `/create_category` · `/create_role` · `/create_group` · `/assign_role` · `/remove_role` · `/set_channel_perms`

> Die Betreiberbefehle unter den gemeinsamen laufen auf Discord über den
> **Original-Telegram-Handler** (ein Update/Context-Shim) — eine Logik, kein
> Duplikat; ein Fix am Telegram-Handler wirkt auf Discord mit. Auf Discord
> brauchen sie die Admin-Rolle, auf Telegram die Freischaltung.
> `/track`, `/tracklist`, `/recstatus`, `/stats`, `/ai` und `/help` haben auf
> Discord eine eigene, für die Community offene Umsetzung; `/untrack` dürfen
> dort nur Admins oder wer das Tracking angelegt hat.
>
> Nur auf Telegram: *start* (Einstieg) und *update* — ein Update spielt Code
> auf den Server und gehört an die kleinste Tür, die Telegram-Freischaltliste,
> nicht an eine Discord-Rolle.

</details>

---

## 📡 Restream

```mermaid
flowchart LR
    SRC["🎥 TikTok-Quelle"] --> FF["ffmpeg<br/>Transcode wird erzwungen,<br/>sobald ein Zusatzziel aktiv ist<br/>feste 2s-Keyframes"]
    FF --> TEE{{"tee<br/>onfail=ignore"}}
    TEE --> K["🟢 Kick<br/>primär"]
    TEE --> T["🟣 Twitch<br/>optional"]
    TEE --> Y["🔴 YouTube<br/>optional"]
    K -.- V
    T -.- V
    Y -.- V
    V["🔎 restream_guard<br/>fragt die Plattform-APIs selbst<br/>90s Anlaufkarenz · 3× Hysterese<br/>UNKNOWN ≠ OFFLINE"]
    V ==>|"Ziel nachweislich tot →<br/>Prozess neu aufbauen"| FF

    classDef src fill:#1c2b3a,stroke:#2de1c2,color:#e6edf3
    classDef proc fill:#3a2415,stroke:#ff8c42,color:#ffd9a0
    classDef out fill:#1c2b1e,stroke:#53fc18,color:#e6edf3
    classDef guard fill:#241c3a,stroke:#a78bfa,color:#e6edf3
    class SRC src
    class FF,TEE proc
    class K,T,Y out
    class V guard
```

Ziele scharf schalten — im Deck unter Einstellungen oder in der `.env`:
`KICK_STREAM_KEY`, `TWITCH_ENABLED` + `TWITCH_STREAM_KEY`, `YOUTUBE_ENABLED` +
`YOUTUBE_STREAM_KEY`, Deckel `RESTREAM_MAX_CONCURRENT`. Sobald ein Zusatzziel
aktiv ist, wird transkodiert (feste 2-s-Keyframes) — die drei Plattformen
verlangen verschiedene GOPs. Ein Ziel gilt erst als online, wenn die Plattform
es selbst bestätigt: Anlaufkarenz 90 s, drei Fehlanzeigen in Folge,
„unbekannt“ ist nicht „offline“.

Im Sendebild steht auf Wunsch **AZRAEL als Figur** (`RESTREAM_OVERLAY=1`) —
der Mund geht genau dann, wenn er im Chat oder auf den Stream antwortet.

---

## 🧠 AZRAEL und die Wächter

`brain/` ist ein eigenständiger KI-Kern mit eigener Datenbank. Fehlt er, startet
der Bot wie ohne — jeder Baustein ist additiv und einzeln abschaltbar.
AZRAEL antwortet mit Anthropic (mit Key), lokal mit ik_llama.cpp (Qwen3-14B-Uncensored, `sudo bash tools/ikllama.sh`), sobald es läuft,
sonst über freie APIs — mit Budget und Tier-Steuerung.

### 🛰️ Die 19 Wächter

| Agent | Wacht über | Agent | Wacht über |
|---|---|---|---|
| `health` | Gesamtzustand | `restream_sentinel` | still scheiternde Restream-Ziele |
| `recovery` | festgefahrene Aufnahmen, Selbstheilung | `toxicity` | Toxizitäts-Wellen im Chat (Raid) |
| `scout` | neue Live-Quellen | `uptime` | Chat-Verbindungen, Reconnect-Flattern |
| `analytics` | Kennzahlen und Trends | `recording` | Aufnahmen, deren Datei nicht wächst |
| `learning` | Lernfortschritt des Wissensgraphen | `proxy` | TikTok-Fetch-Erfolg, 403-Blocks |
| `sentinel` | CrowdSec, blinde Abwehr | `swap` | Swap-Belegung, mit OOM-Schutz |
| `disk` | Plattenplatz, Stunden bis voll | `datenbank` | Antwortzeit, Zuwachs, Journal, Schema |
| `prometheus` | Alarmzentrale selbst: erreichbar, liest den Bot, Regeln, feuernde Alarme — startet neu | `grafana` | Anmeldung, Datenquelle, Dashboard — startet neu |
| `last` | wer die Kerne belegt (Whisper, Sprachmodell, Encodes, Chromium …), mit Abhilfe | `antwort` | AZRAEL angesprochen, aber keine Antwort — je Plattform, mit Grund |
| `plattform` | Titel und Zuschauer auf Kick, Twitch, YouTube — Fehlschläge in Folge, mit Abhilfe | | |

Die beiden letzten laufen nur, wenn Prometheus bzw. Grafana eingerichtet ist
(`PROMETHEUS_URL` / `GRAFANA_URL`). Neu starten dürfen sie über die
sudo-Regel, die `sudo bash tools/observability.sh` anlegt — genau drei feste
Befehle, sonst nichts. Abschalten der Selbstheilung: `BRAIN_ACT_PROMETHEUS=0`
bzw. `BRAIN_ACT_GRAFANA=0`.

Jeder Agent läuft isoliert — ein toter kann den Takt nie anhalten. Abschalten:
`BRAIN_AGENT_<NAME>=0`.

### 🛡️ SENTINEL-SHIELD

Deterministische Erkennung **vor** Banned-Words und **vor** jeder KI:

- **Anti-Doxxing** — Telefonnummern, IBAN, Wohnadressen, Koordinaten, E-Mail, Klarnamen-Ansagen
- **Anti-Hate/Drohung** — Volksverhetzung inkl. Code-Zahlen (mit Kaufkontext-Guard), Suizid-Aufforderung, Gewaltandrohung
- **Tarnungs-Normalisierung** — Leetspeak, Unicode-Homoglyphen (`ѕіеg` → `sieg`), Zero-Width-Zeichen, Diakritika (NFKD), Trennzeichen (`h-e-i-l`)

> [!NOTE]
> Der Shield ist bewusst auf **null False Positives** getrimmt: `Sieglinde`,
> `1488 euro`, `heiliger`, `e-mail` und echtes Kyrillisch bleiben unangetastet.
> Bei Moderation ist ein zu Unrecht bestrafter Zuschauer schlimmer als ein
> durchgerutschter Troll. Abschalten: `SENTINEL_SHIELD=0`.

---

## 🖥️ Dashboard

Das Deck läuft auf `127.0.0.1:8050` — von außen **nur** per SSH-Tunnel:

```bash
ssh -L 3000:localhost:8050 ubuntu@<server-ip>      # dann http://localhost:3000
```

| Reiter | Inhalt |
|---|---|
| **Übersicht** | Kennzahlen, Software-Stand mit Update, **Lagebild**: Kern, sieben Stationen, die Wächter an ihrem Arbeitsplatz mit Fortschritt bis zum nächsten Lauf, die Live-Nutzer mit Aufnahme- und Restream-Zustand |
| **Control · Streams** | Restream-Kontrollraum, Ziele, Live-Wand, Transkript |
| **Community** | Discord, Loyalty, Events |
| **System** | Ressourcen, Tunnel, **Prometheus & Grafana**, Live-Log, Fehler |
| **AZRAEL Brain · Betrieb · Insights** | Gehirn, Zielprüfung, Auswertungen |
| **Einstellungen** | alle Variablen, im Deck gesetzt und in der Datenbank gespeichert |

**Themen:** Messing (dunkel, Vorgabe) · Blaupause (hell) · Kontrast (WCAG AAA,
automatisch bei „mehr Kontrast“) · Phosphor (Nacht) · Leitstand (Neonblau) ·
Signal (Orange auf Schwarz). **Sprachen:** Deutsch,
Englisch, Spanisch — nach Browser oder per Auswahl. Als **PWA** aufs Handy:
Chrome → „Zum Startbildschirm hinzufügen“ (braucht HTTPS).

Weitere Seiten: `/brain` (Wissensgraph, Flotte), `/overlay` (Browser-Quelle für
OBS), `/api/selftest` („was ist gerade kaputt?“ — mit dem Befehl, der es behebt).

---

## 📈 Beobachtung

```bash
sudo bash tools/observability.sh --grafana     # oder geführt: bash tools/update.sh
```

- **Prometheus** als eigener Dienst, nur auf `127.0.0.1`, liest `/metrics`:
  Event-Loop, Gegendruck, Aufnahmen, Restreams, Prüfstand der Trackings, Quellen
  der Stream-Adressen, Tunnel- und Update-Lage, Schema, Log-Schleuse.
- **Grafana** mit fertigem Dashboard — **jeder** Messwert hat ein Panel, jedes
  Panel sagt, ab wann es ein Befund ist. Kein admin/admin: das Passwort wird
  erzeugt und steht in der `.env` unter `GRAFANA_ADMIN_PASSWORD`. Zugang per
  Tunnel: `ssh -L 3001:127.0.0.1:3000 <server>`.
- **16 Alarmregeln** mit `promtool`-Tests: Bot weg, Neustart-Schleife,
  Datenbank, Platte, Event-Loop, Deskriptoren, überfällige Trackings, Live ohne
  Stream-Adresse, Tunnel, Update ohne Neustart, Schema neuer als der Code, …
- In die `.env` kommen `PROMETHEUS_URL` und `GRAFANA_*`; das Deck (System →
  „Prometheus & Grafana“) fragt damit nach, ob Prometheus den Bot wirklich liest.

---

## 🚀 Betrieb

```bash
sudo systemctl enable --now nightcrawler
journalctl -u nightcrawler -f
curl -s localhost:8050/healthz | python3 -m json.tool
```

| Weg | Wann |
|---|---|
| **Update-Funktion** (Deck, `/update`) | der normale Weg — holt den Stand aus GitHub, startet ihn zur Probe, danach neu starten |
| **`tools/zurueck.py`** | der Weg zurück, wenn der Bot nach einem Update nicht mehr startet |
| **`tools/deploy.sh <build.zip>`** | Archiv aus `tools/build_release.py`; prüft im Nebenverzeichnis, schwenkt erst bei Grün um und spielt bei Fehlern das Backup zurück |
| **Totmann-Meldung** | `OnFailure=nightcrawler-notify@%n.service` — stirbt der Prozess, kommt eine Nachricht mit den letzten Logzeilen, danach höchstens alle 30 Minuten eine mit der Zahl der Versuche |

Ausführlich: **[`docs/DEPLOY.md`](docs/DEPLOY.md)** · **[`docs/START_HIER.txt`](docs/START_HIER.txt)**.

---

## 🛡️ Sicherheit

| Regel | Warum |
|---|---|
| **Deck nur auf `127.0.0.1`** | ohne Token und PIN erzwungen; Zugang per SSH-Tunnel |
| **`.env` nie im Repo, nie im Archiv** | Cookies, OAuth-Tokens, Stream-Keys |
| **Geschützte Einstellungen** | Zugang, Befehle, Pfade und Datenbank-Verbindung nur aus der `.env` |
| **Redaction beim Logging** | Cookies, Keys und Tokens werden vor dem Loggen geschwärzt |
| **Ledger mit Hash-Kette** | append-only; Korrektur ist eine Gegenbuchung |

> [!WARNING]
> **Geld nicht vermischen.** Spenden-Telemetrie sind **Schätzwerte**, das
> Einnahmen-Journal (`nc/ledger.py`) sind gebuchte **Auszahlungen**. TikTok-Gifts
> gehen an den getrackten Streamer und laufen in **keine** Geldsumme.

Sicherheitslücke gefunden? → **[`docs/SECURITY.md`](docs/SECURITY.md)** — bitte kein öffentliches Issue.

---

## 🩺 Fehlersuche

```bash
curl -s localhost:8050/api/selftest | python3 -m json.tool
```

Jeder Befund mit dem Befehl, der ihn behebt. Live, aber kein Restream? In
Telegram `/quelle ‹name›` — misst jeden Weg zur Stream-Adresse. Die
Störungsbilder und ihre echten Ursachen: **[`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md)**.

---

## 🧪 Entwicklung

```bash
python3 test_smoke.py ; python3 test_nc_modules.py ; python3 test_restream.py
python3 -m pytest -k w145          # eine Welle einzeln
python3 tools/ncpatch.py find "donations"      # wo steht etwas in bot.py?
```

`bot.py` hat 30.765 Zeilen und wird nie ganz gelesen — die Navigationskarte
`.claude/INDEX.md` kennt 411 Routen und 819 Funktionen mit Zeilennummer. Vor
jedem Pull Request läuft die vollständige Prüfkette aus
**[`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md)**: Lint, Templates, Doku-Zahlen,
Sperren gegen stille Fehlerpfade und Riesenfunktionen, Übersetzungskatalog,
Überdeckung — jede neue Aussage per Mutationsprobe gegengeprüft.

```
bot.py · discordbot.py · telegramversand.py · brain_bridge.py
nc/          Fachmodule, nc/routes/ Blueprints
brain/       KI-Kern und Wächter
templates/   Deck, Brain-Seite, Overlay, PWA      website/   öffentliche Seite
locales/     de · en · es                          tools/     Installer, update.sh, Prüfwerkzeuge
deploy/      Prometheus, Grafana, Alarmregeln      docs/      Anleitungen, Changelog
```

---

## 🆕 Neu in v5.45

**„Wer wirklich sendet“ (5.45.1)** — automatisch pausierte Nutzer stehen nicht mehr dauerhaft auf LIVE.

**„Auf einen Blick“ (5.45.0)** — die Telegram-Benachrichtigungen neu gestaltet.

- LIVE mit Titelbild, Titel, Zuschauern, Startzeit, Followern und Qualität; OFFLINE mit Dauer, Besuchern und
  der Bilanz der Aufnahmen. Alle anderen Meldungen folgen demselben Aufbau.

**„Jede Antwort übersetzt“ (5.44.1)** — Telegram antwortet in der Sprache der Oberfläche.

- Rund 300 Texte kamen in Englisch und Spanisch noch deutsch an. Die deutsche Ausgabe ist unverändert.

**„Zeile für Zeile“ (5.44.0)** — ein Durchgang durch das ganze Projekt.

- **Sicherheit:** Das Statusbild beim Login konnte fremde Befehle als root ausführen. Nach dem Update
  einmal `sudo bash tools/motd.sh --install` ausführen, die installierte Kopie erneuert das Update nicht.
- Den Claude-Schlüssel im Deck zu speichern tat nichts und meldete Erfolg. Backups und mehrere Knöpfe
  scheiterten still. Jetzt steht der Grund da.
- `tools/deploy.sh` rollt einen Bot mit eigenem TLS nicht mehr zurück, `/daily` zahlt nur noch einmal.
- Rund 110 Antworten sind jetzt auch auf Englisch und Spanisch übersetzt.

## Neu in v5.43

**„Schlüssel passt“ (5.43.1)** — CrowdSec wird wieder erkannt.

- Ein im Deck gesetzter Schlüssel gilt sofort. Steht CrowdSec auf einem anderen üblichen Port, findet der
  Bot es selbst. Klappt die Verbindung nicht, nennt das Deck den wirklichen Grund.
- Ein Aufruf der Brain-Seite konnte den Arbeitsspeicher füllen, und eine unlesbare Zahl in den
  Einstellungen den nächsten Start verhindern. Beides ist behoben.

**„Angekommen“ (5.43.0)** — jede fertige Aufnahme kommt an, vollständig und nur einmal.

- Scheitert ein Teil des Uploads, schickt der Bot genau diesen nach. Bisher war er verloren. Ein
  Netzausfall darf bis zu zwei Tage dauern, und ein Neustart mittendrin schickt nichts doppelt.
- Bekommen mehrere Gruppen dieselbe Aufnahme, lädt der Bot sie nur einmal hoch. Bei drei Gruppen
  sind das 0,5 statt 1,5 GB, mit einem Zehntel des Arbeitsspeichers.
- Videos stehen in Telegram mit Vorschaubild und Länge statt als leere Kachel mit 0:00.
- Zusammengefügte Sitzungen laufen in der richtigen Geschwindigkeit, auch wenn in ein Stück schon
  der Chat eingebrannt ist.
- Neu im Deck unter „Betrieb“: wartende Uploads mit Grund, Aufnahmen noch einmal senden,
  zusammengefügte Dateien herunterladen, senden und löschen.

## 🆕 Neu in v5.42

**„Hinter der Tür“ (5.42.0)** — der Bot findet private Lives.

- Einem Fremden sagt TikTok bei einem privaten Konto immer dasselbe, ob es sendet oder nicht. Der
  Bot fragt jetzt zusätzlich den Raum-Server, der den Unterschied kennt, und meldet das Live in
  Telegram. Das gilt auch für Lives nur für Freunde.
- Sehen und aufnehmen kann er es nur mit den Cookies eines TikTok-Kontos, das der Streamer
  zugelassen hat. Ob die Anmeldung gilt, steht in `/cookies` und im Deck.
- Aufnehmen ist ausgeschaltet, bis du es im Deck unter „Eingeschränkte Lives“ einschaltest:
  Mitschneiden ohne Erlaubnis des Streamers kann strafbar sein (§ 201 StGB).
- Private Lives gehen nie in den Restream und nie nach Discord oder auf die Website.
- Nachsehen am Server: `venv/bin/python tools/zugang_mess.py --trackings`.

## 🆕 Neu in v5.41

**„Klartext“ (5.41.0)** — der TikTok-Status stimmt, und `/userinfo` sagt viel mehr.

- Das Ende eines Streams fällt nach etwa 50 Sekunden auf statt nach zwei bis drei Minuten, ein
  neuer Live früher: bei 40 Trackings alle 40 statt alle 90 Sekunden.
- Namen, die noch nie live waren, bleiben nicht mehr auf „unbekannt“ stehen. Gibt es einen Namen
  nicht oder ist das Konto privat, sagen das Deck, `/live` und `/track`.
- Ändert jemand seinen TikTok-Namen, zieht das Tracking mit, samt allem, was daran hängt.
- `/userinfo` nennt dazu das ungefähre Kontoalter, Status, Geschenke, Öffnungszeiten,
  Privatsphäre, Rechte in der Gruppe und was der Bot selbst über die Person weiß.

## 🆕 Neu in v5.40

**„Steckbrief“ (5.40.0)** — `/userinfo` zeigt in Telegram das Profil einer Person.

- Name, ID, Benutzername, Bio, Geburtstag, eigener Kanal, Premium, Profilbild und in
  Gruppen die Rolle: was Telegram dem Bot zu dieser Person gibt.
- Nennen lässt sie sich als Antwort auf eine Nachricht, weitergeleitet, als Kontakt, per
  ID, `@name` oder Link, oder im privaten Chat über den Knopf „Person auswählen“.
- Zu einem `@name` gibt Telegram einem Bot keine ID. Dann kommen Name, Bio und Bild von der
  öffentlichen Seite, und die Antwort sagt, wie man den Rest bekommt.
- Fremde Profile sieht nur, wer in `ALLOWED_USER_IDS` oder `ALLOWED_CHAT_IDS` steht.

## 🆕 Neu in v5.39

**„Nahtlos“ (5.39.0)** — Aufnahmen haben keine Lücken mehr, und das Deck passt aufs Handy.

- Die nächste Datei läuft schon, bevor die alte endet. Bisher fehlten alle 28 Minuten 4 bis
  5 Sekunden, in geplanten Fenstern bis zu 60.
- Eine Aufnahme aus dem Deck läuft so lange wie eingestellt und endet nicht mehr, wenn
  TikToks Adresse abläuft. Hängt die Quelle, geht es mit einer neuen Datei weiter.
- Beim Zusammenfügen einer Sitzung laufen die doppelten Sekunden nur einmal.
- Auf dem Handy ragt nichts mehr aus dem Bild, auch quer. Die Schrift ist lesbar, jeder
  Knopf lässt sich treffen, und das iPhone zoomt bei Eingaben nicht mehr hinein.

## 🆕 Neu in v5.38

**„Ortszeit“ (5.38.0)** — viele Zeiten im Deck standen in UTC, also eine Stunde daneben und
im Sommer zwei. Jetzt gilt überall deine Uhr, auch über Neujahr und die Zeitumstellung.

- Geplante Aufnahmefenster nehmen wirklich auf. Bisher wurden sie nur gespeichert.
- Tagesbericht und Sicherung laufen genau einmal am Tag und werden nach einem Neustart
  nachgeholt, der Wochenrückblick auf Discord ebenso.
- „Heute“, beste Sendezeiten, Spendenziel und Steuerjahr rechnen in Ortszeit.
- Der Alarm bei hoher Fehlerquote zählt wieder eine Stunde und nicht zwei bis drei.
- AZRAEL weiß, welcher Tag und wie spät es ist.
- `ZEITZONE` legt fest, welche Zone gilt. Ohne sie gilt die des Servers.

## 🆕 Neu in v5.37

**„Eigene Stimme“ (5.37.0)** — AZRAEL lässt sich nichts mehr in den Mund legen. Bisher
genügte ein passender Anzeigename, und er schrieb und sprach Hetze im Namen des Kanals
oder las seinen kompletten Auftrag vor. Jetzt wird geprüft, bevor etwas hinausgeht.

- Was der Kanal einem Zuschauer nicht durchgehen ließe, sagt AZRAEL auch selbst nicht:
  weder im Chat noch über die Stimme, im Sendebild oder auf Discord.
- Anstößige Namen erscheinen als „Zuschauer“, Hetze aus dem TikTok-Chat gar nicht.
- Schweigt AZRAEL deshalb, stehen Grund und Wortlaut im Deck unter Moderation.
- Alarme an Discord, ntfy, Pushover und Webhooks sagen im Log, wenn sie nicht ankommen.
- Deck und Overlay laden keine fremden Skripte mehr.

**„Frisch gestartet“ (5.37.1)** — nach einem Neustart des Servers schwieg der Bot bis zu
einer Stunde lang, auch bei „Platte voll“ und hoher Fehlerquote. Clips, Streamtitel und
Antworten blieben in den ersten Minuten ebenfalls aus. Jetzt meldet er sich sofort.

## 🆕 Neu in v5.36

**„Hausrecht“ (5.36.0)** — Kick, Twitch und YouTube werden gleich moderiert, und der
Filter trifft die Richtigen. An 144 harmlosen Chatzeilen schlug er bisher bei 64 an,
jetzt bei 6, und er erkennt mehr von dem, was wirklich raus muss.

- Hetze führt überall sofort zur Auszeit. Fremdwerbung wird erst verwarnt, und wer
  verwarnt wird, hat Zeit zu reagieren.
- Verstöße verschwinden aus dem Chat. Das lässt sich im Deck abschalten.
- AZRAEL antwortet nicht mehr auf sich selbst und schreibt jede Antwort nur einmal.
- Während die KI nachdenkt, läuft die Moderation weiter.
- Lehnt eine Plattform etwas ab, steht im Log und im Deck, warum.

**Nach dem Update einmal einschalten:** Die Schalter der Moderation wurden bisher nie
gespeichert und standen nach jedem Neustart wieder auf „aus“. Ab jetzt bleiben sie.

## 🆕 Neu in v5.35

**„Ausdauer“ (5.35.0)** — fällt die Leitung zu einer Plattform aus, senden die
anderen weiter. Bisher hing alles an einem gemeinsamen Sender, und ein Aussetzer
bei Twitch nahm nach einer halben Minute auch Kick mit. Jetzt verbindet sich jedes
Ziel selbst neu, und im Deck steht je Ziel, was dort wirklich ankommt.

- Nach einem kompletten Netzausfall ist die Sendung nach rund 5 statt 25 Sekunden
  wieder da.
- War Telegram nicht erreichbar, kommt die LIVE-Meldung nach, und die Aufnahme
  wartet nicht mehr darauf.
- Der Bot räumt seine Protokolle jetzt täglich selbst auf. Bisher galten die
  Fristen im Deck nur, wenn jemand `/cleanup` schrieb.
- Große Bestände laden schneller: Mit einem Jahr Daten braucht die
  Beobachtungsliste 0,03 statt 2 Sekunden.

**Vor dem Update lesen:** Der erste Lauf löscht alle Protokollzeilen, die älter
sind als ihre Frist. Wer sie behalten will, stellt die Fristen vorher hoch, siehe
[Changelog](docs/CHANGELOG.md).

## 🆕 Neu in v5.34

**„Nahtlos“ (5.34.0)** — ein Neustart kostet keine Aufnahme mehr. Was gerade
läuft, wird abgeschlossen und nach dem Start an alle Gruppen und Discord
geschickt; bisher wurde es hart beendet, und der Chat las „OFFLINE“, obwohl
weitergesendet wurde. Nach einem Absturz gilt dasselbe.

- Die Sendung ist nach dem Start nach rund 8 statt 38 Sekunden wieder da, die
  24/7-Pause nach 5 statt 53.
- Kein „OFFLINE“ und „LIVE“ mehr im Wechsel, wenn nur die Stream-Adresse erneuert
  wird. Das kam rund alle 28 Minuten.
- Discord kündigt jetzt auch den zweiten Stream eines Streamers an und zeigt am
  Ende die Bilanz.
- Vor dem Neustart steht da, welche Aufnahmen gerade laufen.

## 🆕 Neu in v5.33

**„Generalprobe“ (5.33.0)** — ein Update kann den Bot nicht mehr still kaputt
machen. Bevor eine Datei geschrieben wird, startet der neue Stand in einem
eigenen Ordner auf diesem Rechner: alle Module, die Datenbank, eine Seite des
Decks. Scheitert das, bleibt alles, wie es ist, und das Deck nennt den Grund und,
wenn ein Paket fehlt, den Befehl dazu.

- Vor dem Einspielen steht da, was sich geändert hat und ob die Prüfungen bei
  GitHub bestanden sind. „Trotzdem einspielen“ gilt nur für genau den Stand, dessen
  Befund angezeigt wurde.
- Ist die Platte voll, bleibt der alte Stand vollständig. Bisher war er danach halb
  ersetzt.
- „Zurückrollen“ geht Schritt für Schritt weiter zurück und nennt vorher das Ziel.
  Startet der Bot gar nicht mehr, hilft `python3 tools/zurueck.py`.
- Die Totmann-Meldung kommt sofort und dann höchstens alle 30 Minuten. Bisher kam
  sie bei jedem Startversuch, also alle zehn Sekunden.

## 🆕 Neu in v5.32

**„Weitergesagt“ (5.32.0)** — ein Suchtreffer geht als Clip an Telegram. Unter
`/suche` steht je Fundstelle ein Knopf: Der Ausschnitt (eineinhalb Minuten ab der
Stelle) kommt in den Chat, in dem gefragt wurde, mit Streamer, Tag und dem
gefundenen Satz. Im Deck schickt der Knopf neben dem Video denselben Clip an alle
Telegram-Gruppen, die den Streamer verfolgen, und sagt, ob er angekommen ist.

- Geschnitten wird als Kopie, ohne den Encoder neben der Sendung zu belasten. Ist
  der Ausschnitt für Telegram zu groß, wird er kürzer statt schlechter.
- Höchstens zwei Clips gehen zugleich raus. Derselbe Clip kommt in einem Chat
  frühestens nach zehn Minuten wieder.

## 🆕 Neu in v5.31

**„Fundstelle“ (5.31.0)** — „Wer hat das gesagt, und wann?“ Die Übersicht hat
jetzt eine Suche über alle Aufnahmen: was gesprochen und was im Chat geschrieben
wurde, dazu Notizen, Marken und Kapitel. Ein Klick auf den Treffer zeigt das
Video ab dieser Stelle, daneben den Text der eineinhalb Minuten drumherum.
Dasselbe gibt es als `/suche ‹worte› [@name]` in Telegram und Discord.

- Mehrere Wörter müssen innerhalb einer Minute fallen, „in Anführungszeichen“
  genau so hintereinander. Auch Wortteile zählen: „politik“ findet
  „Kommunalpolitik“.
- Die Suche kostet im Leerlauf nichts. Es gibt keinen Index, der mitläuft; der
  Text entsteht bei AZRAELs Transkript und im Chat-Mitschnitt ohnehin.
- Durchsuchbar ist, was ab dieser Fassung aufgenommen wird. Gesprochenes ist
  dabei, wo AZRAEL live mithört. Mit `ARCHIVE_INDEX_ENABLED=1` transkribiert der
  Bot auch ältere Aufnahmen nach, das kostet Rechenzeit.
- Wird eine Aufnahme gelöscht, geht ihr Text mit.

## 🆕 Neu in v5.30

**„Sparflamme“ (5.30.0)** — dieselbe Sendung mit weniger Rechenzeit, jede Zahl
vorher und nachher gemessen (CPU-Kerne):

| | vorher | jetzt |
|---|---|---|
| Restream, Studio-Layout 1080p30 | 1,47 | 1,06 |
| Pausenbild mit AZRAEL, während die Quelle sendet | 0,37 | 0 |
| Browser hinter dem HTML-Overlay | 1,2 | 0,13 |

Die gezeichnete Oberfläche ist Bild für Bild dieselbe. Ein einziger Punkt kostet
etwas: Der Encoder läuft mit `superfast` statt `veryfast`, gemessen höchstens
0,13 dB schlechter; wer das nicht will, setzt `RESTREAM_X264_PRESET=veryfast`.
Beim Messen gefunden und behoben: Wechselte die Quelle zwischen Hoch- und
Querformat, ging das neue Bild verzerrt hinaus.

## 🆕 Neu in v5.29

**„Ernstfall“ (5.29.0)** — die Tests laufen jetzt bei jeder Änderung auch gegen
echte MariaDB-Server (10.11 und 11.8), also gegen das, worauf der Betrieb
steht. Der teuerste Fund: die tägliche MariaDB-Sicherung ließ sich mit keinem
Werkzeug des Projekts zurückspielen. `tools/dbwiederher.py` baut daraus jetzt
eine neue Datenbank neben der laufenden, zeigt die Zeilen und stellt um —
Anleitung in [`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md#eine-sicherung-zurückholen).
Der Datenbank-Import kürzt nichts mehr still und lehnt halbe Exporte ab, und
Ranglisten springen bei Gleichstand nicht mehr.

## 🆕 Neu in v5.28

**„Bestandsaufnahme“ (5.28.0)** — eine vollständige Programmanalyse: dieselben
Daten gegen SQLite **und** MariaDB, 57 kaputte Antworten gegen jede Funktion,
die mit Twitch, YouTube und Kick spricht, das Deck im Browser. Der Betrieb
läuft auf MariaDB, die Tests liefen fast nur auf SQLite — dort lagen die
teuersten Funde: der Datenbank-Export brach nach dem Kopf ab, und jede
Systemsicherung ging ohne das Gedächtnis der KI raus. Dazu blockierte ein
gescheitertes Update jedes weitere bis zum Neustart, ein Fehlerstatus der
Plattformen hieß „nicht live, 0 Zuschauer“, geplante Ankündigungen fielen aus,
wenn der Bot in ihrer Minute neu startete, und AZRAELs Stimme aus dem Deck
überlebte keinen Neustart. Fünf Funktionen waren nie gelaufen, weil ein stilles
`except` den Programmfehler darin verdeckte.

## 🆕 Neu in v5.27

**„Gegenstelle“ (5.27.0)** — Telegram verwirft eine HTML-Nachricht mit einem
einzigen losen `<` oder über 4096 Zeichen **ganz**, und der Bot schickt fast
alles als HTML. Der Befehls-Fuzz aus 5.22 konnte das nie finden: seine
Attrappe nahm jede Nachricht an. `nc/tghtml.py` baut Telegrams Prüfung jetzt
nach (tdlib `parse_html`: erlaubte Tags, Verschachtelung, Entities, Länge nach
dem Parsen), und `_safe_send` prüft vorher. Was Telegram ablehnen würde, geht
als Klartext raus, zu lang wird geteilt, und die Quelle steht auf ERROR — bis
dahin endete ein Live-Hinweis mit „<3“ im Titel auf einer Warnzeile, und es kam
nichts an. Dazu zwei Quellen: `/diag` setzte Fehlertexte und Pfade ungeprüft
in die Tabelle, und `/logs` maß den Text vor dem Maskieren.

## 🆕 Neu in v5.26

**„Gegenprobe“ (5.26.0)** — zwei Stellen, die das Gegenteil dessen sagten, was
der Code tut. `brain/test_m6.py` erwartete seit B120, dass die Cloud-Reserve
nicht antwortet; er war nur ohne Netz grün und lief deshalb in keiner CI. Er
prüft die KI-Kette jetzt mit einer Attrappe in beide Richtungen, und die CI
fährt ihn und `test_bughunt` mit. Und 503-Antworten mit dem Kennzeichen
„vorübergehend“ trafen auch echte Fehler: Restream- und Kick-Start nannten
**jeden** `RuntimeError` „Event-Loop nicht bereit“, das Deck verschluckte die
Meldung und riet zum Warten. Jetzt heißt nur der hochfahrende Loop so;
Stream-Prüfung und Profilabfrage trennen 503 (Startfenster), 504 (Frist),
502 (Gegenstelle) und 500 (Programmfehler), und transiente 503 stehen nach
einem Neustart auf INFO statt im ERROR-Log.

## 🆕 Neu in v5.25

**„Klartext“ (5.25.0)** — das Deck ist in Englisch und Spanisch vollständig.
Seine Ansichten entstehen als mehrzeilige Template-Literale, und der
Übersetzungs-Extraktor las sie nur einzeilig: Knöpfe, Kopfzeilen und Hinweise
blieben in der englischen Oberfläche deutsch. Ein eigener Zerleger findet jetzt
647 Texte mehr (2789 Einträge je Sprache). Dazu ein Messwerkzeug für den Fall
„live, aber keine Stream-Adresse“: `tools/livedetail_mess.py` fragt je Tracking
drei TikTok-Wege ab und prüft gefundene Adressen per ffprobe. Ergebnis der
ersten Messung: `/api/live/detail/`, den yt-dlp in genau diesem Fall ruft, ist
von TikTok abgeschaltet (HTTP 400, „live detail API is deprecated“). Auf dem
Server: `venv/bin/python tools/livedetail_mess.py --trackings`.

## 🆕 Neu in v5.24

**„Bordmittel“ (5.24.0)** — Sicherheit statt Tempo. Für drei Lücken in orjson
(10.12., Use-after-free und Schlüsselcache in `loads()`, Pufferüberlauf in
`dumps()`) gibt es keine behobene Fassung; das Deck liest und schreibt JSON
deshalb mit der Standardbibliothek, und discord.py ebenso, auch wenn orjson noch
installiert ist. Nichts wird dabei lockerer: NaN, 1e400, einzelne Surrogate und
zu tiefe Verschachtelung bleiben ein 400. filelock steht auf mindestens 4.3.0
(30 Lücken in 4.2.5). Neu ist die **Paketlage**: weil die Update-Funktion kein
pip ausführt, meldet der Bot beim Start und im Selbsttest jedes Paket unter
seiner Grenze — mit dem Befehl, der es behebt.

**„Eigner“ (5.24.1)** — dieser Befehl scheiterte beim Betreiber mit „Permission
denied“: in seiner venv lagen Pakete, die irgendwann als root installiert worden
waren. Die Abhilfe läuft jetzt als Dienstnutzer und gibt die venv vorher per
`chown` zurück, wenn dort Fremdes liegt. `update.sh` ruft pip als Eigner der
venv statt als der, der es startet — `sudo bash tools/update.sh` hatte genau
diese root-eigenen Pakete erzeugt.

## 🆕 Neu in v5.23

**„Antwort“ (5.23.0)** — die Discord-Hälfte der Befehls-Fehlersuche. Alle 41
eigenen Slash-Befehle liefen gegen Attrappen, die ablehnen wie Discord, und
siebzehn sagten etwas Falsches: `/kick` und `/ban` mit langem Grund handelten
und meldeten dann „Fehler“, ein langer `/warn`-Grund machte `/warnings`
dauerhaft unbrauchbar, eine falsche Farbe legte die Rolle still ohne Farbe an,
`/clips` fand Clips von Namen mit Punkt nie, und `/untrack`, `/unfollow` und
`/clearwarns` meldeten Erfolg, wo es nichts zu beenden gab. Jetzt wird vor der
ersten Wirkung geprüft, Rollenvergabe sagt vorher, warum sie nicht geht, und
`/event` lehnt vergangene, zu ferne und titellose Termine ab.

## 🆕 Neu in v5.22

**„Befehle“ (5.22.0)** — die Fehlersuche der letzten beiden Fassungen auf der
Befehlsseite. 609 Aufrufe von 29 Telegram-Befehlen mit bösen Argumenten liefen
ohne eine Ausnahme durch — der Befund war eine *freundliche* Antwort: `/track -1`
meldete „TRACKING AKTIV“, `/bulkadd` nahm `x` und 40 Ziffern an. Jetzt nehmen
`/track`, `/track_exact` und `/bulkadd` nur Namen, die TikTok vergeben kann, und
`/bulkadd` nennt die abgelehnten. Discords `/timeout` und `/purge` tragen ihre
Grenzen in der Signatur (höchstens 28 Tage bzw. 100 Nachrichten), und das
Lernmodul schreibt seinen Zustand atomar.

**„Grenze“ (5.21.0)** — gelöscht wird nur, was die Vorschau gezeigt hat, und
keine Zahl reißt mehr eine Route um. Drei Löschknöpfe des Decks —
Wartungs-Retention, Speicher-Aufräumen und verwaiste Dateien — rechneten beim
Klick neu und nahmen, was sie *jetzt* trafen; jetzt schicken sie die Liste aus
ihrer Vorschau zurück, und was seither dazugekommen ist, bleibt liegen und
wird als „nicht bestätigt“ gemeldet. Beide Retentionen löschen über eine
gemeinsame Schleife (Datei, dann Zeile, je Datei gesichert, Abbruch beim
ersten Datenbankfehler), und eine unlesbare Datenbank heißt 503 statt
„0 Treffer“. Dazu die Nachbarklasse von 5.20: eine Nummer im Pfad über
2⁶³ war bei 33 der 51 Regeln mit Nummer ein 500, jetzt 404; `"²"` galt an 38 Stellen als Ziffer
— eine davon vor jeder Anmeldung, im PIN-Cookie.

**„Eingang“ (5.20.0)** — Eingabefehler sind 400, nie 500. Eine Fehlersuche
über alle schreibenden Routen des Decks fand 74, die an einem Anfragekörper
starben, der kein JSON-Objekt ist, und rund 40, die an einem Feld vom falschen
Typ starben — jedes Mal 500 mit ERROR-Zeile. Ein Riegel vor jeder schreibenden
Route lehnt jetzt Listen, Texte, Zahlen, kaputtes JSON und NaN/Infinity ab, und
`nc/koerper.py` liest Felder streng: die Antwort nennt das Feld und den Grund.
Schwerer wogen zwei Stellen, die nicht abstürzten: die Regel-Retention las
„abc“ oder ein leeres Feld als „ohne Altersgrenze“ und hätte beim Anwenden jede
nicht markierte Aufnahme gelöscht, und kaputtes JSON lief bei manchen Routen
als leeres Update durch. Gelöscht wird jetzt nur noch die Anzahl, die die
Vorschau gezeigt hat; trifft die Regel inzwischen mehr, antwortet der Server
mit 409 und löscht nichts.

**„Wechsel“ (5.19.0)** — AZRAELs Figur per Knopf. Im Leitstand der Übersicht
steht im Kopf von *SENDUNG · LIVE* der Knopf „3D-Avatar aktivieren“ bzw.
„deaktivieren“. Der Wechsel greift sofort und unterbricht nichts: der neue
Bildsatz wird im laufenden Writer zwischen zwei Bildern getauscht, die FIFO
zum Sender bleibt offen. Gespeichert wird über die Deck-Einstellungen
(`AVATAR_FIGUR`), also überlebt die Wahl jeden Neustart. Fehlt der Figur die
Ruheschleife, lehnt der Server ab und nennt den Befehl zum Erzeugen; eine
`.env`-Zeile mit `RESTREAM_AVATAR_*`, die die Figur überstimmt, nennt das Deck.

**„Gestalt“ (5.18.0)** — AZRAEL als 3D-Figur, selbst gebaut. Ohne Vorlage
und ohne Fremdmodell entsteht er aus Code und liegt als offenes Avatar-Format
vor: `assets/azrael3d/azrael.vrm` (VRM 1.0, Skelett, Mundbilder und Lidschlag
als Morph-Ziele, lädt in VSeeFace, Warudo oder VMagicMirror). Die Schleifen
fürs Sendebild werden **aus dieser Datei** gerendert — Ruhe, Sprechen in
Vokalen, AFK als Haltung — und haben dieselben Namen und Maße wie die 2D-Figur.
`AVATAR_FIGUR=3d` schaltet um, Vorgabe bleibt `2d`; Mundpegel, Pausenbild und
Füller laufen unverändert. `python3 tools/vrm.py datei.vrm` prüft jede Figur.

**„Lippe“ (5.17.0)** — AZRAELs Mund folgt dem, was wirklich zu hören ist.
Mit Stimme (`RESTREAM_TTS=1`) misst der Bot den Pegel des Tons, der in die
Sendung geht, und öffnet den Mund in drei Stufen; Pausen zwischen Wörtern
schließen ihn. Ohne Stimme spricht der Mund die gebrannte Zeile mit: Vokale
öffnen, m/b/p schließen die Lippen, und er hört auf, wenn die Zeile aus dem
Bild ist. Der Körper bleibt dabei in der Ruhe-Bewegung, nur der Mund wechselt
(`assets/azrael/mund.png`, erzeugt aus der gelieferten Ruheschleife). Signal-
und Testton öffnen den Mund nicht. `AVATAR_MUND=schleife` stellt die alte
Sprechschleife zurück.

**„Austausch“ (5.16.0)** — vier Bausteine getauscht, jeder mit Rückweg. Der
YouTube-Chat kommt als **Strom** statt als Abfrage alle paar Sekunden. YouTube
schließt jede Verbindung nach rund zehn Sekunden; ein Takt verteilt deshalb das
Restkontingent bis Mitternacht pazifischer Zeit, und der Chat bleibt den ganzen
Tag lesbar, statt nach gut zwei Stunden taub zu werden. Das Transkript läuft über **Parakeet**
(Whisper übernimmt ohne Paket oder bei einem Ausfall), AZRAEL spricht auf
Wunsch mit **Kokoro** (Piper bei jedem Fehlschlag), und der Installer kennt
das MoE-Sprachmodell **Qwen3.5-35B-A3B** — ab rund 29 GB RAM als Vorgabe, ohne
ein schon liegendes Modell zu verdrängen. `tools/modellmessung.py` misst die
Tausche auf der eigenen Box, bevor umgestellt wird.

**„Signal“ (5.15.0)** — die Übersicht als Lageraum: ein Netz aus Quelle,
Nutzern, Sendebrücke, Plattformen, AZRAEL und Wächtern, in dem nur die
Kanten laufen, über die gerade Daten fließen; eine Lagematrix, die für jeden
Tab die letzten 30 Minuten zeigt (je Minute die schlechteste Lage); und
„Sendung · live“ mit Zuschauern aller drei Plattformen, Chat je Minute,
Antwortquote von AZRAEL und der Latenz des Bots. Eine Prüfzeile sagt, wie
viele Quellen gelesen wurden und welche nicht. Dazu das Thema **Signal** —
Orange auf Schwarz mit gefüllten Titelleisten. Auf dem Handy ist die
Übersicht ab dem Software-Stand nicht mehr leer.

**„Gleichstand“ (5.14.0)** — Twitch und YouTube können, was Kick kann: der
Living-Title und der Pausentitel stehen auf allen drei Plattformen (YouTube
höchstens alle 30 Minuten, des Kontingents wegen), die Zuschauerkurve zählt
alle drei, und AZRAEL beantwortet Fragen, moderiert und clippt Chat-Hype aus
jedem Chat. Super Chats, Super Sticker und neue Mitglieder auf YouTube
bekommen Overlay und Dank. Drei neue Wächter sagen, **wer** die Kerne
belegt, **wo** AZRAEL angesprochen wurde und nicht antwortete, und **welche**
Plattform Titel oder Zuschauerzahl verweigert — jeweils mit Abhilfe.

---

## 🆕 Neu in v5.13

**„Lebenszeichen“ (5.13.1)** — AZRAEL bewegt sich in der Pause und spricht,
wenn er antwortet; Zuschauerfragen in Kick, Twitch und YouTube haben wieder
Vorrang vor den automatischen Live-Kommentaren. Der Selbsttest meldet nur
noch, was gerade klemmt, und eine Absage des Modells wird nie mehr
Kanaltitel.

**„Nachtwache“ (5.13.0)** — der Restream geht auf Wunsch rund um die Uhr live
(`RESTREAM_DAUERSENDUNG=1`): ist keiner der getrackten Nutzer live, sendet er
ein Pausenbild, bis der nächste live kommt — im Standard- und im Text-Modus,
mit allen Overlays. Kommt derselbe Nutzer zurück, schaltet die Sendebrücke
nahtlos; ein anderer übernimmt nach kurzem Neuaufbau. Pausenbild ist AZRAEL,
ein eigenes Bild lädt man im Deck hoch (Restream › „24/7-Sendung —
Pausenbild“), und es geht sofort in jede laufende Sendung. Dazu kommen die
Tonspuren zurück: Aufnahmen mit unlesbarem AAC-Kopf werden repariert statt
mit Stille hochgeladen, der Bestand per `python3 tools/tonspur_reparieren.py
recordings/`.

---

## 🆕 Neu in v5.12

**„Tonprobe“ (5.12.1)** — Uploads überstehen Aufnahmen mit einer Tonspur, deren
Decoder nicht aufgeht (die Teile bekommen Stille statt des Tons, das Original
bleibt), neu kodierte Teile halten die Grenze des Servers, und die
Fehlermeldung nennt den Rat zur Ursache statt immer „Fehlt dem Bot das Recht?“.

**„Gleichstart“ (5.12.0)** — eine fertige Aufnahme startet auf allen
Telegram-Gruppen und allen Discord-Servern gleichzeitig, statt Ziel für Ziel.
Hochgeladen wird nur dort, wo der Nutzer getrackt wird: in Telegram-Gruppen
mit aktivem Tracking, auf Discord dem Hauptserver und jedem Server, der ihn
trackt — dort in Teilen nach der Grenze der jeweiligen Boost-Stufe; Telegram teilt sie einmal (bis 45 MB je
Teil, Bot-Limit 50 MB) für alle Gruppen. Zwischen zwei Teilen an dieselbe
Gruppe liegen 3 statt 5 Sekunden (`UPLOAD_TEIL_PAUSE_S`).

---

## 🆕 Neu in v5.11

**„Rangordnung“ (5.11.4)** — Discord-Befehle prüfen die Rangfolge des
Aufrufers statt der Rechte des Bots, und der Bot pingt per Vorgabe niemanden.
Proxy-Passwörter stehen nicht mehr im Log, die Archivkopie ist atomar,
Telegram und Discord überstehen einen Netzausfall beim Start, und `deploy.sh`
dreht im Abbruch nur noch Code zurück — nie mehr Datenbank oder Cookies.

**„Kehrwoche“ (5.11.3)** — die Aufräumer löschen nur noch, was sie sicher
kennen: keine OAuth-Tokens mehr bei gesetzter Aufbewahrungsfrist, keine
Aufnahmen von Nutzern mit `_part` im Namen. Ein Stop während des Starts gilt,
der Durchreicher hinterlässt keine Waisen, und eine Test-Spende bucht kein Geld.

**„Gegenprobe“ (5.11.2)** — der Chat steht wieder im Studio-Sendebild, auch
mit TLS am Deck; eine Chromium-Fehlerseite wird nie mehr gesendet. Dazu der
zweite Bughunt: mehrere Restreams teilen sich kein Overlay mehr, gültige
Cookies schlagen abgelaufene, Highlight-Clips haben immer Ton, und ein
Fehlstart der Sendebrücke heißt nicht mehr „live“.

**„Türschild“ (5.11.1)** — das Login-Statusbild sieht aus wie die Übersicht:
Kopf mit Ampel und `ON AIR`, Kennzahl-Kacheln, Lieferkette und die neun
Tafeln — aus `/api/leitstand`, also auch unter MariaDB mit Zahlen. Erscheint
es doppelt, nennt es die Ursache; `sudo tools/motd.sh --install` räumt auf.

**„Heimkehr“** — die Discord-Bereiche je Nutzer sind zurück:

- Jeder getrackte Nutzer hat wieder `🎯 name` mit `-aufnahmen`, `-chat` und
  `-hype`; ganze Aufnahmen und Hype-Clips gehen dorthin. `/setup_community`
  legt sie an, nichts wird mehr automatisch gelöscht.
- `/setup_targets` sortiert, was in `#clips` liegt, in die Bereiche ein.
- ⭐-Highlights gehen nicht mehr ungefragt nach Telegram.

## 🆕 Neu in v5.10

**„Leitstand“** — die Übersicht als dichter Kommandostand:

- **Alles auf einer Seite:** jede Ansicht (Control, Streams, Community, System,
  AZRAEL, Betrieb, Insights, Einstellungen, MCP) ist ein Bereich der Übersicht —
  Kopf, Lage-Tafel und alle ihre Panels, dicht im Mauerwerk-Raster. Die
  Tab-Leiste springt nur noch; Bereiche laden beim Näherkommen.
- **Lieferkette, Ereignisstrom, Schlüsselmomente:** Erfassen → Live → Aufnahme
  → Kodieren → Versand → Restream → Archiv als Leiste; Warnungen und
  gestartete Restreams springen auf und lassen ihre Tafel aufleuchten.
- **Bewegung mit Bedeutung:** Lichtströme werden mit der Last dichter, die
  Wächter fliegen als Drohnen zu ihrer Tafel. „Ruhig“ hält alles an.
- **Neues Thema „Leitstand“** (◈): Leuchtblau und Violett auf Nachtblau.

## 🆕 Neu in v5.9

**„Schaltpult“** — eine KI-Wahl, mehrere Plätze, Antworten mit Herkunft:

- **Eine KI-Wahl für alles:** Lokal, Free oder Auto im KI-Cockpit — gilt für
  Deck, Telegram und AZRAEL im Stream. „Lokal“ heißt nur das Modell auf dem
  Server, ohne stillen Wechsel in die Cloud.
- **Jede Antwort sagt, woher sie kommt:** Abzeichen lokal / free / Claude im
  Deck, in Telegram steht es im Fuß.
- **Mehrere Inferenz-Plätze:** bis zu vier Antworten zugleich
  (`LLM_PLAETZE`); `/brain` wartet auf einen freien Platz statt „Slot belegt“.
  Kein Stundendeckel mehr per Vorgabe — die Cloud wartet nicht hinter dem
  lokalen Platz.
- **Telegram:** AZRAEL antwortet auf Antworten (auch ohne Redis und in
  Themen-Gruppen), eine Antwort auf `/brain` geht zurück ans Brain.
- **Emoji im Restream-Chat farbig:** den Chat-Kasten zeichnet Chromium statt
  ffmpeg; in Aufnahmen sind Emoji einfarbig lesbar (Schriften zieht `update.sh` nach).
- **Getrackte Nutzer aus Telegram und Discord** landen automatisch in der
  Restream-Auto-Liste (Kick, YouTube, Twitch); im Deck gelöschte bleiben draußen.

## 🆕 Neu in v5.8

**„Nachlese“** — Bughunt mit Sicherheit, Aufräumen, Monolith-Abtrag:

- **Kein Datenverlust bei gesperrter Datenbank:** „Zeitplan hinzufügen“ und die
  Konfiguration von Marketing, News, Co-Host, Highlight-Radar und Signalton
  lasen nachsichtig und schrieben zurück — eine gesperrte Datenbank löschte so
  alle anderen Zeitpläne. Jetzt streng gelesen und unter Sperre geschrieben.
- **`build/` begrenzt:** die Evolution legte bei jedem Lernzyklus eine volle
  Kopie des Monolithen ab (rund 2 GB im Jahr, in jeder Sicherung) — jetzt höchstens 20.
- **Zusammenschnitt nicht mehr in Telegram:** das „Highlights & Memes“-Video
  nach jeder Aufnahme geht nur noch nach Discord — Telegram nur mit
  `MEME_REEL_TELEGRAM=1`.
- **Aufgeräumt und abgetragen:** 27 tote Weiterleitungen und ein totes Modul
  entfernt; Sperrliste/SSH-Angriffe nach `nc/abwehrlage.py`. `bot.py` schrumpfte von 27.956 auf 27.322.

## 🆕 Neu in v5.7

**„Werkzeugkasten“** — MCP-Server im Deck verwalten:

- **Reiter „09 MCP“:** Server anlegen, bearbeiten, aktiv schalten, löschen.
  Der Token bleibt auf dem Server — er steht in keiner Antwort und in keinem Log.
- **Verbindungstest** mit echtem MCP-Handshake (Streamable HTTP, JSON und
  SSE): Protokoll, Servername, Werkzeugliste — oder der Grund mit Abhilfe.
- **Export** als `mcp_server.json`, mit Token nur nach Rückfrage. Die
  llama-Oberfläche (Reiter „MCP“, seit v5.6 wieder da) führt ihre eigene Liste
  im Browser; der Reiter zeigt, ob `--webui llamacpp` und der MCP-Proxy laufen.

## 🆕 Neu in v5.6

**„Kehraus“** — Bughunt, Aufräumen, Monolith-Abtrag:

- **KI-Abfrage im Deck repariert:** unter MariaDB scheiterten vier von sechs
  Regel-Abfragen (SQLite-Datumsfunktionen); jede Abfrage hat jetzt eine Frist
  von 15 s und einen Zeilendeckel, der auch bei innerem `LIMIT` greift.
- **Cookies bereinigen:** Knopf in der Cookie-Prüfung des System-Tabs — erst
  Vorschau, dann Bestätigung; entfernt abgelaufene Cookies und Domain-Varianten,
  die der Bot nicht sendet. Backup, Rechte 0600, die Anmeldung bleibt.
- **Arbeiter ohne Leerlauf:** yt-dlp und Piper starten nach einem Fehlstart
  zehn Minuten nicht neu, statt es bei jedem Aufruf zu versuchen.
- **`--selfcheck` zeigt die Diagnose** einer unlesbaren Datenbank, statt am
  Bericht zu sterben.
- **Monolith:** `bot.py` rund drei Prozent kürzer; Website-Statistik und
  Tagesbericht leben in `nc/`, tote Hüllen und alte Patches sind weg.

## 🆕 Neu in v5.5

**„Stimme“** — AZRAEL spricht mit seiner Persona über das lokale Qwen3-14B:

- **Gebunden statt geraten:** `AZRAEL_LLM=lokal` (Vorgabe, sobald llama-server
  eingerichtet ist) — kein Claude davor, kein stiller Wechsel in die Cloud.
  Antwortet Qwen nicht, schweigt AZRAEL und das Log sagt warum.
- **Die Persona kommt überall an:** Telegram, Discord und `!ask` bekamen sie
  bisher gar nicht. Alle Wege beginnen jetzt mit derselben Persona aus dem Deck.
- **Schneller auf der CPU:** Prompt-Cache und feste Teile vorn — die Persona
  wird einmal eingelesen, nicht bei jeder Nachricht.
- **Vorrang:** Gespräche warten auf den Rechenplatz und überholen Reaktionen;
  Eigeninitiative fällt bei Stau weg. `/healthz` zeigt, wer antwortet.

## 🆕 Neu in v5.4

**„Schlüsselbund“** — damit Aufnahme und Restream an die Stream-Adresse kommen:

- **Cookies vom Telefon:** Cookie-Editor-Export als JSON, Netscape **oder**
  Header-String; im Deck einfügen oder **Datei wählen**, oder die Datei in
  Telegram mit der Beschriftung `/cookies` senden (die Nachricht wird danach
  gelöscht). Chrome für Android kann nicht exportieren, Firefox für Android
  mit Cookie-Editor schon.
- **18+-Lives beim Namen:** TikTok-Code 4003110 wird erkannt — die Meldung
  sagt, dass ein eingeloggtes, altersbestätigtes Konto fehlt.
- **Das richtige yt-dlp:** der Bot stellt seine venv vor den PATH, meldet
  Alter und fehlendes curl_cffi, `update.sh` hält yt-dlp und streamlink frisch.

## 🆕 Neu in v5.3

**„Leichtgewicht“** — zehn Bausteine getauscht, geteilt oder schlanker
eingestellt, jeder gemessen und einzeln abschaltbar:

- **Ein Chromium für alle Overlays** statt einer je Restream: drei Restreams
  1076 → 530 MB (`OVERLAY_BROWSER_TEILEN`).
- **yt-dlp und Piper als dauerhafte Arbeiter:** ein Nachschlag 0,83 → 0,067
  CPU-Sekunden; Piper hält die Stimme geladen (`YTDLP_ARBEITER`,
  `PIPER_ARBEITER`). Hängt einer, wird er beendet wie bisher.
- **MariaDB:** C-Treiber mysqlclient (3–7× weniger CPU je Abfrage,
  `bash tools/update.sh --mysqlclient`) und eigene Server-Einstellungen
  (`--mariadb-konf`: kein DNS je Verbindung, Commit 329 → 177 µs).
- **Whisper** wird nach 15 min ohne Sprache entladen (`WHISPER_ENTLADEN_MIN`),
  **Discord** lädt keine vollständige Mitgliederliste mehr, **ik_llama.cpp**
  läuft mit quantisiertem KV-Cache (`LLM_KV_CACHE`).
- [Konzept und Messungen](docs/KONZEPT_SPARFLAMME.md#nachtrag-530--leichtgewicht)

## Neu in v5.2

**„Sparflamme“** — Stabilität und Ressourcen, erst gemessen, dann gebaut
([Konzept](docs/KONZEPT_SPARFLAMME.md)):

- **MariaDB (v5.2.1):** 233 statt rund 130 µs je Zugriff — kein `ping` bei
  jedem Ausleihen, kein `rollback` nach erfolgreichem `commit`. Ein
  Server-Neustart kostet keinen einzigen gescheiterten Aufruf; der Pool steht
  mit Kennzahlen in `/healthz`.
- **SQLite:** 2 statt 180 µs je Zugriff — Verbindungen werden
  wiederverwendet (`DB_VORRAT`, Vorgabe 4), der Seiten-Cache wird warm. Nie
  über einen Dateitausch, Pfadwechsel oder eine offene Transaktion hinweg.
- **Speicher geht zurück:** zwei glibc-Arenen statt bis zu 64 und alle zehn
  Minuten `malloc_trim` — nach einer Lastspitze gemessen rund 105 MB statt
  861 MB Rest-RSS (`SPEICHER_ARENEN`, `SPEICHER_TRIM_MIN`).
- **v5.1.1 „Hausrecht“** davor: DNS-Rebinding gegen den SSH-Tunnel
  geschlossen, PIN-Cookie mit Serverschlüssel, Betreiberbefehle im offenen
  Telegram-Modus gesperrt, `/healthz` für Fremde knapp.

## 🆕 Neu in v5.1

**„Hellhörig“** — lokales LLM und die Befunde aus dem Produktionslog vom 11.11.:

- **ik_llama.cpp mit Qwen3-14B-Uncensored** statt llama.cpp. `tools/ikllama.sh`
  entfernt ein vorhandenes llama.cpp zuerst, baut ik_llama.cpp, lädt das Modell
  (rund 9 GB, Prüfsumme, Wiederaufnahme) und richtet `llama-server.service` auf
  demselben Port ein. Installer und `update.sh --ik-llama` rufen dasselbe
  Werkzeug; erst `bash tools/ikllama.sh --dry-run` probieren.
- **Qwen3 denkt nicht laut:** Denkmodus aus, `<think>`-Blöcke werden entfernt.
- **Live-Prüfung staut nicht mehr:** ein Eintrag je Tracking, jede Prüfung mit
  Frist (`LIVE_CHECK_FRIST_S`), Prozessstart hat Vorrang vor Whisper.
- **Whisper-Modellwechsel prüft den Speicher** — der Sprung auf 4,5 GB RSS kam
  vom Umschalten auf `medium`, nicht von einem Leck.
- **Kleinere Korrekturen:** Cookie-Bezug ohne Desktop meldet den Grund statt
  HTTP 502, keine Telegram-Aufrufe für Discord-Server-IDs, leere TikTok-Room-ID
  wird erklärt.
- **Lagebild:** Encode- und Upload-Schlange, Discord-Aufnahme, Overlay-Browser,
  Tunnelwache, Kick-Chat und Spendenziel auf einen Blick.

## 🆕 Neu in v5.0

**„Gleichtakt“** — ein Tiefengrund-Bughunt über alle Bereiche, 60 behobene
Befunde, jeder mit Vertrag und Mutationsprobe:

- **Restream stabil:** der Wächter schoss bei Plattenlast den gesunden Sender
  ab — alle Ziele zugleich. Dazu Zombie-Prozesse, hängender Stopp, Restream
  der nach dem Stopp wieder anlief.
- **Zeitstempel-Glättung** in Aufnahme und Restream: Sprünge der TikTok-Quelle
  ergeben kein Standbild ohne Ton mehr.
- **Encode-Warteschlange:** Hintergrund-Kodierungen nacheinander, nur bei
  freier Maschine.
- **Telegram:** wieder ein Thema je Nutzer, Supergruppen-Wechsel, keine
  verlorenen Uploads. **Discord:** die ganze Aufnahme in Teilen.
- **AZRAEL mit Brain-Kontext**, Kick-Chat über Centrifugo, `/spenden`, ein
  Spendenziel überall.
- **Sicherheit:** CSRF-Schutz im Deck, gefährliche Umgebungsvariablen gesperrt.

## 🆕 Neu in v4.6

**„Leitstand“** — alles einstellbar, alles beobachtet:

- **Einstellungen im Deck**, gespeichert in der Datenbank — mit geschützten
  Schlüsseln, die nur aus der `.env` kommen.
- **SQLite → MariaDB in einem Schritt**, nachgezählt, mit Rückweg; das
  MariaDB-Schema war vorher nie lauffähig und ist es jetzt.
- **Prometheus und Grafana vollständig:** jeder Messwert ein Panel, 16
  Alarmregeln, Passwort erzeugt statt admin/admin, Einträge in der `.env`.
- **Drei neue Wächter:** einer für die Datenbank, je einer für Prometheus und
  Grafana — mit Neustart, wenn sie hängen.
- **Restream ohne ziehbare Adresse:** der Durchreicher lässt yt-dlp den Stream selbst holen.
- **`update.sh` bleibt ausführbar** — auch nach einem Update über das Deck.
- **Das Lagebild neu gezeichnet** — Leitstand statt Figur, in jedem Thema lesbar.
- **`update.sh` fragt nach**, was fehlt.

**Patch 4.6.1** — Tiefengrund-Bughunt: hinter dem nginx des Installers war das
Deck ohne Anmeldung offen, der OAuth-Rückruf band fremde Konten, Storno-Buchungen
brachen die Hash-Kette, und die Retention löschte markierte Aufnahmen. Elf
Befunde, jeder mit Vertrag und Mutationsprobe.
**Patch 4.6.2** — der Umzug nach MariaDB nimmt Steuer-Journal und Stream-Archiv
mit; `%` in Daten und `.recover`-Reste brechen ihn nicht mehr.
**Patch 4.6.3** — MariaDB vergleicht bytegenau wie SQLite: `Nora` und `nora`
bleiben zwei Zuschauer.
**Patch 4.6.4** — Secure-Cookies hinter dem HTTPS-Proxy, kein Login-Absturz bei
Umlauten, kein Rollback neben einem laufenden Update.
**Patch 4.6.5** — Abo-/18+-Lives werden erkannt statt im 20-Sekunden-Takt
angefragt, ein dunkler Restream meldet sich, Kick sucht den Pusher-Cluster selbst.
**Patch 4.6.6** — ein Restream, dessen Quelle Daten ohne umschaltbares Bild
liefert, steht nicht mehr still auf dem Pausenbild.
**Patch 4.6.7** — das Lagebild der Übersicht ist ein Radarschirm mit Strahl,
Nachleuchten, Glasmodulen und Datenpaketen.
**Patch 4.6.8** — Kick sucht nur echte Pusher-Cluster, Restream-Status
blockiert den Loop nicht mehr, keine Resolver-Log-Flut.
**Patch 4.6.9** — der TikTok-Chat steht jetzt auch in den Aufnahmen
(eingebrannt oder als Untertitelspur, `AUFNAHME_CHAT`).
**Patch 4.6.10** — ein Restream ohne Quellbild weicht auf ein Ziel mit Bild
aus, der Hype-Director schneidet Memes zusammen, Clips tragen den Chat.
**Patch 4.6.11** — im HTML-Modus kommen Quellbild und Quellton wieder an
(Rückstau beim Sender galt als stumme Quelle).
**Patch 4.6.12** — Tiefengrund-Bughunt: Kick-Cluster-Suche nach Key-Umzug,
verschlossener Raum endet mit dem Live, Aufnahme-Chat endet mit der
Aufnahme, kein doppelter Chat im Clip, fremde 🎯-Bereiche auf Discord tabu.
**Patch 4.6.13** — der Meme-Zusammenschnitt hält das Upload-Fenster, das
Steuer-Journal prüft Kurs und Originalbetrag.
**Patch 4.6.14** — der Chat einer beim Stopp gesicherten Aufnahme wird beim
nächsten Start eingearbeitet statt als `.ass` danebengelegt.
**Patch 4.6.15** — alte `.ass`-Beilagen werden beim Start eingesammelt und
eingearbeitet; im Deck eingetragene Spenden zählen im Overlay-Spendenziel.
**Patch 4.6.16** — „keine spielbare Quell-URL" nennt im Deck auch den Grund,
warum der Durchreicher nicht lief.
**Patch 4.6.17** — Telegram-Uploads für Discord-Trackings, Upload wartet nicht
auf den Chat, Durchreicher mit streamlink, Kick probiert bekannte Keys.
**Patch 4.6.18** — ein Telegram-Upload-Thema statt @name-Themen (alte
nachgezogen, dann gelöscht), ein Discord-Clip-Kanal statt 🎯-Bereichen,
Dashboard-Trackings landen in Telegram.
**Patch 4.6.19** — YouTube-/TikTok-Link in Telegram oder Discord posten, der Bot
antwortet mit dem Video.
**Patch 4.6.20** — der HTML-Overlay hält einen Chromium je Restream offen,
statt für jedes Bild einen neu zu starten: rund elfmal weniger CPU.
**Patch 4.6.21** — der Kick-Chat läuft wieder: Kick hat von Pusher auf Centrifugo
gewechselt, der Bot folgt (Prüfung auf dem Server: `tools/kickchat.py`).
**Patch 4.6.22** — `/spenden` auf Telegram und Discord: PayPal, Krypto-Adressen und
Spendenziel aus der `.env`, für jeden.
**Patch 4.6.23** — ein Spendenziel für Website, Overlay, Sendebild und `/spenden`:
dasselbe Ziel, derselbe Stand, derselbe Zeitraum.

Alle Wellen einzeln: **[`docs/CHANGELOG.md`](docs/CHANGELOG.md)**.

---

## 📊 Projektstatus

**Produktiv im Dauerbetrieb** auf einem 8-Kern-Ubuntu-Server.

| | |
|---|---|
| Aktuelle Version | **5.45.1** — „Wer wirklich sendet“ (2027.01) |
| Flask-Routen | 411 (34 in `bot.py` · 377 in `nc/routes/`) |
| Discord-Slash-Commands | 68 |
| Fachmodule | 275 in `nc/` (+43 in `nc/routes/`, +2 in `nc/intel/`), 10 in `brain/` |
| Sentinel-Agenten | 19 |
| Konfigurationsvariablen | ~671 |
| Sprachen | Deutsch (Quelle), Englisch, Spanisch |

Nächster großer Schritt: `bot.py` weiter zerlegen — **[`docs/ROADMAP.md`](docs/ROADMAP.md)**.

---

## 💸 Unterstützen

NIGHTCRAWLER und Azrael Sentinel laufen selbst gehostet, ohne Werbung und ohne
Sponsor. Server, VPS-Tunnel, Speicher und KI-Rechenzeit kosten jeden Monat
echtes Geld.

| Weg | Adresse |
|---|---|
| **PayPal** | [`paypal@voice4you.org`](https://www.paypal.com/donate/?business=paypal%40voice4you.org&currency_code=EUR&item_name=Azrael%20Sentinel%20-%20Betrieb) |

Krypto-Adressen und den Stand des Spendenziels zeigt die Website; im Chat
nennt der Bot alles mit **`/spenden`** (Telegram und Discord). Betreiber setzen
die Adressen in der `.env` (`DONATION_PAYPAL`, `DONATION_<COIN>_ADDRESS`).

---

## 🤝 Mitwirken

Beiträge sind willkommen — bitte vorher **[`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md)**
lesen. Die harten Regeln sind aus echten Ausfällen entstanden: Prüfkette vor
jedem Pull Request, `nc/*` und `brain/*` importieren nie aus `bot.py`,
Kommentare auf Deutsch und mit dem Warum, kein `except: pass` in Dauerläufern.
Fragen gehören auf den **[Discord-Server](https://discord.gg/psvnxm7tSV)**; es
gilt der **[Verhaltenskodex](docs/CODE_OF_CONDUCT.md)**.

---

## 📄 Lizenz

**GNU General Public License v3.0 oder später** — Volltext in **[`LICENSE`](LICENSE)**,
Fremdcode in **[`docs/THIRD_PARTY_LICENSES.md`](docs/THIRD_PARTY_LICENSES.md)**.

```
NIGHTCRAWLER — Kontrollraum für Live-Streaming
Copyright (C) 2026  Mr-Miner (itsamemedev)

Dieses Programm ist freie Software: Sie können es weitergeben und/oder
verändern, unter den Bedingungen der GNU General Public License, wie von der
Free Software Foundation veröffentlicht — Version 3 der Lizenz oder (nach
Ihrer Wahl) jede spätere Version.

Dieses Programm wird in der Hoffnung verteilt, dass es nützlich ist, aber
OHNE JEDE GEWÄHRLEISTUNG — sogar ohne die implizite Gewährleistung der
MARKTGÄNGIGKEIT oder EIGNUNG FÜR EINEN BESTIMMTEN ZWECK. Siehe die GNU
General Public License für weitere Einzelheiten.

Sie sollten eine Kopie der GNU General Public License zusammen mit diesem
Programm erhalten haben. Falls nicht: <https://www.gnu.org/licenses/>.
```

---

<div align="center">

**NIGHTCRAWLER v5.0.0 · „Gleichtakt“**

**[🌐 lafap.de](https://lafap.de)** · **[💬 Discord](https://discord.gg/psvnxm7tSV)** · **[📓 Changelog](docs/CHANGELOG.md)**

</div>
