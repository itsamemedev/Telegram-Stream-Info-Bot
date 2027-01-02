"""discordbot.py — der Discord-Teil, aus dem Monolithen herausgelöst (v4.2-W15).

Warum diese Datei bot-seitig liegt und nicht unter nc/: sie importiert
`discord.py` und baut Slash-Commands. `nc/*` ist bewusst bot-frei und
bibliotheksartig — ein Modul, das ein Gateway aufmacht, gehört dort nicht hin.
Die Grenze, die gilt, ist die andere Richtung: **hier steht kein einziges
`from bot import`.** Alles, was der Monolith beisteuert, kommt durch genau
einen Kanal, `starte(ctx)` mit einem `nc.botctx.BotKontext`.

Warum die Namen unten als Modul-Globale gefüllt werden statt als `ctx.spawn`
im Rumpf: der verschobene Code ist damit ZEICHENGLEICH mit dem, was vorher in
`bot.py` stand. Ein Umschreiben von 1.900 Zeilen auf Attributzugriffe hätte
jede Zeile zu einer möglichen Regression gemacht — bei einem Teil, für den es
hier keinen Gateway und keinen Test gibt, der ihn wirklich ausführt. So ist
der Diff nachprüfbar: verschoben, nicht umgeschrieben.

Warum `bot.py` diese Datei ERST IN main() importiert: die Schalter unten
stehen in `bot.py` als Modul-Konstanten und werden über den Kontext gereicht.
Ein Import am Kopf von `bot.py` würde `starte()` zwar nicht auslösen, aber die
Reihenfolge stillschweigend festschreiben. Der späte Import macht sichtbar,
dass hier nichts läuft, bevor der Bot steht — dieselbe Falle wie bei den
Modul-Konstanten, die `.env` einfrieren (CLAUDE.md).

Es gibt keinen Discord-Gateway in der Entwicklungsumgebung. Prüfbar ist
deshalb die Form: der Importgraph, dass kein Name direkt aus `bot.py` gelesen
wird, und dass `starte()` jeden Platzhalter belegt. Ob ein Slash-Command
antwortet, zeigt erst der Server.
"""

import asyncio
import logging
import os
import re
import time as _time_mod
import types
from datetime import datetime, timedelta, timezone

import nc.community as _community
from nc import ortszeit as _nc_ortszeit          # v5.38: gezeigt und eingegeben wird Ortszeit
from nc import zeitplan as _nc_zeitplan
from nc import dbgesundheit as _nc_dbgesund    # v5.28: DB-Groesse in beiden Backends
from nc import dcspar as _nc_dcspar            # v5.2-W193: Discord ohne volle Mitgliederliste
from nc import ausspruch as _nc_ausspruch    # v5.37-W25: Anzeigenamen im Clip
from nc import azraelstate as _nc_azrael
from nc import badwords as _nc_badwords
from nc import brainstate as _nc_brainstate
from nc import channels as _nc_channels
from nc import discordrang as _nc_rang
from nc import discordeingabe as _nc_eingabe   # v5.23-W11: pruefen, bevor gehandelt wird
from nc import discordlimits as _nc_dclimits  # v4.2-W169: Upload-Limit je Guild
from nc import linkvideo as _nc_linkvideo     # v4.2-W169: Link gepostet -> Video als Antwort
from nc import discordziele as _nc_ziele      # v4.2-W153: User-Bereiche abgleichen
from nc import meldetakt as _nc_meldetakt     # v4.2-W161: fremde Bereiche gedrosselt melden
from nc import telegramfehler as _nc_tgfehler  # v5.1-W182: Discord-ID ist kein Telegram-Ziel
from nc import befehle as _nc_befehle
from nc import spendeninfo as _nc_spendeninfo  # v4.2-W172: /spenden
from nc import discordstate as _nc_discordstate
from nc import ffbuild as _nc_ffbuild       # v5.11.4 (DC-8): Thread-Deckel fuer ffmpeg
from nc import kindprozess as _nc_kind     # v5.11.4 (DC-8): ffmpeg/ffprobe mit Zeitlimit
from nc import raumsperre as _nc_raumsperre  # v5.42-W30: private Lives nie in Discord
from nc import restreamstate as _nc_rsstate  # v5.11.4 (DC-8): Live-Vorrang vor Sprachnachrichten
from nc import i18n as _nc_i18n
from nc import tgmarkdown as _nc_tgmd   # v4.2-W138: HTML -> Discord-Markdown
from nc import sqldialekt as _nc_sqldialekt   # v4.2-W143: Upsert in beiden Dialekten
from nc import modheuristics as _nc_mod
from nc import trackingdb as _nc_trackingdb
from nc import textutil as _nc_textutil       # DC-3: dieselbe Namenspruefung wie Telegram
from nc import jsonsicher as _nc_jsonsicher   # v5.24-W12: discord.py ohne orjson
from nc.dbwrap import db_async, db_conn
from nc.logfilters import _DiscordErrorHandler
from nc.shield import _sentinel_screen
from nc.envnum import ziffern as _ziffern   # v5.21: statt str.isdigit() ("²")

# B79-Fix: discord.py wertet Parameter-Annotationen (z.B. `member: discord.Member`)
# zur Command-Registrierung ueber callback.__globals__ aus. Steht der Import nur
# lokal in einer Funktion, ist er dort nicht sichtbar -> NameError beim
# Registrieren, und der GESAMTE Discord-Bot faellt aus.
try:
    import discord as discord   # noqa: F401 — modulweite Sichtbarkeit fuer Annotationen
    from discord import app_commands   # noqa: F401
except Exception:
    discord = None
    app_commands = None
# v5.24-W12: ohne orjson, auch wenn es installiert ist (nc/jsonsicher.py).
# bot.py setzt dasselbe schon beim eigenen Import; hier noch einmal, weil
# discordbot auch ohne bot.py geladen wird (Vertraege, Werkzeuge).
if discord is not None:
    _nc_jsonsicher.discord_absichern(discord.utils)
# v4.2-W72: app_commands aus demselben Grund wie discord hier oben. Die
# Befehle stehen jetzt in Registrier-Funktionen auf Modulebene, und deren
# `@app_commands.describe(...)` wird beim Aufruf im MODUL-Namensraum
# aufgeloest — vorher war es eine Closure-Variable von _discord_run_once.
# pyflakes hat den Umzug prompt mit 25x "undefined name 'app_commands'"
# gemeldet; genau dafuer wurde vorher geprueft, dass es das tut.
#
# Fehlt discord.py, bleibt hier None stehen. Das ist gefahrlos: die
# Dekoratoren laufen erst, wenn eine Registrier-Funktion aufgerufen wird, und
# dazu kommt es nur, nachdem _discord_run_once den Import geprueft hat.

# Aliase auf nc-Register. Direkt statt ueber den Kontext, weil sie ohnehin
# bot-frei sind und der Bot sie nie neu bindet — ein Kontextfeld waere hier
# nur eine zweite Signatur, an der etwas driften kann.
_NEXT_CHECK_AT = _nc_brainstate.NEXT_CHECK_AT
_AI_CALL_TS = _nc_azrael.CALL_TS
_restream_active = _nc_channels.restream_active


# ══════════════════════════════════════════════════════════════════════════
# Vom Bot gefuellt — siehe starte(). Vor dem Aufruf ist hier alles None bzw.
# leer; das ist Absicht: ein Zugriff vor starte() soll krachen und nicht
# stillschweigend einen Default benutzen.
# ══════════════════════════════════════════════════════════════════════════
log = None
_spawn = None
_loop_fehler = None
_modlog = None
_auto_on = None
_cfg_get = None
_cfg_set = None
_discord_notify = None
_discord_post_user = None
_disc_state_get = None
_disc_state_set = None
_whisper_transcribe = None
add_tracking = None
azrael_chat = None
clip_moment = None
_einladung_merken = None
_KICK_MOD = None
_DC_ERR_QUEUE = None
_BOOT_TS = None

# v5.22-W10: die laengste Stummschaltung, die Discord annimmt (28 Tage).
TIMEOUT_MAX_MIN = 28 * 24 * 60

# Telegram-Handler, die Discord ueber den Shim mitbenutzt — Name -> Funktion.
# v4.2-W109: ein Woerterbuch statt 15 einzelner Platzhalter; welche es sind,
# steht in nc/befehle.py.
_TG_HANDLER = {}
_bot_app_holen = None

# Konfiguration aus .env — gelesen wird sie ausschliesslich in bot.py.
ALLOWED_CHAT_IDS = None
ALLOWED_USER_IDS = None
AZRAEL_MAX_CALLS_MIN = None
CLIP_DIR = None
CLIP_HIGHLIGHT_STARS = None
CLIP_HIGHLIGHT_TO_TG = None
DB_BACKEND = None
DB_PATH = None
DISCORD_BOT_TOKEN = None
DISCORD_GUILD_ID = None
DISCORD_MODLOG_CHANNEL = None
DISCORD_TRACK_GROUP_ID = None
DISCORD_WEBHOOK_URL = None
KICK_CHANNEL_URL = None
MAX_TRACKINGS_PER_CHAT = None
CLIP_CMD_COOLDOWN_S = None
COMMUNITY_HIGHLIGHT_SHARE_ENABLED = None
DISCORD_ADMIN_ROLE = None
DISCORD_AI_MOD = None
DISCORD_AUTOMOD = None
DISCORD_AUTOMOD_ACTION = None
DISCORD_AZRAEL_REPLY = None
DISCORD_CLIP_OF_WEEK = None
DISCORD_DAILY_STREAK_XP = None
DISCORD_DAILY_XP = None
DISCORD_ERROR_CHANNEL = None
DISCORD_ERROR_PUSH = None
DISCORD_EVENTS_CHANNEL = None
DISCORD_LEVELING = None
DISCORD_LEVELUP_CHANNEL = None
DISCORD_LIVEBOARD = None
DISCORD_TARGET_CAP = None
DISCORD_VOICE_AI = None
DISCORD_WARN_TIMEOUT_MIN = None
DISCORD_WEEKLY_DIGEST = None
DISCORD_XP_LIVE_BOOST = None


def _uebernehmen(ctx):
    """Belegt die Platzhalter oben aus dem Kontext. Genau einmal, beim Start."""
    global log, _spawn, _loop_fehler, _modlog, _auto_on, _cfg_get, _cfg_set, _discord_notify, _discord_post_user, _disc_state_get, _disc_state_set, _whisper_transcribe, add_tracking, azrael_chat, clip_moment, _einladung_merken, _KICK_MOD, _DC_ERR_QUEUE, _BOOT_TS
    global _bot_app_holen
    global ALLOWED_CHAT_IDS, ALLOWED_USER_IDS, AZRAEL_MAX_CALLS_MIN, CLIP_DIR, CLIP_HIGHLIGHT_STARS, CLIP_HIGHLIGHT_TO_TG, DB_BACKEND, DB_PATH, DISCORD_BOT_TOKEN, DISCORD_GUILD_ID, DISCORD_MODLOG_CHANNEL, DISCORD_TRACK_GROUP_ID, DISCORD_WEBHOOK_URL, KICK_CHANNEL_URL, MAX_TRACKINGS_PER_CHAT, CLIP_CMD_COOLDOWN_S, COMMUNITY_HIGHLIGHT_SHARE_ENABLED, DISCORD_ADMIN_ROLE, DISCORD_AI_MOD, DISCORD_AUTOMOD, DISCORD_AUTOMOD_ACTION, DISCORD_AZRAEL_REPLY, DISCORD_CLIP_OF_WEEK, DISCORD_DAILY_STREAK_XP, DISCORD_DAILY_XP, DISCORD_ERROR_CHANNEL, DISCORD_ERROR_PUSH, DISCORD_EVENTS_CHANNEL, DISCORD_LEVELING, DISCORD_LEVELUP_CHANNEL, DISCORD_LIVEBOARD, DISCORD_TARGET_CAP, DISCORD_VOICE_AI, DISCORD_WARN_TIMEOUT_MIN, DISCORD_WEEKLY_DIGEST, DISCORD_XP_LIVE_BOOST
    log = ctx.log
    _spawn = ctx.spawn
    _loop_fehler = ctx.loop_fehler
    _modlog = ctx.modlog
    _auto_on = ctx.auto_on
    _cfg_get = ctx.cfg_get
    _cfg_set = ctx.cfg_set
    _discord_notify = ctx.discord_notify
    _discord_post_user = ctx.discord_post_user
    _disc_state_get = ctx.disc_state_get
    _disc_state_set = ctx.disc_state_set
    _whisper_transcribe = ctx.whisper_transcribe
    add_tracking = ctx.add_tracking
    azrael_chat = ctx.azrael_chat
    clip_moment = ctx.clip_moment
    _einladung_merken = ctx.einladung_merken
    _KICK_MOD = ctx.kick_mod
    _DC_ERR_QUEUE = ctx.fehler_schlange
    _BOOT_TS = ctx.boot_ts
    _TG_HANDLER.clear()
    _TG_HANDLER.update(ctx.befehle)
    _bot_app_holen = ctx.bot_app_holen
    ALLOWED_CHAT_IDS = ctx.schalter["ALLOWED_CHAT_IDS"]
    ALLOWED_USER_IDS = ctx.schalter["ALLOWED_USER_IDS"]
    AZRAEL_MAX_CALLS_MIN = ctx.schalter["AZRAEL_MAX_CALLS_MIN"]
    CLIP_DIR = ctx.schalter["CLIP_DIR"]
    CLIP_HIGHLIGHT_STARS = ctx.schalter["CLIP_HIGHLIGHT_STARS"]
    CLIP_HIGHLIGHT_TO_TG = ctx.schalter["CLIP_HIGHLIGHT_TO_TG"]
    DB_BACKEND = ctx.schalter["DB_BACKEND"]
    DB_PATH = ctx.schalter["DB_PATH"]
    DISCORD_BOT_TOKEN = ctx.schalter["DISCORD_BOT_TOKEN"]
    DISCORD_GUILD_ID = ctx.schalter["DISCORD_GUILD_ID"]
    DISCORD_MODLOG_CHANNEL = ctx.schalter["DISCORD_MODLOG_CHANNEL"]
    DISCORD_TRACK_GROUP_ID = ctx.schalter["DISCORD_TRACK_GROUP_ID"]
    DISCORD_WEBHOOK_URL = ctx.schalter["DISCORD_WEBHOOK_URL"]
    KICK_CHANNEL_URL = ctx.schalter["KICK_CHANNEL_URL"]
    MAX_TRACKINGS_PER_CHAT = ctx.schalter["MAX_TRACKINGS_PER_CHAT"]
    CLIP_CMD_COOLDOWN_S = ctx.schalter["CLIP_CMD_COOLDOWN_S"]
    COMMUNITY_HIGHLIGHT_SHARE_ENABLED = ctx.schalter["COMMUNITY_HIGHLIGHT_SHARE_ENABLED"]
    DISCORD_ADMIN_ROLE = ctx.schalter["DISCORD_ADMIN_ROLE"]
    DISCORD_AI_MOD = ctx.schalter["DISCORD_AI_MOD"]
    DISCORD_AUTOMOD = ctx.schalter["DISCORD_AUTOMOD"]
    DISCORD_AUTOMOD_ACTION = ctx.schalter["DISCORD_AUTOMOD_ACTION"]
    DISCORD_AZRAEL_REPLY = ctx.schalter["DISCORD_AZRAEL_REPLY"]
    DISCORD_CLIP_OF_WEEK = ctx.schalter["DISCORD_CLIP_OF_WEEK"]
    DISCORD_DAILY_STREAK_XP = ctx.schalter["DISCORD_DAILY_STREAK_XP"]
    DISCORD_DAILY_XP = ctx.schalter["DISCORD_DAILY_XP"]
    DISCORD_ERROR_CHANNEL = ctx.schalter["DISCORD_ERROR_CHANNEL"]
    DISCORD_ERROR_PUSH = ctx.schalter["DISCORD_ERROR_PUSH"]
    DISCORD_EVENTS_CHANNEL = ctx.schalter["DISCORD_EVENTS_CHANNEL"]
    DISCORD_LEVELING = ctx.schalter["DISCORD_LEVELING"]
    DISCORD_LEVELUP_CHANNEL = ctx.schalter["DISCORD_LEVELUP_CHANNEL"]
    DISCORD_LIVEBOARD = ctx.schalter["DISCORD_LIVEBOARD"]
    DISCORD_TARGET_CAP = ctx.schalter["DISCORD_TARGET_CAP"]
    DISCORD_VOICE_AI = ctx.schalter["DISCORD_VOICE_AI"]
    DISCORD_WARN_TIMEOUT_MIN = ctx.schalter["DISCORD_WARN_TIMEOUT_MIN"]
    DISCORD_WEEKLY_DIGEST = ctx.schalter["DISCORD_WEEKLY_DIGEST"]
    DISCORD_XP_LIVE_BOOST = ctx.schalter["DISCORD_XP_LIVE_BOOST"]


async def starte(ctx):
    """Der EINE Einstieg. Uebernimmt den Kontext und haelt die Session am Leben."""
    _uebernehmen(ctx)
    await _discord_start()


# B120: Hintergrund-Loops einmalig ueber ALLE Sessions hinweg. Der alte
# Guard hing als Attribut am client-Objekt; nach einem Reconnect gibt es
# ein NEUES client-Objekt, der Guard war leer und jede Session startete
# _liveboard_loop/_weekly_digest_loop/... erneut. Bei n Reconnects liefen
# n parallele Endlosschleifen gegen dieselben Channels.
_DISCORD_BGTASKS_STARTED = False
# v4.1-W16: dasselbe Dict wie in nc/discordstate.py — der Supervisor hier
# schreibt es fort, die Route liest es. Eine zweite Kopie, und das Panel
# meldete "nie verbunden", waehrend der Bot seit Stunden im Server sitzt.
_DISCORD_SESSION = _nc_discordstate.SESSION


async def _discord_start():
    """B120-Supervisor: haelt den Discord-Client dauerhaft am Leben.

    VORHER stand hier ein einziges `await client.start(TOKEN)` in einem
    try/except, das die Exception nur als WARNING loggte. Riss die
    Gateway-Verbindung endgueltig ab (ConnectionClosed mit nicht
    wiederaufnehmbarem Code, GatewayNotFound, DNS-Aussetzer beim
    Reconnect, abgelaufene Session), endete die Coroutine — und Discord
    blieb bis zum KOMPLETTEN Bot-Neustart tot, waehrend Recording,
    Restream und Telegram munter weiterliefen. Genau dieses Bild:
    "Discord-Funktionen gehen nicht mehr", ohne eine einzige Zeile im
    Fehlerlog (WARNING taucht in einem ERROR-Log nicht auf).

    Jetzt: Exponentielles Backoff 5s -> 300s, unbegrenzte Versuche.
    Konfigurationsfehler (kein Token, Token ungueltig, privilegierte
    Intents nicht aktiviert, discord.py fehlt) werden davon
    ausgenommen — die heilt kein Retry, die brauchen den Operator.
    """
    delay = 5
    never_connected = 0      # Fehlversuche, die on_ready NIE erreicht haben
    while True:
        _DISCORD_SESSION["attempt"] += 1
        fehler, art = None, "ende"
        try:
            fatal = await _discord_run_once()
            if fatal:
                return                      # Konfigfehler: Retry sinnlos
            reason = "Gateway-Verbindung beendet"
        except asyncio.CancelledError:
            raise                           # Shutdown: nicht abfangen
        except Exception as e:
            fehler, art = e, _dc_fehlerart(e)
            reason = f"{type(e).__name__}: {e}"
            if art != "endgueltig":
                if _DISCORD_SESSION.get("connected_since"):
                    # Nach einer echten Sitzung ist das ein neuer Ausfall —
                    # er meldet sofort, nicht erst nach der Drossel-Ruhezeit.
                    _nc_meldetakt.zuruecksetzen(_DC_SITZUNG_KANAL)
                _dc_abbruch_melden(e, reason, 5 if _DISCORD_SESSION.get("connected_since") else delay)
        _reached_ready = bool(_DISCORD_SESSION.get("connected_since"))
        _DISCORD_SESSION.update(last_error=reason,
                                last_disconnect=_time_mod.time(),
                                connected_since=None)
        _DISCORD_SESSION["reconnects"] += 1
        _nc_discordstate.CLIENT["obj"] = None
        if art == "endgueltig":
            # v5.11.4 (DC-4): ein Close-Code, den discord.py selbst nicht
            # wiederaufnimmt (4004 Token, 4010–4013 Shard/Version/Intents,
            # 4014 privilegierte Intents) — kein Warten heilt das.
            log.error("Discord: Gateway lehnt die Sitzung endgueltig ab (%s) — "
                      "kein Neuversuch. DISCORD_BOT_TOKEN und die Intents im "
                      "Developer Portal pruefen, danach Bot neu starten.", reason)
            return
        if _reached_ready:
            never_connected = 0
            delay = 5                       # nach echter Session neu starten
        elif art != "netz":
            # Kam die Session nie bis on_ready und ist der Grund KEIN
            # Netzfehler, ist er vermutlich deterministisch (kaputte
            # Command-Registrierung, falsche Guild-ID). Dann nach 5 solchen
            # Versuchen laut aufgeben statt leise weiterloopen.
            #
            # v5.11.4 (DC-4): Netzfehler zaehlen hier NICHT mehr. `login()`
            # wiederholt weder DNS-Aussetzer noch HTTP 5xx; fuenf davon in
            # Folge (5+10+20+40 s ≈ 75 s plus Zeitlimits, gemessen rund
            # 155 s) schalteten Discord bis zum naechsten Neustart ab —
            # obwohl der Docstring oben genau diese Faelle heilbar nennt.
            never_connected += 1
            if never_connected >= 5:
                log.error("Discord: 5 Startversuche ohne eine einzige "
                          "erfolgreiche Verbindung — aufgegeben. Letzter "
                          "Grund: %s. Nach Behebung Bot neu starten.", reason)
                return
        if fehler is None:
            log.warning("Discord-Session beendet (%s) — Neuversuch in %ss",
                        reason, delay)
        await asyncio.sleep(delay)
        delay = min(delay * 2, 300)


# v5.11.4 (DC-4): Gateway-Close-Codes, die discord.py nicht selbst
# wiederaufnimmt (DiscordWebSocket._can_handle_close) und die kein Warten
# heilt. Alle anderen Codes behandelt discord.py intern oder sie sind
# voruebergehend.
DC_CLOSE_ENDGUELTIG = frozenset({4004, 4010, 4011, 4012, 4013, 4014})
# Klassennamen statt isinstance: discord.py und aiohttp sind optional, und
# der Vertrag faehrt das ohne beide. `ClientError` ist aiohttps Basis,
# `TimeoutError`/`OSError` decken DNS, Verbindungsabbau und Zeitlimits.
_DC_NETZ_NAMEN = frozenset({"OSError", "TimeoutError", "ClientError",
                            "GatewayNotFound", "DiscordServerError"})
_DC_SITZUNG_KANAL = "discord-sitzung"


