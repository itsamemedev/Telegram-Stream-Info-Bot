# NIGHTCRAWLER v37 — working brief

> 🌐 **English** · [Deutsch](CLAUDE.md)
>
> **The German [`CLAUDE.md`](CLAUDE.md) is the authoritative version** — that is
> the file Claude Code actually loads. This translation exists so English-
> speaking contributors can read the rules; when the two disagree, the German
> one wins.

TikTok live monitoring, recording, multi-target restream and AI moderation
(AZRAEL). A Python monolith plus two bot-free libraries, operated as a systemd
service on an 8-core Ubuntu box. Delivery happens as a ZIP laid over the
existing installation, not through `git pull` — see `.claude/skills/nc-betrieb`.
The GitHub repository carries history, CI and issues; it is not the deployment
route.

## The one rule

`bot.py` has **30,765 lines / 1.4 MB ≈ 290,000 tokens**. That file is **never**
read in full and **never** searched blindly. First ask where something is, then
fetch the excerpt:

    python tools/ncpatch.py find "donations"           # where is X? (~100 tokens)
    python tools/ncpatch.py sym  bot.py api_brain      # line range of a symbol
    python tools/ncpatch.py show bot.py 24750 24810    # only this excerpt
    python tools/ncpatch.py grep "tree.command" bot.py -C 3
    python tools/ncpatch.py map                        # rebuild the map
    python tools/ncpatch.py map --check                # is the map current?
    python tools/ncpatch.py verify patches/x.json      # dry run
    python tools/ncpatch.py apply  patches/x.json      # all-or-nothing, writes a .bak
    python tools/ncpatch.py check                      # templates: duplicate IDs, CSS balance
    python tools/ncpatch.py docs                       # documentation numbers vs. the source

`find` answers from `.claude/INDEX.md` — 361 routes (34 in `bot.py`, 327 in
`nc/routes/`), 66 slash commands, 475 functions with line numbers. After changes
to routes, commands or top-level functions, run `map` again. Details: skill
`nc-navigation`.

For “who calls this?” and “what is the type?” the language server is cheaper
than any search: `findReferences`, `incomingCalls`, `goToDefinition`, `hover`.

On the author's Windows machine the interpreter is called **`python`**
(3.13.12); `python3` does not exist there. On the server it is `python3`.

## Layout

    bot.py               monolith: Telegram, Flask dashboard (34 own
                         routes), scraper, recorder, restream, schema (init_db).
                         Was called bot_v37.py until v4.0-W119 — keep that in
                         mind when searching old notes and patch files.
    discordbot.py        the Discord part (67 slash commands), lifted out in
                         v4.2-W15. It lives bot-side because it imports
                         discord.py and opens a gateway — not under nc/, which
                         stays bot-free. Everything reaches it via starte(ctx);
                         it NEVER imports from bot.py.
    nc/botctx.py         the one channel there: BotKontext (frozen).
    telegramversand.py   the delivery path for recordings (split_and_send_video),
                         lifted out in v4.2-W19. Bot-side as well: it needs
                         telegram.error at runtime. Gets five helpers via
                         konfiguriere(); never imports from bot.py.
    brain_bridge.py      adapter bot ↔ brain/ (M2)
    brain/               AI core: state, rules, router, agents, memory,
                         semantic, knowledge, scheduler, llm, report
    nc/                  132 domain modules: db, scraping, restream, oauth, ledger, i18n, …
    nc/routes/           36 Flask blueprints with 327 further API routes
    locales/             de.json, en.json, es.json — the translation catalogue
    templates/           dashboard.html, brain.html, overlay.html, PWA
    website/             lafap_index.html (the public site)
    tools/ncpatch.py     patch and verification tool
    docs/                every guide and the history — DEPLOY, START_HIER,
                         CONTRIBUTING, SECURITY, CHANGELOG, README_V37, the
                         SETUP_* guides, plus docs/en/ with the English
                         versions. In the root the only text files left are
                         README.md / README.en.md (entry point), CLAUDE.md
                         (the German working brief, which has to sit there or
                         Claude Code will not find it), this file and LICENSE.
    .claude/skills/      working instructions — here and only here does Claude
                         Code find them. They belong in the release archive
                         (they used to live under skills/, where they were
                         never loaded).

