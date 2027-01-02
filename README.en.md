<div align="center">

<img src="docs/assets/banner.svg" alt="NIGHTCRAWLER — v5.0.0 Lockstep" width="100%">

### The control room for live streaming
#### Monitoring · Recording · Multi-target restream · AI moderation

🌐 **English** · [Deutsch](README.md) · [Español](README.es.md)

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg?style=for-the-badge&logo=gnu)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![CI](https://img.shields.io/github/actions/workflow/status/itsamemedev/Telegram-Stream-Info-Bot/ci.yml?branch=main&style=for-the-badge&label=CI&logo=githubactions&logoColor=white)](../../actions/workflows/ci.yml)
[![CodeQL](https://img.shields.io/github/actions/workflow/status/itsamemedev/Telegram-Stream-Info-Bot/codeql.yml?branch=main&style=for-the-badge&label=CodeQL&logo=github&logoColor=white)](../../actions/workflows/codeql.yml)
[![Release](https://img.shields.io/github/v/release/itsamemedev/Telegram-Stream-Info-Bot?style=for-the-badge&label=Release&logo=github&color=E8C86A&labelColor=0C0B09)](https://github.com/itsamemedev/Telegram-Stream-Info-Bot/releases/latest)

[![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=flat-square&logo=telegram&logoColor=white)](#️-operating-it)
[![Discord](https://img.shields.io/badge/Discord-67%20slash%20commands-5865F2?style=flat-square&logo=discord&logoColor=white)](#️-operating-it)
[![Kick · Twitch · YouTube](https://img.shields.io/badge/Restream-Kick%20%C2%B7%20Twitch%20%C2%B7%20YouTube-53FC18?style=flat-square)](#-restream)
[![SQLite · MariaDB](https://img.shields.io/badge/Database-SQLite%20%C2%B7%20MariaDB-003545?style=flat-square&logo=mariadb&logoColor=white)](#️-database)
[![Prometheus · Grafana](https://img.shields.io/badge/Monitoring-Prometheus%20%C2%B7%20Grafana-E6522C?style=flat-square&logo=prometheus&logoColor=white)](#-monitoring)
[![Languages](https://img.shields.io/badge/Languages-DE%20%C2%B7%20EN%20%C2%B7%20ES-4B8BBE?style=flat-square&logo=googletranslate&logoColor=white)](#️-dashboard)

[![Website: lafap.de](https://img.shields.io/badge/Website-lafap.de-E8C86A?style=for-the-badge&logo=firefoxbrowser&logoColor=0C0B09&labelColor=0C0B09)](https://lafap.de)
[![Join Discord](https://img.shields.io/badge/Discord-Join%20the%20community-5865F2?style=for-the-badge&logo=discord&logoColor=white&labelColor=0C0B09)](https://discord.gg/psvnxm7tSV)

<br>

> **A TikTok stream goes live → it is detected, recorded, restreamed to Kick,
> Twitch and YouTube, moderated and commented on in all three chats — fully
> automatic, on a single server, without a cloud subscription.**

</div>

### At a glance

| | |
|---|---|
| **What for** | Live monitoring, recording and multi-target restreaming of TikTok streams, with AI moderation on Kick, Twitch and YouTube |
| **For whom** | Operators who want this on **their own** hardware — one Linux server, no SaaS, no third-party platform between stream and targets |
| **Runs on** | Ubuntu/Debian with systemd, Python 3.12–3.14, ffmpeg, streamlink, yt-dlp — database SQLite or MariaDB |
| **Operated through** | Telegram, Discord (67 slash commands) and a web deck with six themes in German, English and Spanish — settings right in the deck |
| **Monitoring** | 19 watchdog agents, real-time situation map, Prometheus and Grafana with alert rules |
| **Quality** | over a thousand contracts, CI on three Python versions and against the frozen production state, `pip-audit`, CodeQL |
| **License** | GPL-3.0-or-later |

---

## 📋 Contents

- [✨ What NIGHTCRAWLER does](#-what-nightcrawler-does) · [🏗️ Architecture](#️-architecture)
- [📦 Installation](#-installation) · [🔄 Updating and extending](#-updating-and-extending)
- [⚙️ Settings](#️-settings) · [🗄️ Database](#️-database)
- [🕹️ Operating it](#️-operating-it) · [📡 Restream](#-restream) · [🧠 AZRAEL and the watchdogs](#-azrael-and-the-watchdogs)
- [🖥️ Dashboard](#️-dashboard) · [📈 Monitoring](#-monitoring) · [🚀 Operations](#-operations)
- [🛡️ Security](#️-security) · [🩺 Troubleshooting](#-troubleshooting) · [🧪 Development](#-development)
- [🆕 New in v5.1](#-new-in-v51) · [New in v5.0](#-new-in-v50) · [New in v4.6](#-new-in-v46) · [📊 Project status](#-project-status) · [💸 Support](#-support) · [🤝 Contributing](#-contributing) · [📄 License](#-license)

---

## ✨ What NIGHTCRAWLER does

| | | |
|---|---|---|
| **🔍 Detect** — adaptive polling with anti-flap hysteresis; every row in the deck says when it was last checked | **⏺️ Record** — three-stage recorder (ffmpeg → streamlink → yt-dlp) with preflight, audio-track check and stall detection | **📡 Restream** — Kick, Twitch and YouTube at once, target verification against the platform APIs |
| **🛡️ Moderate** — SENTINEL-SHIELD against doxxing and hate, deterministic and **before** any AI | **🤖 Talk along** — AZRAEL answers in three chats, reacts to the broadcast and appears in the picture | **📊 Evaluate** — deck with 397 API routes, knowledge graph, revenue journal with a hash chain, PWA |

<details>
<summary><b>🔎 Full feature list</b></summary>

<br>

| Area | Function |
|---|---|
| **Live detection** | Adaptive polling · anti-flap hysteresis · subscriber-stream detection · proxy/SOCKS support · cookie rotation |
| **Recording** | Three-stage recorder fallback · preflight GET before spawn · suffix fallback for CDN quirks · recording watchdog against frozen captures · S3 backup (optional) |
| **Restream** | Kick / Twitch / YouTube in parallel · `tee`, each target with its own buffer and its own reconnect · forced transcode with multiple targets · target verification through the platform APIs · resume after restart · safe test push without broadcast risk · cap on concurrent restreams |
| **Chat & moderation** | SENTINEL-SHIELD (doxxing / hate / threats) · shared moderation heuristic across Kick, Twitch, YouTube · foreign-advertising detection with an own-channel allowlist · banned words · timeout escalation |
| **AI (AZRAEL)** | Chat answers when addressed · live reactions to the broadcast · speech output (Piper) · persona system · multi-backend: Anthropic (with key) → local ik_llama.cpp with Qwen3-14B-Uncensored (preferred as soon as it runs) → free APIs · budget and tier control |
| **Brain (`brain/`)** | State machine · rule-based tier-1 decisions with a why-log · long-term memory · knowledge graph (triple store) · semantic search · forecasts · weekly report |
| **Sentinel fleet** | 19 watchdog agents (health, recovery, scout, analytics, learning, sentinel, disk, swap, restream, toxicity, uptime, recording, proxy, datenbank, prometheus, grafana, last, antwort, plattform) with Telegram alarms, individually switchable |
| **Community** | Recognition of regular viewers · loyalty points & ranks · Discord XP, levels, daily streak · live ping · highlight share · community events |
| **Money** | Donation telemetry (estimates) · separate revenue journal (`nc/ledger.py`) with a hash chain and CSV export for the tax office |
| **Dashboard** | 397 Flask routes · live panels · brain visualisation with a learning curve · overlay for OBS · installable PWA (Android) · QR login |
| **Operations** | systemd service · deploy script with pre-check and auto-rollback · self-test route · dead-man's report on process death · CrowdSec integration · log redaction for cookies and stream keys |
| **Multilingual** | German, English and Spanish, switchable in the dashboard · `UI_LANG` for the bot · browser language detection · translation catalogue in `locales/` |
| **Database** | SQLite **or** MariaDB · move with `update.sh --mariadb`, counted again · central schema module · export tool · database watchdog |
| **Settings** | “Settings” tab in the deck: all ~600 variables searchable, stored in the database, protected keys only from `.env` |
| **Monitoring** | `/metrics` for Prometheus · Grafana dashboard with every metric · 16 alert rules with tests · set up with `tools/observability.sh` |

</details>

### The life cycle of a stream

```mermaid
flowchart TD
    START(("Start")):::edge --> BEO["Observed"]:::phase
    BEO -->|"adaptive polling"| PRUEF["Checked"]:::phase
    PRUEF -->|"offline"| BEO
    PRUEF -->|"live detected · anti-flap hysteresis"| LIVE["Live"]:::phase
    LIVE -->|"resolve the source"| PRE["Preflight"]:::phase
    PRE -->|"all 404 · no spawn"| BEO
    PRE -->|"target responds"| AUF["Recording"]:::aktiv
    AUF -->|"auto_start_due · respect the cap"| RES["Restream"]:::aktiv
    RES -->|"target dead · rebuild"| AUF
    AUF -->|"stream ends"| NACH["Post-processing"]:::phase
    RES -->|"stream ends"| NACH
    NACH -->|"clips, highlights, archive, statistics"| BEO
    NACH --> ENDE(("End")):::edge

    classDef phase fill:#1a2430,stroke:#7fe7d4,color:#e6edf3
    classDef aktiv fill:#3a2415,stroke:#ff8c42,color:#ffd9a0
    classDef edge fill:#14202c,stroke:#8fd3f4,color:#e6edf3
```

---

## 🏗️ Architecture

```mermaid
flowchart TB
    TG["📨 Telegram"]:::ein --> BOT
    DC["🎮 Discord<br/>67 slash commands"]:::ein --> BOT
    TT["🎥 TikTok<br/>live detection + chat"]:::ein --> BOT
    BOT["bot.py<br/>monolith · 30,765 lines<br/>scraper · recorder · restream<br/>Flask deck · 34 own routes"]:::core
    BOT -->|configure| NC["nc/ — 185 domain modules<br/>39 blueprints"]:::lib
    BOT --> BR["brain_bridge.py"]:::lib
    BR --> BRAIN["brain/ — own brain.db<br/>rules · memory · knowledge graph<br/>19 watchdog agents"]:::brain
    BOT --> DB[("SQLite or MariaDB<br/>+ settings")]:::db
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
> `nc/*`, `brain/*` and `discordbot.py` **never** import from `bot.py`.
> Configuration comes in through `configure(...)` injection — this keeps the
> libraries testable in isolation and prevents circular imports.

---

## 📦 Installation

### Guided — one command

```bash
git clone https://github.com/itsamemedev/Telegram-Stream-Info-Bot.git ~/nightcrawler
bash ~/nightcrawler/tools/installer.sh        # --express = fewer questions, --unattended = none
```

On Windows: `tools\install.bat`. The script explains every step, asks before
each change, creates the venv and `.env`, installs the system packages, checks
the result with `bot.py --selfcheck` and, if you want, sets up autostart
(systemd with a dead-man's report, launchd, Task Scheduler). A second run brings
an existing installation up to date instead of overwriting it.

### By hand

```bash
git clone https://github.com/itsamemedev/Telegram-Stream-Info-Bot.git && cd Telegram-Stream-Info-Bot
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
sudo apt install -y ffmpeg streamlink yt-dlp
cp .env.example .env && nano .env      # at least BOT_TOKEN
python3 bot.py
```

Step by step, with OAuth and a local LLM: **[`docs/en/INSTALL.md`](docs/en/INSTALL.md)**.

| | Minimum | Recommended |
|---|---|---|
| **System** | Linux with systemd | Ubuntu 22.04 / 24.04 LTS |
| **Python** | 3.12 (PEP 701 — `bot.py` does not parse on 3.11) | 3.13 / 3.14 |
| **CPU · RAM** | 4 cores · 4 GB | 8 cores · 16 GB (transcode, local LLM) |
| **Disk · upload** | 20 GB · 10 Mbit | 200 GB+ · 50 Mbit+ |

---

## 🔄 Updating and extending

**Installing new code** goes through the update function — in the deck
(Overview → software state) or with Telegram `/update`. It fetches the state
from this repository, starts it once in a separate folder as a test and only
then installs it; afterwards restart the service (button in the deck). Until
then `/healthz` reports the state as `veraltet` (outdated).

**Going back** works in the deck, with `/update zurueck` or, if the bot no longer
starts, on the server:

```bash
python3 tools/zurueck.py             # show where it leads back to, and ask
sudo systemctl restart tiktok-bot
```

**Installing what is missing** is the job of `tools/update.sh`:

```bash
bash tools/update.sh                 # guided: checks, shows the plan, asks about add-ons
bash tools/update.sh --check         # check only, exit code 1 if something is missing
bash tools/update.sh --dry-run       # show what would run
bash tools/update.sh --mariadb       # move the database from SQLite to MariaDB
```

In guided mode it asks about everything that is still missing: **Prometheus**
(with **Grafana**), optional Python packages and — if the database still lives
in SQLite — the move to **MariaDB**. Unattended and with `--check` it asks
nothing and triggers nothing; a schedule never silently moves a database.

---

## ⚙️ Settings

**In the deck, tab “Settings”.** All of the roughly 600 variables from
`.env.example` with group, default and description, searchable. Every row says
where the value comes from — *set in the deck*, *from .env* or *default*. Values
are stored in the database (SQLite or MariaDB) and take precedence over `.env`
at the next start:

```
deck (database)   ›   .env   ›   default in the code
```

- **“Import from .env”** copies `.env` into the database once — a button, not
  an automatism: if it ran silently at start, no later change to `.env` would
  ever take effect.
- **“Back to .env”** deletes an entry; the file applies again.
- The bot reads many values only at start — restart the service after saving
  (button in the tab).
- **Secrets** (tokens, keys, passwords) are write-only; the deck shows *whether*
  they are set, never the value.

> [!IMPORTANT]
> **`.env` only** — from the deck they would be a remote-control button for the
> server: the database connection (`DB_*`, `MARIADB_*`), deck access
> (`DASHBOARD_TOKEN`, `DASHBOARD_PIN`, `WEB_HOST`, port, TLS, `TRUSTED_PROXIES`)
> and anything that decides code, programs or paths (`UPDATE_*`, `*_CMD`,
> `*_BIN`, `*_DIR`, `*_PATH`). Such an entry in the database is ignored at
> start and reported.

**The minimum in `.env`:**

```ini
BOT_TOKEN=123456:ABC-DEF…            # Telegram bot from @BotFather
ADMIN_CHAT_ID=123456789              # your Telegram ID (alarms, admin commands)
```

OAuth: **[Twitch](docs/en/SETUP_TWITCH_OAUTH.md)** · **[YouTube](docs/en/SETUP_YT_OAUTH.md)** · Kick right in the deck.

> [!WARNING]
> **`.env` never belongs in the repository.** It contains cookies, OAuth tokens
> and stream keys; a secret committed once stays in the history forever.

---

## 🗄️ Database

| | MariaDB (default since v5.3.1) | SQLite |
|---|---|---|
| **What for** | its own server, the least CPU per query with the C driver, separate backups | one file, no service — where data already lives in SQLite, without a package manager, or below 1 GB of RAM |
| **Setup** | new installation: the installer; existing one: `bash tools/update.sh --mariadb` | nothing |

For a **new** installation the installer sets up MariaDB — server, database,
user, C driver and settings. If the server cannot be set up, the installation
stays on SQLite and says so. An **existing** SQLite installation is never
switched silently: `update.sh` recommends the move and only does it when asked
or with `--mariadb`.

**The move** (`--mariadb`, `tools/zu_mariadb.py`) installs the server, creates
the database and user (the password never appears on a command line), stops the
bot briefly, moves **every table**, **counts again** and only then sets
`DB_BACKEND=mariadb` in `.env` — first it writes `.env.vor-mariadb-<time>`. A
non-empty target is never overwritten, and the bot starts again in any case.
Check beforehand: `venv/bin/python tools/zu_mariadb.py --dry-run`.

> [!TIP]
> **Way back:** the SQLite file stays untouched. Set `DB_BACKEND=sqlite` in
> `.env` and restart — done.

The **database watchdog** measures response time, size, growth, the SQLite
journal (`-wal`) and whether the schema matches the code, every five minutes.

---

## 🕹️ Operating it

### Telegram

Since v4.2-W109 every command lives in **one** registry
([`nc/befehle.py`](nc/befehle.py)) — Telegram and Discord register from it, and
`/help` builds its list from it on both platforms. The 31 shared commands have
**the same name on both platforms**; the former `sys_` names on Discord are gone.

| Command | Effect |
|---|---|
| `/tiktok` `‹name›` | Profile analysis of a TikTok account |
| `/live` `@user` | Check live status now |
| `/quelle` `‹name›` | Measure a live user's stream sources — every route, ffprobe, with the fix |
| `/track_exact` `‹name›` | Track the exact username (no correction) |
| `/pause` `@user` | Pause tracking |
| `/resume` `@user` | Resume tracking |
| `/unpause` `@user` | Re-enable an auto-paused source |
| `/bulkadd` `a b c` | Track several users at once |
| `/stoprec` `@user` | Stop a running recording cleanly |
| `/cleanup` | Clean up old recordings |
| `/quota` | Storage quota |
| `/teststream` `@user` | Recorder self-test |
| `/suche` `‹words› [@name]` | Search all recordings: speech, chat, notes; a button sends the spot as a clip |
| `/topusers` | Top streamers by recordings |
| `/summary` | Daily summary |
| `/aireset` | Reset AI context |
| `/brain` | Brain status: rules, agents, recommendations |
| `/report` | Azrael Sentinel weekly report |
| `/cookies` `[holen]` | Cookie status — use 'holen' to fetch them yourself |
| `/sysres` | System resources |
| `/logs` | Latest errors from the log |
| `/diag` | Full diagnostics |
| `/einnahmen` | Revenue and donations |
| `/about` | About this bot |
| `/tracklist` | Show tracked accounts |
| `/track` `‹name›` | Track a TikTok user |
| `/untrack` `‹name›` | Stop tracking a TikTok user |
| `/recstatus` | Running recordings |
| `/stats` | Statistics |
| `/ai` `‹frage›` | Ask AZRAEL |
| `/help` | Show all commands |
| `/spenden` | Support the project: PayPal and crypto addresses |
| `/start` | Start and quick overview (Telegram only) |
| `/userinfo` `[@name \| ID]` | Telegram profile of a person: name, ID, bio, picture (Telegram only) |
| `/update` | Install update from the repo (Telegram only) |

<details>
<summary><h3>Discord — 67 slash commands</h3></summary>

<br>

**Shared with Telegram** *(same name, same effect)*
`/tiktok` · `/live` · `/quelle` · `/track_exact` · `/pause` · `/resume` · `/unpause` · `/bulkadd` · `/stoprec` · `/cleanup` · `/quota` · `/teststream` · `/suche` · `/topusers` · `/summary` · `/aireset` · `/brain` · `/report` · `/cookies` · `/sysres` · `/logs` · `/diag` · `/einnahmen` · `/about` · `/tracklist` · `/track` · `/untrack` · `/recstatus` · `/stats` · `/ai` · `/help` · `/spenden`

**Analysis**
`/status` · `/streaminfo`

**Tracking**
`/livenow` · `/restream_status` · `/follow` · `/unfollow`

**Recordings**
`/topstreamers` · `/clips` · `/clip` · `/clipoftheweek`

**AI and brain**
`/ask`

**System** *(admin role required)*
`/botstats` · `/post_test`

**Community**
`/rank` · `/leaderboard` · `/daily` · `/profile` · `/event` · `/events`

**Moderation**
`/warn` · `/warnings` · `/clearwarns` · `/purge` · `/kick` · `/ban` · `/timeout`

**Server** *(admin role required)*
`/setup_community` · `/setup_targets` · `/create_channel` · `/create_voice` · `/create_category` · `/create_role` · `/create_group` · `/assign_role` · `/remove_role` · `/set_channel_perms`

> The operator commands among the shared ones run on Discord through the
> **original Telegram handler** (an update/context shim) — one logic, no
> duplicate. On Discord they need the admin role, on Telegram the allowlist.
> `/track`, `/tracklist`, `/recstatus`, `/stats`, `/ai` and `/help` have their own
> community-open implementation on Discord; `/untrack` there is limited to
> admins and whoever created the tracking.
>
> Telegram only: *start* and *update* — an update deploys code to the server
> and belongs behind the smallest door, the Telegram allowlist.

</details>

---

## 📡 Restream

```mermaid
flowchart LR
    SRC["🎥 TikTok source"] --> FF["ffmpeg<br/>transcoding is forced<br/>as soon as a second target is active<br/>fixed 2s keyframes"]
    FF --> TEE{{"tee<br/>onfail=ignore"}}
    TEE --> K["🟢 Kick<br/>primary"]
    TEE --> T["🟣 Twitch<br/>optional"]
    TEE --> Y["🔴 YouTube<br/>optional"]
    K -.- V
    T -.- V
    Y -.- V
    V["🔎 restream_guard<br/>polls the platform APIs itself<br/>90s startup grace · 3× hysteresis<br/>UNKNOWN ≠ OFFLINE"]
    V ==>|"target demonstrably dead →<br/>rebuild the process"| FF

    classDef src fill:#1c2b3a,stroke:#2de1c2,color:#e6edf3
    classDef proc fill:#3a2415,stroke:#ff8c42,color:#ffd9a0
    classDef out fill:#1c2b1e,stroke:#53fc18,color:#e6edf3
    classDef guard fill:#241c3a,stroke:#a78bfa,color:#e6edf3
    class SRC src
    class FF,TEE proc
    class K,T,Y out
    class V guard
```

Enable targets in the deck under Settings or in `.env`: `KICK_STREAM_KEY`,
`TWITCH_ENABLED` + `TWITCH_STREAM_KEY`, `YOUTUBE_ENABLED` + `YOUTUBE_STREAM_KEY`,
cap `RESTREAM_MAX_CONCURRENT`. As soon as an extra target is active, the stream
is transcoded (fixed 2 s keyframes) — the three platforms require different
GOPs. A target only counts as online once the platform itself confirms it:
90 s start-up grace, three misses in a row, “unknown” is not “offline”.

On request **AZRAEL appears as a figure** in the broadcast
(`RESTREAM_OVERLAY=1`) — his mouth moves exactly when he answers in the chat or
reacts to the stream.

---

## 🧠 AZRAEL and the watchdogs

`brain/` is a self-contained AI core with its own database. Without it the bot
starts as if it were not there — every building block is additive and can be
switched off individually. AZRAEL answers through Anthropic (with a key),
locally through ik_llama.cpp (Qwen3-14B-Uncensored, `sudo bash tools/ikllama.sh`) as soon as it runs, otherwise through free APIs —
with budget and tier control.

### 🛰️ The 19 watchdogs

| Agent | Watches | Agent | Watches |
|---|---|---|---|
| `health` | overall state | `restream_sentinel` | silently failing restream targets |
| `recovery` | stuck recordings, self-healing | `toxicity` | toxicity waves in chat (raids) |
| `scout` | new live sources | `uptime` | chat connections, reconnect flapping |
| `analytics` | figures and trends | `recording` | recordings whose file does not grow |
| `learning` | learning progress of the knowledge graph | `proxy` | TikTok fetch success, 403 blocks |
| `sentinel` | CrowdSec, blind defence | `swap` | swap usage, with OOM protection |
| `disk` | disk space, hours until full | `datenbank` | response time, growth, journal, schema |
| `prometheus` | the alert hub itself: reachable, scrapes the bot, rules, firing alerts — restarts it | `grafana` | login, data source, dashboard — restarts it |
| `last` | who occupies the cores (Whisper, language model, encodes, Chromium …), with a remedy | `antwort` | AZRAEL addressed but no reply — per platform, with the reason |
| `plattform` | title and viewers on Kick, Twitch, YouTube — consecutive failures, with a remedy | | |

Every agent runs isolated — a dead one can never stop the tick. Switch off:
`BRAIN_AGENT_<NAME>=0`.

### 🛡️ SENTINEL-SHIELD

Deterministic detection **before** banned words and **before** any AI:

- **Anti-doxxing** — phone numbers, IBANs, home addresses, coordinates, e-mail, real-name callouts
- **Anti-hate/threat** — incitement including code numbers (with a purchase-context guard), calls to suicide, threats of violence
- **De-obfuscation** — leetspeak, Unicode homoglyphs (`ѕіеg` → `sieg`), zero-width characters, diacritics (NFKD), separators (`h-e-i-l`)

> [!NOTE]
> The shield is deliberately tuned to **zero false positives**: `Sieglinde`,
> `1488 euro`, `heiliger`, `e-mail` and genuine Cyrillic stay untouched. In
> moderation, a viewer punished unjustly is worse than a troll slipping
> through. Switch it off with `SENTINEL_SHIELD=0`.

---

## 🖥️ Dashboard

The deck runs on `127.0.0.1:8050` — from outside **only** through an SSH tunnel:

```bash
ssh -L 3000:localhost:8050 ubuntu@<server-ip>      # then http://localhost:3000
```

| Tab | Contents |
|---|---|
| **Overview** | key figures, software state with update, **situation map**: core, seven stations, the watchdogs at their workplace with progress to the next run, the live users with recording and restream state |
| **Control · Streams** | restream control room, targets, live wall, transcript |
| **Community** | Discord, loyalty, events |
| **System** | resources, tunnel, **Prometheus & Grafana**, live log, errors |
| **AZRAEL Brain · Operations · Insights** | brain, target verification, analyses |
| **Settings** | every variable, set in the deck and stored in the database |

**Themes:** Brass (dark, default) · Blueprint (light) · Contrast (WCAG AAA,
automatic with “more contrast”) · Phosphor (night) · Leitstand (neon blue) ·
Signal (orange on black). **Languages:** German,
English, Spanish — from the browser or chosen. As a **PWA** on the phone:
Chrome → “Add to home screen” (needs HTTPS).

More pages: `/brain` (knowledge graph, fleet), `/overlay` (browser source for
OBS), `/api/selftest` (“what is broken right now?” — with the command that
fixes it).

---

## 📈 Monitoring

```bash
sudo bash tools/observability.sh --grafana     # or guided: bash tools/update.sh
```

- **Prometheus** as its own service, only on `127.0.0.1`, reads `/metrics`:
  event loop, back-pressure, recordings, restreams, check state of the
  trackings, sources of the stream addresses, tunnel and update state, schema,
  log gate.
- **Grafana** with a ready-made dashboard — **every** metric has a panel, every
  panel says when it is a finding. No admin/admin: the password is generated
  and stored in `.env` as `GRAFANA_ADMIN_PASSWORD`. Access through a tunnel:
  `ssh -L 3001:127.0.0.1:3000 <server>`.
- **16 alert rules** with `promtool` tests: bot gone, restart loop, database,
  disk, event loop, descriptors, overdue trackings, live without a stream
  address, tunnel, update without restart, schema newer than the code, …
- `.env` receives `PROMETHEUS_URL` and `GRAFANA_*`; the deck (System →
  “Prometheus & Grafana”) uses them to ask whether Prometheus really reads the
  bot.

---

## 🚀 Operations

```bash
sudo systemctl enable --now nightcrawler
journalctl -u nightcrawler -f
curl -s localhost:8050/healthz | python3 -m json.tool
```

| Route | When |
|---|---|
| **Update function** (deck, `/update`) | the normal route — fetches the state from GitHub, then restart |
| **`tools/deploy.sh <build.zip>`** | archive from `tools/build_release.py`; checks in a side directory, switches over only when green and restores the backup on failure |
| **Dead-man's report** | `OnFailure=nightcrawler-notify@%n.service` — if the process dies, a message with the last log lines arrives |

In detail: **[`docs/en/DEPLOY.md`](docs/en/DEPLOY.md)**.

---

## 🛡️ Security

| Rule | Why |
|---|---|
| **Deck only on `127.0.0.1`** | enforced without token and PIN; access through an SSH tunnel |
| **`.env` never in the repo or the archive** | cookies, OAuth tokens, stream keys |
| **Protected settings** | access, commands, paths and the database connection only from `.env` |
| **Redaction when logging** | cookies, keys and tokens are blacked out before logging |
| **Ledger with a hash chain** | append-only; a correction is a counter-entry |

> [!WARNING]
> **Do not mix money.** Donation telemetry is **estimates**, the revenue journal
> (`nc/ledger.py`) is booked **payouts**. TikTok gifts go to the tracked
> streamer and flow into **no** money total.

Found a vulnerability? → **[`docs/en/SECURITY.md`](docs/en/SECURITY.md)** — please no public issue.

---

## 🩺 Troubleshooting

```bash
curl -s localhost:8050/api/selftest | python3 -m json.tool
```

Every finding with the command that fixes it. Live but no restream? In
Telegram, `/quelle ‹name›` measures every route to the stream address. Failure
patterns and their real causes: **[`docs/en/TROUBLESHOOTING.md`](docs/en/TROUBLESHOOTING.md)**.

---

## 🧪 Development

```bash
python3 test_smoke.py ; python3 test_nc_modules.py ; python3 test_restream.py
python3 -m pytest -k w145          # one wave on its own
python3 tools/ncpatch.py find "donations"      # where is something in bot.py?
```

`bot.py` has 30,765 lines and is never read in full — the navigation map
`.claude/INDEX.md` knows 397 routes and 710 functions with line numbers. Before
every pull request the full verification chain from
**[`docs/en/CONTRIBUTING.md`](docs/en/CONTRIBUTING.md)** runs: lint, templates,
documentation figures, locks against silent failure paths and giant functions,
translation catalogue, coverage — every new claim cross-checked by a mutation
probe.

```
bot.py · discordbot.py · telegramversand.py · brain_bridge.py
nc/          domain modules, nc/routes/ blueprints
brain/       AI core and watchdogs
templates/   deck, brain page, overlay, PWA        website/   public site
locales/     de · en · es                          tools/     installer, update.sh, checks
deploy/      Prometheus, Grafana, alert rules      docs/      guides, changelog
```

---

## 🆕 New in v5.45

**“Who Is Really Live” (5.45.1)** — automatically paused users no longer stay LIVE forever.

**“At a Glance” (5.45.0)** — redesigned Telegram notifications.

- LIVE with cover image, title, viewers, start time, followers and quality; OFFLINE with duration, visitors and
  a recording summary. All other notifications follow the same layout.

**“Every Reply Translated” (5.44.1)** — Telegram answers in the language of the interface.

- About 300 texts still arrived in German when the interface was set to English or Spanish.

**“Line by Line” (5.44.0)** — a pass through the whole project.

- **Security:** the login status screen could run someone else's commands as root. After the update run
  `sudo bash tools/motd.sh --install` once; the update does not renew the installed copy.
- Saving the Claude key in the dashboard did nothing and reported success. Backups and several buttons
  failed silently. Now the reason is shown.
- `tools/deploy.sh` no longer rolls back a bot that serves TLS itself, and `/daily` pays only once.
- About 110 replies are now translated into English and Spanish as well.

## New in v5.43

**“The Key Fits” (5.43.1)** — CrowdSec is recognised again.

- A key set in the dashboard takes effect at once. If CrowdSec sits on another common port, the bot
  finds it by itself. If the connection fails, the dashboard names the real reason.
- One request to the Brain page could fill up the memory, and an unreadable number in the settings
  could prevent the next start. Both are fixed.

**“Arrived” (5.43.0)** — every finished recording arrives, complete and only once.

- If part of an upload fails, the bot sends exactly that part again. Until now it was lost. A
  network outage may last up to two days, and a restart halfway through sends nothing twice.
- If several groups get the same recording, the bot uploads it only once. With three groups that
  is 0.5 GB instead of 1.5 GB, using a tenth of the memory.
- Videos show up in Telegram with a preview and their length instead of an empty tile saying 0:00.
- Joined sessions play at the right speed, even if one of the pieces already has the chat burned in.
- New in the dashboard under “Operations”: waiting uploads and why they wait, sending a recording
  again, and downloading, sending or deleting joined files.

## 🆕 New in v5.42

**“Behind the door” (5.42.0)** — the bot finds private lives.

- For a private account, TikTok gives strangers the same answer whether it is live or not. The bot
  now also asks the room server, which knows the difference, and reports the live on Telegram.
  This includes lives for friends only.
- It can only watch and record with the cookies of a TikTok account the streamer has approved.
  `/cookies` and the dashboard say whether that login is valid.
- Recording is off until you switch it on in the dashboard under “Restricted lives”: recording
  without the streamer's permission can be a criminal offence (in Germany § 201 StGB).
- Private lives never go to the restream, to Discord or to the website.
- To check on the server: `venv/bin/python tools/zugang_mess.py --trackings`.

## 🆕 New in v5.41

**“Plain answers” (5.41.0)** — the TikTok status is right, and `/userinfo` says much more.

- The end of a stream is noticed after about 50 seconds instead of two to three minutes, and a
  new one sooner: with 40 trackings every 40 seconds instead of every 90.
- Names that have never been live no longer stay on “unknown”. If a name does not exist or the
  account is private, the dashboard, `/live` and `/track` say so.
- If someone changes their TikTok name, the tracking follows, with everything attached to it.
- `/userinfo` adds the approximate age of the account, status, gifts, opening hours, privacy,
  rights in the group and what the bot itself knows about the person.

## 🆕 New in v5.40

**“Profile” (5.40.0)** — `/userinfo` shows a person's Telegram profile.

- Name, ID, username, bio, birthday, own channel, Premium, profile picture and, in groups,
  the role: whatever Telegram gives the bot about that person.
- Name them by replying to a message, forwarding one, sharing a contact, by ID, `@name` or
  link, or with the “Pick a person” button in a private chat.
- Telegram does not give a bot an ID for an `@name`. You then get name, bio and picture from
  the public page, and the answer says how to get the rest.
- Only people listed in `ALLOWED_USER_IDS` or `ALLOWED_CHAT_IDS` can look up others.

## 🆕 New in v5.39

**“Seamless” (5.39.0)** — recordings no longer have gaps, and the dashboard fits a phone.

- The next file is already running before the old one ends. Until now 4 to 5 seconds were
  missing every 28 minutes, and up to 60 in planned windows.
- A recording started from the dashboard runs as long as you set it, and no longer stops
  when TikTok's address expires. If the source hangs, it continues in a new file.
- When a session is joined, the overlapping seconds play only once.
- On a phone nothing sticks out of the screen any more, in landscape either. The text is
  readable, every button can be hit, and the iPhone no longer zooms in on input fields.

## 🆕 New in v5.38

**“Local Time” (5.38.0)** — many times in the dashboard were shown in UTC, an hour off and
two in summer. Now your own clock applies everywhere, across New Year and the clock change.

- Planned recording windows really record. Until now they were only stored.
- The daily report and the backup run exactly once a day and are caught up after a
  restart, and so is the weekly review on Discord.
- “Today”, best broadcast times, the donation goal and the tax year use local time.
- The alert for a high error rate counts one hour again, not two or three.
- AZRAEL knows what day and what time it is.
- `ZEITZONE` sets which time zone applies. Without it, the server's zone does.

## 🆕 New in v5.37

**“Own Voice” (5.37.0)** — nobody can put words into AZRAEL's mouth any more. Until now a
suitable display name was enough, and it wrote and spoke hate in the channel's name or
read out its complete instructions. Now everything is checked before it goes out.

- What the channel would not accept from a viewer, AZRAEL does not say either: not in
  chat, not by voice, not in the broadcast picture and not on Discord.
- Offensive names appear as “Zuschauer” (viewer), hate from the TikTok chat not at all.
- When AZRAEL stays silent for that reason, the dashboard shows why and what it was
  about to say, under moderation.
- Alerts to Discord, ntfy, Pushover and webhooks say in the log when they do not arrive.
- The dashboard and the overlay no longer load third-party scripts.

**“Fresh Start” (5.37.1)** — after a server reboot the bot stayed silent for up to an
hour, even for “disk full” and a high error rate. Clips, stream titles and replies were
missing in the first minutes as well. Now the first alert always goes out at once.

## 🆕 New in v5.36

**“House Rules” (5.36.0)** — Kick, Twitch and YouTube are moderated the same way, and
the filter hits the right people. Out of 144 harmless chat lines it used to flag 64,
now 6, and it catches more of what really has to go.

- Hate leads to an immediate timeout everywhere. Third-party advertising gets a
  warning first, and whoever is warned has time to react.
- Violations disappear from the chat. This can be switched off in the dashboard.
- AZRAEL no longer answers itself and writes each answer only once.
- Moderation keeps running while the AI is thinking.
- If a platform refuses something, the log and the dashboard say why.

**Switch it on once after the update:** the moderation switches were never saved and
went back to “off” after every restart. From now on they stay.

## 🆕 New in v5.35

**“Endurance” (5.35.0)** — when the line to one platform fails, the others keep
broadcasting. Until now everything hung on one shared sender, and a hiccup at
Twitch took Kick down with it after half a minute. Now every target reconnects on
its own, and the dashboard shows for each target what really arrives there.

- After a complete network outage the broadcast is back in about 5 seconds instead
  of 25.
- If Telegram could not be reached, the LIVE message is delivered later, and the
  recording no longer waits for it.
- The bot now cleans up its logs every day by itself. Until now the retention
  periods in the dashboard applied only when somebody typed `/cleanup`.
- Large histories load faster: with a year of data the watchlist takes 0.03
  instead of 2 seconds.

**Read this before updating:** the first run deletes every log row older than its
retention period. To keep them, raise the periods first, see the
[changelog](docs/CHANGELOG.md).

## 🆕 New in v5.34

**“Seamless” (5.34.0)** — a restart no longer costs a recording. Whatever is
running is finished properly and sent to all groups and Discord after the start;
until now it was killed, and the chat read “OFFLINE” although the streamer was
still live. The same holds after a crash.

- After a start the broadcast is back in about 8 seconds instead of 38, the 24/7
  pause screen in 5 instead of 53.
- No more “OFFLINE” and “LIVE” in turn when only the stream address is renewed.
  That happened about every 28 minutes.
- Discord now announces a streamer's second stream too, and shows the summary at
  the end.
- Before a restart you see which recordings are running.

## 🆕 New in v5.33

**“Dress rehearsal” (5.33.0)** — an update can no longer quietly break the bot.
Before a single file is written, the new version starts in a separate folder on
this machine: every module, the database, one page of the dashboard. If that
fails, everything stays as it is, and the dashboard names the reason and, if a
package is missing, the command for it.

- Before installing you see what changed and whether the checks on GitHub passed.
  “Install anyway” applies only to the exact version whose result was shown.
- If the disk is full, the old version stays complete. Until now it was left half
  replaced.
- “Roll back” goes further back step by step and names its target first. If the
  bot does not start at all, `python3 tools/zurueck.py` helps.
- The dead-man message arrives at once and then every 30 minutes at most. Until
  now it came with every start attempt, that is every ten seconds.

## 🆕 New in v5.32

**“Passed on” (5.32.0)** — a search match goes to Telegram as a clip. Below
`/suche` there is one button per match: the excerpt (a minute and a half from that
point) arrives in the chat where the question was asked, with the streamer, the
date and the sentence that was found. In the dashboard, the button next to the
video sends the same clip to every Telegram group that follows the streamer, and
tells you whether it arrived.

- Cutting is a plain copy and puts no encoder next to the broadcast. If the
  excerpt is too large for Telegram, it gets shorter, not worse.
- At most two clips go out at a time. The same clip returns to a chat after ten
  minutes at the earliest.

## 🆕 New in v5.31

**“Found it” (5.31.0)** — “Who said that, and when?” The overview now has a
search across all recordings: what was spoken, what was written in chat, plus
notes, markers and chapters. One click on a match plays the video from that
point, next to the text of the minute and a half around it. The same search is
available as `/suche ‹words› [@name]` in Telegram and Discord.

- Several words must occur within one minute, “in quotes” exactly in that order.
  Parts of words count too: “politik” finds “Kommunalpolitik”.
- Idle cost is zero. There is no index running alongside; the text already
  exists in AZRAEL's transcript and in the chat log.
- Everything recorded from this version on is searchable. Speech is included
  wherever AZRAEL listens live. With `ARCHIVE_INDEX_ENABLED=1` the bot also
  transcribes older recordings, which costs CPU time.
- When a recording is deleted, its text goes with it.

## 🆕 New in v5.30

**“Low flame” (5.30.0)** — the same broadcast for less computing time, every
number measured before and after (CPU cores):

| | before | now |
|---|---|---|
| Restream, studio layout 1080p30 | 1.47 | 1.06 |
| Break picture with AZRAEL while the source is live | 0.37 | 0 |
| Browser behind the HTML overlay | 1.2 | 0.13 |

The drawn interface is identical frame by frame. One thing has a small cost: the
encoder runs with `superfast` instead of `veryfast`, measured at most 0.13 dB
worse; set `RESTREAM_X264_PRESET=veryfast` if you don't want that. Found and
fixed while measuring: when the source switched between portrait and landscape,
the new picture was sent distorted.

## 🆕 New in v5.29

**“The real thing” (5.29.0)** — on every change the tests now also run against
real MariaDB servers (10.11 and 11.8), which is what production uses. The most
expensive finding: no tool in this project could restore the daily MariaDB
backup. `tools/dbwiederher.py` now builds a new database next to the running
one, shows the rows and switches over — see
[`docs/en/TROUBLESHOOTING.md`](docs/en/TROUBLESHOOTING.md#restoring-a-backup).
The database import no longer cuts values off silently and rejects incomplete
exports, and leaderboards no longer jump around when scores are tied.

## 🆕 New in v5.28

**“Stocktake” (5.28.0)** — a full program analysis: the same data against
SQLite **and** MariaDB, 57 broken replies against every function that talks to
Twitch, YouTube and Kick, the deck in a browser. Production runs on MariaDB,
the tests ran almost only on SQLite — that is where the most expensive findings
were: the database export stopped after its header, and every system backup went
out without the AI's memory. On top of that, one failed update blocked every
later one until a restart, an error status from the platforms read as “not
live, 0 viewers”, scheduled announcements were lost if the bot restarted in
their minute, and AZRAEL's voice settings from the deck did not survive a
restart. Five features had never worked because a silent `except` hid the
programming error inside them.

## 🆕 New in v5.27

**“Remote end” (5.27.0)** — Telegram rejects an HTML message with a single
stray `<` or more than 4096 characters **entirely**, and the bot sends almost
everything as HTML. The command fuzz from 5.22 could never find this: its stub
accepted every message. `nc/tghtml.py` now rebuilds Telegram's check (tdlib
`parse_html`: allowed tags, nesting, entities, length after parsing), and
`_safe_send` checks first. Whatever Telegram would reject goes out as plain
text, overlong text is split, and the source is logged on ERROR — until now a
live notice with “<3” in its title ended on a warning line and never arrived.
Plus two sources: `/diag` put error texts and paths into its table unescaped,
and `/logs` measured the text before escaping it.

## 🆕 New in v5.26

**“Cross-check” (5.26.0)** — two places that said the opposite of what the code
does. Since B120 `brain/test_m6.py` expected the cloud fallback not to answer;
it was only green without network and therefore ran in no CI. It now checks the
AI chain with a stub in both directions, and CI runs it and `test_bughunt`. And
503 responses flagged “temporary” also hit real errors: restream and Kick start
called **every** `RuntimeError` “event loop not ready”, the deck swallowed the
message and advised waiting. Now only the starting loop is called that; stream
check and profile lookup separate 503 (start window), 504 (time limit), 502
(remote side) and 500 (program error), and transient 503s land on INFO after a
restart instead of in the ERROR log.

## 🆕 New in v5.25

**“Plain text” (5.25.0)** — the deck is complete in English and Spanish. Its
views are built as multi-line template literals, and the translation extractor
read them only on one line: buttons, headings and hints stayed German in the
English UI. A dedicated tokenizer now finds 647 more texts (2789 entries per
language). Plus a measurement tool for the case “live, but no stream address”:
`tools/livedetail_mess.py` queries three TikTok paths per tracking and checks
any address it finds with ffprobe. First result: `/api/live/detail/`, which
yt-dlp calls in exactly this case, has been switched off by TikTok (HTTP 400,
“live detail API is deprecated”). On the server:
`venv/bin/python tools/livedetail_mess.py --trackings`.

## 🆕 New in v5.24

**“On board” (5.24.0)** — security over speed. Three holes in orjson (Dec 10,
use-after-free and key cache in `loads()`, buffer overflow in `dumps()`) have
no fixed release, so the deck now reads and writes JSON with the standard
library, and so does discord.py, even while orjson is still installed. Nothing
gets looser: NaN, 1e400, lone surrogates and too-deep nesting stay a 400.
filelock is now at least 4.3.0 (30 holes in 4.2.5). New: **package status** —
the update function runs no pip, so the bot reports every package below its
floor at start-up and in the self-test, with the command that fixes it.

**“Owner” (5.24.1)** — that command failed for the operator with “Permission
denied”: their venv held packages that had once been installed as root. The fix
now runs as the service user and hands the venv back with `chown` first when
something foreign is in it. `update.sh` runs pip as the venv's owner instead of
whoever starts it — `sudo bash tools/update.sh` had created exactly those
root-owned packages.

## 🆕 New in v5.23

**“Answer” (5.23.0)** — the Discord half of the command bug hunt. All 41 own
slash commands ran against mocks that reject like Discord does, and seventeen
said something wrong: `/kick` and `/ban` with a long reason acted and then
reported “error”, a long `/warn` reason broke `/warnings` for good, a wrong
colour silently created the role without colour, `/clips` never found clips of
names with a dot, and `/untrack`, `/unfollow` and `/clearwarns` reported
success where there was nothing to end. Input is now checked before the first
effect, role assignment says up front why it can't work, and `/event` rejects
past, too distant and untitled dates.

## 🆕 New in v5.22

**“Commands” (5.22.0)** — the bug hunt of the last two releases, on the command
side. 609 calls of 29 Telegram commands with hostile arguments went through
without a single exception — the finding was a *friendly* answer: `/track -1`
reported “tracking active”, `/bulkadd` accepted `x` and 40 digits. Now `/track`,
`/track_exact` and `/bulkadd` only take names TikTok can hand out, and
`/bulkadd` names the rejected ones. Discord's `/timeout` and `/purge` carry
their limits in the signature (at most 28 days and 100 messages), and the
learning module writes its state atomically.

**“Limit” (5.21.0)** — only what the preview showed gets deleted, and no number
brings a route down any more. Three delete buttons of the deck — maintenance
retention, storage cleanup and orphaned files — recomputed on click and took
whatever matched *now*; they now send back the list from their preview, and
anything that appeared since stays and is reported as “not confirmed”. Both
retentions delete through one shared loop (file, then row, committed per file,
abort on the first database error), and an unreadable database means 503
instead of “0 matches”. Plus the neighbouring class of 5.20: a number in the
path above 2⁶³ was a 500 on 33 routes, now 404; `"²"` counted as a digit in 38
places — one of them before any login, in the PIN cookie.

**“Intake” (5.20.0)** — input errors are 400, never 500. A bug hunt across
every write route of the deck found 74 that died on a request body that is not
a JSON object, and about 40 that died on a field of the wrong type — each time
a 500 with an ERROR line. A gate in front of every write route now rejects
lists, strings, numbers, broken JSON and NaN/Infinity, and `nc/koerper.py`
reads fields strictly: the response names the field and the reason. Two spots
that did not crash weighed more: the rule-based retention read “abc” or an
empty field as “no age limit” and would have deleted every unmarked recording
on apply, and broken JSON passed as an empty update on some routes. Apply now
deletes only the count the preview showed; if the rule matches more by then,
the server answers 409 and deletes nothing.

**“Switch” (5.19.0)** — AZRAEL's figure at the press of a button. The
dashboard overview (control room) now has an “Enable 3D avatar” / “Disable 3D
avatar” button in the head of *SENDUNG · LIVE*. The switch takes effect at once
and interrupts nothing: the new frame set is swapped inside the running writer
between two frames, and the FIFO to the sender stays open. The choice is
stored through the deck settings (`AVATAR_FIGUR`), so it survives every
restart. If the figure lacks its idle loop, the server refuses and names the
command that generates it; a `RESTREAM_AVATAR_*` line in `.env` that overrides
the figure is named by the deck.

**“Form” (5.18.0)** — AZRAEL as a 3D character, built in-house. No template
and no third-party model: he is generated from code and shipped in an open
avatar format, `assets/azrael3d/azrael.vrm` (VRM 1.0 with skeleton, mouth
shapes and blink as morph targets; loads in VSeeFace, Warudo or VMagicMirror).
The broadcast loops are rendered **from that file** — idle, speaking in vowels,
AFK as a posture — with the same names and dimensions as the 2D figure.
`AVATAR_FIGUR=3d` switches over, the default stays `2d`; mouth level, pause
picture and filler work unchanged. `python3 tools/vrm.py file.vrm` checks any
figure.

**“Lips” (5.17.0)** — AZRAEL’s mouth follows what can actually be heard.
With a voice (`RESTREAM_TTS=1`) the bot measures the level of the audio that
goes into the broadcast and opens the mouth in three steps; pauses between
words close it. Without a voice the mouth speaks the burned-in line: vowels
open it, m/b/p close the lips, and it stops when the line leaves the picture.
The body keeps its idle motion, only the mouth changes
(`assets/azrael/mund.png`, generated from the shipped idle loop). The cue and
test tones no longer open the mouth. `AVATAR_MUND=schleife` brings back the old
speaking loop.

**“Austausch” (5.16.0)** — four building blocks swapped, each with a way
back. The YouTube chat arrives as a **stream** instead of a poll every few
seconds. YouTube closes every connection after about ten seconds, so a pacer
spreads the remaining quota until Pacific midnight, and the chat stays readable
all day instead of going deaf after two hours. Transcripts run on **Parakeet** (Whisper takes
over without the package or on a failure), AZRAEL can speak with **Kokoro**
(Piper on every failure), and the installer knows the MoE language model
**Qwen3.5-35B-A3B** — the default from about 29 GB of RAM, without displacing a
model that is already there. `tools/modellmessung.py` measures the swaps on
your own box before you switch.

**“Signal” (5.15.0)** — the overview as a situation room: a network of
source, users, broadcast bridge, platforms, AZRAEL and watchdogs in which only
the edges that are carrying data right now move; a status matrix showing the
last 30 minutes for every tab (the worst state of each minute); and
“Broadcast · live” with viewers from all three platforms, chat per minute,
AZRAEL’s reply rate and the bot’s latency. A check line says how many sources
were read and which were not. Plus the **Signal** theme — orange on black with
filled title bars. On phones the overview is no longer empty below the
software panel.

**“Level Playing Field” (5.14.0)** — Twitch and YouTube can do what Kick can:
the living title and the break title are set on all three platforms (YouTube
at most every 30 minutes, because of the quota), the viewer curve counts all
three, and AZRAEL answers questions, moderates and clips chat hype from every
chat. Super Chats, Super Stickers and new members on YouTube get an overlay and
a thank-you. Three new watchdogs say **who** occupies the cores, **where**
AZRAEL was addressed and did not reply, and **which** platform refuses the
title or the viewer count — each with a remedy.

---

## 🆕 New in v5.13

**“Sign of Life” (5.13.1)** — AZRAEL moves during the break and speaks when
he answers; viewer questions on Kick, Twitch and YouTube take priority over the
automatic live comments again. The self-test only reports what is stuck right
now, and a model refusal never becomes the channel title again.

**“Night Watch” (5.13.0)** — the restream can go live around the clock
(`RESTREAM_DAUERSENDUNG=1`): when none of the tracked users is live, it sends a
break image until the next one goes live — in standard and text mode, with all
overlays. If the same user comes back, the broadcast bridge switches
seamlessly; another user takes over after a short reconnect. The break image is
AZRAEL; an own image is uploaded in the deck (Restream › “24/7 broadcast —
break image”) and goes into every running broadcast right away. Audio tracks
are back as well: recordings with an unreadable AAC header are repaired instead
of being uploaded with silence; the backlog via `python3
tools/tonspur_reparieren.py recordings/`.

---

## 🆕 New in v5.12

**“Simultaneous Start” (5.12.0)** — a finished recording starts uploading to
all Telegram groups and all Discord servers at the same time instead of one
target after the other. Uploads only go where the user is tracked: Telegram groups
with an active tracking, and on Discord the main server plus every server
tracking them, split by that server's boost-level limit; Telegram splits it once (parts up to
45 MB, bot limit 50 MB) for all groups. Two parts to the same group are now
3 instead of 5 seconds apart (`UPLOAD_TEIL_PAUSE_S`).

---

## 🆕 New in v5.11

**“Pecking Order” (5.11.4)** — Discord commands check the caller's rank
instead of the bot's permissions, and the bot pings nobody by default. Proxy
passwords no longer land in the log, the archive copy is atomic, Telegram and
Discord survive a network outage at start-up, and on abort `deploy.sh` only
rolls back code — never the database or cookies.

**“Sweep Week” (5.11.3)** — the cleaners only delete what they know for
sure: no more lost OAuth tokens with a retention period set, no more
recordings of users with `_part` in their name. A stop during start sticks,
the pass-through leaves no orphans, and a test donation books no money.

**“Countercheck” (5.11.2)** — the chat is back in the studio broadcast, also
with TLS on the deck; a Chromium error page is never broadcast again. Plus the
second bug hunt: parallel restreams no longer share one overlay, valid cookies
beat expired ones, highlight clips always have sound, and a failed start of
the broadcast bridge no longer reports “live”.

**“Doorplate” (5.11.1)** — the login status screen looks like the overview:
header with status light and `ON AIR`, metric tiles, the delivery chain and
the nine panels — from `/api/leitstand`, so with numbers under MariaDB too.
If it shows twice, it names the cause; `sudo tools/motd.sh --install` cleans up.

**“Homecoming”** — the per-user Discord areas are back:

- Every tracked user has `🎯 name` again with `-aufnahmen`, `-chat` and
  `-hype`; full recordings and hype clips go there. `/setup_community`
  creates them, nothing is deleted automatically any more.
- `/setup_targets` sorts what sits in `#clips` into the areas.
- ⭐ highlights no longer go to Telegram unasked.

## 🆕 New in v5.10

**“Control Room”** — the overview as a dense command center:

- **Everything on one page:** every view (Control, Streams, Community, System,
  AZRAEL, Operations, Insights, Settings, MCP) is a section of the overview —
  header, state panel and all of its panels in a dense masonry grid. The tab
  bar only jumps; sections load as you approach them.
- **Delivery chain, event stream, key moments:** Capture → Live → Recording →
  Encode → Upload → Restream → Archive as a strip; warnings and started
  restreams pop up and light up their panel.
- **Motion with meaning:** light streams grow denser with load, the watchers
  fly as drones to the panel they work on. “Calm” stops all motion.
- **New theme “Leitstand”** (◈): glowing blue and violet on night blue.

## 🆕 New in v5.9

**“Control Desk”** — one AI choice, several slots, answers that name their source:

- **One AI choice for everything:** Local, Free or Auto in the AI cockpit —
  applies to the deck, Telegram and AZRAEL in the stream. “Local” means only
  the model on the server, without a silent switch to the cloud.
- **Every answer says where it comes from:** a local / free / Claude badge in
  the deck; in Telegram it is in the footer.
- **Several inference slots:** up to four answers at once (`LLM_PLAETZE`);
  `/brain` waits for a free slot instead of “slot busy”. No hourly cap by
  default anymore — the cloud no longer waits behind the local slot.
- **Telegram:** AZRAEL answers replies (also without Redis and in topic
  groups), a reply to `/brain` goes back to the brain.
- **Colour emoji in the restream chat:** Chromium draws the chat box instead of
  ffmpeg; in recordings emoji are readable in one colour (`update.sh` installs the fonts).
- **Users tracked from Telegram and Discord** land in the restream auto list
  automatically (Kick, YouTube, Twitch); ones deleted in the deck stay out.

## 🆕 New in v5.8

**“Gleaning”** — bug hunt with security, clean-up, monolith reduction:

- **No data loss on a locked database:** “add schedule” and the settings of
  marketing, news, co-host, highlight radar and signal tone read leniently and
  wrote back — a locked database wiped every other schedule. Now read strictly
  and written under a lock.
- **`build/` bounded:** every evolution cycle stored a full copy of the
  monolith (about 2 GB a year, in every backup) — now at most 20.
- **Compilation no longer in Telegram:** the “Highlights & Memes” video after
  each recording goes to Discord only — Telegram only with `MEME_REEL_TELEGRAM=1`.
- **Cleaned and reduced:** 27 dead forwarders and a dead module removed;
  ban list/SSH attacks moved to `nc/abwehrlage.py`. `bot.py` shrank from 27,956 to 27,322.

## 🆕 New in v5.7

**“Toolbox”** — manage MCP servers in the deck:

- **Tab “09 MCP”:** add, edit, enable and delete servers. The token stays on
  the server — it appears in no response and in no log.
- **Connection test** with a real MCP handshake (Streamable HTTP, JSON and
  SSE): protocol, server name, tool list — or the reason with a remedy.
- **Export** as `mcp_server.json`, with the token only after confirmation. The
  llama web UI (its “MCP” tab is back since v5.6) keeps its own list in the
  browser; the tab shows whether `--webui llamacpp` and the MCP proxy are on.

## 🆕 New in v5.6

**“Sweep”** — bug hunt, clean-up, monolith reduction:

- **Deck AI query fixed:** on MariaDB four of six rule queries failed (SQLite
  date functions); every query now has a 15 s deadline and a row cap that also
  holds with an inner `LIMIT`.
- **Clean up cookies:** button in the cookie check of the System tab — preview
  first, then confirm; removes expired cookies and domain variants the bot does
  not send. Backup, mode 0600, the login stays.
- **Workers without idling:** after a failed start yt-dlp and Piper wait ten
  minutes instead of retrying on every call.
- **`--selfcheck` shows the diagnosis** of an unreadable database instead of
  dying in the report.
- **Monolith:** `bot.py` 28,831 → 27,954 lines; website statistics and the
  daily summary live in `nc/`, dead wrappers and old patches are gone.

## 🆕 New in v5.5

**“Voice”** — AZRAEL speaks with its persona through the local Qwen3-14B:

- **Bound, not guessed:** `AZRAEL_LLM=lokal` (default once llama-server is set
  up) — no Claude in front, no silent switch to the cloud. If Qwen does not
  answer, AZRAEL stays silent and the log says why.
- **The persona arrives everywhere:** Telegram, Discord and `!ask` never got it.
  All paths now start with the same persona from the deck.
- **Faster on CPU:** prompt cache with the fixed parts first — the persona is
  read once, not with every message.
- **Priority:** conversations wait for the slot and overtake reactions;
  self-initiated chatter is dropped when busy. `/healthz` shows who answers.

## 🆕 New in v5.4

**“Keyring”** — so recording and restream get at the stream address:

- **Cookies from a phone:** Cookie-Editor export as JSON, Netscape **or**
  header string; paste it in the deck or **choose a file**, or send the file
  in Telegram with the caption `/cookies` (the message is deleted afterwards).
  Chrome for Android cannot export; Firefox for Android with Cookie-Editor can.
- **18+ lives named as such:** TikTok code 4003110 is recognised — the message
  says a logged-in, age-verified account is missing.
- **The right yt-dlp:** the bot puts its venv first on PATH, reports age and a
  missing curl_cffi, and `update.sh` keeps yt-dlp and streamlink current.

## 🆕 New in v5.1

**“Keen-eared”** — local LLM and the findings from the production log of 11 Nov:

- **ik_llama.cpp with Qwen3-14B-Uncensored** instead of llama.cpp.
  `tools/ikllama.sh` removes an existing llama.cpp first, builds ik_llama.cpp,
  downloads the model (about 9 GB, checksum, resumable) and sets up
  `llama-server.service` on the same port. The installer and
  `update.sh --ik-llama` call the same tool; try `bash tools/ikllama.sh --dry-run` first.
- **Qwen3 does not think out loud:** thinking mode off, `<think>` blocks stripped.
- **Live checks no longer pile up:** one entry per tracking, every check with a
  deadline (`LIVE_CHECK_FRIST_S`), process start takes priority over Whisper.
- **Whisper model switch checks memory** — the jump to 4.5 GB RSS came from
  switching to `medium`, not from a leak.
- **Smaller fixes:** cookie fetch without a desktop names the reason instead of
  HTTP 502, no Telegram calls for Discord server IDs, empty TikTok room ID explained.
- **Situation view:** encode and upload queues, Discord recording, overlay
  browser, tunnel watch, Kick chat and donation goal at a glance.

## 🆕 New in v5.0

**“Lockstep”** — a deep bug hunt across every area, 60 findings fixed, each
with a contract and a mutation probe:

- **Stable restream:** under disk load the watchdog killed the healthy sender —
  all targets at once. Plus zombie processes, a hanging stop, and a restream
  that came back after being stopped.
- **Timestamp smoothing** in recording and restream: jumps in the TikTok source
  no longer produce a frozen picture without sound.
- **Encode queue:** background encodes run one after another, only when the
  machine has room.
- **Telegram:** one topic per user again, supergroup migration, no lost uploads.
  **Discord:** the whole recording in parts.
- **AZRAEL with brain context**, Kick chat via Centrifugo, `/spenden`, one
  donation goal everywhere.
- **Security:** CSRF protection in the deck, dangerous environment variables
  blocked.

## 🆕 New in v4.6

**“Control Room”** — everything configurable, everything watched:

- **Settings in the deck**, stored in the database — with protected keys that
  only come from `.env`.
- **SQLite → MariaDB in one step**, counted again, with a way back; the MariaDB
  schema never worked before and does now.
- **Prometheus and Grafana complete:** every metric a panel, 16 alert rules,
  a generated password instead of admin/admin, entries in `.env`.
- **Three new watchdogs:** one for the database, one each for Prometheus and
  Grafana — restarting them when they hang.
- **Restream without a pullable address:** the pass-through lets yt-dlp fetch the stream itself.
- **`update.sh` stays executable** — even after an update from the deck.
- **The situation map redrawn** — a control room instead of a figure, readable
  in every theme.
- **`update.sh` asks** about what is missing.

**Patch 4.6.1** — deep bug hunt: behind the installer's nginx the deck was open
without login, the OAuth callback bound foreign accounts, reversal entries broke
the hash chain, and retention deleted starred recordings. Eleven findings, each
with a contract and a mutation probe.
**Patch 4.6.2** — the move to MariaDB takes the tax journal and the stream
archive along; `%` in data and `.recover` leftovers no longer break it.
**Patch 4.6.3** — MariaDB compares byte for byte like SQLite: `Nora` and
`nora` stay two viewers.
**Patch 4.6.4** — secure cookies behind the HTTPS proxy, no login crash on
umlauts, no rollback next to a running update.
**Patch 4.6.5** — subscriber/18+ lives are recognised instead of polled every
20 seconds, a dark restream reports itself, Kick finds its Pusher cluster.
**Patch 4.6.6** — a restream whose source sends data without a switchable
picture no longer sits silently on the pause screen.
**Patch 4.6.7** — the overview's situation map is a radar scope with sweep,
afterglow, glass modules and data packets.
**Patch 4.6.8** — Kick probes only real Pusher clusters, restream status no
longer blocks the loop, no resolver log flood.
**Patch 4.6.9** — the TikTok chat now appears in recordings too (burned in or
as a subtitle track, `AUFNAHME_CHAT`).
**Patch 4.6.10** — a restream without source picture switches to a target
with one, the hype director compiles memes, clips carry the chat.
**Patch 4.6.11** — in HTML mode the source picture and sound arrive again
(back-pressure at the sender was taken for a silent source).
**Patch 4.6.12** — deep bug hunt: Kick cluster search after a key move, a
locked room ends with the live, recording chat ends with the recording, no
double chat in clips, foreign 🎯 categories on Discord are left alone.
**Patch 4.6.13** — the meme compilation respects the upload window, the tax
journal checks exchange rate and original amount.
**Patch 4.6.14** — the chat of a recording saved at shutdown is worked into the
file on the next start instead of lying next to it as an `.ass` file.
**Patch 4.6.15** — old `.ass` files are collected and worked in at startup;
donations entered in the deck count towards the overlay donation goal.
**Patch 4.6.16** — "no playable source URL" now also tells in the deck why the
pass-through did not run.
**Patch 4.6.17** — Telegram uploads for Discord trackings, uploads no longer
wait for the chat, pass-through falls back to streamlink, Kick tries known keys.
**Patch 4.6.18** — one Telegram upload topic instead of @name topics (old ones
re-uploaded, then deleted), one Discord clip channel instead of 🎯 areas,
dashboard trackings land in Telegram.
**Patch 4.6.19** — post a YouTube/TikTok link in Telegram or Discord and the bot
replies with the video.
**Patch 4.6.20** — the HTML overlay keeps one Chromium per restream open
instead of starting a new one for every frame: about eleven times less CPU.
**Patch 4.6.21** — Kick chat works again: Kick moved from Pusher to Centrifugo
and the bot follows (check on the server: `tools/kickchat.py`).
**Patch 4.6.22** — `/spenden` on Telegram and Discord: PayPal, crypto addresses and
the donation goal from the `.env`, for everyone.
**Patch 4.6.23** — one donation goal for website, overlay, stream picture and
`/spenden`: same goal, same progress, same period.

Every wave on its own: **[`docs/CHANGELOG.md`](docs/CHANGELOG.md)**.

---

## 📊 Project status

**In continuous production use** on an 8-core Ubuntu server.

| | |
|---|---|
| Current version | **5.45.1** — “Who Is Really Live” (2027.01) |
| Flask routes | 411 (34 in `bot.py` · 377 in `nc/routes/`) |
| Discord slash commands | 67 |
| Domain modules | 275 in `nc/` (+43 in `nc/routes/`, +2 in `nc/intel/`), 10 in `brain/` |
| Sentinel agents | 19 |
| Configuration variables | ~659 |
| Languages | German (source), English, Spanish |

Next big step: keep taking `bot.py` apart — **[`docs/en/ROADMAP.md`](docs/en/ROADMAP.md)**.

---

## 💸 Support

NIGHTCRAWLER and Azrael Sentinel are self-hosted, without ads and without a
sponsor. Server, VPS tunnel, storage and AI compute cost real money every
month.

| Method | Address |
|---|---|
| **PayPal** | [`paypal@voice4you.org`](https://www.paypal.com/donate/?business=paypal%40voice4you.org&currency_code=EUR&item_name=Azrael%20Sentinel%20-%20Betrieb) |

Crypto addresses and the donation goal are on the website; in chat the bot
lists everything with **`/spenden`** (Telegram and Discord). Operators set the
addresses in the `.env` (`DONATION_PAYPAL`, `DONATION_<COIN>_ADDRESS`).

---

## 🤝 Contributing

Contributions are welcome — please read **[`docs/en/CONTRIBUTING.md`](docs/en/CONTRIBUTING.md)**
first. The hard rules came out of real outages: the verification chain before
every pull request, `nc/*` and `brain/*` never import from `bot.py`, comments in
German and explaining why, no `except: pass` in long-running loops. Questions go
to the **[Discord server](https://discord.gg/psvnxm7tSV)**; the
**[code of conduct](docs/en/CODE_OF_CONDUCT.md)** applies.

---

## 📄 License

**GNU General Public License v3.0 or later** — full text in **[`LICENSE`](LICENSE)**,
third-party code in **[`docs/en/THIRD_PARTY_LICENSES.md`](docs/en/THIRD_PARTY_LICENSES.md)**.

```
NIGHTCRAWLER — control room for live streaming
Copyright (C) 2026  Mr-Miner (itsamemedev)

This program is free software: you can redistribute it and/or modify it
under the terms of the GNU General Public License as published by the Free
Software Foundation, either version 3 of the License, or (at your option)
any later version.

This program is distributed in the hope that it will be useful, but
WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General
Public License for more details.

You should have received a copy of the GNU General Public License along
with this program.  If not, see <https://www.gnu.org/licenses/>.
```

---

<div align="center">

**NIGHTCRAWLER v5.0.0 · “Lockstep”**

**[🌐 lafap.de](https://lafap.de)** · **[💬 Discord](https://discord.gg/psvnxm7tSV)** · **[📓 Changelog](docs/CHANGELOG.md)**

</div>