def _dc_fehlerart(exc) -> str:
    """Warum ist die Sitzung abgebrochen? -> "endgueltig" | "netz" | "unbekannt"

    Nur "unbekannt" zaehlt auf die Fuenf-Versuche-Grenze; "netz" wird
    unbegrenzt mit gedeckelter Pause wiederholt, "endgueltig" beendet den
    Supervisor sofort."""
    namen = {k.__name__ for k in type(exc).__mro__}
    if namen & {"LoginFailure", "PrivilegedIntentsRequired"}:
        return "endgueltig"
    if "ConnectionClosed" in namen:
        return "endgueltig" if getattr(exc, "code", None) in DC_CLOSE_ENDGUELTIG else "netz"
    if "HTTPException" in namen:
        status = getattr(exc, "status", 0) or 0
        return "netz" if status >= 500 or status == 429 else "unbekannt"
    return "netz" if namen & _DC_NETZ_NAMEN else "unbekannt"


def _dc_abbruch_melden(fehler, reason, delay):
    """ERROR je Abbruch, gedrosselt je Fehlerklasse (nc/meldetakt): ein
       Discord-Ausfall von einer Stunde waere bei 300 s Pause sonst zwoelfmal
       derselbe Traceback. Nach einer echten Sitzung setzt der Supervisor die
       Drossel zurueck — der naechste Abbruch meldet wieder sofort."""
    laut, weg = _nc_meldetakt.melden(_DC_SITZUNG_KANAL, type(fehler).__name__,
                                     _time_mod.monotonic())
    if laut:
        log.error("Discord-Session abgebrochen (%s) — Neuversuch in %ss%s",
                  reason, delay, _nc_meldetakt.zusatz(weg), exc_info=fehler)


async def _ensure_discord_invite(client):
    """v4.0-W35: erzeugt GENAU EINMAL einen nie ablaufenden Discord-Invite und
       legt ihn in app_config ab. Danach wird nie wieder ein neuer erzeugt —
       weder bei Reconnect noch bei Neustart (der gespeicherte Wert bleibt).

       max_age=0 → läuft nie ab, max_uses=0 → unbegrenzt, unique=False → falls
       Discord schon einen passenden Invite hat, wird DER wiederverwendet statt
       ein Duplikat anzulegen. Steht bereits einer in .env oder app_config,
       passiert nichts."""
    try:
        if (_cfg_get("discord.invite_url", "") or "").strip():
            return                                   # schon einmal erzeugt → fertig
        if (os.getenv("DISCORD_INVITE_URL", "") or "").strip():
            return                                   # .env-Wert hat Vorrang, nichts erzeugen
        guild = None
        if DISCORD_GUILD_ID:
            guild = client.get_guild(DISCORD_GUILD_ID)
        if guild is None:
            _c = _dc_client()
        guild = (_c.guilds[0] if _c and _c.guilds else None)
        if guild is None:
            log.info("Discord-Invite: Bot in keiner Guild — übersprungen.")
            return
        me = guild.me
        chan = None
        sysc = getattr(guild, "system_channel", None)
        if sysc is not None and sysc.permissions_for(me).create_instant_invite:
            chan = sysc
        else:
            for c in guild.text_channels:
                try:
                    if c.permissions_for(me).create_instant_invite:
                        chan = c
                        break
                except Exception:
                    continue
        if chan is None:
            log.warning("Discord-Invite: KEIN Kanal, in dem der Bot 'Einladung erstellen' darf — "
                        "bitte dem Bot die Berechtigung geben, dann erzeugt er den Invite selbst.")
            return
        invite = await chan.create_invite(
            max_age=0, max_uses=0, unique=False,
            reason="LAFAP: dauerhafter Community-Invite (einmalig)")
        url = invite.url
        _cfg_set("discord.invite_url", url)
        # ANKER GEWANDERT (v4.2-W15, nicht der Vertrag): hier stand
        # `global DISCORD_INVITE_URL` + Zuweisung. In dieser Datei haette das
        # nur die Kopie hier gesetzt — DIE Variable, die der Announcer liest,
        # liegt in bot.py. Der Setzer kommt deshalb durch den Kontext und
        # traegt die "nur wenn noch leer"-Bedingung mit.
        _einladung_merken(url)
        log.info("Discord-Invite EINMALIG erzeugt (nie ablaufend, in app_config gespeichert): %s | "
                 "Für die .env kannst du eintragen: DISCORD_INVITE_URL=%s", url, url)
    except Exception as e:
        log.warning("Discord-Invite konnte nicht erzeugt werden: %s", e)


# ---------------------------------------------------------------------------
# v4.2-W77: Sitzungs-Zwischenspeicher. Sie standen in _discord_run_once und
# waren damit der Grund, warum die letzten Rueckrufe nicht heraus konnten.
#
# WICHTIG — die Lebensdauer bleibt DIESELBE: _discord_run_once leert sie zu
# Beginn jeder Sitzung. Sie einfach hier stehen zu lassen waere eine
# Verhaltensaenderung gewesen: Cooldowns wuerden dann einen Reconnect
# ueberleben, und ein Nutzer, der vor dem Abriss XP bekommen hat, bekaeme
# danach 60 Sekunden lang keine.
_disc_clip_last = {}      # F84: user_id -> monotonic (Cooldown fuer /clip)
_xp_cool = {}             # user_id -> monotonic (max 1x XP / 60s)
_dc_ai_last = {"ts": _nc_meldetakt.NIE}
_dc_reply_last = {"ts": _nc_meldetakt.NIE}

# Der Semaphor wird je Sitzung NEU erzeugt statt geleert: er gehoert an die
# laufende Ereignisschleife, und ein aus einer toten Schleife stammender
# Warteplatz waere ein Haenger, den niemand findet.
#
# Als Register-Dict und nicht als `= None`, aus zwei Gruenden. Erstens ist es
# dasselbe Idiom wie nc.discordstate.CLIENT — „Register statt Modul-Global,
# weil der Bot ihn NEU BINDET". Zweitens ist `= None` auf Modulebene in dieser
# Datei RESERVIERT: der Vertrag aus v4.2-W15 liest jede solche Zuweisung als
# Platzhalter, den _uebernehmen(ctx) belegen muss, und hat den ersten Entwurf
# dieser Welle prompt gemeldet. Lebender Sitzungszustand ist nie None.
_dc_ai_sema = {"obj": None}


# ---------------------------------------------------------------------------
# v4.2-W71: Diese neun Helfer standen in _discord_run_once — der mit 1730
# Zeilen groessten Funktion des Bestands. Sie brauchen KEINE einzige
# Closure-Variable von dort, nur Modul-Namen. Auf Modulebene sind sie
# einzeln lesbar, und pyflakes prueft jeden Namen darin; in der Closure
# entstanden sie bei jeder Discord-Sitzung neu, ohne dass das etwas
# gebracht haette.
# ---------------------------------------------------------------------------

# v4.1-W7: die Sprache dieses Discord-Benutzers fuer diese Anfrage merken.
#
# interaction_check laeuft vor JEDEM Slash-Befehl — das ist der einzige
# Punkt, an dem man alle 46 erwischt, ohne 46 Dekoratoren anzufassen.
# discord.py liefert die Sprache als Locale-Objekt ("de", "en-US", …);
# str() darauf ergibt das Kuerzel, das nc.i18n normalisiert.
#
# Der Rueckgabewert MUSS True sein: interaction_check ist eigentlich eine
# Berechtigungspruefung. Gaebe diese Funktion False oder wuerfe sie, waere
# jeder Slash-Befehl im Discord tot — die Spracherkennung haette den Bot
# abgeschaltet. Deshalb faengt sie alles und antwortet immer True.
async def _disc_sprache_setzen(inter):
    try:
        _nc_i18n.sprache_setzen(str(getattr(inter, "locale", "") or ""))
    except Exception as e:
        log.debug("Spracherkennung (Discord): %s", e)
    return True


def _is_admin(inter) -> bool:
    """Guild-Admin/Manage-Guild ODER konfigurierte DISCORD_ADMIN_ROLE.

    DC-1: DISCORD_ADMIN_ROLE darf eine Rollen-ID sein, und beim Namen zaehlt
    nur die hoechste gleichnamige Rolle (nc.discordrang.admin_rolle). Vorher
    machte der blosse Namensvergleich jeden mit „Rollen verwalten" zum
    Bot-Admin: gleichnamige Rolle anlegen, sich geben, fertig.
    """
    try:
        perms = getattr(inter.user, "guild_permissions", None)
        if perms and (perms.administrator or perms.manage_guild):
            return True
        if DISCORD_ADMIN_ROLE and getattr(inter.user, "roles", None):
            return _nc_rang.admin_rolle_traegt(
                inter.user.roles, getattr(getattr(inter, "guild", None), "roles", None),
                DISCORD_ADMIN_ROLE)
    except Exception:
        pass
    return False


async def _ensure_rank_roles(guild):
    """Legt fehlende Rang-Rollen an (hoist=sichtbar getrennt). Gibt {name: role}."""
    roles = {}
    for _need, rname, color in _nc_rang.RANG_STUFEN:
        r = discord.utils.get(guild.roles, name=rname)
        if r is None:
            try:
                r = await guild.create_role(name=rname, colour=discord.Colour(color),
                                            hoist=True, mentionable=False,
                                            reason="Azrael Sentinel Community-Setup")
            except Exception as e:
                log.warning("Discord: Rolle %s nicht erstellt: %s", rname, e); continue
        roles[rname] = r
    return roles


async def _provision_base_channels(guild):
    created = []
    ev = guild.default_role
    ro = discord.PermissionOverwrite(send_messages=False, view_channel=True)
    info = discord.utils.get(guild.categories, name="📋 INFO")
    if info is None:
        info = await guild.create_category("📋 INFO"); created.append("📋 INFO")
    for nm in ("willkommen", "regeln", "ankündigungen"):
        if discord.utils.get(guild.text_channels, name=nm) is None:
            await guild.create_text_channel(nm, category=info, overwrites={ev: ro}); created.append(nm)
    comm = discord.utils.get(guild.categories, name="💬 COMMUNITY")
    if comm is None:
        comm = await guild.create_category("💬 COMMUNITY"); created.append("💬 COMMUNITY")
    for nm in ("general", "live-feed", "clips-feed", "ki-moderator"):
        if discord.utils.get(guild.text_channels, name=nm) is None:
            await guild.create_text_channel(nm, category=comm); created.append(nm)
    if discord.utils.get(guild.voice_channels, name="🔊 Lounge") is None:
        await guild.create_voice_channel("🔊 Lounge", category=comm); created.append("🔊 Lounge")
    # mod-log: nur Owner/Moderator sichtbar (Auto-Moderation-Flags)
    if discord.utils.get(guild.text_channels, name=DISCORD_MODLOG_CHANNEL) is None:
        ovw = {guild.default_role: discord.PermissionOverwrite(view_channel=False)}
        for rn in ("👑 Owner", "🛡 Moderator"):
            rr = discord.utils.get(guild.roles, name=rn)
            if rr: ovw[rr] = discord.PermissionOverwrite(view_channel=True)
        await guild.create_text_channel(DISCORD_MODLOG_CHANNEL, category=comm, overwrites=ovw)
        created.append(DISCORD_MODLOG_CHANNEL)
    return created


def _ziel_guild():
    """Der Server fuer Bereiche und Clip-Kanal: DISCORD_GUILD_ID, sonst der erste.
    Ohne Verbindung keiner — die Schleife wartet dann auf den naechsten Takt."""
    _c = _dc_client()
    g = _c.get_guild(DISCORD_GUILD_ID) if (_c is not None and DISCORD_GUILD_ID) else None
    return g or (_c.guilds[0] if (_c is not None and _c.guilds) else g)


async def _clip_kopieren(msg, ziel):
    """Eine Nachricht samt Anhaengen in einen anderen Kanal kopieren, mit Marke
    (W168: in den Clip-Kanal; seit W209: aus ihm in den Bereich des Nutzers)."""
    von = "" if msg.author.bot else f"(von {msg.author.display_name}) "
    dateien = [await a.to_file() for a in msg.attachments]
    text = (von + (msg.content or ""))[:1850] + _nc_ziele.umzugsmarke(msg.id)
    neu = await ziel.send(content=text, files=dateien)
    try:
        await neu.add_reaction("⭐")
    except discord.HTTPException as e:
        log.info("Clip-Umzug: ⭐ an %s nicht gesetzt: %s", neu.id, e)
    return neu


async def _umzugsmarken(ziel):
    """{Quell-ID: Kopie} aller schon umgezogenen Clips im Ziel (Review #210).
    Einmal je Abgleich gelesen, nicht je Bereich — bei 40 Bereichen waere es
    sonst 40-mal der ganze Kanalverlauf."""
    schon = {}
    async for alt in ziel.history(limit=None):
        qid = _nc_ziele.umzugsmarke_lesen(alt.content)
        if qid:
            schon.setdefault(qid, alt)
    return schon


async def _link_video(message, urls):
    """v4.2-W169: YouTube-/TikTok-Links einer Nachricht -> Videos als Antwort.
    Das Limit ist das der Guild (Boost-Stufe); in einer DM gilt das freie."""
    gilde = getattr(message.guild, "filesize_limit", 0) if message.guild else 0
    limit = _nc_dclimits.gate_mb(_nc_dclimits.effective_upload_mb(gilde))
    for url in urls:
        erg = {}
        try:
            async with _nc_linkvideo.sperre():
                async with message.channel.typing():
                    erg = await _nc_linkvideo.holen(url, limit)
                    if erg["pfad"]:
                        await message.reply(
                            _nc_linkvideo.bildunterschrift(erg["titel"], url)[:1900],
                            file=discord.File(erg["pfad"]), mention_author=False)
                        log.info("Link-Video → Discord #%s: %s", getattr(message.channel, "name", "DM"), url)
            if not erg.get("pfad"):
                log.info("Link-Video nicht geladen (%s): %s", url, erg.get("grund"))
                await message.reply(_nc_i18n.t("⚠ Video nicht geladen: {grund}").format(
                    grund=erg.get("grund") or "?"), mention_author=False)
        except Exception as e:
            laut, weg = _nc_meldetakt.melden("linkvideo-dc", type(e).__name__, _time_mod.monotonic())
            if laut:
                log.error("Link-Video Discord (%s): %s%s", url, e, _nc_meldetakt.zusatz(weg))
        finally:
            await asyncio.to_thread(_nc_linkvideo.aufraeumen, erg)


async def _getrackte_nutzer():
    """Alle getrackten Nutzer (Telegram, Discord, Deck), pausierte nicht —
    wer pausiert, will diesen Nutzer gerade nicht verfolgen (wie W204)."""
    return await db_async(lambda c: [r["username"] for r in c.execute(
        "SELECT DISTINCT username FROM trackings WHERE COALESCE(paused, 0) = 0").fetchall()])


async def _ziele_abgleichen(guild, erzwingen=False):
    """v5.11-W209: je getracktem Nutzer ein Bereich (🎯 name mit -aufnahmen,
    -chat, -hype). Der Betreiber am 14.11.: „die getrackten Nutzer samt
    Aufnahmen, Channel und Hype-Channel sind verschwunden. Das sollte doch der
    /setup-Befehl regeln." Bis hierher zog dieser Abgleich (W168) jeden
    Bereich in #clips und LOESCHTE ihn — alle zehn Minuten.

    Jetzt wird nur angelegt und ergaenzt. Ein Bereich, dessen Nutzer nicht
    mehr getrackt wird, bleibt stehen und wird gemeldet (verwaist); von Hand
    angelegte Kanaele darin bleiben unberuehrt. `erzwingen` meldet das
    Ergebnis auch, wenn nichts zu tun war (/setup_*).
    -> {"angelegt", "ergaenzt", "verwaist", "ausgelassen", "fehler"} (Namen)"""
    r = {"angelegt": [], "ergaenzt": [], "verwaist": [], "ausgelassen": [], "fehler": []}
    if not _nc_ziele.bereiche_an():
        return r
    nutzer = await _getrackte_nutzer()
    kategorien = {c.name: [ch.name for ch in c.channels] for c in guild.categories}
    p = _nc_ziele.plan(nutzer, kategorien)
    r["verwaist"] = list(p["verwaist"])
    for u in list(p["anlegen"]) + list(p["ergaenzen"]):
        try:
            for art in _nc_ziele.ARTEN:
                await _nc_ziele.bereich_kanal_holen(guild, u, art)
            (r["angelegt"] if u in p["anlegen"] else r["ergaenzt"]).append(u)
        except _nc_ziele.KeinPlatz as e:
            # Voll ist voll: jeder weitere Versuch in dieser Runde scheiterte
            # genauso. Die Uebrigen werden gezaehlt und einmal laut gemeldet.
            rest = list(p["anlegen"]) + list(p["ergaenzen"])
            r["ausgelassen"] = rest[rest.index(u):]
            log.error("Discord: kein Platz fuer weitere Nutzer-Bereiche (%s) — %d Nutzer ohne "
                      "Bereich, ihre Aufnahmen und Clips gehen nach #%s. Abhilfe: verwaiste "
                      "Bereiche von Hand loeschen oder DISCORD_BEREICHE=0.", e,
                      len(r["ausgelassen"]), _nc_ziele.clip_kanal())
            break
        except Exception as e:
            r["fehler"].append(u)
            laut, weg = _nc_meldetakt.melden("discord-bereich", type(e).__name__, _time_mod.monotonic())
            if laut:
                log.error("Discord: Bereich fuer @%s nicht angelegt: %s — fehlt dem Bot das Recht "
                          "„Kanaele verwalten\"? Der naechste Abgleich versucht es erneut.%s",
                          u, e, _nc_meldetakt.zusatz(weg))
    if r["angelegt"] or r["ergaenzt"]:
        log.info("Discord: Nutzer-Bereiche angelegt: %s · ergaenzt: %s",
                 ", ".join(r["angelegt"][:15]) or "—", ", ".join(r["ergaenzt"][:15]) or "—")
    if r["verwaist"] and erzwingen:
        log.info("Discord: %d Bereiche ohne getrackten Nutzer (bleiben stehen): %s",
                 len(r["verwaist"]), ", ".join(r["verwaist"][:15]))
    return r


async def _clips_einsortieren(guild):
    """v5.11-W209: was seit W168 in #clips liegt, in die Bereiche kopieren.

    Aufnahmen nach -aufnahmen, Highlights nach -hype — erkannt am Text
    (nc.discordziele.einsortieren) oder an der discord_clips-Zeile. In #clips
    wird NICHTS geloescht: die Kopie traegt die Quell-ID als Marke, ein
    zweiter Lauf kopiert nichts doppelt. discord_clips folgt der Kopie, damit
    die Sterne des Clip-of-the-Week dort zaehlen, wo sie vergeben werden.
    -> {"kopiert": n, "ohne_nutzer": n, "nicht_getrackt": n, "fehler": n}"""
    r = {"kopiert": 0, "ohne_nutzer": 0, "nicht_getrackt": 0, "fehler": 0}
    quelle = await _nc_ziele.clip_kanal_holen([guild], guild.id, anlegen=False)
    if quelle is None:
        return r
    getrackt = {_nc_rang.slug(u) for u in await _getrackte_nutzer()}
    namen = await db_async(lambda c: {row["message_id"]: row["username"] for row in c.execute(
        "SELECT message_id, username FROM discord_clips WHERE channel_id=?", (quelle.id,)).fetchall()})
    marken = {}                     # Zielkanal-ID -> {Quell-ID: Kopie}
    async for msg in quelle.history(limit=None, oldest_first=True):
        if not msg.attachments:
            continue
        art, nutzer = _nc_ziele.einsortieren(msg.content)
        if nutzer is None and namen.get(msg.id):
            art, nutzer = "hype", namen[msg.id]
        if nutzer is None:
            r["ohne_nutzer"] += 1
            continue
        if _nc_rang.slug(nutzer) not in getrackt:
            # Ein Nutzer, der nicht mehr getrackt wird, bekommt keinen neuen
            # Bereich — seine Clips bleiben in #clips, wo sie sind.
            r["nicht_getrackt"] += 1
            continue
        try:
            ziel = await _nc_ziele.bereich_kanal_holen(guild, nutzer, art)
            if ziel.id not in marken:
                marken[ziel.id] = await _umzugsmarken(ziel)
            if msg.id in marken[ziel.id]:
                continue
            kopie = await _clip_kopieren(msg, ziel)
            marken[ziel.id][msg.id] = kopie
            await db_async(lambda c, a=msg.id, n=kopie: c.execute(
                "UPDATE discord_clips SET guild_id=?, channel_id=?, message_id=? WHERE message_id=?",
                (n.guild.id, n.channel.id, n.id, a)))
            r["kopiert"] += 1
        except Exception as e:
            r["fehler"] += 1
            laut, weg = _nc_meldetakt.melden("discord-einsortieren", type(e).__name__,
                                             _time_mod.monotonic())
            if laut:
                log.error("Discord: Nachricht %s aus #%s nicht nach @%s einsortiert: %s — sie "
                          "bleibt in #%s.%s", msg.id, quelle.name, nutzer, e, quelle.name,
                          _nc_meldetakt.zusatz(weg))
    log.info("Discord: aus #%s einsortiert: %d kopiert, %d ohne Nutzer, %d nicht mehr getrackt, "
             "%d Fehler", quelle.name, r["kopiert"], r["ohne_nutzer"], r["nicht_getrackt"], r["fehler"])
    return r


def _ziele_takt_min():
    """DISCORD_ZIELE_SYNC_MIN — als Funktion gelesen (.env kommt spaeter)."""
    roh = (os.getenv("DISCORD_ZIELE_SYNC_MIN", "10") or "").strip()
    return float(roh) if _ziffern(roh.replace(".", "", 1)) else 10.0


async def _ziele_sync_loop():
    """v4.2-W153: der Abgleich laeuft von selbst — vorher nur per /setup_targets.
    v5.11-W209: er legt an und ergaenzt (neue Trackings bekommen ihren
    Bereich binnen DISCORD_ZIELE_SYNC_MIN), er loescht nichts."""
    while True:                      # v5.11.4 (DC-5): siehe _dc_warten
        await _dc_warten()
        takt = _ziele_takt_min()
        if takt <= 0:
            log.info("Discord-Bereiche: automatischer Abgleich aus (DISCORD_ZIELE_SYNC_MIN=0)")
            return
        try:
            guild = _ziel_guild()
            if guild is not None:
                await _ziele_abgleichen(guild)
        except Exception as e:
            _loop_fehler("_ziele_sync_loop", e)
        await asyncio.sleep(takt * 60)


def _par_chat_id():
    return next(iter(ALLOWED_CHAT_IDS), next(iter(ALLOWED_USER_IDS), 0))


# v5.11.4 (DC-8): Sprachnachrichten kosten Whisper — und Whisper teilt sich
# _whisper_sem/_whisper_live_gate mit der Live-Transkription. Bis hierher
# loeste JEDES Mitglied (auch per DM) mit JEDEM Audio-Anhang ffmpeg plus eine
# volle Transkription aus: ohne Abklingzeit, ohne Laengengrenze, und
# `proc.wait()` ohne Zeitlimit. Zehn Minuten Audio im Sekundentakt genuegten,
# um die Live-Transkription zu verdraengen.
DC_VOICE_ABKLING_S = 60                 # je Nutzer
DC_VOICE_MAX_BYTES = 25 * 1024 * 1024   # vor dem Herunterladen
DC_VOICE_PROBE_S = 15                   # Zeitlimit ffprobe
DC_VOICE_WANDEL_S = 60                  # Zeitlimit ffmpeg (hoechstens MAX_S Audio)
_voice_zuletzt = {}                     # user_id -> monotonic
# Modul-global, nicht am Client (CLAUDE.md: Guards als Objekt-Attribut
# brechen beim Reconnect): hoechstens EINE Discord-Sprachnachricht zugleich.
_VOICE_LAUF = {"aktiv": False}