**The architectural boundary that holds:** `nc/*`, `brain/*` and
`discordbot.py` **never** import
from `bot.py`. Configuration comes through `configure(...)` injection. That
keeps both testable in isolation and prevents circular imports. `brain/` is
thread-based and stdlib-only (`urllib`, no `aiohttp`).

## The mandatory verification chain — before EVERY release

    python -m py_compile <changed .py>
    python -m pyflakes   <changed .py>        # 0 findings
    python -m ruff check --select F,E9,B --ignore B905 <changed .py>
    python tools/ncpatch.py check
    python tools/ncpatch.py docs
    python tools/ncpatch.py map --check
    python tools/i18n_extract.py --check en
    python tools/i18n_extract.py --check es
    python test_smoke.py ; python test_nc_modules.py ; python test_restream.py
    NC_TEST_MARIADB=host:port:user:password python test_mariadb.py   # after every SQL change

**On the author's Windows machine, set `$env:PYTHONUTF8="1"` first.** The tests
open `bot.py` without `encoding=`; without UTF-8 mode cp1252 kicks in and they
die with a `UnicodeDecodeError` instead of checking anything. On the server
UTF-8 is the default and nothing needs setting.

**`test_smoke.py` has run in CI since v4.1-W31** — job `Rauchtest (bot.py
laeuft wirklich)`. The old reasoning ("needs the full server stack") was wrong:
the test stubs TikTokLive and python-telegram-bot itself, everything else is
imported inside functions. What remains is five packages in
`requirements-smoke.txt`, about 20 seconds to install. Locally:

    python -m pip install -r requirements-smoke.txt
    python test_smoke.py

`requirements-smoke.txt` is the **only** place a new third-party package for
the smoke test gets entered. The contract
`_test_w31_rauchtest_laeuft_in_der_ci` compares the module level of `bot.py`,
`nc/` and `brain/` against that list and reports every missing package with
file and name — instead of letting the CI job die on a bare `ImportError`. It
reports dead entries too: a list that quietly grows makes the job expensive
again.

The static contracts in `test_restream.py` anchor themselves to the **literal
source text** of `bot.py`. If a signature changes, the contract breaks even
though the code is right — it has happened three times (`stop(self, rid)` became
`stop(self, rid, _keep_desired=False)`). The same goes for windows of the form
`src[i:i + 3000]`: if the function grows past them, the test reports something
as missing that sits two lines further down. **Before fixing the code, check
whether the contract or only its anchor is broken.**

For JS in `templates/*.html`, additionally extract the script blocks and run
`node --check` (check JSON-LD as JSON, not as JS).

Always in addition: no duplicate top-level defs (`ast.parse` → `module.body`),
no duplicate Flask routes **including `methods=`** (the same path with GET and
POST is not a duplicate — a naive regex raises a false alarm).

## Pitfalls that have already bitten

**Silent `except` blocks are the main enemy.** The bot catches broadly and logs
at `warning`/`debug`. A `log.warning` **never** shows up in an ERROR log — that
is how the death of the Discord gateway stayed invisible for months. When
something “stopped working”, look for the `except` eating the reason first.

For periodic loops there is **`_loop_fehler(name, exc)`**: the first report goes
out immediately at `error` level with a traceback, after that at most one every
15 minutes — carrying the number of suppressed cases. Every long-running
watchdog belongs there, never on `log.debug` and never on `pass`. The only paths
that may legitimately stay silent are cleanup paths whose failure is meaningless
(`proc.terminate()` on a dead process, `os.remove()` on an already-deleted file)
and the error channel itself — logging there creates recursion.

**The gates were blind themselves.** Four of the counting tools — `monolith`,
`stillecheck`, `blindstellen`, `importzeit` — shared the same loop, and each
ended in `except (OSError, SyntaxError): continue`. That is the silent
`except` they were built against, at the spot where it costs most: `bot.py` is
roughly half the production code. Drop that file from the measurement and the
gate does not report "I could not look" — it reports **progress**. Measured on
Python 3.11: `stillecheck: OK — 733 silent blocks, –352 since the baseline`
when the true number is 1085, and `monolith:` reporting 22 instead of 63 on
the 100er step. Both with exit code 0.

