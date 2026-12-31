# Troubleshooting

> 🌐 **English** · [Deutsch](../TROUBLESHOOTING.md)

The common failure patterns and where their cause really sits. Entry point in
the README: **[🩺 Troubleshooting](../../README.en.md#-troubleshooting)**.

---

## First: ask the bot itself

```bash
curl -s localhost:8050/api/selftest | python3 -m json.tool
```

It summarises what would otherwise be five separate log greps: dead broadcast
targets, the YouTube reason, defence permissions, disturbed background loops,
silent core loops, disk fill level — **every finding with the command that fixes
it**.

---

## “It stopped working” — silent `except` blocks are the main enemy

The bot catches broadly and logs at `warning`/`debug`. A `log.warning` **never**
shows up in an ERROR log — that is how a dead Discord gateway stayed invisible
for months. When something “stopped working”, look for the `except` that is
eating the reason first.

For periodic loops there is `_loop_fehler(name, exc)`: the first report goes out
immediately at `error` level with a traceback, after that at most one every 15
minutes — carrying the number of suppressed cases. Every long-running watchdog
belongs there, never on `log.debug` and never on `pass`.

The only paths that may legitimately stay silent are cleanup paths whose failure
is meaningless (`proc.terminate()` on a dead process, `os.remove()` on an
already-deleted file) and the error channel itself — logging there creates
recursion.

---

## Recordings fail

```
KEIN Recorder installiert — Aufnahmen werden FEHLSCHLAGEN.
```

```bash
sudo apt install ffmpeg        # recommended, for the native path
pip install -U yt-dlp          # fallback recorder
```

The recorder falls back in three stages: native (ffmpeg) → streamlink → yt-dlp.
Before every spawn a preflight GET runs, so no ffmpeg spends minutes running
against a 404.

---

## A private live is reported but not recorded

The bot recognises private lives even without access. For picture and sound it needs two things:

1. **Access.** The cookies of a TikTok account the streamer has approved as a follower. `/cookies`
   lists the ways and says whether the login is still valid.
2. **The switch** “Record private lives” in the dashboard under “Restricted lives”. It is off because
   recording without the streamer's permission can be a criminal offence (in Germany § 201 StGB).

```bash
venv/bin/python tools/zugang_mess.py --trackings   # or individual names
```

This shows for each tracking whether the account is private and what TikTok answers the bot. Private
lives never go to the restream or to Discord.

---

## The AI does not answer / answers are cut off

```bash
python3 -c "from dotenv import load_dotenv; load_dotenv(); import nc.freeai as f; print(f.diagnose())"
```

Shows per backend: free/blocked, latency, keyless/KEY, last error. For truncated
answers raise `BRAIN_LLM_MAX_TOKENS`, for timeouts `BRAIN_LLM_TIMEOUT_S` — with
CPU inference the two hang together.

`REACTION_AI_TIMEOUT` deliberately stays **short**: the live reaction has to be
snappy, otherwise the watchdog raises an alarm.

---

## Configuration is not picked up

**Module constants freeze the `.env`.** The `.env` is partly loaded only after
the first imports. Always read configuration through a function
(`_backend_conf()`), never as a module constant.

---

## “Online” does not mean “the process is running”

Twitch and YouTube carry `onfail=ignore` in the `tee` muxer — so that a stuck
Twitch does not drag Kick down with it. That is exactly why ffmpeg keeps running
when they drop out: the panel showed three green targets while nothing arrived
on two platforms.

`_restream_verify_loop` therefore polls **the platforms themselves**
periodically (Kick keyless, Twitch Helix, YouTube Data API). The four rules in
`nc/restream_guard.py` against restart loops are in the README under
**[📡 Restream](../../README.en.md#-restream)**.

### One platform receives nothing, the others are fine

Since v5.35 every target reconnects on its own while the sender keeps running.
*Control → restream health* shows for each target what arrives:

| Shown | Meaning | What to do |
|---|---|---|
| `Line down, reconnecting` | the other side acknowledges nothing any more | wait; the reason is next to it |
| `Line too slow` | less arrives than the encoder produces | lower `RESTREAM_BITRATE_K` |
| `given up` | this target is not tried any more | the watchdog rebuilds the sender |

“DNS kennt … nicht” (unknown to DNS) is a problem of the server, not of the
platform. `RESTREAM_SELBSTHEILUNG=0` restores the behaviour before v5.35.

### Moderation does nothing, or the wrong thing

At startup the log says what applies: `Moderation: an, Auto-Antwort aus, … (aus dem
Deck)`. Without “aus dem Deck” nobody has saved anything there yet.

| Log or dashboard | Meaning | What to do |
|---|---|---|
| `Auszeit fuer … greift nicht (HTTP 403 …)` | the bot lacks the permission | reconnect the platform in the dashboard; the exact name of the permission is next to it |
| `Zeile nicht angenommen (…)` | the platform refused, the reason is in the brackets | usually a chat setting (followers only, slow mode) |
| `Twitch … nur lesend` | the token is no longer valid | “Twitch verbinden” in the dashboard |
| Your own shop or a friend's channel counts as advertising | the bot does not know the address | `MOD_EIGENE_DOMAINS=shop.example twitch.tv/friend` |
| Ordinary words are punished | they are in the banned list | the dashboard names them below the list; remove them there |
| `AZRAEL schweigt (…)`, or “AZRAEL stayed silent” in the dashboard | the model was about to say something no viewer would be allowed to write here; the reason is given | look at the text in the dashboard under moderation; for “Sperrwort” remove the word from the list, for “Fremdwerbung” add the address to `MOD_EIGENE_DOMAINS` |
| `… hat eine Meldung nicht angenommen (HTTP …)` | Discord, ntfy, Pushover or your own webhook refuses alerts | check the variable named in the log; a deleted Discord webhook answers 404 |

---

## Restoring a backup

The daily archive `nightcrawler_sys_<date>.tar.gz` (`LOCAL_BACKUP_DIR`) carries
the main database and the Brain's memory under `db/`. The command is the same
for SQLite and MariaDB:

    cd ~/tiktok-bot
    sudo venv/bin/python tools/dbwiederher.py /path/nightcrawler_sys_<date>.tar.gz

- **MariaDB:** builds a new database `<name>_wh_<time>` **next to** the running
  one and shows the rows per table. If the numbers look right,
  `sudo venv/bin/python tools/dbwiederher.py --umstellen <name>_wh_<time>`
  points `.env` at it (backed up first). Then
  `sudo systemctl restart tiktok-bot`. To go back: `--umstellen <name>`;
  nothing is deleted.
- **SQLite:** builds a new file and prints the commands for swapping it in.
  `-wal` and `-shm` have to be moved aside as well, otherwise the old state
  comes back.
- **The Brain's memory** (always SQLite): the same command with
  `--brain -o brain_neu.db`.

## When a contract in `test_restream.py` breaks

The static contracts anchor themselves to the **literal source text** of
`bot.py`. If a signature changes, the contract breaks even though the code is
right. The same goes for windows of the form `src[i:i + 3000]`: if a function
grows past them, the test reports something as missing that sits two lines
further down.

**Before fixing the code, check whether the contract or only its anchor is
broken.**

---

Next: **[`DEPLOY.md`](DEPLOY.md)** (rolling out and rolling back) ·
**[`CROWDSEC.md`](../CROWDSEC.md)** (defence panel, German) ·
**[`START_HIER.txt`](../START_HIER.txt)** (first aid in one command, German)