def _voice_max_s() -> float:
    """DISCORD_VOICE_MAX_S — als Funktion gelesen (.env kommt spaeter)."""
    roh = (os.getenv("DISCORD_VOICE_MAX_S", "120") or "").strip()
    try:
        return max(1.0, float(roh))
    except ValueError:
        log.warning("DISCORD_VOICE_MAX_S=%r ist keine Zahl — es gilt 120 s.", roh)
        return 120.0


def _voice_zulassen(message, att, jetzt) -> str:
    """Darf diese Sprachnachricht jetzt transkribiert werden? -> "ok" oder Grund.

    "live" ist der Vorrang des Sendebilds (B98): laeuft ein Restream, hat die
    Live-Transkription jeden Whisper-Platz, und eine Sprachnachricht wartete
    sonst in derselben Schlange mit."""
    if getattr(message, "guild", None) is None:
        return "dm"                     # DMs: kein Whisper fuer Unbekannte
    if (getattr(att, "size", 0) or 0) > DC_VOICE_MAX_BYTES:
        return "gross"
    if _nc_rsstate.ACTIVE_ALL:
        return "live"
    if _VOICE_LAUF["aktiv"]:
        return "belegt"
    if jetzt - _voice_zuletzt.get(message.author.id, float("-inf")) < DC_VOICE_ABKLING_S:
        return "abklingzeit"
    return "ok"


async def _voice_dauer(pfad):
    """Dauer per ffprobe in Sekunden, oder None (unbekannt — Browser-WebM
       traegt oft keine; dann begrenzt `-t` beim Wandeln)."""
    rc, out, _err = await _nc_kind.ausfuehren(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", pfad], DC_VOICE_PROBE_S, art="dc-voice-probe")
    txt = (out or b"").decode("ascii", "replace").strip()
    if rc != 0 or not re.fullmatch(r"\d+(\.\d+)?", txt):
        log.info("Discord Voice-AI: Dauer unbekannt (ffprobe rc=%s, %r) — "
                 "es begrenzt -t beim Wandeln.", rc, txt[:40])
        return None
    return float(txt)


def _shim_chat_id(inter):
    """DC-6: die Gruppe, auf der ein Shim-Befehl arbeitet — dieselbe wie /track.

    Der Shim gab den Telegram-Handlern die ERSTE ALLOWED_CHAT_ID mit, das
    native /track schreibt dagegen nach `DISCORD_TRACK_GROUP_ID or guild_id`.
    Zwei Listen also: /pause foo fand ein per Discord getracktes foo nicht,
    /bulkadd und /track_exact legten in der Telegram-Gruppe an, /stoprec und
    /quota sahen die falsche. Die Freischaltung haengt seither an
    `nc_discord_admin` (bot._is_authorized), nicht mehr an dieser ID.
    Ausserhalb einer Gilde (DM) bleibt es beim alten Ziel.
    """
    return DISCORD_TRACK_GROUP_ID or getattr(inter, "guild_id", None) or _par_chat_id()


async def _handle_voice_ai(message, att):
    """Sprachnachricht → ffmpeg→16k-WAV → Whisper → ai_chat → Antwort."""
    import tempfile
    jetzt = _time_mod.monotonic()
    grund = _voice_zulassen(message, att, jetzt)
    if grund != "ok":
        log.info("Discord Voice-AI: Sprachnachricht von %s uebersprungen (%s).",
                 message.author.id, grund)
        try:
            if grund == "live":
                await message.reply(_nc_i18n.t(
                    "🎤 Gerade läuft ein Livestream — Sprachnachrichten beantworte "
                    "ich danach wieder."), mention_author=False)
            elif grund in ("abklingzeit", "belegt"):
                await message.add_reaction("⏳")
        except Exception as e:
            log.info("Discord Voice-AI: Hinweis nicht zustellbar: %s", e)
        return
    if len(_voice_zuletzt) > 500:       # Register begrenzt halten
        for k in [k for k, t in _voice_zuletzt.items() if jetzt - t >= DC_VOICE_ABKLING_S]:
            _voice_zuletzt.pop(k, None)
    _voice_zuletzt[message.author.id] = jetzt
    _VOICE_LAUF["aktiv"] = True
    max_s = _voice_max_s()
    tmp_in = os.path.join(tempfile.gettempdir(), f"disc_voice_{message.id}_{_nc_rang.slug(att.filename)}")
    tmp_wav = tmp_in + ".wav"
    try:
        await att.save(tmp_in)
        dauer = await _voice_dauer(tmp_in)
        if dauer is not None and dauer > max_s:
            await message.reply(_nc_i18n.t(
                "🎤 Sprachnachricht zu lang ({dauer} s) — höchstens {max} s.",
                dauer=int(dauer), max=int(max_s)), mention_author=False)
            return
        # `-t`: auch eine WebM ohne Dauerangabe wird nach max_s abgeschnitten.
        # Ueber nc.kindprozess, damit ein haengendes ffmpeg nach Zeitlimit
        # abgeraeumt wird (vorher `proc.wait()` ohne Zeitlimit).
        # Thread-Deckel und nice wie jeder ffmpeg-Bauer (nc.ffbuild): eine
        # Sprachnachricht darf dem Sendebild keine Kerne nehmen.
        await _nc_kind.ausfuehren(_nc_ffbuild.ff_cmd(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", tmp_in,
             "-t", str(int(max_s)), "-ar", "16000", "-ac", "1", tmp_wav],
            threads=1, nice=10),
            DC_VOICE_WANDEL_S, art="dc-voice-wandel",
            stdout=_nc_kind.DEVNULL, stderr=_nc_kind.DEVNULL)
        if not os.path.exists(tmp_wav) or os.path.getsize(tmp_wav) < 100:
            return
        async with message.channel.typing():
            text = await _whisper_transcribe(tmp_wav)
            if not text:
                await message.reply(_nc_i18n.t("🎤 Konnte die Sprachnachricht nicht transkribieren."), mention_author=False)
                return
            txt, err = await azrael_chat("Telegram Voice", text, timeout=30, links=True)   # F90: eine KI-Identität
        await message.reply(f"🎤 **Du:** {text[:300]}\n\n🤖 {(txt or err or '—')[:1700]}", mention_author=False)
    except Exception as e:
        # War log.debug — ein Fehler hier (ffmpeg-Zeitlimit, Download) ist fuer
        # den Betreiber sonst dasselbe wie `pass`.
        log.warning("Discord Voice-AI: %s: %s", type(e).__name__, e)
    finally:
        _VOICE_LAUF["aktiv"] = False
        for f in (tmp_in, tmp_wav):
            try:
                if os.path.exists(f): os.remove(f)
            except OSError:
                pass


async def _discord_automod(message):
    # Owner/Moderator nicht moderieren
    if {r.name for r in getattr(message.author, "roles", [])} & {"👑 Owner", "🛡 Moderator"}:
        return
    reason = _disc_automod_check(message.content, message.author.id)
    if not reason:
        return
    try:
        mlog = discord.utils.get(message.guild.text_channels, name=DISCORD_MODLOG_CHANNEL)
        if mlog:
            await mlog.send(f"⚠️ **{reason}** · {message.author.mention} in {message.channel.mention}: "
                            f"`{(message.content or '')[:180]}`")
    except Exception:
        pass
    # V37-W-SHIELD: Doxxing/Volksverhetzung/Drohung wird IMMER entfernt
    # + eskalierender Timeout — unabhängig von DISCORD_AUTOMOD_ACTION.
    if reason.startswith("🛑"):
        try:
            await message.delete()
        except Exception:
            pass
        try:
            mins = _KICK_MOD._escalation_minutes(f"dc:{message.author.id}")
            await message.author.timeout(timedelta(minutes=mins),
                                         reason=f"SENTINEL: {reason}")
        except Exception:
            pass
        _modlog("timeout", "sentinel-shield", (message.content or "")[:200],
                {"user": str(message.author), "reason": reason,
                 "platform": "discord"})
        return True
    if DISCORD_AUTOMOD_ACTION == "delete":
        try:
            await message.delete()
            # DC-2: der Client pingt per Vorgabe niemanden; hier soll der
            # Verfasser es merken — nur er, nicht was in `reason` steht.
            w = await message.channel.send(_nc_i18n.t("{mitglied} Nachricht entfernt — {grund}.", mitglied=message.author.mention, grund=reason),
                                           allowed_mentions=discord.AllowedMentions(users=[message.author]))
            await w.delete(delay=6)
            return True
        except Exception:
            pass
    return False


# ---------------------------------------------------------------------------
# v4.2-W72: Zweite Hebung. Diese sechs wurden erst durch W71 frei — `_guard`
# etwa haengt nur noch an `_is_admin`, und das steht seit W71 oben. Solche
# Ketten loesen sich nacheinander, nicht auf einmal: nach jeder Hebung ist
# neu zu messen, was dadurch frei geworden ist.
# ---------------------------------------------------------------------------

async def _guard(inter) -> bool:
    if _is_admin(inter):
        return True
    await inter.response.send_message(_nc_i18n.t("⛔ Nur Admins (oder konfigurierte Admin-Rolle)."), ephemeral=True)
    return False


async def _follow_erlaubt(inter, u) -> bool:
    """DC-3: /follow legte je BELIEBIGEM Namen eine Rolle an — bis zur Grenze
    von 250 Rollen je Gilde, danach scheiterte jedes Rollen-Anlegen des
    Servers. Gepingt wird ohnehin nur fuer getrackte Namen."""
    if not _nc_textutil.is_valid_tiktok_username(u):
        await inter.response.send_message(_name_ungueltig(), ephemeral=True)
        return False
    getrackt = await db_async(lambda c: c.execute(
        "SELECT 1 FROM trackings WHERE LOWER(username)=LOWER(?) LIMIT 1", (u,)).fetchone())
    if getrackt is None:
        await inter.response.send_message(_nc_i18n.t(
            "ℹ @{u} wird nicht getrackt — /follow gibt es nur für getrackte Streamer."
        ).format(u=u), ephemeral=True)
        return False
    return True


def _name_ungueltig():
    return _nc_i18n.t("⚠️ Das kann kein TikTok-Name sein: 2–24 Zeichen, nur Buchstaben, "
                      "Ziffern, Punkt und Unterstrich; kein Punkt am Ende.")


def _rang_satz(grund):
    if grund == "rolle_hoeher":
        return _nc_i18n.t("⛔ Diese Rolle steht nicht unter deiner höchsten Rolle.")
    if grund == "rolle_macht":
        return _nc_i18n.t("⛔ Rollen mit Verwaltungs-, Kick- oder Bann-Rechten vergibt nur ein Administrator.")
    if grund == "ziel_hoeher":
        return _nc_i18n.t("⛔ Dieses Mitglied steht nicht unter deiner höchsten Rolle.")
    if grund == "rolle_jeder":
        return _nc_i18n.t("⛔ @everyone trägt jedes Mitglied — diese Rolle lässt sich weder geben noch nehmen.")
    if grund == "rolle_integration":
        return _nc_i18n.t("⛔ Diese Rolle gehört einer Integration (Bot, Booster, Abo) — Discord lässt sie nicht von Hand vergeben.")
    if grund == "rolle_ueber_bot":
        return _nc_i18n.t("⛔ Diese Rolle steht nicht unter der Rolle des Bots — zieh die Bot-Rolle in den Servereinstellungen darüber.")
    return _nc_i18n.t("⛔ Diesen Kanal darfst du selbst nicht sehen.")


async def _rang_pruefen(inter, rolle=None, ziel=None, kanal=None, selbst_ok=False) -> bool:
    """DC-1: darf der AUFRUFER das — nicht nur der Bot?

    `_guard` fragt nur, ob jemand Bot-Admin ist; gehandelt wird danach mit
    den Rechten des Bots. Ohne diese Pruefung gab sich ein Mitglied mit nur
    „Server verwalten" per /assign_role die Owner-Rolle (administrator),
    bannte Hoehergestellte und oeffnete #mod-log per /set_channel_perms.
    Die Regeln stehen bot-frei in nc.discordrang.
    """
    grund = _nc_rang.rang_einwand(inter.user, inter.guild, rolle=rolle, ziel=ziel,
                                  selbst_ok=selbst_ok)
    if grund == "frei" and kanal is not None:
        grund = _nc_rang.kanal_einwand(kanal, inter.user, inter.guild)
    if grund == "frei":
        return True
    # Ein abgewiesener Griff nach fremden Rechten ist eine Nachricht an den
    # Betreiber, kein Rauschen — einmal je Versuch, er kommt von Hand.
    log.warning("Discord: %s von %s abgewiesen (%s)", getattr(getattr(inter, "command", None),
                "name", "?"), getattr(inter.user, "id", "?"), grund)
    await inter.response.send_message(_rang_satz(grund), ephemeral=True)
    return False


async def _vergabe_pruefen(inter, rolle) -> bool:
    """v5.23-W11: laesst Discord den BOT diese Rolle vergeben? Erst nach
    _rang_pruefen — wer gar nicht darf, bekommt dessen Antwort. Kein Warnlog:
    das ist kein Griff nach fremden Rechten, sondern eine Rolle, die niemand
    von Hand vergibt."""
    grund = _nc_rang.vergabe_einwand(rolle, inter.guild)
    if grund == "frei":
        return True
    await inter.response.send_message(_rang_satz(grund), ephemeral=True)
    return False


def _eingabe_satz(grund):
    """Satz zu einem nc.discordeingabe.Ungueltig-Grund."""
    if grund in ("leer", "lang"):
        return _nc_i18n.t("⚠️ Namen für Kanäle, Kategorien und Rollen haben 1–100 Zeichen.")
    if grund == "farbe":
        return _nc_i18n.t("⚠️ Farbe als Hex angeben, z. B. 00ff9c oder #f0a — die Rolle wurde nicht angelegt.")
    if grund == "titel":
        return _nc_i18n.t("⚠️ Das Event braucht einen Titel.")
    if grund == "vergangen":
        return _nc_i18n.t("⚠️ Dieser Zeitpunkt liegt nicht in der Zukunft (es gilt die Uhrzeit "
                          "in {zone}).").format(zone=_nc_ortszeit.name())
    if grund == "weit":
        return _nc_i18n.t("⚠️ Events lassen sich höchstens 366 Tage im Voraus ankündigen.")
    return _nc_i18n.t("⚠ Zeit nicht verstanden. Formate: `2026-07-10 20:00`, `+2h`, `+30m`, `+1d`.")


async def _on_level_up(message, newlvl):
    try:
        rkname = _nc_rang.rang_fuer_level(newlvl)
        if rkname:
            roles = await _ensure_rank_roles(message.guild)
            role = roles.get(rkname)
            if role and role not in getattr(message.author, "roles", []):
                old = [discord.utils.get(message.guild.roles, name=n) for _, n, _c in _nc_rang.RANG_STUFEN]
                old = [r for r in old if r and r != role and r in message.author.roles]
                try:
                    if old: await message.author.remove_roles(*old, reason="Rang-Upgrade")
                    await message.author.add_roles(role, reason=f"Level {newlvl}")
                except Exception as e:
                    # v4.2-W175: bisher `pass` — ohne „Rollen verwalten" (oder
                    # mit der Bot-Rolle UNTER den Rang-Rollen) bekam niemand je
                    # einen Rang, und nichts sagte warum.
                    laut, weg = _nc_meldetakt.melden("discord-rangrolle", type(e).__name__,
                                                     _time_mod.monotonic())
                    if laut:
                        log.error("Discord: Rang-Rolle %s nicht vergeben (%s) — braucht der "
                                  "Bot „Rollen verwalten“ und steht seine Rolle ueber den "
                                  "Rang-Rollen?%s", rkname, e, _nc_meldetakt.zusatz(weg))
        txt = f"🎉 {message.author.mention} ist jetzt **Level {newlvl}**" + (f" — Rang **{rkname}**!" if rkname else "!")
        ch = discord.utils.get(message.guild.text_channels, name=DISCORD_LEVELUP_CHANNEL) if DISCORD_LEVELUP_CHANNEL else None
        await (ch or message.channel).send(_nc_i18n.t(txt),   # DC-2: bewusster Ping, nur der Aufsteiger
                                           allowed_mentions=discord.AllowedMentions(users=[message.author]))
    except Exception as e:
        # v4.2-W175: stand auf debug. /daily reichte hier eine Interaction
        # herein, die kein `.author` hat — jeder Level-Aufstieg ueber /daily
        # endete in einem AttributeError, den kein Log je zeigte.
        laut, weg = _nc_meldetakt.melden("discord-levelup", type(e).__name__,
                                         _time_mod.monotonic())
        if laut:
            log.error("Discord Level-Up (Level %s) nicht gemeldet: %s: %s%s", newlvl,
                      type(e).__name__, e, _nc_meldetakt.zusatz(weg))


class _ParBot:
    def __init__(self, sink): self._sink = sink
    async def send_message(self, chat_id=None, text="", **kw):
        await self._sink(str(text))
    async def send_document(self, chat_id=None, document=None, filename=None,
                            caption=None, **kw):
        await self._sink(f"[Datei: {filename or 'dokument'}] {caption or ''}".strip())
    async def send_chat_action(self, *a, **kw): pass


# ===================== V37-W-PAR: Telegram-Parität ======================
# Die restlichen TG-Kommandos laufen über einen Shim, der die ORIGINAL-
# Handler (pause_tracking, sysres, …) unverändert ausführt: ein Fake-
# Update/Context sammelt jede reply_text-Ausgabe ein und schickt sie als
# Interaction-Followup. Eine Logik, null Code-Duplikate — Fixes an den
# TG-Handlern wirken automatisch auch in Discord.
class _ParMsg:
    def __init__(self, sink, chat_id=None):
        self._sink = sink
        self.text = ""
        self.message_id = 0
        self.chat = types.SimpleNamespace(id=_par_chat_id() if chat_id is None else chat_id)
    async def reply_text(self, text, **kw):
        await self._sink(str(text)); return self
    reply_html = reply_markdown = reply_markdown_v2 = reply_text
    async def reply_document(self, document=None, filename=None, caption=None, **kw):
        await self._sink(f"[Datei: {filename or 'dokument'}] {caption or ''}".strip())
        return self
    async def edit_text(self, text, **kw):
        await self._sink(str(text)); return self


async def _run_tg_handler(inter, fn, args_str=""):
    if not _is_admin(inter):
        await inter.response.send_message(_nc_i18n.t("Nur Admins."), ephemeral=True); return
    await inter.response.defer(thinking=True)
    chunks = []
    async def _sink(t):
        chunks.append(t)
    cid = _shim_chat_id(inter)          # DC-6: dieselbe Liste wie /track
    msg = _ParMsg(_sink, cid)
    uid = next(iter(ALLOWED_USER_IDS), 0)
    upd = types.SimpleNamespace(
        effective_user=types.SimpleNamespace(id=uid, first_name="discord",
                                             username="discord"),
        effective_chat=types.SimpleNamespace(id=cid),
        effective_message=msg, message=msg, callback_query=None,
        # v5.2-W190: _is_admin ist oben schon geprueft; bot._betreiber_pruefen
        # erkennt daran den Shim (die uid ist im offenen Modus 0).
        nc_discord_admin=True)
    # application: der echte Telegram-Bot. /tiktok liest daraus den Scraper
    # (context.application.bot_data["scraper"]); ohne ihn starb der Handler
    # mit AttributeError, und der Shim meldete nur „Handler-Fehler".
    ctx = types.SimpleNamespace(args=(args_str or "").split(),
                                bot=_ParBot(_sink),
                                application=_bot_app_holen() if _bot_app_holen else None,
                                user_data={}, chat_data={}, bot_data={})
    try:
        await fn(upd, ctx)
    except Exception as e:
        chunks.append(f"❌ Handler-Fehler: {type(e).__name__}: {e}")
    out = "\n\n".join(c for c in chunks if c) or "✅ Ausgeführt (keine Ausgabe)."
    # v4.2-W138: hier stand ein Einzeiler, der JEDEN Tag zu "**" machte —
    # auch <pre>, womit jede Tabelle aus /tiktok ihre Spalten verlor.
    out = _nc_tgmd.html_zu_md(out)
    for stueck in _nc_tgmd.teilen(out, 1900):
        await inter.followup.send(_nc_i18n.t(stueck))


async def _ensure_team_roles(guild):
    """Legt funktionale Rollen mit Rechten+Farbe an (idempotent). Gibt {name: role}."""
    out = {}
    for name, color, hoist, perms in _nc_rang.TEAM_ROLLEN:
        r = discord.utils.get(guild.roles, name=name)
        if r is None:
            try:
                p = discord.Permissions(**perms) if perms else discord.Permissions.none()
                r = await guild.create_role(name=name, colour=discord.Colour(color),
                                            hoist=hoist, mentionable=False, permissions=p,
                                            reason="Azrael Sentinel Community-Setup")
            except Exception as e:
                log.warning("Discord: Team-Rolle %s nicht erstellt: %s", name, e); continue
        out[name] = r
    return out


# ---------------------------------------------------------------------------
# v4.2-W72: Registrier-Funktionen. Jede nimmt `tree` und haengt ihre Befehle
# dort ein. Bewusst mehrere kleine statt einer grossen: eine einzige
# Sammelfunktion waere mit ueber 600 Zeilen selbst wieder ein Riese gewesen,
# und tools/monolith.py haette sie zu Recht gemeldet.
#
# Die Ruempfe stehen WOERTLICH wie vorher da, ohne eine Zeile Einrueckung zu
# aendern: innerhalb von _discord_run_once lagen sie eine Ebene tief, hier
# liegen sie ebenso tief. Das macht den Umzug pruefbar.
# ---------------------------------------------------------------------------