Since v4.2-W83 everything parses through **`tools/quelle.py`**, and an
unreadable file aborts: exit code **2**, kept separate from the 1 that means
"the estate grew". Plus `pflicht_erfuellt` for the case no exception reports —
a glob pointing nowhere drops `bot.py` from the count just as quietly.
`vertragscheck` never had the bug; it reads without catching.

**Nothing checked the navigation map.** `.claude/INDEX.md` carries this
project's "one rule" and was stale in **483 entries** on 13.09. — `/healthz`
was listed at 17805 and sat at 17839. An index whose line numbers are off by
34 is worse than none: it sends every `ncpatch show` to the wrong place.
`ncpatch map --check` has been in the verification chain and in CI since
v4.2-W83.

**Forward migration does not answer the rollback question.** The schema is
brought up idempotently on every start — right, and it stays. It says nothing
about the one genuinely dangerous case: delivery is a ZIP over the estate,
straight against production, rollback is "put the previous ZIP back", and the
**database does not roll back with it**. Since v4.2-W85 the database carries a
counter (`nc/schemastand.py`, `ERWARTET`): equal is **silent**, lower is one
INFO line, **higher** is an ERROR — and it is not written back down, or the
trace would be gone after one start.

**The running estate could not be tied to a commit.** Since v4.2-W85
`build_release.py` writes an `AUSLIEFERUNG.json` into the archive and
`nc/auslieferung.py` reports it at startup, in `/healthz` and `/api/version` —
from the archive, else from `git`, else honestly "unknown".

**The suites run one contract at a time since v4.2-W86.** Until then there was
exactly one way in — `python test_nc_modules.py`, all or nothing, about a
minute per run. The reason was not intent: the test-database setup sat inside
`main()`, so a contract called on its own got no configured database,
`db_conn()` fell back to the default path and created a `tiktok_bot.db` **in
the working directory**. On the second run `_test_dbexport` died with "table
dbx_t already exists".

    python -m pytest                                    all 323, one by one
    python -m pytest "test_nc_modules.py::_test_dbexport"   just one (0.06 s)

`conftest.py` calls the same `richte_testdatenbank_ein()` as `main()`. **Both
ways stay** — `python test_nc_modules.py` remains what the chain runs.

**Coverage is measured since v4.2-W86: 50.3 %** of `nc/` and `brain/` (19,495
statements, 9,695 of them unexercised). That is the number that gives the 433
contracts their scale. Only growth is gated, and by the **count** of
unexercised statements, not by the percentage. Seven modules stood between
zero and 16 % and are at 92–100 % since v4.2-W87 — among them an unguarded
money rule (TikTok gifts belong to the *tracked* streamer) and the two
`resp.release()` calls without which every retry leaks a connection.

Every guarded claim is mutation-checked. Beware the trap that voids those
checks: Python validates its bytecode cache on **(mtime, size)**. A
same-length mutation (`404` → `410`) restored within the same mtime second
leaves a `.pyc` Python considers valid, so it keeps running the mutated code.
Clear `__pycache__` and run with `PYTHONDONTWRITEBYTECODE=1`.

**Module constants freeze the `.env`.** The `.env` is partly loaded only after
the first imports. Read configuration through a function (`_backend_conf()`),
never as a module constant.

**Reading with a default and writing back is a delete on a locked
database.** `nc.cfgstore.get()` returns the default on error — fine for a
display, destructive for read-modify-write: a locked SQLite turned “add one
schedule” into “every other schedule gone”. W198 fixed it for the MCP servers;
W199 found seven more next to it. Since then there is **one** place,
`nc/cfgstore.aendern()` — strict read, shape check, write under a lock.
**When a class is fixed in one place, it usually sits right next door — look
before the wave closes.**

**An upload from the deck does not go through `apiPost()`.** The helper wraps
every body as JSON — a `FormData` would arrive as `{}` and the server would
reject every image as “no file”. Uploads use `fetch(…, {body: fd})`. And
`send_file()` resolves a **relative** path against the app folder, not the
working directory — `RECORDINGS_DIR` is relative. Both are pinned by
`_test_v513_pausenbild_deck`.

**What the extractor does not find, `--check` does not report as missing.**
Deck views are built as multi-line `` root.innerHTML=`…` ``, and until v5.25
the extractor read template literals only on one line: 647 texts stayed German
in the English UI while `--check` said “missing: 0”. `template_literale()` now
splits them completely (nested `${…}`, regex, comments, escapes); static text
around a placeholder becomes a pattern with `{0}`. Two rules remain: a text
node built at runtime from value and word (`${n} Läufe · ${m} Befunde`) is
**one** node for the browser translator and needs `${T('…')}` per word. And
deliberate English (panel tags, names, commands) goes into `_KEIN_TEXT` — the
W6 contract rejects a translation identical to its key. That list is capped
below 80 (W28), so an identifier in markup (browser name, log level, `ffmpeg`)
gets `data-i18n-skip` at the source instead; the browser and the extractor
both skip it.

**“Temporary” is a statement — a false one swallows the error.** The deck
does not show a 503 with `transient:true` (B86), which is right for the seconds
while the bot loop starts. Restream and Kick start, however, turned **every**
`RuntimeError` into one, and two routes caught `RuntimeError` before
`Exception`: a program error looked like waiting in the deck. Since v5.26
`transient` stands only under `if _loop_not_ready(e)`, and
`_test_v526_transient_ehrlich` checks that in the syntax tree for every 503 in
`bot.py` and `nc/routes/`. **Whoever marks a response as temporary checks the
one reason that makes it so — not the exception class it hides in.** And
`_log_5xx` writes transient 503s at INFO: an ERROR log that is red after every
restart trains people to look away (W85).

**A test that is only green without network checks the environment.**
Since B120 `brain/test_m6.py` expected nothing to answer when llama.cpp is
dead — the default chain has taken the cloud fallback ever since. It was green
only when `nc.freeai` reached no base, and because CI has network, it was left
out there “on purpose”. Since v5.26 a stub replaces the fallback, CI runs it,
and a contract pins every `brain/test_*.py` in `ci.yml`.

**Measured, not claimed (v5.25):** `/api/live/detail/`, which yt-dlp calls
when the main endpoint carries no mp4 URL, answers HTTP 400 with
`statusCode 10201` “live detail API is deprecated” (13 Dec 2026,
`tools/livedetail_mess.py`). The remaining candidate for “live, but no
address” is `webcast/room/info`; run
`venv/bin/python tools/livedetail_mess.py --trackings` on the server.

**A reply the remote end rejects is no reply.** The command fuzz from v5.22
reported 609 calls without a finding — against a stub that accepted every
message. Telegram drops an HTML message with a stray `<` entirely, and
`_safe_send` said so on `warning`: a live notice with “<3” in its title never
arrived. Since v5.27 `nc/tghtml.py` checks like tdlib (`parse_html`), and the
push path sends rejected text as plain text. Whoever builds HTML for Telegram
escapes **before** measuring and **after** cutting — and `pre_table` escapes by
itself, so pass values raw. W11 holds one level deeper: the stub must reject
what the remote end rejects.

**The suites never saw the production database.** v5.28 put the same data into
SQLite and MariaDB and compared every answer. Under MariaDB the export stopped
after 608 bytes (HTTP 200) because the wrapper around PyMySQL lacked two cursor
names, and `brain.db` was missing from every system backup because the dump
depended on `DB_BACKEND` — although it is always SQLite. **Whoever uses
something new on the cursor adds it to the wrapper in `nc/dbwrap.py`; whoever
ties something to `DB_BACKEND` asks which of the two databases is meant;** and a
time limit comes from `nc.sqlutil.seit_iso()`, never from `datetime('now')` or
`NOW()`.

**An error status is not an answer.** `(await r.json()).get("data") or []` turns
a 429 into “not live, 0 viewers”. Since v5.28 foreign replies go through
`nc/fremdantwort.py`: `objekt()` raises `ApiFehler` with the remote end's
reason, `lesen()` always returns a dict, `dauer()` accepts `expires_in: null`.

**A silent `except` also hides code that could never run.** A method that did
not exist (`llm.alive()`), a column that did not exist (`detail`,
`tracking_id`), a tuple treated as text (`freeai.chat()`) — five features that
reported “no AI” or 0 for weeks. No contract fell, because each expected the
empty result. **Whoever brings a dead feature to life checks what it publishes
from now on.**