def _reg_tracking(tree):
    """/track und /untrack.

    v4.2-W109: aus _reg_info herausgeloest. Die Rechtepruefung an /untrack
    (Admin oder Anleger) hob _reg_info ueber 100 Zeilen — die Sperre aus W72
    meldet das zu Recht; zwei kleine statt einer, die wieder waechst.
    """
    @tree.command(name="track", description=_nc_i18n.t("TikTok-User tracken"))
    @app_commands.describe(username="TikTok-Username (ohne @)")
    async def _c_track(inter, username: str):
        gid = DISCORD_TRACK_GROUP_ID or (inter.guild_id or 0)   # B63: Schalter wurde ignoriert
        # DC-3: hier stand nur strip/lstrip("@"). Ein 2000-Zeichen-Name brach
        # /tracklist, „@everyone" landete in der Liste, und jeder Name bekam
        # binnen DISCORD_ZIELE_SYNC_MIN eine Kategorie und drei Kanaele.
        # Dieselbe Pruefung wie auf Telegram, bot-frei aus nc.textutil.
        u = _nc_textutil.clean_username(username)
        if not u:
            await inter.response.send_message(_nc_i18n.t("Username fehlt."), ephemeral=True)
            return
        if not _nc_textutil.is_valid_tiktok_username(u):
            await inter.response.send_message(_name_ungueltig(), ephemeral=True)
            return
        try:
            # DC-3: /track ist fuer jedes Mitglied offen, MAX_TRACKINGS_PER_CHAT
            # zaehlt je Gilde und ist per Vorgabe 0 — rund 120 Aufrufe EINES
            # Kontos fuellten die 500-Kanal-Grenze. Admins zaehlen nicht mit.
            grenze = _nc_dclimits.track_grenze_je_mitglied()
            if grenze and not _is_admin(inter):
                row = await db_async(lambda c: c.execute(
                    "SELECT COUNT(*) AS n FROM trackings WHERE group_id=? AND added_by=?",
                    (gid, inter.user.id)).fetchone())
                if row is not None and row["n"] >= grenze:
                    await inter.response.send_message(_nc_i18n.t(
                        "⛔ Du hast hier schon {n} Trackings angelegt — mehr erlaubt "
                        "DISCORD_TRACK_MAX_JE_MITGLIED nicht. /untrack gibt einen Platz frei."
                    ).format(n=row["n"]), ephemeral=True)
                    return
            ok = await asyncio.to_thread(add_tracking, gid, u, inter.user.id)
            if ok:
                with db_conn() as conn:
                    row = conn.execute("SELECT id FROM trackings WHERE group_id=? AND username=?",
                                       (gid, u)).fetchone()
                if row:
                    _NEXT_CHECK_AT[row["id"]] = 0   # sofort prüfen statt aufs Intervall warten
                await inter.response.send_message(_nc_i18n.t("✅ Tracke @{user} — erster Check läuft.", user=u))
            else:
                # B63: Ehrliches Feedback — 'schon getrackt' stimmte nur bei Duplikat
                # in DIESER Gruppe. Quota-Ablehnung sah identisch aus → User glaubte
                # das Tracking existiert, obwohl nie eins angelegt wurde.
                with db_conn() as conn:
                    here = conn.execute("SELECT 1 FROM trackings WHERE group_id=? AND username=?",
                                        (gid, u)).fetchone()
                if here:
                    await inter.response.send_message(_nc_i18n.t("ℹ @{user} ist hier schon getrackt.", user=u))
                else:
                    await inter.response.send_message(
                        _nc_i18n.t("⛔ @{u} NICHT angelegt — Tracking-Limit erreicht (MAX_TRACKINGS_PER_CHAT={n}).",
                                   u=u, n=MAX_TRACKINGS_PER_CHAT), ephemeral=True)
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="untrack", description=_nc_i18n.t("TikTok-User nicht mehr tracken"))
    @app_commands.describe(username="TikTok-Username (ohne @)")
    async def _c_untrack(inter, username: str):
        gid = DISCORD_TRACK_GROUP_ID or (inter.guild_id or 0)   # B63: Schalter wurde ignoriert
        # v5.23-W11: clean_username wie /track — eine eingefuegte Profil-URL
        # traf vorher nie. Bewusst OHNE Gueltigkeitspruefung: ein Altbestand
        # von vor DC-3 muss sich weiter entfernen lassen.
        u = _nc_textutil.clean_username(username)
        try:
            # v4.2-W109: stand jedem Servermitglied offen und loeschte das
            # Tracking der ganzen Gruppe, gleich wer es angelegt hatte. Auf
            # Telegram darf das nur ein freigeschalteter Nutzer. Jetzt:
            # Admin, oder wer es angelegt hat (trackings.added_by) — /track
            # ist auf Discord fuer jeden offen, also gehoert dem Anleger auch
            # das Zuruecknehmen.
            row = await db_async(lambda c: c.execute(
                "SELECT added_by FROM trackings WHERE group_id=? AND username=?",
                (gid, u)).fetchone())
            if row is None:
                # v5.23-W11: hier stand „🗑 @x wird nicht mehr getrackt“ —
                # auch fuer einen Namen, den es nie gab.
                await inter.response.send_message(_nc_i18n.t(
                    "ℹ @{u} wird hier nicht getrackt — nichts beendet.").format(
                        u=_nc_eingabe.kuerzen(u, _nc_eingabe.NAME_ECHO)), ephemeral=True)
                return
            if not _is_admin(inter) and row["added_by"] != inter.user.id:
                await inter.response.send_message(_nc_i18n.t(
                    "⛔ Nur Admins oder wer das Tracking angelegt hat."),
                    ephemeral=True)
                return
            await asyncio.to_thread(_nc_trackingdb.remove_tracking, gid, u)
            await inter.response.send_message(_nc_i18n.t("🗑 @{user} wird nicht mehr getrackt", user=u))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)


def _reg_info(tree):
    """Info und Telegram-Paritaet.

    v4.2-W72: aus _discord_run_once herausgeloest. Diese Befehle brauchen
    von dort nichts ausser `tree` — gemessen, nicht angenommen.
    """
    # v4.2-W71: _is_admin steht jetzt auf Modulebene (brauchte keine
    # einzige Closure-Variable).

    # v4.2-W72: _guard steht jetzt auf Modulebene.

    # ───────── INFO / Telegram-Parität ─────────
    @tree.command(name="status", description=_nc_i18n.t("Azrael Sentinel Status: Trackings, Live, Restream"))
    async def _c_status(inter):
        try:
            with db_conn() as conn:
                at = conn.execute("SELECT COUNT(*) FROM trackings").fetchone()[0]
                ln = conn.execute("SELECT COUNT(*) FROM trackings WHERE last_live=1").fetchone()[0]
                rc = conn.execute("SELECT COUNT(*) FROM recordings WHERE deleted_at IS NULL").fetchone()[0]
            act = _restream_active()
            rs = ("@" + str(act["user"])) if act.get("user") else "— inaktiv"
            await inter.response.send_message(
                _nc_i18n.t("**Azrael Sentinel**\n• Trackings: `{trackings}`   • Live: `{live}`   • Recordings: `{aufnahmen}`\n• Restream: `{restream}`", trackings=at, live=ln, aufnahmen=rc, restream=rs))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="tracklist", description=_nc_i18n.t("Getrackte TikTok-User dieses Servers"))
    async def _c_tracklist(inter):
        gid = DISCORD_TRACK_GROUP_ID or (inter.guild_id or 0)   # B63: Schalter wurde ignoriert
        try:
            with db_conn() as conn:
                rows = conn.execute("SELECT username, last_live FROM trackings WHERE group_id=? "
                                    "ORDER BY username", (gid,)).fetchall()
            if not rows:
                await inter.response.send_message(_nc_i18n.t("Keine Trackings auf diesem Server. `/track <user>`"), ephemeral=True)
                return
            lines = [("🔴 " if r["last_live"] and not _nc_raumsperre.privat(r["username"]) else "⚪ ")
                     + "@" + r["username"] for r in rows]
            await inter.response.send_message("**" + _nc_i18n.t("Trackings") + "**\n" + "\n".join(lines[:50]))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="ai", description=_nc_i18n.t("AZRAEL / KI fragen (Text oder Sprachnachricht)"))
    @app_commands.describe(prompt="Deine Frage")
    async def _c_ai(inter, prompt: str):
        await inter.response.defer()
        try:
            content, err = await azrael_chat("Discord /ai", prompt, timeout=30, links=True)   # F90: eine KI-Identität
            if err == "budget":
                await inter.followup.send(_nc_i18n.t("⏳ AZRAEL ist gerade ausgelastet — gleich nochmal."))
            elif err or not content:
                await inter.followup.send(_nc_i18n.t("KI nicht verfügbar ({grund}).", grund=err or 'leer'))
            else:
                await inter.followup.send(_nc_i18n.t(content[:1900]))
        except Exception as e:
            await inter.followup.send(_nc_i18n.t("Fehler: {grund}", grund=e))
    @tree.command(name="restream_status", description=_nc_i18n.t("Restream-Status"))
    async def _c_restream_status(inter):
        act = _restream_active()
        await inter.response.send_message("Restream: " + ("@" + str(act["user"]) if act.get("user") else "— " + _nc_i18n.t("inaktiv")))


def _reg_server(tree):
    """Server-Verwaltung: Kanaele, Rollen, Rechte (Admin).

    v4.2-W72: aus _discord_run_once herausgeloest. Diese Befehle brauchen
    von dort nichts ausser `tree` — gemessen, nicht angenommen.
    """
    # ───────── SERVER-VERWALTUNG (Admin) ─────────
    @tree.command(name="create_channel", description=_nc_i18n.t("Text-Channel anlegen (optional in Kategorie)"))
    @app_commands.describe(name="Channel-Name", category="optional: Kategorie-Name (wird angelegt falls neu)")
    async def _c_create_channel(inter, name: str, category: str = None):
        if not await _guard(inter):
            return
        try:
            # v5.23-W11: beide Namen VOR dem ersten Anlegen pruefen. Vorher
            # entstand die Kategorie, dann scheiterte der Kanal an Discords
            # 100-Zeichen-Grenze — „Fehler: 400“ und eine leere Kategorie.
            name = _nc_eingabe.name(name)
            category = _nc_eingabe.name(category) if (category or "").strip() else None
        except _nc_eingabe.Ungueltig as e:
            await inter.response.send_message(_eingabe_satz(e.grund), ephemeral=True)
            return
        try:
            cat = None
            if category:
                cat = discord.utils.get(inter.guild.categories, name=category) or \
                    await inter.guild.create_category(category)
            ch = await inter.guild.create_text_channel(name, category=cat)
            await inter.response.send_message(_nc_i18n.t("✅ Channel {ch} angelegt", ch=ch.mention)
                                              + (f" · **{cat.name}**" if cat else ""))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="create_voice", description=_nc_i18n.t("Voice-Channel anlegen"))
    @app_commands.describe(name="Name", category="optional: Kategorie")
    async def _c_create_voice(inter, name: str, category: str = None):
        if not await _guard(inter):
            return
        try:
            # v5.23-W11: beide Namen VOR dem ersten Anlegen pruefen. Vorher
            # entstand die Kategorie, dann scheiterte der Kanal an Discords
            # 100-Zeichen-Grenze — „Fehler: 400“ und eine leere Kategorie.
            name = _nc_eingabe.name(name)
            category = _nc_eingabe.name(category) if (category or "").strip() else None
        except _nc_eingabe.Ungueltig as e:
            await inter.response.send_message(_eingabe_satz(e.grund), ephemeral=True)
            return
        try:
            cat = None
            if category:
                cat = discord.utils.get(inter.guild.categories, name=category) or \
                    await inter.guild.create_category(category)
            ch = await inter.guild.create_voice_channel(name, category=cat)
            await inter.response.send_message(_nc_i18n.t("✅ Voice-Channel **{name}** angelegt", name=ch.name))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="create_category", description=_nc_i18n.t("Kategorie anlegen"))
    @app_commands.describe(name="Kategorie-Name")
    async def _c_create_category(inter, name: str):
        if not await _guard(inter):
            return
        try:
            name = _nc_eingabe.name(name)            # v5.23-W11
        except _nc_eingabe.Ungueltig as e:
            await inter.response.send_message(_eingabe_satz(e.grund), ephemeral=True)
            return
        try:
            cat = await inter.guild.create_category(name)
            await inter.response.send_message(_nc_i18n.t("✅ Kategorie **{name}** angelegt", name=cat.name))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="create_role", description=_nc_i18n.t("Rolle / Nutzergruppe anlegen"))
    @app_commands.describe(name="Rollenname", color="optional: Hex (z.B. 00ff9c)", mentionable="erwähnbar?")
    async def _c_create_role(inter, name: str, color: str = None, mentionable: bool = True):
        if not await _guard(inter):
            return
        try:
            # v5.23-W11: eine unlesbare Farbe wurde still verworfen, und die
            # Rolle entstand ohne Farbe mit „✅ angelegt“.
            kwargs = {"name": _nc_eingabe.name(name), "mentionable": mentionable}
            farbe = _nc_eingabe.farbe(color)
        except _nc_eingabe.Ungueltig as e:
            await inter.response.send_message(_eingabe_satz(e.grund), ephemeral=True)
            return
        try:
            if farbe is not None:
                kwargs["colour"] = discord.Colour(farbe)
            role = await inter.guild.create_role(**kwargs)
            await inter.response.send_message(_nc_i18n.t("✅ Rolle {rolle} angelegt", rolle=role.mention))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)


def _reg_rollen(tree):
    """Rollen, Gruppen und Kanalrechte (Admin).

    v4.2-W72: aus _reg_server herausgeteilt. Nicht aus Ordnungsliebe: die
    Sammelfunktion war mit ueber 100 Zeilen selbst wieder ein Fall fuer
    tools/monolith.py, und die Sperre hat das gemeldet.
    """
    @tree.command(name="create_group", description=_nc_i18n.t("Nutzergruppe (= Rolle) anlegen"))
    @app_commands.describe(name="Gruppenname")
    async def _c_create_group(inter, name: str):
        if not await _guard(inter):
            return
        try:
            name = _nc_eingabe.name(name)            # v5.23-W11
        except _nc_eingabe.Ungueltig as e:
            await inter.response.send_message(_eingabe_satz(e.grund), ephemeral=True)
            return
        try:
            role = await inter.guild.create_role(name=name, mentionable=True)
            await inter.response.send_message(_nc_i18n.t("✅ Gruppe {rolle} angelegt", rolle=role.mention))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="assign_role", description=_nc_i18n.t("Rolle/Gruppe einem Mitglied geben"))
    @app_commands.describe(member="Mitglied", role="Rolle/Gruppe")
    async def _c_assign_role(inter, member: discord.Member, role: discord.Role):
        if not await _guard(inter):
            return
        try:
            if not await _rang_pruefen(inter, rolle=role, ziel=member, selbst_ok=True):
                return
            if not await _vergabe_pruefen(inter, role):     # v5.23-W11
                return
            await member.add_roles(role)
            await inter.response.send_message(f"✅ {member.mention} → {role.mention}")
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="remove_role", description=_nc_i18n.t("Rolle/Gruppe entfernen"))
    @app_commands.describe(member="Mitglied", role="Rolle/Gruppe")
    async def _c_remove_role(inter, member: discord.Member, role: discord.Role):
        if not await _guard(inter):
            return
        try:
            if not await _rang_pruefen(inter, rolle=role, ziel=member, selbst_ok=True):
                return
            if not await _vergabe_pruefen(inter, role):     # v5.23-W11
                return
            await member.remove_roles(role)
            await inter.response.send_message(_nc_i18n.t("✅ {rolle} von {mitglied} entfernt", rolle=role.mention, mitglied=member.mention))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="set_channel_perms", description=_nc_i18n.t("Rechte einer Rolle für einen Channel setzen"))
    @app_commands.describe(channel="Channel", role="Rolle", view="ansehen", send="schreiben")
    async def _c_set_perms(inter, channel: discord.TextChannel, role: discord.Role,
                           view: bool = True, send: bool = True):
        if not await _guard(inter):
            return
        try:
            if not await _rang_pruefen(inter, rolle=role, kanal=channel):
                return
            await channel.set_permissions(role, view_channel=view, send_messages=send)
            await inter.response.send_message(
                _nc_i18n.t("✅ {rolle} in {kanal}: ansehen={ansehen}, schreiben={schreiben}", rolle=role.mention, kanal=channel.mention, ansehen=view, schreiben=send))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)


def _reg_moderation(tree):
    """Moderation am Discord-Server selbst.

    v4.2-W72: aus _discord_run_once herausgeloest. Diese Befehle brauchen
    von dort nichts ausser `tree` — gemessen, nicht angenommen.
    """
    @tree.command(name="kick", description=_nc_i18n.t("Mitglied kicken"))
    @app_commands.describe(member="Mitglied", reason="Grund (optional)")
    async def _c_kick(inter, member: discord.Member, reason: str = None):
        if not await _guard(inter):
            return
        try:
            if not await _rang_pruefen(inter, ziel=member):
                return
            # v5.23-W11: ein Grund ueber ~1990 Zeichen machte die Bestaetigung
            # laenger als Discords 2000 — der Kick war da schon geschehen, und
            # der Moderator las „Fehler: 400“. Das Audit-Log nimmt 512.
            reason = _nc_eingabe.grund(reason) or None
            await member.kick(reason=reason)
            await inter.response.send_message(_nc_i18n.t("👢 {mitglied} gekickt", mitglied=member) + (
                " — " + reason if reason else ""))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="ban", description=_nc_i18n.t("Mitglied bannen"))
    @app_commands.describe(member="Mitglied", reason="Grund (optional)")
    async def _c_ban(inter, member: discord.Member, reason: str = None):
        if not await _guard(inter):
            return
        try:
            if not await _rang_pruefen(inter, ziel=member):
                return
            reason = _nc_eingabe.grund(reason) or None    # v5.23-W11, s. /kick
            await member.ban(reason=reason, delete_message_days=0)
            await inter.response.send_message(_nc_i18n.t("🔨 {mitglied} gebannt", mitglied=member) + (
                " — " + reason if reason else ""))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="timeout", description=_nc_i18n.t("Mitglied stummschalten (Minuten)"))
    @app_commands.describe(member="Mitglied", minutes="Minuten", reason="Grund (optional)")
    async def _c_timeout(inter, member: discord.Member,
                         minutes: app_commands.Range[int, 1, TIMEOUT_MAX_MIN], reason: str = None):
        # v5.22-W10: Discord nimmt hoechstens 28 Tage. Ohne Grenze kam jede
        # groessere Zahl als „Fehler: 400 Bad Request …" zurueck, und ab
        # ~10^12 Minuten starb schon timedelta mit OverflowError. Range
        # begrenzt die Eingabemaske; die Zeile darunter haelt, falls ein alter
        # Befehlsstand im Client noch ohne Grenze geschickt wird.
        if not await _guard(inter):
            return
        try:
            if not await _rang_pruefen(inter, ziel=member):
                return
            import datetime as _dt
            minutes = max(1, min(TIMEOUT_MAX_MIN, minutes))
            until = _dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(minutes=minutes)
            await member.timeout(until, reason=_nc_eingabe.grund(reason) or None)   # v5.23-W11
            await inter.response.send_message(_nc_i18n.t("🔇 {mitglied} für {minuten} min stummgeschaltet", mitglied=member, minuten=minutes))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="purge", description=_nc_i18n.t("Letzte N Nachrichten im Channel löschen (max 100)"))
    @app_commands.describe(count="Anzahl")
    async def _c_purge(inter, count: app_commands.Range[int, 1, 100]):
        if not await _guard(inter):
            return
        try:
            await inter.response.defer(ephemeral=True)
            deleted = await inter.channel.purge(limit=max(1, min(100, count)))
            await inter.followup.send(_nc_i18n.t("🧹 {anzahl} Nachrichten gelöscht", anzahl=len(deleted)), ephemeral=True)
        except Exception as e:
            try:
                await inter.followup.send(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
            except Exception:
                pass


def _bereiche_bericht(r):
    """Ein Absatz fuer /setup_*: was an Nutzer-Bereichen angelegt wurde und was nicht."""
    if not _nc_ziele.bereiche_an():
        return _nc_i18n.t("Nutzer-Bereiche aus (DISCORD_BEREICHE=0) — alles geht nach #{kanal}.").format(
            kanal=_nc_ziele.clip_kanal())
    zeilen = [_nc_i18n.t("• Nutzer-Bereiche: {a} angelegt · {e} ergänzt").format(
        a=len(r["angelegt"]), e=len(r["ergaenzt"]))]
    if r["angelegt"]:
        zeilen.append("  " + ", ".join(r["angelegt"][:25]))
    if r["verwaist"]:
        zeilen.append(_nc_i18n.t("• Ohne getrackten Nutzer (bleiben stehen):") + " " + ", ".join(r["verwaist"][:15]))
    if r["ausgelassen"]:
        zeilen.append("⚠ " + _nc_i18n.t("Kein Platz mehr auf dem Server — ohne Bereich:") + " "
                      + ", ".join(r["ausgelassen"][:15]))
    if r["fehler"]:
        zeilen.append("⚠ " + _nc_i18n.t("Nicht angelegt, siehe Log:") + " " + ", ".join(r["fehler"][:10]))
    return "\n".join(zeilen)


def _reg_community_setup(tree):
    """Community-Einrichtung und Rangliste.

    v4.2-W72: aus _discord_run_once herausgeloest. Diese Befehle brauchen
    von dort nichts ausser `tree` — gemessen, nicht angenommen.
    """
    # ───────── COMMUNITY-SETUP: Ranking, Channels, Rechte, Target-Channels ─────────
    # Rang-Tiers: (min_level, Rollenname, Farbe). Reihenfolge niedrig→hoch (Cyberpunk).
    # v4.2-W71: Rang-Stufen, XP-Kurve und der Kanal-Slug stehen jetzt in
    # nc/discordrang.py. Reine Rechnung, die hier 330 Zeilen tief in einer
    # Closure sass — nicht einzeln aufrufbar und nicht pruefbar.

    # v4.2-W71: _ensure_rank_roles steht jetzt auf Modulebene (brauchte keine
    # einzige Closure-Variable).

    # v4.2-W72: TEAM_ROLLEN steht jetzt in nc/discordrang.py — reine Daten.

    # v4.2-W72: _ensure_team_roles steht jetzt auf Modulebene.

    # v4.2-W71: _provision_base_channels steht jetzt auf Modulebene (brauchte keine
    # einzige Closure-Variable).

    # v5.11-W209: die Nutzer-Bereiche sind zurueck (W168 hatte sie
    # abgeschafft). /setup_community legt sie mit an — dort hat der Betreiber
    # sie gesucht („das sollte doch der /setup-Befehl regeln").

    @tree.command(name="setup_community", description=_nc_i18n.t("Community-Server einrichten: Ränge, Channels, Rechte"))
    async def _c_setup_community(inter):
        if not await _guard(inter):
            return
        await inter.response.defer(ephemeral=True)
        try:
            roles = await _ensure_rank_roles(inter.guild)
            team = await _ensure_team_roles(inter.guild)
            chans = await _provision_base_channels(inter.guild)
            r = await _ziele_abgleichen(inter.guild, erzwingen=True)
            await inter.followup.send(
                _nc_i18n.t("✅ Community eingerichtet.") + "\n"
                + _nc_i18n.t("• Team-Rollen: {x}", x=", ".join(team.keys()) or "—") + "\n"
                + _nc_i18n.t("• Rang-Rollen: {x}", x=", ".join(roles.keys()) or "—") + "\n"
                + _nc_i18n.t("• Channels: {x}", x=", ".join(chans) or _nc_i18n.t("alle bereits vorhanden")) + "\n"
                + _bereiche_bericht(r), ephemeral=True)
        except Exception as e:
            await inter.followup.send(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="setup_targets", description=_nc_i18n.t("Nutzer-Bereiche anlegen und Clips aus #clips einsortieren"))
    async def _c_setup_targets(inter):
        if not await _guard(inter):
            return
        await inter.response.defer(ephemeral=True)
        try:
            # v5.11-W209: derselbe Abgleich wie der Automat (anlegen, nie
            # loeschen), danach einmal das Einsortieren aus #clips.
            r = await _ziele_abgleichen(inter.guild, erzwingen=True)
            e = await _clips_einsortieren(inter.guild)
            await inter.followup.send(
                _bereiche_bericht(r) + "\n" + _nc_i18n.t(
                    "Aus #{kanal} einsortiert: {k} kopiert · {o} ohne Nutzer · {n} nicht mehr "
                    "getrackt · {f} Fehler (nichts gelöscht).").format(
                        kanal=_nc_ziele.clip_kanal(), k=e["kopiert"], o=e["ohne_nutzer"],
                        n=e["nicht_getrackt"], f=e["fehler"]),
                ephemeral=True)
        except Exception as e:
            await inter.followup.send(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="rank", description=_nc_i18n.t("Dein Level und Rang anzeigen"))
    async def _c_rank(inter):
        try:
            with db_conn() as conn:
                row = conn.execute("SELECT xp FROM discord_xp WHERE guild_id=? AND user_id=?",
                                   (inter.guild_id, inter.user.id)).fetchone()
            xp = row["xp"] if row else 0
            lvl = _nc_rang.xp_zu_level(xp); need = _nc_rang.xp_fuer_level(lvl + 1)
            await inter.response.send_message(
                f"🏅 **{inter.user.display_name}** · Level **{lvl}** · **{_nc_rang.rang_fuer_level(lvl) or '—'}**\n"
                f"XP: {xp} / {need} " + _nc_i18n.t("(nächstes Level)"), ephemeral=True)
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="leaderboard", description=_nc_i18n.t("Top-10 der Community nach XP"))
    async def _c_leaderboard(inter):
        try:
            with db_conn() as conn:
                rows = conn.execute("SELECT user_id, xp FROM discord_xp WHERE guild_id=? "
                                    "ORDER BY xp DESC, user_id LIMIT 10", (inter.guild_id,)).fetchall()
            if not rows:
                await inter.response.send_message(_nc_i18n.t("Noch keine XP-Daten."), ephemeral=True); return
            lines = []
            for i, r in enumerate(rows, 1):
                # v5.2-W193: ohne Mitgliederliste im RAM. Ein Nutzer, den der
                # Speicher kennt, steht mit Namen; sonst als Erwaehnung, die
                # Discord selbst als Namen anzeigt — ohne Ping (s.u.).
                nm = _nc_dcspar.anzeige(inter.guild.get_member(r["user_id"]), r["user_id"])
                lines.append(f"`{i:2}.` **{nm}** — Lvl {_nc_rang.xp_zu_level(r['xp'])} ({r['xp']} XP)")
            await inter.response.send_message("🏆 **Leaderboard**\n" + "\n".join(lines),
                                              allowed_mentions=discord.AllowedMentions.none())
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)