**A backup nobody can restore is not a backup.** After the move to MariaDB the
daily archive carried a mysqldump, and no tool in this project could read it.
Since v5.29 `nc/mariadbrestore.py` builds a new database next to the running
one, and `test_mariadb.py` runs backup **and** restore on every change.
**Whoever changes where data lives checks the way back, not only the way
there.** A dump with `USE` or `CREATE DATABASE` picks its own database and would
end up in the running one — it is rejected.

**The import cut values off silently.** The export wrote `SET sql_mode=''` into
its header and the import executed it: a value wider than its column was cut to
255 characters, “ok: true”. The setting also stayed on the connection that went
back into the pool. **A file you read must not decide how strictly it is read.**

**A comparison does not find what is wrong on both sides.** `test_mariadb.py`
compares 284 GET answers. A sort by a column that does not exist produced the
same empty list in both databases, because a silent `except` swallowed the
error. It now counts every SQL error, caught or not.

**Search text is normalised before storing, not while comparing.** Both databases
compare byte by byte, and SQLite's `LOWER()` only knows ASCII: “ärger” did not
find “Ärger” there, but did under MariaDB. Since v5.31 text goes through
`nc.volltext.falten()` and every LIKE through `muster()` with `ESCAPE '!'`. The
comparison run in `test_mariadb.py` found it as soon as it called routes **with a
query** (`FRAGEN`); a new route with parameters belongs there.

**Whoever stores text for a recording deletes it with the recording** —
`nc.volltext.entfernen()`, called from the one deletion loop.

**What the dashboard shows and what the bot uses must come from the same read.** CrowdSec “not recognised
despite the key” (v5.43.1): the dashboard read the key live, the bot used a constant from startup. When the
intended route fails, its error is the answer, not that of the fallback, and a 200 does not prove the right
program answered: the key only goes out once the other side has identified itself.

**A fuzzer only sees routes that exist while it runs.** The 25 Brain routes are created in `main()`; four runs
never saw them, and `?hours=10^20` took memory until the kernel killed the bot. Numbers from the address go
through `clamp_int`/`clamp_float` with **both** bounds, numbers from the environment through `nc.envnum`.

**Whatever runs as root does no arithmetic on foreign text.** In `$(( x ))` bash executes `a[$(command)0]`. The
MOTD read such a file from `/var/tmp`, under a guessable name, at every login as root (v5.44). Cache files belong
in a directory only the owner can write to, and numbers from them are checked for digits first. No update
reaches the installed copy: whoever changes `tools/motd.sh` raises `NC_MOTD_VERSION`.

**Notifications are built by `nc/tgmeldung.py` and nowhere else.** One layout for all of them, escaped there. Work
that takes time goes into delivery: `_live_melden` accepts a coroutine, because a recording never waits for a message.

**`t()` takes the whole sentence with `{name}`, markup included, no space at the edges, never an f-string and never `+`.** And `fetch()` without a header
sends `text/plain`, which no route reads: requests in the dashboard go through `api()`/`apiPost()`.

**A one-shot `await` without a supervisor.** Every long-running client needs
reconnect with backoff **and** an abort criterion for deterministic errors.

**Guards as an object attribute.** `getattr(client, "_started", False)` breaks as
soon as the object is recreated → parallel endless loops. Guard module-globally.

**Contract breaks against `brain/`.** When changing
`router.route(topic, payload)`, check every call site:
`grep -n 'router.route('`. A key drift (`prompt` vs. `question`) once failed
only on the Telegram path, because the Flask route used the right key.

**An empty 200 is a throttle, not a result.** TikTok answers too many questions with HTTP 200 and an
empty body. The bot read that as “no JSON” and asked three more ways. Since v5.41
`nc/liveabfrage.py` interprets every answer in **one** place, and `Takt` holds the pace. The end of a
stream needs two sources for the **same room**; and because three of 40 streamers opened a new room
within 42 s, the bot still waits 40 s. A TikTok name is not a key: whatever is stored under it moves
along in `bot._konto_umgezogen`. **Whoever queries someone else's interface collects real answers
first and writes the interpretation second.**