_DAILY_LAEUFT = set()       # (guild_id, user_id), solange /daily bucht


def _reg_daily_profil(tree):
    """Taegliche Streak und Profilkarte.

    v4.2-W72: aus _discord_run_once herausgeloest. Diese Befehle brauchen
    von dort nichts ausser `tree` — gemessen, nicht angenommen.
    """
    # ───────── F102: COMMUNITY — Daily-Streak, Profil, AZRAEL-Q&A, Events ─────────
    @tree.command(name="daily", description=_nc_i18n.t("Tägliche XP-Belohnung abholen (Streak-Bonus!)"))
    async def _c_daily(inter):
        # v5.44: zwischen Lesen und Buchen liegen Spruenge in den Thread-Pool —
        # ein Doppelklick las zweimal „noch nicht abgeholt“ und buchte zweimal.
        wer = (inter.guild_id, inter.user.id)
        if wer in _DAILY_LAEUFT:
            await inter.response.send_message(_nc_i18n.t("⏳ Wird gerade abgeholt."), ephemeral=True)
            return
        _DAILY_LAEUFT.add(wer)
        try:
            today = datetime.now().date()        # v5.38: Mitternacht hier, nicht in UTC
            # v4.1-W29: Erst LESEN, dann antworten, dann schreiben.
            #
            # Vorher lag das `await inter.response.send_message(...)` im
            # Fruehausstieg INNERHALB des offenen db_conn()-Blocks. Das
            # blockiert den Loop nicht (das await gibt ihn frei) — es haelt
            # aber die Verbindung offen, waehrend auf Discord gewartet wird.
            # Bei einem langsamen Discord bekommt in der Zeit jeder andere
            # Schreiber "database is locked".
            row = await db_async(lambda c: c.execute(
                "SELECT last_claim, streak, best_streak, total_claims "
                "FROM discord_daily WHERE guild_id=? AND user_id=?",
                (inter.guild_id, inter.user.id)).fetchone())
            last = None
            if row and row["last_claim"]:
                try:
                    last = datetime.fromisoformat(row["last_claim"]).date()
                except Exception:
                    last = None
            if last == today:
                await inter.response.send_message(
                    _nc_i18n.t("⏳ Heute schon abgeholt — komm morgen wieder für deinen Streak-Bonus!"),
                    ephemeral=True)
                return

            def _buchen(conn):
                # Streak: gestern geclaimt → +1, sonst Reset auf 1
                streak = (row["streak"] + 1) if (row and last == today - timedelta(days=1)) else 1
                best = max(streak, row["best_streak"] if row else 0)
                total = (row["total_claims"] if row else 0) + 1
                bonus = min(DISCORD_DAILY_STREAK_XP * (streak - 1), DISCORD_DAILY_STREAK_XP * 14)
                gain = DISCORD_DAILY_XP + bonus
                conn.execute(
                    "INSERT INTO discord_daily (guild_id,user_id,last_claim,streak,best_streak,total_claims) "
                    "VALUES (?,?,?,?,?,?) "
                    # v4.2-W143: ON CONFLICT ist SQLite — auf MariaDB fiel der
                    # Tagesbonus sonst still aus (nc/sqldialekt.py).
                    + _nc_sqldialekt.bei_konflikt(
                        DB_BACKEND, "guild_id,user_id",
                        ["last_claim=excluded.last_claim", "streak=excluded.streak",
                         "best_streak=excluded.best_streak",
                         "total_claims=excluded.total_claims"]),
                    (inter.guild_id, inter.user.id, today.isoformat(), streak, best, total))
                xprow = conn.execute("SELECT xp, level FROM discord_xp WHERE guild_id=? AND user_id=?",
                                     (inter.guild_id, inter.user.id)).fetchone()
                oldlvl = xprow["level"] if xprow else 0
                newxp = (xprow["xp"] if xprow else 0) + gain
                newlvl = _nc_rang.xp_zu_level(newxp)
                nowiso = datetime.now(timezone.utc).isoformat()
                if xprow:
                    conn.execute("UPDATE discord_xp SET xp=?, level=?, last_ts=? WHERE guild_id=? AND user_id=?",
                                 (newxp, newlvl, nowiso, inter.guild_id, inter.user.id))
                else:
                    conn.execute("INSERT INTO discord_xp (guild_id,user_id,xp,level,last_ts) VALUES (?,?,?,?,?)",
                                 (inter.guild_id, inter.user.id, newxp, newlvl, nowiso))
                conn.commit()
                return streak, best, total, gain, bonus, oldlvl, newlvl

            streak, best, total, gain, bonus, oldlvl, newlvl = await db_async(_buchen)
            fire = "🔥" * min(streak, 7)
            await inter.response.send_message(
                _nc_i18n.t("🎁 **+{gain} XP** abgeholt!", gain=gain) + f"  {fire}\n"
                + _nc_i18n.t("Streak: **{n} Tage** (Bonus +{bonus}) · Bestwert {best} · insgesamt {total}× abgeholt",
                             n=streak, bonus=bonus, best=best, total=total),
                ephemeral=True)
            if newlvl > oldlvl:
                # v4.2-W175: _on_level_up erwartet eine Nachricht (author,
                # guild, channel) — eine Interaction hat `user`, nicht
                # `author`. _on_level_up faengt selbst und meldet laut.
                await _on_level_up(types.SimpleNamespace(
                    author=inter.user, guild=inter.guild, channel=inter.channel), newlvl)
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
        finally:
            _DAILY_LAEUFT.discard(wer)


def _reg_profil(tree):
    """Profilkarte.

    v4.2-W72: aus _reg_daily_profil herausgeteilt. Nicht aus Ordnungsliebe: die
    Sammelfunktion war mit ueber 100 Zeilen selbst wieder ein Fall fuer
    tools/monolith.py, und die Sperre hat das gemeldet.
    """
    @tree.command(name="profile", description=_nc_i18n.t("Dein Community-Profil: Level, Rang, Streak, Rang-Platz"))
    async def _c_profile(inter, member: discord.Member = None):
        try:
            target = member or inter.user
            with db_conn() as conn:
                xr = conn.execute("SELECT xp, level FROM discord_xp WHERE guild_id=? AND user_id=?",
                                  (inter.guild_id, target.id)).fetchone()
                dr = conn.execute("SELECT streak, best_streak, total_claims FROM discord_daily "
                                  "WHERE guild_id=? AND user_id=?", (inter.guild_id, target.id)).fetchone()
                xp = xr["xp"] if xr else 0
                place = conn.execute("SELECT COUNT(*)+1 AS p FROM discord_xp WHERE guild_id=? AND xp>?",
                                     (inter.guild_id, xp)).fetchone()["p"]
                total_members = conn.execute("SELECT COUNT(*) AS c FROM discord_xp WHERE guild_id=?",
                                             (inter.guild_id,)).fetchone()["c"]
            lvl = _nc_rang.xp_zu_level(xp)
            need = _nc_rang.xp_fuer_level(lvl + 1)
            prev = _nc_rang.xp_fuer_level(lvl)
            pct = int(100 * (xp - prev) / max(1, need - prev))
            bar = "█" * (pct // 10) + "░" * (10 - pct // 10)
            emb = discord.Embed(title=f"🦇 {target.display_name}", color=0x00ff9c)
            emb.add_field(name="Level", value=f"**{lvl}** · {_nc_rang.rang_fuer_level(lvl) or 'GHOST'}", inline=True)
            # v5.23-W11: ohne XP-Zeile stand hier „#3 / 2“ — ein Platz hinter
            # der Zahl aller Plaetze.
            emb.add_field(name=_nc_i18n.t("Rang-Platz"), value=(f"#{place} / {total_members}" if xr
                                                    else "— " + _nc_i18n.t("Noch keine XP")), inline=True)
            emb.add_field(name="XP", value=f"{xp}", inline=True)
            emb.add_field(name=_nc_i18n.t("Fortschritt"), value=f"`{bar}` {pct}%  ({xp}/{need})", inline=False)
            if dr:
                emb.add_field(name="Daily-Streak", value="🔥 " + _nc_i18n.t("{n} Tage (Bestwert {best})", n=dr["streak"], best=dr["best_streak"]), inline=True)
            if target.display_avatar:
                emb.set_thumbnail(url=target.display_avatar.url)
            await inter.response.send_message(embed=emb)
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)


def _reg_frage(tree):
    """AZRAEL-Fragen.

    v4.2-W72: aus _discord_run_once herausgeloest. Diese Befehle brauchen
    von dort nichts ausser `tree` — gemessen, nicht angenommen.
    """
    @tree.command(name="ask", description=_nc_i18n.t("AZRAEL etwas fragen — der KI-Community-Assistent"))
    async def _c_ask(inter, frage: str):
        await inter.response.defer()
        try:
            # Live-Kontext mitgeben, damit AZRAEL community-bewusst antwortet
            ctx = ""
            try:
                with db_conn() as conn:
                    live = [r["username"] for r in conn.execute(
                        "SELECT username FROM trackings WHERE last_live=1 LIMIT 20").fetchall()
                            if not _nc_raumsperre.privat(r["username"])][:5]
                if live:
                    ctx = "Gerade live: " + ", ".join("@" + u for u in live) + ". "
            except Exception:
                pass
            txt, err = await azrael_chat(
                "Discord-Community-Frage",
                f"{inter.user.display_name} fragt: {frage}", links=True,
                extra_system=(ctx + "Du bist AZRAEL, der KI-Community-Assistent dieses "
                              "TikTok-Restream-Servers. Antworte hilfreich, freundlich, kurz "
                              "(max 4 Sätze), auf Deutsch. Kennst du etwas nicht, sag es ehrlich."))
            if err or not txt:
                await inter.followup.send(_nc_i18n.t("⚠ AZRAEL konnte nicht antworten ({grund}).", grund=err or 'leer'))
                return
            emb = discord.Embed(description=txt[:3900], color=0x00e5ff)
            emb.set_author(name="🦇 AZRAEL")
            emb.set_footer(text=_nc_i18n.t("gefragt von {name}", name=inter.user.display_name))
            await inter.followup.send(embed=emb)
        except Exception as e:
            await inter.followup.send(_nc_i18n.t("Fehler: {grund}", grund=e))


def _reg_events(tree):
    """Community-Termine ankuendigen und auflisten.

    v5.23-W11: abgeteilt von `_reg_frage_events` — mit den Pruefungen dieser Welle
    lag die Sammelfunktion ueber 100 Zeilen, und sie darf nicht der
    naechste Riese werden (W72). Braucht nichts ausser `tree`.
    """
    @tree.command(name="event", description=_nc_i18n.t("Community-Event ankündigen (Admin) — mit Countdown"))
    async def _c_event(inter, titel: str, wann: str, beschreibung: str = ""):
        if not await _guard(inter):
            return
        try:
            # v5.23-W11: Zeit UND Text pruefen, bevor gespeichert wird. Vorher
            # stand ein Event von gestern fuer immer unter „Kommende Events“,
            # „+99999999999d“ kam als OverflowError zurueck, und ein Titel
            # ueber 256 Zeichen scheiterte erst NACH dem INSERT — der Admin las
            # „Fehler“ und legte das Event ein zweites Mal an.
            try:
                when = _nc_eingabe.event_zeit(wann)
                titel, beschreibung = _nc_eingabe.event_text(titel, beschreibung)
            except _nc_eingabe.Ungueltig as e:
                await inter.response.send_message(_eingabe_satz(e.grund), ephemeral=True)
                return
            with db_conn() as conn:
                conn.execute("INSERT INTO community_events (guild_id,title,description,starts_at,"
                             "created_by,created_at) VALUES (?,?,?,?,?,?)",
                             (inter.guild_id, titel, beschreibung, when.isoformat(),
                              inter.user.id, datetime.now(timezone.utc).isoformat()))
            ts = int(when.timestamp())
            emb = discord.Embed(title=f"📅 {titel}", description=beschreibung or None, color=0xffb000)
            emb.add_field(name=_nc_i18n.t("Wann"), value=f"<t:{ts}:F>  ·  <t:{ts}:R>", inline=False)
            emb.set_footer(text=_nc_i18n.t("angekündigt von {name}", name=inter.user.display_name))
            ev_ch = discord.utils.get(inter.guild.text_channels, name=DISCORD_EVENTS_CHANNEL)
            if ev_ch:
                try:
                    await ev_ch.send(content="@here " + _nc_i18n.t("📢 Neues Event!"), embed=emb, allowed_mentions=discord.AllowedMentions(everyone=True))   # DC-2: gewollt
                except Exception as e:
                    # v5.23-W11: das Event ist gespeichert — ein „Fehler“ hier
                    # liess es wie nicht angelegt aussehen. Hier zeigen statt dort.
                    await inter.response.send_message(_nc_i18n.t(
                        "✅ Event gespeichert — in #{k} ließ es sich nicht posten ({e}), deshalb hier:").format(
                            k=DISCORD_EVENTS_CHANNEL, e=_nc_eingabe.kuerzen(e, 120)), embed=emb)
                    return
                await inter.response.send_message(_nc_i18n.t("✅ Event in #{kanal} angekündigt.", kanal=DISCORD_EVENTS_CHANNEL), ephemeral=True)
            else:
                await inter.response.send_message(embed=emb)
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="events", description=_nc_i18n.t("Kommende Community-Events anzeigen"))
    async def _c_events(inter):
        try:
            with db_conn() as conn:
                rows = conn.execute("SELECT title, description, starts_at FROM community_events "
                                    "WHERE guild_id=? AND done=0 ORDER BY starts_at, id LIMIT 10",
                                    (inter.guild_id,)).fetchall()
            if not rows:
                await inter.response.send_message(_nc_i18n.t("📭 Keine kommenden Events. Admins: `/event`."), ephemeral=True)
                return
            emb = discord.Embed(title=_nc_i18n.t("📅 Kommende Events"), color=0xffb000)
            for r in rows:
                try:
                    ts = int(datetime.fromisoformat(r["starts_at"]).timestamp())
                    when = f"<t:{ts}:R> · <t:{ts}:f>"
                except Exception:
                    when = r["starts_at"]
                # v5.23-W11: ein leerer Titel (Altbestand) und zehn lange
                # Beschreibungen (10 x 620 > 6000) brachen /events fuer alle.
                emb.add_field(name=_nc_eingabe.kuerzen(r["title"] or "—", _nc_eingabe.EVENT_TITEL_MAX),
                              value=_nc_eingabe.kuerzen(r["description"] or "", _nc_eingabe.EVENT_FELD_TEXT)
                              + f"\n{when}", inline=False)
            await inter.response.send_message(embed=emb)
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)


def _reg_spenden(tree):
    """v4.2-W172: /spenden — fuer jedes Servermitglied, nur Oeffentliches wie
    auf der Website. Eigene Funktion: _reg_betrieb stand an der 100er-Grenze."""
    @tree.command(name="spenden", description=_nc_i18n.t("Projekt unterstützen: PayPal und Krypto-Adressen"))
    async def _c_spenden(inter):
        # v4.2-W173: der Text liest den Spendenstand aus der Datenbank — neben dem Loop.
        _text = await asyncio.to_thread(_nc_spendeninfo.text, "md", _nc_i18n.t)
        await inter.response.send_message(_text, suppress_embeds=True)


def _reg_betrieb(tree):
    """Betriebsauskunft, Clips und Hilfe.

    v4.2-W72: aus _discord_run_once herausgeloest. Diese Befehle brauchen
    von dort nichts ausser `tree` — gemessen, nicht angenommen.
    """
    # ───────── BOT-STEUERUNG: recstatus (track/untrack/tracklist/ai existieren bereits oben) ─────────
    @tree.command(name="recstatus", description=_nc_i18n.t("Aktuell laufende Aufnahmen"))
    async def _c_recstatus(inter):
        try:
            with db_conn() as conn:
                rows = conn.execute("SELECT username, output_file FROM trackings WHERE recording=1 "
                                    "ORDER BY username").fetchall()
            rows = [r for r in rows if not _nc_raumsperre.privat_datei(r["output_file"])]
            if not rows:
                await inter.response.send_message(_nc_i18n.t("⚫ Keine aktiven Aufnahmen."), ephemeral=True); return
            lines = [f"🔴 @{r['username']}" + (f" — `{os.path.basename(r['output_file'])}`" if r["output_file"] else "") for r in rows]
            await inter.response.send_message("**" + _nc_i18n.t("Aktive Aufnahmen") + f" ({len(rows)})**\n" + "\n".join(lines[:40]))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="livenow", description=_nc_i18n.t("Welche getrackten User sind gerade live"))
    async def _c_livenow(inter):
        try:
            with db_conn() as conn:
                rows = conn.execute("SELECT username, recording FROM trackings WHERE last_live=1 "
                                    "ORDER BY username").fetchall()
            rows = [r for r in rows if not _nc_raumsperre.privat(r["username"])]
            if not rows:
                await inter.response.send_message(_nc_i18n.t("⚫ Gerade niemand live."), ephemeral=True); return
            lines = [("🔴 REC " if r["recording"] else "🟢 LIVE ") + f"@{r['username']}" for r in rows]
            await inter.response.send_message("**" + _nc_i18n.t("Live jetzt") + f" ({len(rows)})**\n" + "\n".join(lines[:40]))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="clips", description=_nc_i18n.t("Letzte Highlight-Clips eines Users"))
    @app_commands.describe(username="TikTok-Username")
    async def _c_clips(inter, username: str):
        # v5.23-W11: hier stand `slug(username) in name`. Der Slug macht aus
        # „.“ und „_“ einen Bindestrich, der Clip-Dateiname einen Unterstrich
        # — fuer jeden Namen mit Punkt oder Unterstrich fand /clips nie etwas,
        # und „/clips max“ zeigte die Clips von „maxi“. Jetzt dieselbe Regel,
        # mit der clip_moment die Datei benennt (nc.discordeingabe).
        u = _nc_textutil.clean_username(username)
        if not _nc_textutil.is_valid_tiktok_username(u):
            await inter.response.send_message(_name_ungueltig(), ephemeral=True)
            return
        try:
            if not os.path.isdir(CLIP_DIR):
                await inter.response.send_message(_nc_i18n.t("Keine Clips vorhanden."), ephemeral=True); return
            files = [f for f in os.listdir(CLIP_DIR) if _nc_eingabe.clip_gehoert(f, u)]
            files.sort(key=lambda f: os.path.getmtime(os.path.join(CLIP_DIR, f)), reverse=True)
            if not files:
                await inter.response.send_message(_nc_i18n.t("Keine Clips für @{user}.", user=u), ephemeral=True); return
            lines = [f"• `{f}` ({os.path.getsize(os.path.join(CLIP_DIR, f)) // 1048576} MB)" for f in files[:10]]
            await inter.response.send_message(f"**Clips @{u} ({len(files)})**\n" + "\n".join(lines))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="post_test", description=_nc_i18n.t("Test: Nachricht in den Channel eines getrackten Users posten"))
    @app_commands.describe(username="TikTok-Username")
    async def _c_post_test(inter, username: str):
        if not await _guard(inter):
            return
        u = _nc_textutil.clean_username(username)
        if not _nc_textutil.is_valid_tiktok_username(u):
            await inter.response.send_message(_name_ungueltig(), ephemeral=True)
            return
        # v5.23-W11: die Antwort lautete „gesendet (falls der Kanal existiert)“
        # — der Bot wusste es nicht und sagte trotzdem „gesendet“. Ob es
        # #live-feed hier gibt, laesst sich vorher nachsehen.
        if discord.utils.get(inter.guild.text_channels, name="live-feed") is None:
            # Markup ausserhalb von t(): ein Literal mit Backticks nimmt der
            # Extraktor nicht in den Katalog, der Satz bliebe englisch deutsch.
            await inter.response.send_message("ℹ " + _nc_i18n.t(
                "Auf diesem Server gibt es keinen Kanal {k} — {c} legt ihn an.").format(
                    k="`#live-feed`", c="`/setup_community`"), ephemeral=True)
            return
        await inter.response.defer(ephemeral=True)
        try:
            # v4.2-W168: es gibt keinen #{slug}-clips mehr — der Test geht in #live-feed.
            await _discord_post_user(u, f"✅ Test-Post für **@{u}** — der Feed funktioniert.", feed="live-feed")
            await inter.followup.send(_nc_i18n.t("Test-Nachricht geschickt an {k}.").format(
                k="`#live-feed`"), ephemeral=True)
        except Exception as e:
            await inter.followup.send(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="help", description=_nc_i18n.t("Alle Bot-Befehle anzeigen"))
    async def _c_help(inter):
        # v4.2-W109: gebaut aus nc/befehle.py. Der handgeschriebene Absatz,
        # der hier stand, nannte 27 von 45 Befehlen — die sys_*-Befehle kein
        # einziges Mal. Wer kein Admin ist, sieht nur, was er benutzen darf.
        await inter.response.send_message(
            "**🦇 Azrael Sentinel — " + _nc_i18n.t("Verfügbare Befehle") + "**\n" +
            _nc_befehle.hilfe_text(_nc_befehle.DC, _nc_i18n.t,
                                   ist_betreiber=_is_admin(inter)),
            ephemeral=True)


def _reg_folgen(tree):
    """Live-Pings abonnieren und abbestellen.

    v5.23-W11: abgeteilt von `_reg_betrieb` — mit den Pruefungen dieser Welle
    lag die Sammelfunktion ueber 100 Zeilen, und sie darf nicht der
    naechste Riese werden (W72). Braucht nichts ausser `tree`.
    """
    @tree.command(name="follow", description=_nc_i18n.t("Bei Live-Gang eines Streamers gepingt werden"))
    @app_commands.describe(username="TikTok-Username")
    async def _c_follow(inter, username: str):
        u = _nc_textutil.clean_username(username)
        rname = f"🔔 {_nc_rang.slug(u)}"
        try:
            if not await _follow_erlaubt(inter, u):     # DC-3
                return
            role = discord.utils.get(inter.guild.roles, name=rname)
            if role is None:
                role = await inter.guild.create_role(name=rname, mentionable=True,
                                                     colour=discord.Colour(0x00e5ff), reason="Streamer-Notify")
            await inter.user.add_roles(role, reason="follow")
            await inter.response.send_message(_nc_i18n.t("🔔 Du wirst gepingt wenn **@{user}** live geht.", user=u), ephemeral=True)
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="unfollow", description=_nc_i18n.t("Live-Pings für einen Streamer abbestellen"))
    @app_commands.describe(username="TikTok-Username")
    async def _c_unfollow(inter, username: str):
        u = _nc_textutil.clean_username(username)
        zeig = _nc_eingabe.kuerzen(u, _nc_eingabe.NAME_ECHO)
        try:
            role = discord.utils.get(inter.guild.roles, name=f"🔔 {_nc_rang.slug(u)}")
            if not (role and role in inter.user.roles):
                # v5.23-W11: „Keine Live-Pings mehr“ auch dann, wenn nie welche kamen.
                await inter.response.send_message(_nc_i18n.t(
                    "ℹ Du folgst @{u} nicht — es gibt nichts abzubestellen.").format(u=zeig),
                    ephemeral=True)
                return
            await inter.user.remove_roles(role, reason="unfollow")
            await inter.response.send_message(_nc_i18n.t("🔕 Keine Live-Pings mehr für **@{user}**.", user=zeig), ephemeral=True)
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)


def _reg_streamer(tree):
    """Streamer-Zahlen und Rangliste.

    v4.2-W72: aus _discord_run_once herausgeloest. Diese Befehle brauchen
    von dort nichts ausser `tree` — gemessen, nicht angenommen.
    """
    @tree.command(name="stats", description=_nc_i18n.t("Statistik zu einem getrackten Streamer"))
    @app_commands.describe(username="TikTok-Username")
    async def _c_stats(inter, username: str):
        # v5.23-W11: dieselbe Pruefung wie /track. Vorher nahm /stats jeden
        # Text — „@everyone“ bekam eine Statistik, 2000 Zeichen ein „Fehler: 400“.
        u = _nc_textutil.clean_username(username)
        if not _nc_textutil.is_valid_tiktok_username(u):
            await inter.response.send_message(_name_ungueltig(), ephemeral=True)
            return
        try:
            with db_conn() as conn:
                rc = conn.execute("SELECT COUNT(*) AS n, MAX(created_at) AS last FROM recordings WHERE username=?", (u,)).fetchone()
                snap = conn.execute("SELECT follower_count, heart_count, video_count FROM profile_snapshots "
                                    "WHERE username=? ORDER BY captured_at DESC LIMIT 1", (u,)).fetchone()
                live = conn.execute("SELECT last_live, recording FROM trackings WHERE username=? LIMIT 1", (u,)).fetchone()
            if _nc_raumsperre.privat(u):
                live = None
            n = rc["n"] if rc else 0
            last = _nc_ortszeit.tag(rc["last"]) if rc and rc["last"] else "—"
            status = "🔴 REC" if (live and live["recording"]) else ("🟢 LIVE" if (live and live["last_live"]) else "⚫ offline")
            lines = [f"📊 **@{u}** · {status}", f"🎬 Aufnahmen: **{n}**" + (f" (letzte {last})" if n else "")]
            if snap:
                if snap["follower_count"] is not None: lines.append(f"👥 Follower: **{snap['follower_count']:,}**")
                if snap["heart_count"] is not None: lines.append(f"❤️ Herzen: **{snap['heart_count']:,}**")
                if snap["video_count"] is not None: lines.append(f"🎥 Videos: **{snap['video_count']:,}**")
            await inter.response.send_message(_nc_i18n.t("\n".join(lines)))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="topstreamers", description=_nc_i18n.t("Rangliste der Streamer nach Aufnahmen"))
    async def _c_topstreamers(inter):
        try:
            with db_conn() as conn:
                rows = conn.execute("SELECT username, COUNT(*) AS n FROM recordings "
                                    "GROUP BY username ORDER BY n DESC, username LIMIT 10").fetchall()
            if not rows:
                await inter.response.send_message(_nc_i18n.t("Noch keine Aufnahmen."), ephemeral=True); return
            medals = ["🥇", "🥈", "🥉"] + ["🔹"] * 7
            lines = [f"{medals[i]} **@{r['username']}** — {r['n']} " + _nc_i18n.t("Aufnahmen") for i, r in enumerate(rows)]
            await inter.response.send_message("🏆 **Top-Streamer**\n" + "\n".join(lines))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)


def _reg_verwarnungen(tree):
    """Verwarnungen: warn, warnings, clearwarns.

    v5.23-W11: abgeteilt von `_reg_streamer` — mit den Pruefungen dieser Welle
    lag die Sammelfunktion ueber 100 Zeilen, und sie darf nicht der
    naechste Riese werden (W72). Braucht nichts ausser `tree`.
    """
    @tree.command(name="warn", description=_nc_i18n.t("Mitglied verwarnen (eskaliert ab 3 Verwarnungen zu Timeout)"))
    @app_commands.describe(member="Mitglied", reason="Grund")
    async def _c_warn(inter, member: discord.Member, reason: str = "kein Grund"):
        if not await _guard(inter):
            return
        try:
            # DC-1: ab der 3. Verwarnung folgt ein Timeout mit Bot-Rechten.
            if not await _rang_pruefen(inter, ziel=member):
                return
            # v5.23-W11: gekuerzt GESPEICHERT. Ein Grund mit 5000 Zeichen machte
            # /warnings fuer dieses Mitglied dauerhaft unbrauchbar — die Liste
            # lag ueber Discords 2000 Zeichen, bis jemand /clearwarns rief.
            reason = _nc_eingabe.grund(reason, "kein Grund")
            with db_conn() as conn:
                conn.execute("INSERT INTO discord_warns (guild_id, user_id, moderator, reason, created_at) "
                             "VALUES (?,?,?,?,?)",
                             (inter.guild_id, member.id, str(inter.user), reason, datetime.now(timezone.utc).isoformat()))
                n = conn.execute("SELECT COUNT(*) AS c FROM discord_warns WHERE guild_id=? AND user_id=?",
                                 (inter.guild_id, member.id)).fetchone()["c"]
            msg = f"⚠️ {member.mention} verwarnt ({n}. Verwarnung) — " + reason
            if n >= 3:
                try:
                    until = datetime.now(timezone.utc) + timedelta(minutes=DISCORD_WARN_TIMEOUT_MIN)
                    await member.timeout(until, reason=f"{n} Verwarnungen")
                    msg += f"\n⏳ Timeout {DISCORD_WARN_TIMEOUT_MIN}min (ab 3. Verwarnung)."
                except Exception as e:
                    # v5.23-W11: stand auf `pass` — ohne „Mitglieder moderieren“
                    # blieb die Eskalation aus, und die Antwort schwieg darueber.
                    msg += "\n" + _nc_i18n.t("⚠ Timeout nicht möglich ({e}) — braucht der Bot „Mitglieder moderieren“?").format(
                        e=_nc_eingabe.kuerzen(e, 120))
            # DC-2: der Verwarnte soll es sehen — nur er, nicht was im Grund steht.
            await inter.response.send_message(_nc_i18n.t(msg),
                                              allowed_mentions=discord.AllowedMentions(users=[member]))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="warnings", description=_nc_i18n.t("Verwarnungen eines Mitglieds anzeigen"))
    @app_commands.describe(member="Mitglied")
    async def _c_warnings(inter, member: discord.Member):
        try:
            with db_conn() as conn:
                rows = conn.execute("SELECT reason, moderator, created_at FROM discord_warns "
                                    "WHERE guild_id=? AND user_id=? ORDER BY id DESC LIMIT 15",
                                    (inter.guild_id, member.id)).fetchall()
            if not rows:
                await inter.response.send_message(_nc_i18n.t("{mitglied} hat keine Verwarnungen.", mitglied=member.display_name), ephemeral=True); return
            # v5.23-W11: Altbestand kann Gruende mit tausenden Zeichen tragen —
            # gekuerzt und begrenzt, sonst lehnt Discord die ganze Liste ab.
            lines = [f"• {_nc_ortszeit.tag(r['created_at'] or '')} — "
                     f"{_nc_eingabe.kuerzen(r['reason'], _nc_eingabe.GRUND_ECHO)} "
                     f"_(von {_nc_eingabe.kuerzen(r['moderator'], 60)})_" for r in rows]
            await inter.response.send_message(_nc_eingabe.zeilen(
                f"⚠️ **{member.display_name}** ({len(rows)})", lines,
                _nc_i18n.t("… und {n} weitere")), ephemeral=True)
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)
    @tree.command(name="clearwarns", description=_nc_i18n.t("Alle Verwarnungen eines Mitglieds löschen"))
    @app_commands.describe(member="Mitglied")
    async def _c_clearwarns(inter, member: discord.Member):
        if not await _guard(inter):
            return
        try:
            with db_conn() as conn:
                weg = conn.execute("DELETE FROM discord_warns WHERE guild_id=? AND user_id=?",
                                   (inter.guild_id, member.id)).rowcount
            if not weg:     # v5.23-W11: „gelöscht“ auch dann, wenn es nichts gab
                await inter.response.send_message(_nc_i18n.t("ℹ {m} hatte keine Verwarnungen.").format(
                    m=member.mention), ephemeral=True)
                return
            await inter.response.send_message(_nc_i18n.t("🧹 {n} Verwarnung(en) von {m} gelöscht.").format(
                n=weg, m=member.mention))
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)


def _reg_system(tree):
    """Systembefehle und Streamer-Kompaktkarte.

    v4.2-W72: aus _discord_run_once herausgeloest. Diese Befehle brauchen
    von dort nichts ausser `tree` — gemessen, nicht angenommen.
    """
    # v4.2-W109: /sys_unpause und /sys_report standen hier als eigene Kopien.
    # /report war woertlich der Rumpf des Telegram-Handlers (laut Docstring
    # „identisch"), /unpause gab es nur hier. Beide laufen jetzt als /report
    # und /unpause ueber den Telegram-Handler — eine Logik, siehe nc/befehle.py.
    # =================== ENDE V37-W-PAR ======================================

    @tree.command(name="streaminfo", description=_nc_i18n.t("Kompakt-Karte eines Streamers: Aktivität, Aufnahmen, Follower-Trend"))
    @app_commands.describe(username="TikTok-Username")
    async def _c_streaminfo(inter, username: str):
        # v5.23-W11: ein Name mit Leerzeichen ergab eine Embed-Adresse, die
        # Discord ablehnt, ein langer einen Titel ueber 256 Zeichen.
        u = _nc_textutil.clean_username(username)
        if not _nc_textutil.is_valid_tiktok_username(u):
            await inter.response.send_message(_name_ungueltig(), ephemeral=True)
            return
        try:
            with db_conn() as conn:
                agg = conn.execute("SELECT COUNT(*) AS n, MAX(created_at) AS last, "
                                   "AVG(duration_secs) AS avgd FROM recordings WHERE username=?",
                                   (u,)).fetchone()
                month_ago = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
                snaps = conn.execute("SELECT follower_count, captured_at FROM profile_snapshots "
                                     "WHERE username=? AND captured_at >= ? ORDER BY captured_at",
                                     (u, month_ago)).fetchall()
                is_live = conn.execute("SELECT COUNT(*) AS c FROM trackings WHERE username=? AND last_live=1",
                                       (u,)).fetchone()["c"] > 0 and not _nc_raumsperre.privat(u)
            emb = discord.Embed(title=f"📊 @{u}",
                                url=f"https://www.tiktok.com/@{u}",
                                colour=discord.Colour(0xFF2E88 if is_live else 0x00E5FF))
            emb.add_field(name="Status", value=("🔴 LIVE" if is_live else "⚫ offline"), inline=True)
            emb.add_field(name=_nc_i18n.t("Aufnahmen"), value=str(agg["n"] if agg else 0), inline=True)
            if agg and agg["avgd"]:
                emb.add_field(name=_nc_i18n.t("Ø Dauer"), value=f"{int(agg['avgd'] // 60)} min", inline=True)
            if agg and agg["last"]:
                emb.add_field(name=_nc_i18n.t("Zuletzt gesehen"), value=_nc_ortszeit.text(agg["last"]), inline=True)
            if len(snaps) >= 2 and snaps[0]["follower_count"] and snaps[-1]["follower_count"]:
                diff = int(snaps[-1]["follower_count"]) - int(snaps[0]["follower_count"])
                emb.add_field(name="Follower 30d",
                              value=f"{snaps[-1]['follower_count']:,} ({'+' if diff >= 0 else ''}{diff:,})".replace(",", "."),
                              inline=True)
            emb.set_footer(text="Azrael Sentinel")
            emb.timestamp = datetime.now(timezone.utc)
            await inter.response.send_message(embed=emb)
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)


def _dc_client():
    """Der AKTUELL verbundene Discord-Client, oder None.

    v4.2-W77 — und das ist eine VERHALTENSAENDERUNG, keine Verschiebung.

    Die Hintergrund-Schleifen (Liveboard, Wochen-Digest, Clip der Woche)
    starten laut B120 EINMALIG ueber alle Sitzungen hinweg; der Guard
    `_DISCORD_BGTASKS_STARTED` sorgt dafuer, weil sonst nach n Reconnects n
    parallele Schleifen liefen. Sie hielten dabei aber den `client` aus der
    ERSTEN Sitzung fest — als Closure-Variable.

    Nach einem Reconnect ist das ein totes Objekt: discord.Client.close()
    schliesst die HTTP-Sitzung (`self.http.close()`), und jeder Aufruf
    darueber scheitert. Die Schleifen liefen also weiter und griffen ins
    Leere. Es ist derselbe Fehler, den B120 fuer den GUARD behoben hat und
    fuer die Client-Referenz stehen liess.

    nc.discordstate.CLIENT ist genau dafuer da; sein Docstring sagt es
    woertlich: „Register statt Modul-Global, weil der Bot ihn NEU BINDET
    (bei Reconnect und beim Aufraeumen) — ein direkter Alias zeigte danach
    auf den alten Client."
    """
    return _nc_discordstate.CLIENT["obj"]


def _dc_offen() -> bool:
    """Laeuft gerade ein verbundener Client? -> bool

    Fuer die Schleifenbedingung der Dauerlaeufer. `_dc_client().is_closed()`
    allein reicht NICHT: beim Aufraeumen setzt der Supervisor
    CLIENT["obj"] = None, und genau in diesem Fenster waere das ein
    AttributeError auf None — in einer Endlosschleife, die niemand beobachtet.
    """
    c = _dc_client()
    return c is not None and not c.is_closed()


# v5.11.4 (DC-5): so oft schaut eine wartende Hintergrundschleife nach, ob
# wieder ein Client verbunden ist. Kurz gegen das Neustart-Fenster des
# Supervisors (5–300 s), lang genug, um nicht zu kreiseln.
DC_WARTE_TAKT_S = 15


def _dc_bereit() -> bool:
    """Verbunden UND bereit (on_ready durch)? Vorher liefern get_channel und
       guilds leere Ergebnisse, und eine Schleife, die dann arbeitet, haelt
       "keinen Kanal" fuer den Zustand statt fuer den Anlauf."""
    # Kein await dazwischen: der Supervisor kann CLIENT["obj"] nicht zwischen
    # den beiden Aufrufen auf None setzen.
    return _dc_offen() and bool(_dc_client().is_ready())


async def _dc_warten():
    """v5.11.4 (DC-5): warten, bis wieder ein bereiter Client da ist.

    Die Dauerlaeufer hatten `while _dc_offen():` als Schleifenkopf. Im
    Neustart-Fenster des Supervisors (CLIENT["obj"] = None, 5–300 s) war die
    Bedingung falsch, die Schleife endete STILL — und weil
    `_DISCORD_BGTASKS_STARTED` gesetzt bleibt (B120: sonst liefen nach n
    Reconnects n Schleifen), startete sie nie wieder. Liveboard, Wochen-
    Digest, Clip der Woche und Bereichs-Abgleich hoerten nach dem ersten
    Reconnect einfach auf. Warten statt Enden; `_error_channel_loop` und
    `_community_events_loop` machten es mit `while True` schon richtig."""
    while not _dc_bereit():
        await asyncio.sleep(DC_WARTE_TAKT_S)


# ---------------------------------------------------------------------------
# v4.2-W77: Diese drei brauchten von _discord_run_once nur noch die
# Sitzungs-Zwischenspeicher — und die stehen seit dieser Welle oben.
# Damit gehen sie unveraendert heraus, ohne einen einzigen Parameter.
# ---------------------------------------------------------------------------

async def _award_xp(message):
    uid = message.author.id
    now = _time_mod.monotonic()
    if now - _xp_cool.get(uid, _nc_meldetakt.NIE) < 60:
        return
    _xp_cool[uid] = now
    gain = 15 + int(now) % 11               # 15–25 XP
    # F84: Doppelte XP solange irgendein getrackter Stream live ist —
    # zieht Leute genau dann in den Chat. Live-Status 30s gecacht
    # (kein DB-Hit pro Message).
    if DISCORD_XP_LIVE_BOOST > 1:
        try:
            c = getattr(_award_xp, "_live_cache", None)
            if not c or now - c[0] > 30:
                # v4.1-W29: NEBEN dem Loop. Diese Funktion laeuft bei
                # JEDER Discord-Nachricht; der 30-s-Cache daempft die
                # Zahl der Abfragen, nicht ihre Blockade.
                n = await db_async(lambda cn: cn.execute(
                    "SELECT COUNT(*) AS c FROM trackings WHERE last_live=1").fetchone()["c"])
                c = (now, n > 0)
                _award_xp._live_cache = c
            if c[1]:
                gain *= DISCORD_XP_LIVE_BOOST
        except Exception:
            pass
    try:
        # v4.1-W29: NEBEN dem Loop. Lesen und Schreiben bleiben in EINER
        # Transaktion — sonst koennten zwei Nachrichten desselben Nutzers
        # denselben Stand lesen und einer der beiden XP-Gewinne ginge
        # verloren. Der 60-s-Cooldown oben macht das unwahrscheinlich,
        # aber nicht unmoeglich.
        def _buchen(conn):
            row = conn.execute("SELECT xp, level FROM discord_xp WHERE guild_id=? AND user_id=?",
                               (message.guild.id, uid)).fetchone()
            oldlvl = row["level"] if row else 0
            newxp = (row["xp"] if row else 0) + gain
            newlvl = _nc_rang.xp_zu_level(newxp)
            nowiso = datetime.now(timezone.utc).isoformat()
            if row:
                conn.execute("UPDATE discord_xp SET xp=?, level=?, last_ts=? WHERE guild_id=? AND user_id=?",
                             (newxp, newlvl, nowiso, message.guild.id, uid))
            else:
                conn.execute("INSERT INTO discord_xp (guild_id, user_id, xp, level, last_ts) VALUES (?,?,?,?,?)",
                             (message.guild.id, uid, newxp, newlvl, nowiso))
            conn.commit()
            return oldlvl, newlvl

        oldlvl, newlvl = await db_async(_buchen)
        if newlvl > oldlvl:
            await _on_level_up(message, newlvl)
    except Exception as e:
        log.debug("Discord XP-Update: %s", e)


async def _discord_ai_automod(message) -> bool:
    c = (message.content or "").strip()
    if len(c) < 12 or c.startswith(("/", "!")):
        return False
    if {r.name for r in getattr(message.author, "roles", [])} & {"👑 Owner", "🛡 Moderator"}:
        return False
    now = _time_mod.monotonic()
    if now - _dc_ai_last["ts"] < 3.0:               # max ~1 Klassifikation / 3s
        return False
    if len(_AI_CALL_TS) >= max(1, AZRAEL_MAX_CALLS_MIN):   # globales KI-Budget voll
        return False
    if _dc_ai_sema["obj"].locked():
        return False                                 # kein freier Slot → skip statt Stau
    _dc_ai_last["ts"] = now
    _KICK_MOD.stats["dc_seen"] = _KICK_MOD.stats.get("dc_seen", 0) + 1
    async with _dc_ai_sema["obj"]:
        cls = await _KICK_MOD._classify(c)
    if not cls or cls["toxic"] < float(_KICK_MOD.cfg.get("sensitivity", 0.85)):
        return False
    # Verstoß: löschen + eskalierender Timeout + Mod-Log (Discord + Dashboard)
    mins = _KICK_MOD._escalation_minutes(f"dc:{message.author.id}")
    acted, nein = [], []
    try:
        await message.delete(); acted.append("gelöscht")
    except Exception as e:
        nein.append("löschen: %s" % type(e).__name__)
    try:
        await message.author.timeout(timedelta(minutes=mins),
                                     reason=f"AZRAEL: Toxizität {cls['toxic']:.2f}")
        acted.append(f"Timeout {mins}min")
    except Exception as e:
        nein.append("Timeout: %s" % type(e).__name__)
    # v5.44: gezaehlt und als Auszeit gebucht wurde auch, was Discord abgelehnt
    # hatte (Recht fehlt, Rolle steht ueber dem Bot) — das Deck meldete dann
    # Auszeiten, die es nie gab.
    if nein:
        laut, weg = _nc_meldetakt.melden("dc-ki-mod", ", ".join(nein), _time_mod.monotonic())
        if laut:
            log.warning("Discord KI-Moderation greift nicht ganz (%s) — der Bot braucht dort "
                        "„Nachrichten verwalten“ und „Mitglieder im Timeout“, und seine Rolle "
                        "muss über der des Mitglieds stehen.%s",
                        ", ".join(nein), _nc_meldetakt.zusatz(weg))
    if acted:
        _KICK_MOD.stats["dc_moderated"] = _KICK_MOD.stats.get("dc_moderated", 0) + 1
    _modlog("timeout" if any(a.startswith("Timeout") for a in acted) else "flag", "ai-discord", c[:200],
            {"user": str(message.author), "toxic": round(cls["toxic"], 2), "min": mins,
             "platform": "discord"})
    try:
        mlog = discord.utils.get(message.guild.text_channels, name=DISCORD_MODLOG_CHANNEL)
        if mlog:
            await mlog.send(f"🦇 **AZRAEL KI-Mod** ({', '.join(acted) or 'nur geflaggt'}) · "
                            f"{message.author.mention} · Toxizität `{cls['toxic']:.2f}`\n"
                            f"`{c[:180]}`")
    except Exception:
        pass
    try:
        await _KICK_MOD._learn_from(c)               # neue Schimpfwörter → Review-Queue
    except Exception:
        pass
    return True