**Two identical answers are a question, not information.** For a private account TikTok gives a stranger
the same answer whether it is live or not (`status:4`, no room), and the bot read “offline”. Since v5.42
`_wirklich_offline` also asks the room server, which has its own codes for it (`nc/raumsperre.py`); a code
it does not know stays “unknown”. Private lives never go to the restream, Discord, the website, YouTube
or Twitch, and are recorded only with the switch in the dashboard (off by default). Their files carry
`_privat` in the name. **Whoever builds a new way out asks `privat()` or `privat_datei()`.**

**Whoever produces a result needs someone who reads it.** `split_and_send_video` had recorded exactly what
failed since W175, but after a recording nobody looked: half a minute without a network cost part 2 of 4 for
good. Since v5.43 whatever did not arrive goes into the queue with its state per part
(`nc/uploadschlange.py`). “2 sent, 0 errors” is not finished: an upload looks like that halfway through as
well, which is where a restart hits it. The list of missing parts therefore starts **full** and shrinks. A
network outage does not count as a try, and before splitting the bot asks whether the other side accepts
anything at all. **A state meant to survive an abort has to be right at every moment, not only at the end.**

**The same codec is not the same file.** The concat demuxer applies the first piece's audio format **and time
base** to all of them. After a piece with burned-in chat, everything ran six times too slow, with rc 0.

**python-telegram-bot reads a file completely before sending it**, on the event loop. Everything goes through
`telegramversand.strom()`, and further groups get the `file_id` of the first upload.

## Money — do not mix it up

`REVENUE_PLATFORMS = ("kick","twitch","youtube","manual")`. **TikTok never
belongs there**: TikTok gifts go to the tracked streamer, not to our own
channels. They are stored as `kind="gift"`, never as `donation`, and never enter
a monetary total.

`/api/donations/summary` is live telemetry built from **estimates**.
`nc/ledger.py` holds booked **payouts** for the tax office. Never derive one
from the other — displayed value ≠ payout ≠ time of receipt. Ledger entries are
append-only with a hash chain; a correction is a counter-entry.

## Security

The `.env` has around 503 variables and contains cookies, OAuth tokens and
stream keys — it is never in the archive and is never printed. When logging
`streamlink`/`ffmpeg` commands, cookie headers are redacted (F4); that redaction
path must not be bypassed when the command line changes. The dashboard binds to
`127.0.0.1:8050` by default — since v4.2-W84 that is *enforced*, not merely
recommended: without `DASHBOARD_TOKEN` and without `DASHBOARD_PIN`,
`nc/webserver.bindung()` pulls the address back to loopback whatever `WEB_HOST`
says (`DASHBOARD_OFFEN_ERLAUBEN=1` is the documented way out). The deck is
served by **waitress**; the Werkzeug development server stays only where TLS
hangs off the dashboard directly, and says why. Access runs through an SSH
tunnel, not by opening
the port.

## Language and tone

Code comments and all source strings are written in German. Comments explain
**why**, not what — preferably with the concrete failure the line prevents.
Replies to the operator: short, decisive, without hedging.

**User-facing text is multilingual since v4.1-W6.** The German string is the
key; `locales/en.json` holds the English. A missing entry falls back to German
rather than to a bare key name. After changing user-facing text, run
`tools/i18n_extract.py --check en` — it reports missing *and* orphaned entries.
Log lines stay German on purpose: they are for the operator and never pass
through the translation layer.

## Way of working

Deliver in waves, each wave validated and closed. After every wave report the
state and wait for “weiter”. Deployment goes straight against production with
log and screenshot observation afterwards — changes therefore have to be
individually verifiable and roll-back-able.

## Skills

| Skill | What for |
|---|---|
| `nc-navigation` | **First.** Find something without searching the monolith |
| `nightcrawler` | Changes to `bot.py`, `nc/`, `brain/` — anchor patching, validation |
| `html-templates` | `templates/*.html`, `website/*.html` — six deck themes (Messing, Blaupause, Kontrast, Phosphor, Leitstand, Signal), overview as control room, verification chain |
| `nc-betrieb` | Deployment, systemd, reading logs, rollback, CrowdSec, Kick outages |
| `nc-datenbank` | SQL and schema under SQLite **and** MariaDB |
| `nc-ki-backends` | `nc/freeai`, `brain/llm`, AZRAEL, the tier model, budget |
| `nc-sicherheit` | Secrets, redaction, path guard, dashboard access, CodeQL, ledger |