async def _discord_azrael_reply(message):
    """AZRAEL antwortet, wenn er im Discord direkt erwähnt wird — dieselbe
       eine KI-Identität wie im Kick-Chat/Overlay. 10s-Cooldown gegen Fluten."""
    now = _time_mod.monotonic()
    if now - _dc_reply_last["ts"] < 10:
        return
    _dc_reply_last["ts"] = now
    q = re.sub(r"<@!?\d+>", "", message.content or "").strip()[:600]
    if not q:
        return
    try:
        async with message.channel.typing():
            txt, err = await azrael_chat(
                "Discord-Chat",
                f"{message.author.display_name} schreibt im Discord: {q}", links=True,
                extra_system="Antworte kurz (max 3 Sätze), locker, deutsch.")
        if txt and not err:
            await message.reply(_nc_i18n.t(txt[:1900]), mention_author=False)
            _KICK_MOD.last_spoken = {"text": txt[:200], "ts": _time_mod.monotonic()}
    except Exception as e:
        log.debug("discord azrael reply: %s", e)


# ---------------------------------------------------------------------------
# v4.2-W77: Die Hintergrund-Schleifen und ihre Erzeuger. Sie hingen als
# einziges noch an `client` — und zwar an dem der ERSTEN Sitzung, siehe
# _dc_client(). Ueber das Register gehen sie jetzt auf den aktuellen.
# ---------------------------------------------------------------------------

async def _update_liveboard():
    _c = _dc_client()
    guild = (_c.guilds[0] if _c and _c.guilds else None)
    if not guild:
        return
    ch = discord.utils.get(guild.text_channels, name="live-feed")
    if not ch:
        return
    # v4.2-W117: neben dem Loop — das Board laeuft periodisch, und ein
    # blockierter Loop verpasst hier den Discord-Heartbeat.
    rows = await db_async(lambda c: c.execute(
        "SELECT username, recording FROM trackings WHERE last_live=1 ORDER BY username").fetchall())
    rows = [r for r in rows if not _nc_raumsperre.privat(r["username"])]
    desc = "\n".join((("🔴 " if r["recording"] else "🟢 ") + f"@{r['username']}") for r in rows) if rows else "Gerade niemand live."
    # F84: Restream-Status direkt im Board — Community sieht sofort ob Kick läuft
    _ra = _restream_active()
    if _ra.get("user"):
        desc += f"\n\n📡 **Kick-Restream läuft** — Quelle: @{_ra['user']}"
        if KICK_CHANNEL_URL:
            desc += f"\n{KICK_CHANNEL_URL}"
    emb = discord.Embed(title="🔴 " + _nc_i18n.t("Live jetzt"), colour=discord.Colour(0x00ff9c), description=desc[:4000])
    emb.set_footer(text=_nc_i18n.t("{n} live · aktualisiert", n=len(rows)))
    emb.timestamp = datetime.now(timezone.utc)
    mid = _disc_state_get("liveboard_msg")
    msg = None
    if mid:
        try: msg = await ch.fetch_message(int(mid))
        except Exception: msg = None
    if msg:
        await msg.edit(embed=emb)
    else:
        m = await ch.send(embed=emb)
        try: await m.pin()
        except Exception: pass
        _disc_state_set("liveboard_msg", m.id)


async def _liveboard_loop():
    while True:                      # v5.11.4 (DC-5): siehe _dc_warten
        await _dc_warten()
        try:
            if DISCORD_LIVEBOARD:
                await _update_liveboard()
        except Exception as e:
            _loop_fehler("_liveboard_loop", e)
        await asyncio.sleep(60)


async def _post_weekly_digest():
    _c = _dc_client()
    guild = (_c.guilds[0] if _c and _c.guilds else None)
    if not guild:
        return
    ch = discord.utils.get(guild.text_channels, name="live-feed") or discord.utils.get(guild.text_channels, name="general")
    if not ch:
        return
    since = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    with db_conn() as conn:
        recs = conn.execute("SELECT COUNT(*) AS n FROM recordings WHERE created_at >= ?", (since,)).fetchone()
        top = conn.execute("SELECT username, COUNT(*) AS n FROM recordings WHERE created_at >= ? "
                           "GROUP BY username ORDER BY n DESC, username LIMIT 5", (since,)).fetchall()
    emb = discord.Embed(title=_nc_i18n.t("📅 Wochenrückblick"), colour=discord.Colour(0x00e5ff))
    emb.add_field(name=_nc_i18n.t("Aufnahmen diese Woche"), value=str(recs["n"] if recs else 0), inline=False)
    if top:
        emb.add_field(name="Top-Streamer", value="\n".join(f"**@{r['username']}** — {r['n']}" for r in top), inline=False)
    emb.timestamp = datetime.now(timezone.utc)
    await ch.send(embed=emb)


async def _weekly_digest_loop():
    while True:                      # v5.11.4 (DC-5): siehe _dc_warten
        await _dc_warten()
        try:
            # v5.38: 18 Uhr hier (war UTC), und wer am Sonntagabend nicht
            # verbunden war, holt es bis Montagabend nach (nc/zeitplan.py).
            wk = DISCORD_WEEKLY_DIGEST and _nc_zeitplan.wochenlauf(
                18, 6, await asyncio.to_thread(_nc_discordstate.stand, "digest_week"))
            if wk:
                await _post_weekly_digest()
                _disc_state_set("digest_week", wk)
        except Exception as e:
            _loop_fehler("_weekly_digest_loop", e)
        await asyncio.sleep(1800)   # alle 30min prüfen


async def _clip_week_leader():
    """Clip der letzten 7 Tage mit den meisten ⭐-Votes → (msg, votes, username) oder None."""
    _c = _dc_client()
    guild = (_c.guilds[0] if _c and _c.guilds else None)
    if not guild:
        return None
    since = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    with db_conn() as conn:
        rows = conn.execute("SELECT channel_id, message_id, username FROM discord_clips "
                            "WHERE created_at >= ? ORDER BY id DESC LIMIT 100", (since,)).fetchall()
    best = None
    for r in rows:
        ch = guild.get_channel(int(r["channel_id"]))
        if not ch:
            continue
        try:
            msg = await ch.fetch_message(int(r["message_id"]))
        except Exception:
            continue
        votes = 0
        for rc in msg.reactions:
            if str(rc.emoji) == "⭐":
                # B64: Bot-Seed nur abziehen wenn die Bot-Reaction wirklich
                # existiert (add_reaction kann fehlgeschlagen sein → sonst
                # zählt jeder Clip 1 Vote zu wenig).
                votes = max(0, rc.count - (1 if rc.me else 0))
                break
        if best is None or votes > best[1]:
            best = (msg, votes, r["username"])
    return best


async def _post_clip_of_week():
    leader = await _clip_week_leader()
    if not leader or leader[1] <= 0:
        return
    msg, votes, username = leader
    _c = _dc_client()
    guild = (_c.guilds[0] if _c and _c.guilds else None)
    ch = discord.utils.get(guild.text_channels, name="clips-feed") or discord.utils.get(guild.text_channels, name="live-feed")
    if not ch:
        return
    emb = discord.Embed(title="🏆 Clip of the Week",
                        description=f"**@{username}** · {votes} ⭐\n[▶ " + _nc_i18n.t("zum Clip") + f"]({msg.jump_url})",
                        colour=discord.Colour(0xffb000))
    emb.timestamp = datetime.now(timezone.utc)
    w = await ch.send(embed=emb)
    try:
        await w.pin()
    except Exception:
        pass


async def _clipoftheweek_loop():
    while True:                      # v5.11.4 (DC-5): siehe _dc_warten
        await _dc_warten()
        try:
            wk = DISCORD_CLIP_OF_WEEK and _nc_zeitplan.wochenlauf(
                19, 6, await asyncio.to_thread(_nc_discordstate.stand, "cotw_week"), "%Y-CW%W")
            if wk:
                await _post_clip_of_week()
                _disc_state_set("cotw_week", wk)
        except Exception as e:
            _loop_fehler("_clipoftheweek_loop", e)
        await asyncio.sleep(1800)


async def _stern_highlight(client, payload):
    """F84: Community-kuratierte Highlights — erreicht ein Clip
       CLIP_HIGHLIGHT_STARS echte ⭐, wird er EINMAL automatisch an die
       Telegram-Gruppen gepusht, die den Streamer tracken.

    v5.11.4 (DC-7). Bis hierher: pruefen (stars_pushed=0) → fetch_message
    (Netz) → bedingungsloses `UPDATE stars_pushed=1`. Zwei Sterne kurz
    nacheinander liefen beide durch die Pruefung, bevor einer schrieb — der
    Clip ging doppelt an jede Telegram-Gruppe und doppelt als Community-Post.
    Dieselbe Klasse wie der Live-Cache aus W103: EINMAL geprueft, VOR dem
    Warten. Jetzt ist das UPDATE selbst der Anspruch (`WHERE stars_pushed=0`,
    rowcount 1 — in SQLite und MariaDB gleich), und nur wer ihn bekommt,
    sendet.

    Dazu stand stars_pushed=1 VOR der Frage, ob der Telegram-Bot bereit ist:
    ein Stern waehrend des Telegram-Anlaufs verbrauchte den Push fuer immer.
    Und ein gescheiterter send_video ging auf `log.debug`, waehrend danach
    "→ Telegram gepusht" im Log stand. Ging KEIN Versand durch, wird der
    Anspruch zurueckgegeben (der naechste Stern versucht es erneut); ging
    ein Teil durch, bleibt er — sonst bekaemen die erfolgreichen Gruppen den
    Clip beim naechsten Stern ein zweites Mal.
    """
    if not _auto_on("highlight_tg", CLIP_HIGHLIGHT_TO_TG) or str(payload.emoji) != "⭐":
        return
    if client.user and payload.user_id == client.user.id:
        return
    # v4.1-W29: NEBEN dem Loop. Laeuft bei JEDER Discord-Reaktion.
    row = await db_async(lambda c: c.execute(
        "SELECT id, username, filepath, stars_pushed FROM discord_clips "
        "WHERE message_id=?", (payload.message_id,)).fetchone())
    if not row or row["stars_pushed"] or not row["filepath"]:
        return
    ch = client.get_channel(payload.channel_id)
    if not ch:
        return
    msg = await ch.fetch_message(payload.message_id)
    votes = 0
    for rc in msg.reactions:
        if str(rc.emoji) == "⭐":
            votes = max(0, rc.count - (1 if rc.me else 0))
            break
    if votes < max(1, CLIP_HIGHLIGHT_STARS):
        return
    fp = row["filepath"]
    if not (os.path.exists(fp) and os.path.getsize(fp) < 48 * 1024 * 1024):
        return
    # v4.2-W109: war globals().get("bot_app") — im Namensraum DIESES
    # Moduls, wo es bot_app nie gab. Der Push endete deshalb immer
    # hier, still, seit der Discord-Teil in W15 ausgelagert wurde.
    app = _bot_app_holen() if _bot_app_holen else None
    if not app:
        log.warning("⭐ Highlight @%s (%d Votes): Telegram-Bot nicht "
                    "bereit — kein Push nach Telegram, der naechste Stern "
                    "versucht es erneut.", row["username"], votes)
        return
    rid = row["id"]
    if await db_async(lambda c: c.execute(
            "UPDATE discord_clips SET stars_pushed=1 WHERE id=? AND stars_pushed=0",
            (rid,)).rowcount) != 1:
        return          # ein zweiter Stern war schneller — er sendet
    try:
        gesendet, fehler = await _stern_an_telegram(app, row["username"], fp, votes)
    except BaseException:
        # Auch ein Abbruch gibt den Anspruch zurueck: sonst bleibt ein nie
        # gesendeter Clip fuer immer als "gepusht" markiert.
        await _stern_anspruch_zurueck(rid)
        raise
    if fehler:
        laut, weg = _nc_meldetakt.melden("dc-highlight-tg", "versand", _time_mod.monotonic())
        if laut:
            log.error("⭐ Highlight @%s: send_video an %d von %d Telegram-Gruppen "
                      "gescheitert (%s)%s%s", row["username"], len(fehler),
                      len(fehler) + gesendet, "; ".join(fehler[:3]),
                      _nc_meldetakt.zusatz(weg),
                      "" if gesendet else " — Anspruch zurueckgegeben, der naechste "
                      "Stern versucht es erneut")
        if not gesendet:
            await _stern_anspruch_zurueck(rid)
            return
    if gesendet:
        _nc_meldetakt.zuruecksetzen("dc-highlight-tg")
        log.info("⭐ Highlight-Clip @%s (%d Votes) → Telegram gepusht (%d Gruppen).",
                 row["username"], votes, gesendet)
    # V37-COMMUNITY: denselben Highlight als teilbaren Discord-Post — der
    # Reichweiten-Motor. Aufruf zum Teilen + Sterne-Zahl. Der Clip liegt
    # schon im Discord (dort wurde er ja gevotet), daher kein Re-Upload —
    # nur die Ansage, die zum Teilen anregt.
    if COMMUNITY_HIGHLIGHT_SHARE_ENABLED and DISCORD_WEBHOOK_URL:
        try:
            _post = _community.highlight_post(row["username"], stars=votes)
            await _discord_notify(_post)
        except Exception as _e:
            log.debug("community highlight-share: %s", _e)


async def _stern_an_telegram(app, username, fp, votes):
    """Den Clip an jede Telegram-Gruppe, die @username aktiv trackt. -> (gesendet, fehler)

    v5.12: dieselbe Empfaengerregel wie die Aufnahme (nc.trackingdb.empfaenger).
    Bis dahin `WHERE username=?` — unter SQLite gross/klein-genau, also bekam
    eine Gruppe, die „Peter" trackt, den Highlight von „peter" nie, und eine
    Gruppe, die den Nutzer pausiert hat, bekam ihn trotzdem."""
    zeilen = await db_async(lambda c: _nc_trackingdb.empfaenger(c, username))
    gids = list(dict.fromkeys(z["group_id"] for z in zeilen
                              if z["group_id"] and not z["paused"]))
    cap = f"⭐ Community-Highlight: @{username} — {votes}× gevotet im Discord"
    gesendet, fehler = 0, []
    for gid in gids:
        # v5.1-W182: nicht nur DIESE Guild — jede Discord-ID (ueber 52 Bit,
        # nc/telegramfehler) ist kein Telegram-Ziel. Der Vergleich mit
        # DISCORD_GUILD_ID liess die Trackings einer zweiten Guild durch,
        # und send_video lief gegen „chat not found" (still auf debug).
        if not _nc_tgfehler.ist_telegram_chat(gid):
            continue    # Discord-eigene Liste → kein Telegram-Ziel
        try:
            with open(fp, "rb") as f:
                await app.bot.send_video(chat_id=gid, video=f, caption=cap,
                                         read_timeout=120, write_timeout=120)
            gesendet += 1
        except Exception as e:
            # Je Gruppe laut (ein Highlight ist selten, die Zahl der Gruppen
            # klein); die Summe meldet der Aufrufer gedrosselt.
            log.warning("⭐ Highlight @%s → Telegram %s gescheitert: %s", username, gid, e)
            fehler.append("%s: %s" % (gid, e))
    return gesendet, fehler


async def _stern_anspruch_zurueck(rid):
    try:
        await db_async(lambda c: c.execute(
            "UPDATE discord_clips SET stars_pushed=0 WHERE id=?", (rid,)))
    except Exception as e:
        # Laut: ohne Zuruecksetzen bleibt der Clip fuer immer "gepusht".
        log.error("⭐ Highlight-Anspruch %s nicht zurueckgegeben: %s — der Clip "
                  "gilt als gepusht, obwohl er nicht ankam.", rid, e)


async def _discord_run_once():
    """EINE Discord-Session. Rueckgabe True = nicht neu versuchen."""
    if not DISCORD_BOT_TOKEN:
        log.info("Discord deaktiviert (kein DISCORD_BOT_TOKEN gesetzt).")
        return True
    try:
        import discord
        from discord import app_commands
    except Exception:
        log.warning("Discord aktiviert, aber discord.py fehlt — 'pip install discord.py'. Discord übersprungen.")
        return True

    # B129: Selbstpruefung VOR dem Login. Die beiden folgenden Intents sind
    # PRIVILEGIERT — sie muessen im Developer Portal ausdruecklich
    # eingeschaltet sein (Applications -> Bot -> Privileged Gateway Intents).
    # Sind sie es nicht, verweigert Discord den Login komplett und KEIN
    # einziger Slash-Command funktioniert. Das ist mit Abstand die haeufigste
    # Ursache fuer "der Bot reagiert auf gar nichts", und der Fehler war
    # bisher nur als generische Exception sichtbar.
    log.info("Discord: fordere privilegierte Intents an (message_content, "
             "members). Falls der Login mit PrivilegedIntentsRequired "
             "scheitert, sind sie im Developer Portal nicht aktiviert.")
    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True
    try:
        intents.moderation = True
    except Exception:
        pass

    # v5.2-W193: keine komplette Mitgliederliste beim Start und ein kleiner
    # Nachrichtenspeicher. Mit dem members-Intent laedt discord.py sonst jede
    # Gilde vollstaendig in den RAM (chunk_guilds_at_startup) und haelt 1000
    # Nachrichten vor — gelesen werden Mitglieder an genau einer Stelle (der
    # Rangliste, die ohne Liste auskommt), Nachrichten nur ueber raw-Ereignisse.
    client = discord.Client(intents=intents,
                            **_nc_dcspar.client_optionen(discord.AllowedMentions.none()))
    tree = app_commands.CommandTree(client)
    # v4.2-W77: Sitzungs-Zwischenspeicher zuruecksetzen. Vorher entstanden sie
    # hier neu, weil sie Closure-Variablen waren; die Wirkung ist dieselbe.
    _disc_clip_last.clear()
    _xp_cool.clear()
    _dc_ai_last["ts"] = _nc_meldetakt.NIE
    _dc_reply_last["ts"] = _nc_meldetakt.NIE
    _dc_ai_sema["obj"] = asyncio.Semaphore(2)

    # v4.2-W71: _disc_sprache_setzen steht jetzt auf Modulebene (brauchte keine
    # einzige Closure-Variable).

    tree.interaction_check = _disc_sprache_setzen

    _nc_discordstate.CLIENT["obj"] = client
    # F96: ERROR-Logs aller Logger (bot, TikTokBot, Flask) in die Discord-Queue.
    # Am ROOT-Logger, damit auch Flask-Exceptions (log_exception) mitkommen.
    if DISCORD_ERROR_PUSH and not getattr(logging.getLogger(), "_nc_errhandler", False):
        _eh = _DiscordErrorHandler(level=logging.ERROR)
        _eh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s:%(lineno)d %(message)s",
                                           "%d.%m %H:%M:%S"))
        logging.getLogger().addHandler(_eh)
        logging.getLogger()._nc_errhandler = True

    # v4.2-W72: Die 42 Commands, die nur `tree` brauchen, stehen jetzt in
    # eigenen Registrier-Funktionen auf Modulebene. Drei bleiben unten:
    # sie haengen an Sitzungszustand (client, _disc_clip_last) oder an
    # einer Funktion, die selbst client braucht.
    _reg_info(tree)
    _reg_tracking(tree)
    _reg_server(tree)
    _reg_rollen(tree)
    _reg_moderation(tree)
    _reg_community_setup(tree)
    _reg_daily_profil(tree)
    _reg_profil(tree)
    _reg_frage(tree)
    _reg_events(tree)
    _reg_betrieb(tree)
    _reg_folgen(tree)
    _reg_spenden(tree)
    _reg_streamer(tree)
    _reg_verwarnungen(tree)
    _reg_system(tree)


    @tree.command(name="clipoftheweek", description=_nc_i18n.t("Aktuell führender Clip-of-the-Week (⭐-Voting)"))
    async def _c_cotw(inter):
        await inter.response.defer()
        try:
            leader = await _clip_week_leader()
            if not leader or leader[1] <= 0:
                await inter.followup.send(_nc_i18n.t("Noch keine Votes diese Woche. ⭐ die Clips zum Abstimmen!")); return
            msg, votes, username = leader
            await inter.followup.send(_nc_i18n.t("🏆 **Führend:** @{user} mit **{stimmen}** ⭐\n{link}", user=username, stimmen=votes, link=msg.jump_url))
        except Exception as e:
            await inter.followup.send(_nc_i18n.t("Fehler: {grund}", grund=e))

    # v4.2-W77: _disc_clip_last steht jetzt auf Modulebene.

    @tree.command(name="clip", description=_nc_i18n.t("Highlight-Clip der letzten Sekunden vom laufenden Stream"))
    @app_commands.describe(username="Streamer (leer = der einzige der gerade aufgenommen wird)")
    async def _c_clip(inter, username: str = ""):
        now = _time_mod.monotonic()
        wait = CLIP_CMD_COOLDOWN_S - (now - _disc_clip_last.get(inter.user.id, _nc_meldetakt.NIE))
        if wait > 0:
            await inter.response.send_message(_nc_i18n.t("⏳ Cooldown — versuch's in {sekunden}s nochmal.", sekunden=int(wait)), ephemeral=True)
            return
        u = _nc_textutil.clean_username(username)
        # v5.23-W11: ein ungueltiger Name lief bis clip_moment, verbrauchte die
        # Abklingzeit des Aufrufers und kam bei langer Eingabe als „Fehler:
        # 400“ zurueck (die Absage lag ueber 2000 Zeichen).
        if u and not _nc_textutil.is_valid_tiktok_username(u):
            await inter.response.send_message(_name_ungueltig(), ephemeral=True)
            return
        try:
            if not u:
                with db_conn() as conn:
                    rows = conn.execute("SELECT username FROM trackings WHERE last_live=1 AND recording=1 "
                                        "GROUP BY username").fetchall()
                names = [r["username"] for r in rows if not _nc_raumsperre.privat(r["username"])]
                if not names:
                    await inter.response.send_message(_nc_i18n.t("Gerade läuft keine Aufnahme."), ephemeral=True); return
                if len(names) > 1:
                    await inter.response.send_message(
                        _nc_i18n.t("Mehrere Aufnahmen laufen — gib den Streamer an:") + " " +
                        ", ".join(f"`{n}`" for n in names[:10]), ephemeral=True); return
                u = names[0]
            await inter.response.defer()
            _disc_clip_last[inter.user.id] = now
            wer = _nc_ausspruch.anzeigename(inter.user.display_name)    # v5.37: freier Text
            out = None if _nc_raumsperre.privat(u) else await clip_moment(
                u, reason=f"/clip von {wer}", caption=f"Clip by {wer}")
            if out:
                await inter.followup.send(_nc_i18n.t("✂ Clip von **@{u}** erstellt — landet gleich in **#{kanal}**. ⭐ nicht vergessen!").format(u=u, kanal=_nc_ziele.clip_kanal()))
            else:
                await inter.followup.send(_nc_i18n.t(
                    "Kein Clip möglich für @{u} — keine laufende Aufnahme, Aufnahme zu frisch oder Clip-Cooldown des Streamers aktiv.",
                    u=u))
        except Exception as e:
            try:
                await inter.followup.send(_nc_i18n.t("Fehler: {grund}", grund=e))
            except Exception:
                await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)

    @tree.command(name="botstats", description=_nc_i18n.t("Bot-Health: Uptime, Trackings, Aufnahmen, DB (Admin)"))
    async def _c_botstats(inter):
        if not await _guard(inter):
            return
        try:
            up = int(_time_mod.time() - _BOOT_TS)
            d, rem = divmod(up, 86400); h, rem = divmod(rem, 3600); m = rem // 60
            today = _nc_ortszeit.grenze(_nc_ortszeit.tag())
            with db_conn() as conn:
                tr = conn.execute("SELECT COUNT(*) AS c FROM trackings").fetchone()["c"]
                lv = conn.execute("SELECT COUNT(*) AS c FROM trackings WHERE last_live=1").fetchone()["c"]
                rc = conn.execute("SELECT COUNT(*) AS c FROM recordings WHERE created_at >= ?",
                                  (today,)).fetchone()["c"]
                dbsz = _nc_dbgesund.groesse_b(conn, DB_BACKEND, DB_PATH)
            dbsz = round(dbsz / (1024 * 1024), 1) if dbsz is not None else None
            emb = discord.Embed(title="🦇 Azrael Sentinel Botstats", colour=discord.Colour(0x00FF9C))
            emb.add_field(name="Uptime", value=f"{d}d {h}h {m}m", inline=True)
            emb.add_field(name="Trackings", value=f"{tr} ({lv} live)", inline=True)
            emb.add_field(name=_nc_i18n.t("Aufnahmen heute"), value=str(rc), inline=True)
            if dbsz is not None:
                emb.add_field(name=_nc_i18n.t("DB-Größe"), value=f"{dbsz} MB", inline=True)
            emb.add_field(name=_nc_i18n.t("Discord-Latenz"), value=f"{int(client.latency * 1000)} ms", inline=True)
            _ra = _restream_active()
            emb.add_field(name="Restream", value=(f"📡 @{_ra['user']}" if _ra.get("user") else "—"), inline=True)
            emb.timestamp = datetime.now(timezone.utc)
            await inter.response.send_message(embed=emb, ephemeral=True)
        except Exception as e:
            await inter.response.send_message(_nc_i18n.t("Fehler: {grund}", grund=e), ephemeral=True)


    # v4.2-W72: _ParMsg steht jetzt auf Modulebene.

    # v4.2-W71: _par_chat_id steht jetzt auf Modulebene (brauchte keine
    # einzige Closure-Variable).

    # v4.2-W72: _ParBot steht jetzt auf Modulebene.

    # v4.2-W72: _run_tg_handler steht jetzt auf Modulebene.

    # v4.2-W109: aus nc/befehle.py, unter DEMSELBEN Namen wie auf Telegram.
    # Vorher stand hier eine eigene Tabelle mit `sys_`-Praefix (/sys_pause
    # fuer /pause, /sys_res fuer /sysres) — wer beide Plattformen bediente,
    # musste zwei Namen fuer denselben Befehl kennen.
    for _bf in _nc_befehle.discord_ueber_tg():
        def _mk(handler=_bf.tg_handler, wants_args=bool(_bf.args)):
            if wants_args:
                async def _h(inter, args: str = ""):
                    await _run_tg_handler(inter, _TG_HANDLER[handler], args)
            else:
                async def _h(inter):
                    await _run_tg_handler(inter, _TG_HANDLER[handler])
            return _h
        tree.command(name=_bf.name,
                     description=_nc_befehle.beschreibung(_bf, _nc_i18n.t))(_mk())

    # ───────── XP/Leveling via on_message ─────────
    # v4.2-W77: _xp_cool steht jetzt auf Modulebene.

    # v4.2-W72: _on_level_up steht jetzt auf Modulebene.

    # v4.2-W71: _handle_voice_ai steht jetzt auf Modulebene (brauchte keine
    # einzige Closure-Variable).

    @client.event
    async def on_raw_reaction_add(payload):
        """F84: Community-kuratierte Highlights — v5.11.4 (DC-7) auf
           Modulebene, siehe `_stern_highlight`."""
        try:
            await _stern_highlight(client, payload)
        except Exception as e:
            log.debug("raw-reaction: %s", e)

    # v4.2-W77: _award_xp steht jetzt auf Modulebene.

    # v4.2-W71: _discord_automod steht jetzt auf Modulebene (brauchte keine
    # einzige Closure-Variable).

    # ───────── F93: AZRAEL SENTINEL — KI-Moderation im Discord ─────────
    # Dieselbe eine KI-Identität, die den Kick-Chat bewacht, klassifiziert jetzt
    # auch Discord-Nachrichten (Toxizität via das LLM). CPU-Schutz: Semaphore(2)
    # ohne Warteschlange, min. 3s Abstand, globales KI-Budget wird respektiert.
    # v4.2-W77: _dc_ai_sema und _dc_ai_last stehen jetzt auf Modulebene.

    # v4.2-W77: _discord_ai_automod steht jetzt auf Modulebene.

    # v4.2-W77: _dc_reply_last steht jetzt auf Modulebene.

    # v4.2-W77: _discord_azrael_reply steht jetzt auf Modulebene.

    # v4.2-W77: _update_liveboard steht jetzt auf Modulebene.

    # v4.2-W77: _liveboard_loop steht jetzt auf Modulebene.

    # v4.2-W77: _post_weekly_digest steht jetzt auf Modulebene.

    # v4.2-W77: _weekly_digest_loop steht jetzt auf Modulebene.

    # v4.2-W77: _clip_week_leader steht jetzt auf Modulebene.

    # v4.2-W77: _post_clip_of_week steht jetzt auf Modulebene.

    # v4.2-W77: _clipoftheweek_loop steht jetzt auf Modulebene.

    @client.event
    async def on_message(message):
        if message.author.bot:
            return
        # B138: Direktnachrichten haben KEINE guild. Der frühere Guard
        # "or not message.guild" brach hier ab — damit ignorierte der Bot
        # jede Discord-DM vollständig, auch eine ausdrückliche @Erwähnung.
        # Moderation bleibt serverseitig (in einer DM gibt es nichts zu
        # moderieren, und Löschen/Timeout wäre dort gar nicht möglich),
        # die Ansprache läuft jetzt in beiden Fällen.
        _in_gilde = message.guild is not None
        if _in_gilde:
            # Auto-Moderation (Heuristik/Banned-Words) — bei Löschung Rest überspringen
            if DISCORD_AUTOMOD and await _discord_automod(message):
                return
            # F93: AZRAEL KI-Moderation (KI-Toxizität, budget-geschützt)
            if DISCORD_AI_MOD and await _discord_ai_automod(message):
                return
        # F93: AZRAEL antwortet bei direkter @Mention (eine KI, alle Kanäle).
        # B138: in einer DM ist jede Nachricht eine Ansprache — dort ist eine
        # @Erwähnung unüblich und wäre eine sinnlose Hürde.
        _angesprochen = (
            (not _in_gilde)
            or (client.user and client.user in message.mentions
                and not message.mention_everyone))
        if DISCORD_AZRAEL_REPLY and _angesprochen:
            _spawn(_discord_azrael_reply(message), name="dc-azrael-reply")
        # v4.2-W169: Link gepostet -> Video als Antwort. Eigener Task: ein
        # Download dauert, und on_message darf den Gateway nicht aufhalten.
        _urls = _nc_linkvideo.links(message.content) if _nc_linkvideo.an() else []
        if _urls and _nc_linkvideo.darf("dc:%s" % message.author.id, _time_mod.monotonic()):
            _spawn(_link_video(message, _urls), name="dc-linkvideo")
        # Sprachnachricht → Whisper → KI-Antwort
        if DISCORD_VOICE_AI and message.attachments:
            for att in message.attachments:
                fn = (att.filename or "").lower()
                if (att.content_type or "").startswith("audio") or fn.endswith((".ogg", ".oga", ".mp3", ".m4a", ".wav", ".webm")):
                    await _handle_voice_ai(message, att)
                    break
        # XP/Level-Ranking
        if DISCORD_LEVELING:
            await _award_xp(message)

    @client.event
    async def on_member_join(member):
        try:
            role = discord.utils.get(member.guild.roles, name="👤 Member")
            if role:
                try: await member.add_roles(role, reason="Auto-Role beim Beitritt")
                except Exception: pass
            ch = discord.utils.get(member.guild.text_channels, name="willkommen")
            if ch:
                try:
                    # F84: Willkommens-Embed statt nackter Zeile
                    emb = discord.Embed(
                        title=f"👋 Willkommen, {member.display_name}!",
                        description=("Schön dass du da bist! So legst du los:\n\n"
                                     "📜 Wirf einen Blick in **#regeln**\n"
                                     "🔔 `/follow <streamer>` — Ping nur bei DEINEN Streamern\n"
                                     "✂ `/clip` — Highlight vom laufenden Stream schneiden\n"
                                     "🤖 `/ai <frage>` — frag die Bot-KI (auch per Sprachnachricht)\n"
                                     "⭐ Clips voten — der beste wird **Clip of the Week**\n\n"
                                     "Alle Befehle: `/help`"),
                        colour=discord.Colour(0x00E5FF))
                    try:
                        emb.set_thumbnail(url=member.display_avatar.url)
                    except Exception:
                        pass
                    emb.set_footer(text="Azrael Sentinel Community")
                    await ch.send(content=member.mention, embed=emb,   # DC-2: bewusster Ping
                                  allowed_mentions=discord.AllowedMentions(users=[member]))
                except Exception:
                    try:
                        await ch.send(_nc_i18n.t("👋 Willkommen {mitglied} in der Community!", mitglied=member.mention),
                                      allowed_mentions=discord.AllowedMentions(users=[member]))
                    except Exception:
                        pass
        except Exception as e:
            log.debug("Discord on_member_join: %s", e)

    @client.event
    async def on_ready():
        try:
            if DISCORD_GUILD_ID:
                g = discord.Object(id=DISCORD_GUILD_ID)
                tree.copy_global_to(guild=g)
                await tree.sync(guild=g)
            else:
                await tree.sync()
            log.info("Discord verbunden als %s — %d Slash-Commands aktiv.",
                     client.user, len(tree.get_commands()))
        except Exception as e:
            log.warning("Discord Slash-Sync fehlgeschlagen: %s", e)
        # Hintergrund-Loops einmalig starten (on_ready feuert bei jedem
        # Reconnect erneut — und B120 erzeugt bei jeder Session ein NEUES
        # client-Objekt, weshalb ein Attribut am client als Guard nicht
        # mehr reicht).
        global _DISCORD_BGTASKS_STARTED
        _DISCORD_SESSION["connected_since"] = _time_mod.time()
        if not _DISCORD_BGTASKS_STARTED:
            _DISCORD_BGTASKS_STARTED = True
            # BUGFIX (Tiefensuche): diese fuenf Loops liefen ueber
            # client.loop.create_task(...) OHNE dass jemand die Task-Objekte
            # festhielt. asyncio haelt auf laufende Tasks nur eine SCHWACHE
            # Referenz — ein Task, der gerade in `await asyncio.sleep(...)`
            # haengt, kann vom Garbage Collector eingesammelt werden. Genau
            # das tun alle fuenf: sie schlafen 20-60s zwischen den Durchlaeufen.
            #
            # Verschwindet ein Loop so, gibt es KEINE Exception und KEINE
            # Logzeile — Liveboard, Wochen-Digest, Clip der Woche, Error-Feed
            # oder Event-Countdown hoeren einfach auf zu arbeiten, waehrend der
            # Discord-Bot ansonsten normal weiterlaeuft. Das ist ununterscheid-
            # bar von "die Discord-Funktionen gehen nicht mehr".
            #
            # _spawn() haelt die Referenz in _background_tasks und loggt
            # Abstuerze — dieselbe Behandlung wie alle anderen Loops des Bots.
            if DISCORD_LIVEBOARD:
                _spawn(_liveboard_loop(), name="discord-liveboard")
            if DISCORD_WEEKLY_DIGEST:
                _spawn(_weekly_digest_loop(), name="discord-digest")
            if DISCORD_CLIP_OF_WEEK:
                _spawn(_clipoftheweek_loop(), name="discord-clipoftheweek")
            if DISCORD_ERROR_PUSH:
                _spawn(_error_channel_loop(), name="discord-errorfeed")
            _spawn(_community_events_loop(), name="discord-community-events")
            _spawn(_ziele_sync_loop(), name="discord-ziele")        # v4.2-W153
            # v4.0-W35: nie ablaufenden Community-Invite EINMALIG erzeugen (nur
            # wenn noch keiner in .env/app_config steht) — für Website + Announcer.
            _spawn(_ensure_discord_invite(client), name="discord-invite-once")

    # B120: Ausnahmen NICHT mehr schlucken — der Supervisor oben muss sie
    # sehen, sonst gibt es keinen Reconnect. Nur die vier Faelle, die ein
    # Retry nachweislich nicht heilt, werden hier final abgefangen.
    try:
        await client.start(DISCORD_BOT_TOKEN)
    except discord.PrivilegedIntentsRequired:
        log.error(
            "Discord: PRIVILEGIERTE INTENTS NICHT AKTIVIERT. Der Bot fordert "
            "message_content und members an. Beides muss im Developer Portal "
            "unter Applications -> %s -> Bot -> Privileged Gateway Intents "
            "eingeschaltet sein. Ohne das verweigert Discord den Login und "
            "KEIN Slash-Command funktioniert.",
            "<deine App>")
        return True
    except discord.LoginFailure as e:
        log.error("Discord: Token abgelehnt (%s). DISCORD_BOT_TOKEN pruefen — "
                  "ein neu generierter Token macht den alten sofort ungueltig.", e)
        return True
    except asyncio.CancelledError:
        raise
    finally:
        _nc_discordstate.CLIENT["obj"] = None
        try:
            if not client.is_closed():
                await client.close()
        except Exception:
            pass
    return False


_DC_ERR_CH_CACHE = {}       # guild_id -> Channel
_DC_ERR_CH_RUHE = {}        # guild_id -> wann das Anlegen zuletzt scheiterte
_DC_ERR_CH_RUHE_S = 1800.0


async def _ensure_error_channel(guild):
    """#error-log finden oder anlegen — default_role unsichtbar, Owner/Moderator
       (+ DISCORD_ADMIN_ROLE) und der Bot selbst sichtbar."""
    try:
        import discord
    except Exception:
        return None
    cached = _DC_ERR_CH_CACHE.get(guild.id)
    if cached is not None:
        return cached
    ch = discord.utils.get(guild.text_channels, name=DISCORD_ERROR_CHANNEL)
    if ch is None:
        # v5.44: ein fehlendes Recht galt bis zum Neustart — wer es nachtrug,
        # bekam trotzdem keinen Kanal.
        jetzt = _time_mod.monotonic()
        if jetzt - _DC_ERR_CH_RUHE.get(guild.id, _nc_meldetakt.NIE) < _DC_ERR_CH_RUHE_S:
            return None
        try:
            ovw = {guild.default_role: discord.PermissionOverwrite(view_channel=False),
                   guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)}
            roles = ["👑 Owner", "🛡 Moderator"]
            if DISCORD_ADMIN_ROLE:
                roles.append(DISCORD_ADMIN_ROLE)
            for rn in roles:
                # DC-1: ID oder hoechste gleichnamige Rolle — utils.get nahm die
                # NIEDRIGSTE, also eine frisch angelegte Namens-Kopie.
                rr = _nc_rang.admin_rolle(guild.roles, rn)
                if rr:
                    ovw[rr] = discord.PermissionOverwrite(view_channel=True)
            ch = await guild.create_text_channel(
                DISCORD_ERROR_CHANNEL, overwrites=ovw,
                topic="🦇 NIGHTCRAWLER Fehler-Feed — nur Admins. Automatisch befüllt.",
                reason="NIGHTCRAWLER Error-Channel (F96)")
            log.info("Discord: Admin-Error-Channel #%s angelegt.", DISCORD_ERROR_CHANNEL)
        except Exception as e:
            log.warning("Discord: Error-Channel nicht anlegbar: %s", e)
            _DC_ERR_CH_RUHE[guild.id] = jetzt
            return None
    _DC_ERR_CH_CACHE[guild.id] = ch
    return ch


async def _community_events_loop():
    """F102: Erinnert 10 Min vor Event-Start (@here) und markiert vergangene
       Events als erledigt. Läuft alle 60s, best-effort."""
    await asyncio.sleep(30)
    import discord
    while True:
        try:
            if _nc_discordstate.CLIENT["obj"] and getattr(_nc_discordstate.CLIENT["obj"], "user", None):
                now = datetime.now(timezone.utc)
                # v4.1-W29: ERST lesen, DANN senden, DANN schreiben.
                #
                # Vorher stand `await ch.send(...)` INNERHALB des
                # `with db_conn()`-Blocks. Das blockierte zwar nicht den Loop
                # (das await gibt ihn frei) — es hielt aber die Verbindung und
                # damit den Schreib-Lock offen, waehrend auf Discord gewartet
                # wurde. Bei einem langsamen Discord bekommt in der Zeit JEDER
                # andere Schreiber "database is locked", und die Ursache steht
                # in einer Schleife, die nur alle 60 Sekunden laeuft.
                rows = await db_async(lambda c: c.execute(
                    "SELECT id, guild_id, title, description, starts_at, announced "
                    "FROM community_events WHERE done=0").fetchall())
                erledigt, angekuendigt = [], []
                for r in rows:
                    try:
                        when = datetime.fromisoformat(r["starts_at"])
                    except Exception:
                        continue
                    mins = (when - now).total_seconds() / 60.0
                    guild = _nc_discordstate.CLIENT["obj"].get_guild(r["guild_id"])
                    ch = discord.utils.get(guild.text_channels, name=DISCORD_EVENTS_CHANNEL) if guild else None
                    # 10-Min-Vorwarnung (einmalig via announced=1)
                    if ch and not r["announced"] and 0 < mins <= 10:
                        ts = int(when.timestamp())
                        await ch.send(f"@here ⏰ **{r['title']}** startet <t:{ts}:R>!"
                                      + (f"\n{r['description']}" if r["description"] else ""),
                                      allowed_mentions=discord.AllowedMentions(everyone=True))   # DC-2
                        angekuendigt.append(r["id"])
                    # Start erreicht → Go + erledigt
                    elif ch and mins <= 0:
                        # v4.1-W29: t() um den FESTEN Teil, nicht um den
                        # f-String. Vorher lautete der Schluessel
                        # "@here 🔴 **Filmabend** geht JETZT los!" — mit dem
                        # Titel drin, und traf im Katalog nie.
                        await ch.send("@here 🔴 **%s** %s"
                                      % (r["title"], _nc_i18n.t("geht JETZT los!")),
                                      allowed_mentions=discord.AllowedMentions(everyone=True))   # DC-2
                        erledigt.append(r["id"])
                    elif mins < -120:      # alte Leichen aufräumen
                        erledigt.append(r["id"])

                if angekuendigt or erledigt:
                    # Die Listen kommen als ARGUMENT herein, nicht ueber die
                    # Closure: die Funktion steht in einer while-Schleife, und
                    # eine eingefangene Schleifenvariable ist die Sorte Fehler,
                    # die erst bei der zweiten Runde zuschlaegt (ruff B023).
                    def _fortschreiben(conn, an, erl):
                        for rid in an:
                            conn.execute("UPDATE community_events SET announced=1 WHERE id=?", (rid,))
                        for rid in erl:
                            conn.execute("UPDATE community_events SET done=1 WHERE id=?", (rid,))
                        conn.commit()
                    await db_async(_fortschreiben, angekuendigt, erledigt)
        except Exception as e:
            _loop_fehler("_community_events_loop", e)
        await asyncio.sleep(60)


def _fehlerblock(meldungen, grenze=1990):
    """Meldungen als Codebloecke, hoechstens `grenze` Zeichen — jeder Block
       bleibt geschlossen, auch der letzte."""
    teile, frei = [], grenze
    for m in meldungen:
        platz = frei - 7                     # sechs Striche und der Umbruch
        if platz < 20:
            break
        # Ein ``` in der Meldung wuerde den Block mittendrin schliessen.
        teil = "```" + str(m).replace("```", "'''")[:platz] + "```"
        teile.append(teil)
        frei -= len(teil) + 1
    return "\n".join(teile)


async def _error_channel_loop():
    """Flusht die Error-Queue alle 20s gebündelt in #error-log."""
    last_sent = {}
    await asyncio.sleep(20)
    while True:
        try:
            if _DC_ERR_QUEUE and _nc_discordstate.CLIENT["obj"] and getattr(_nc_discordstate.CLIENT["obj"], "user", None):
                batch = []
                while _DC_ERR_QUEUE and len(batch) < 8:
                    batch.append(_DC_ERR_QUEUE.popleft())
                now = _time_mod.time()
                out = []
                for b in batch:
                    key = b["msg"][:160]                      # Dedup: gleiche Meldung max 1×/10min
                    if now - last_sent.get(key, 0) > 600:
                        last_sent[key] = now
                        out.append(b)
                if len(last_sent) > 500:                       # Dedup-Map nicht wachsen lassen
                    last_sent = {k: v for k, v in last_sent.items() if now - v < 600}
                if out:
                    txt = _fehlerblock([b["msg"] for b in out])
                    for g in _nc_discordstate.CLIENT["obj"].guilds:
                        ch = await _ensure_error_channel(g)
                        if ch:
                            try:
                                await ch.send(txt)
                            except Exception as e:
                                # Gelöschter Kanal: beim nächsten Mal neu suchen.
                                _DC_ERR_CH_CACHE.pop(g.id, None)
                                laut, weg = _nc_meldetakt.melden(
                                    "dc-fehlerkanal", type(e).__name__, _time_mod.monotonic())
                                if laut:
                                    log.warning("Discord: #%s nimmt nichts an (%s)%s",
                                                DISCORD_ERROR_CHANNEL, e, _nc_meldetakt.zusatz(weg))
        except Exception as e:
            _loop_fehler("_error_channel_loop", e)
        await asyncio.sleep(20)


_disc_automod_hist = {}


def _disc_automod_check(content, user_id):
    """Heuristik-Spam + Banned-Words. Gibt Grund-String zurück wenn Verstoß, sonst None."""
    c = (content or "").strip()
    if not c:
        return None
    hard = _sentinel_screen(c)                      # V37-W-SHIELD
    if hard:
        return f"🛑 {hard[0]}: {hard[1]}"
    if _nc_mod.is_caps_spam(c, max_ratio=0.85):
        return "CAPS-Spam"
    if len(re.findall(r"https?://|www\.", c, re.I)) > 3:
        return "Link-Spam"
    if c.count("@") > 6:
        return "Mention-Spam"
    # v5.36: die Liste des laufenden Moderators, mit demselben Vergleich wie
    # Kick, Twitch und YouTube. Bis dahin hielt Discord die beim ERSTEN Verstoss
    # gelesene Fassung bis zum Neustart fest — was im Deck dazukam oder
    # wegfiel, galt hier nie — und sah weder „f1ck" noch „hurensöhne".
    if _nc_badwords.treffer(c, _KICK_MOD.cfg.get("banned_words") if _KICK_MOD else ()):
        return "Verbotenes Wort"
    now = _time_mod.monotonic()
    h = _disc_automod_hist.setdefault(user_id, [])
    h.append((now, c.lower()))
    _disc_automod_hist[user_id] = [(t, m) for (t, m) in h if now - t <= 8]
    _nc_mod.prune_history(_disc_automod_hist, now, 8)   # W14: kein Dauerwachstum
    recent = _disc_automod_hist.get(user_id, [])
    return _nc_mod.flood_reason([m for (_t, m) in recent], c.lower(), flood_max=6, repeat_min=4)
