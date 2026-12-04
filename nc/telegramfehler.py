"""nc.telegramfehler — v4.2-W93: warum das Telegram-Polling klemmt.

════════════════════════════════════════════════════════════════════════
DER ANLASS
════════════════════════════════════════════════════════════════════════
Im Log vom 18.09. steht sechsmal hintereinander dasselbe, jedes Mal ueber
zwoelf Zeilen Traceback durch fremde Bibliotheksrahmen:

    ERROR | telegram.ext.Updater | default_error_callback:371 |
    Exception happened while polling for updates.
    Traceback (most recent call last):
      ... elf Rahmen aus telegram/ext/_utils/networkloop.py,
          _updater.py, _extbot.py, _bot.py, _baserequest.py ...
    telegram.error.Conflict: Conflict: terminated by other getUpdates
    request; make sure that only one bot instance is running

Das ist die Umkehrung des Befunds aus v4.2-W92: dort war die Meldung zu
KURZ, hier ist sie zu LANG — und beide sagen dem Betreiber dasselbe,
naemlich nichts. Kein Rahmen des Tracebacks steht in unserem Code, es gibt
nichts darin nachzusehen. Was fehlt, ist die eine Zeile: was ist die
Folge, und was ist zu tun.

════════════════════════════════════════════════════════════════════════
WARUM DAS NICHT NUR LAERM IST
════════════════════════════════════════════════════════════════════════
Ein `Conflict` hat zwei vollkommen verschiedene Bedeutungen, und im Log
sehen sie identisch aus:

  (a) **Neustart-Ueberlappung.** Die alte Instanz haengt noch in ihrem
      Long-Poll, die neue faengt schon an. Telegram gibt der neuen den
      409, bis die alte die Verbindung loslaesst — binnen etwa einer
      Minute. Genau das ist am 18.09. passiert: 07:23:42 bis 07:24:21
      Konflikt, ab 07:24:39 wieder HTTP 200. Voellig harmlos.

  (b) **Zwei laufende Instanzen.** Ein vergessener Handstart neben dem
      systemd-Dienst, eine zweite Box mit demselben BOT_TOKEN. Dann hoert
      es nie auf, und die Folge ist die gefaehrliche: die Updates gehen an
      die ANDERE Instanz. Dieser Bot nimmt weiter auf, sendet weiter und
      moderiert weiter — er bekommt nur keinen einzigen Telegram-Befehl
      mehr. Nichts stuerzt ab, nichts meldet sich; es geht bloss nichts.

Fall (b) ist damit dieselbe Klasse wie die stillen `return`s aus W81: ein
Ausfall ohne Absturz. Der Unterschied zu (a) ist nicht der Fehlertext —
der ist wortgleich — sondern die DAUER. Genau die misst dieses Modul.

════════════════════════════════════════════════════════════════════════
DIE REGEL
════════════════════════════════════════════════════════════════════════
  - Konflikt innerhalb der Gnadenfrist -> "konflikt_anlauf", Warnung, und
    dazu der Satz, dass ein Neustart genau so aussieht. Niemand soll
    nachts nach einer Ueberlappung suchen.
  - Konflikt darueber hinaus -> "konflikt_dauerhaft", Fehler, mit der
    Dauer und der Abhilfe. Weil der Grund-Schluessel wechselt, laesst
    nc.meldetakt die Eskalation SOFORT durch statt sie in die
    15-Minuten-Drossel zu stecken — der Wechsel ist die Nachricht.

Das Modul ist **bot-frei und uhrfrei**: es importiert `telegram` nicht (es
klassiert ueber den Klassennamen), loggt nicht selbst und liest keine
Zeit, sondern bekommt `jetzt` hereingereicht. Dieselbe Linie wie
nc.meldetakt und nc.resolvergrund — ohne Bot, ohne Netz und ohne Schlaf
pruefbar.
"""
from __future__ import annotations

import asyncio
import time
from typing import Tuple

from nc import meldetakt as _meldetakt
from nc.envnum import ziffern as _ziffern   # v5.21: statt str.isdigit() ("²")

# So lange gilt ein Konflikt als Neustart-Ueberlappung. Gemessen am Fall vom
# 18.09.: 07:23:42 erster Konflikt, 07:24:39 wieder HTTP 200 — 57 s. 90 s
# lassen Luft fuer eine zaeher sterbende alte Instanz, ohne den Fall (b) eine
# geschlagene Viertelstunde lang als harmlos auszugeben.
GNADENFRIST_S = 90.0

# So lange ohne Konflikt heisst: die Straehne ist vorbei, der naechste
# Konflikt faengt eine neue an. PTBs Wiederholungsabstand waechst bei
# anhaltendem Fehler nur in den Bereich einer halben Minute (am 18.09.
# gemessen: 6, 6, 6, 9, 12 s) — 300 s liegen weit darueber. Ohne diese
# Grenze wuerde eine Stunde spaeter ein einzelner, neuer Konflikt sofort als
# "haelt seit einer Stunde an" gemeldet, und das waere schlicht falsch.
STRAEHNE_ENDE_S = 300.0

# Zustand der laufenden Konflikt-Straehne. Ein Dict und keine Modul-Globals:
# wer zuruecksetzt, muss fuer ALLE Leser zuruecksetzen (dieselbe Falle wie
# bei _RESTREAM_ACTIVE, W18, und nc.meldetakt.ZUSTAND).
STRAEHNE: dict = {"seit": None, "zuletzt": None}

# Grund-Schluessel -> Klartext. Bewusst mit Abhilfe und bewusst mit der
# FOLGE: "Conflict" allein sagt nicht, dass Telegram-Befehle ausfallen.
GRUND = {
    "konflikt_anlauf":
        "Eine zweite getUpdates-Abfrage hat den Long-Poll uebernommen. Bei "
        "einem Neustart ist das der Normalfall — die alte Instanz haelt ihre "
        "Verbindung noch bis zu einer Minute. Hoert es binnen der Gnadenfrist "
        "auf, war es genau das und nichts ist zu tun.",
    "konflikt_dauerhaft":
        "Der Konflikt haelt laenger an, als eine Neustart-Ueberlappung dauern "
        "kann: es laeuft WIRKLICH eine zweite Instanz mit demselben "
        "BOT_TOKEN. Folge: DIESER Bot bekommt keine Telegram-Befehle mehr — "
        "die Updates gehen an die andere Instanz. Aufnahme, Restream und "
        "Moderation laufen unbeeindruckt weiter, deshalb faellt es sonst "
        "nirgends auf. Abhilfe: auf ALLEN Maschinen (auch der Test-Box) "
        "nachsehen — pgrep -af 'python3.*bot.py' — und die zweite beenden: "
        "sudo systemctl stop tiktok-bot bzw. kill <PID>.",
    "konflikt_webhook":
        "Fuer diesen Token ist ein Webhook eingetragen, und Telegram laesst "
        "getUpdates und Webhook nicht nebeneinander zu. Folge: keine "
        "Telegram-Befehle. Abhilfe: curl -s "
        "'https://api.telegram.org/bot<TOKEN>/deleteWebhook' — danach "
        "greift das Polling beim naechsten Versuch von selbst.",
    "token_ungueltig":
        "Telegram lehnt das BOT_TOKEN ab. Das heilt nicht von selbst: die "
        "Telegram-Befehle bleiben aus, bis der Token stimmt. Abhilfe: "
        "BOT_TOKEN in der .env gegen den Wert aus dem BotFather pruefen "
        "(/mybots -> API Token), auf Leerzeichen und Zeilenumbrueche achten.",
    "verboten":
        "Telegram antwortet mit 403. Meist ist der Bot aus dem Chat geworfen "
        "oder blockiert worden. Abhilfe: den Bot der Gruppe erneut "
        "hinzufuegen bzw. den Chat wieder oeffnen.",
    "zu_schnell":
        "Telegram drosselt (429, Flood-Limit) und nennt eine Wartezeit. PTB "
        "haelt sie selbst ein. Haelt es an, fragt der Bot zu haeufig ab — "
        "dann gehoert das Poll-Intervall hoch.",
    "zeitueberschreitung":
        "Telegram hat nicht rechtzeitig geantwortet. Einzeln harmlos (der "
        "Long-Poll laeuft in seine eigene Frist), dauerhaft ein Netz- oder "
        "Proxy-Problem. PTB versucht es selbst weiter.",
    "netz":
        "Telegram ist nicht erreichbar (DNS, Route, Proxy oder TLS). PTB "
        "versucht es selbst weiter; bleibt es dabei, hilft nur ein Blick auf "
        "das Netz der Box: curl -s https://api.telegram.org/ >/dev/null && "
        "echo erreichbar.",
}

# Welche Stufe gehoert zu welchem Grund. Ein Dauerkonflikt und ein falscher
# Token sind Ausfaelle des Dienstes und gehoeren auf `error` — alles andere
# heilt sich und waere auf `error` nur Rauschen, das die echten Faelle
# zudeckt. Genau daran ist der Discord-Gateway-Tod monatelang vorbeigelaufen,
# nur in die andere Richtung (CLAUDE.md).
FEHLERSTUFE = ("konflikt_dauerhaft", "konflikt_webhook", "token_ungueltig")


def text(grund: str) -> str:
    """Klartext zu einem Grund-Schluessel. Unbekannt -> der Schluessel selbst,
       damit eine neue Kategorie im Log auftaucht statt zu verschwinden."""
    return GRUND.get(grund, grund or "unbekannt")


def ist_fehler(grund: str) -> bool:
    """Gehoert dieser Grund auf `error` (statt auf `warning`)?"""
    return grund in FEHLERSTUFE


def _klassenname(exc) -> str:
    return type(exc).__name__ if exc is not None else ""


def grund(exc, jetzt: float) -> Tuple[str, float]:
    """Was ist da schiefgegangen? -> (grund_schluessel, dauer_s)

    `dauer_s` ist nur beim Konflikt von Belang: die Laenge der laufenden
    Straehne in Sekunden. Sonst 0.0.

    Klassiert wird ueber den KLASSENNAMEN, nicht ueber isinstance: dieses
    Modul soll ohne installiertes python-telegram-bot importierbar und
    pruefbar bleiben (nc/ ist bot-frei, und die Suite laeuft ohne das
    Paket). Der Klassenname ist dafuer stabil genug — er ist Teil der
    oeffentlichen API von telegram.error.
    """
    name = _klassenname(exc)
    meldung = str(exc or "")
    if name == "Conflict":
        # Zwei Konflikte mit voellig verschiedener Abhilfe, und nur der Text
        # unterscheidet sie. Telegram schreibt beim Webhook-Fall woertlich
        # "can't use getUpdates method while webhook is active".
        if "webhook" in meldung.lower():
            return "konflikt_webhook", 0.0
        return _konflikt_straehne(jetzt)
    if name == "InvalidToken":
        return "token_ungueltig", 0.0
    if name == "Forbidden":
        return "verboten", 0.0
    if name == "RetryAfter":
        return "zu_schnell", 0.0
    if name == "TimedOut":
        return "zeitueberschreitung", 0.0
    if name == "NetworkError":
        return "netz", 0.0
    # Unbekanntes bekommt den Klassennamen IN den Schluessel. Ein Sammeltopf
    # "unbekannt" wuerde zwei verschiedene neue Fehlerbilder zu einem
    # verschmelzen — und dann schluckt die Drossel das zweite, weil sich der
    # Grund fuer sie nicht geaendert hat.
    return ("unbekannt:%s" % (name or "?"), 0.0)


def _konflikt_straehne(jetzt: float) -> Tuple[str, float]:
    """Laeuft der Konflikt noch im Anlauf oder schon dauerhaft?"""
    jetzt = float(jetzt)
    seit, zuletzt = STRAEHNE["seit"], STRAEHNE["zuletzt"]
    if seit is None or zuletzt is None or (jetzt - zuletzt) > STRAEHNE_ENDE_S:
        # Neue Straehne — entweder die erste oder eine nach langer Ruhe.
        STRAEHNE["seit"] = jetzt
        STRAEHNE["zuletzt"] = jetzt
        return "konflikt_anlauf", 0.0
    STRAEHNE["zuletzt"] = jetzt
    dauer = jetzt - float(seit)
    if dauer > GNADENFRIST_S:
        return "konflikt_dauerhaft", dauer
    return "konflikt_anlauf", dauer


# ══════════════════════════════════════════════════════════════════════════
# v5.11.4 (TG-1): der Telegram-Start mit Wiederanlauf
# ══════════════════════════════════════════════════════════════════════════
#
# Bis hierher liefen `initialize()`, `start()` und `start_polling()` genau
# EINMAL. Jede Ausnahme wurde ein ERROR, und dann nichts mehr — PTB versucht
# es selbst nicht erneut (`bootstrap_retries` steht per Vorgabe auf 0). Nach
# einem Neustart, waehrend api.telegram.org kurz nicht erreichbar war, blieben
# die Telegram-Befehle bis zum naechsten HAENDISCHEN Neustart aus: der Prozess
# lief weiter, also griffen weder Exitcode 4 (W100) noch OnFailure noch
# Restart=always. Nichts stuerzte ab, es ging nur nichts.
#
# Endgueltig ist nur, was kein Warten heilt: ein abgelehntes Token. Alles
# andere — Netz, Zeitlimit, Flood-Wait, und auch das Unbekannte — wird mit
# gedeckelter Pause wiederholt. Ein unbekannter Fehler, der deterministisch
# ist, kostet damit hoechstens eine gedrosselte ERROR-Zeile je Viertelstunde;
# ein voruebergehender, den die Liste nicht kennt, kostete sonst wieder den
# ganzen Telegram-Teil bis zum Neustart.

START_ENDGUELTIG = frozenset({"InvalidToken", "Forbidden", "Unauthorized"})
START_PAUSE_MIN_S = 5.0
START_PAUSE_MAX_S = 300.0
# Ein Flood-Wait gilt, auch wenn er laenger ist als die Deckelung — ein Start
# vor Ablauf bekommt nur den naechsten RetryAfter. Begrenzt trotzdem, damit
# ein unsinniger Wert den Start nicht auf Tage verschiebt.
START_FLOOD_MAX_S = 3600.0
START_KANAL = "telegram-start"


def start_endgueltig(exc) -> bool:
    """Heilt Warten diesen Startfehler NICHT? Ueber die ganze Klassenkette,
       nicht nur den letzten Namen — und ueber Namen statt isinstance, aus
       demselben Grund wie bei `grund()` (bot-frei pruefbar)."""
    if exc is None:
        return False
    return bool({k.__name__ for k in type(exc).__mro__} & START_ENDGUELTIG)


def start_pause(versuch: int, exc=None) -> float:
    """Pause vor dem naechsten Versuch: 5, 10, 20 … hoechstens 300 s —
       laenger nur, wenn Telegram selbst einen Flood-Wait nennt."""
    pause = min(START_PAUSE_MAX_S, START_PAUSE_MIN_S * (2 ** max(0, int(versuch) - 1)))
    wunsch = getattr(exc, "retry_after", None)
    if hasattr(wunsch, "total_seconds"):        # PTB >= 21: timedelta
        wunsch = wunsch.total_seconds()
    if isinstance(wunsch, (int, float)) and wunsch > pause:
        pause = min(float(wunsch), START_FLOOD_MAX_S)
    return float(pause)


async def starten(schritt, log, schlafen=None, uhr=None) -> int:
    """`schritt()` so lange versuchen, bis er gelingt. -> Zahl der Versuche.

    Wirft die Ausnahme weiter, wenn sie endgueltig ist (`start_endgueltig`) —
    der Aufrufer (run_bot) stirbt dann, und `_fatal_vom_botteil` macht daraus
    Exitcode 4. Ein Abbruch (`CancelledError`) geht ungefangen durch.

    Jeder Fehlversuch ist ein ERROR, gedrosselt ueber nc.meldetakt je
    (Kanal, Fehlerklasse): beim ersten mit Traceback, danach hoechstens alle
    15 Minuten mit der Zahl der verschluckten. Ohne Drossel waeren das bei
    300 s Pause zwoelf Bloecke je Stunde fuer einen Zustand, den der Betreiber
    nach dem ersten kennt.
    """
    schlafen = schlafen or asyncio.sleep
    uhr = uhr or time.monotonic
    versuch = 0
    while True:
        versuch += 1
        try:
            await schritt()
        except Exception as e:
            if start_endgueltig(e):
                log.error("Telegram-Start ENDGUELTIG abgelehnt (%s: %s) — BOT_TOKEN "
                          "pruefen (@BotFather, /token; ein neu erzeugtes Token macht "
                          "das alte sofort ungueltig). Der Bot beendet sich mit "
                          "Exitcode 4, damit systemd es meldet.", _klassenname(e), e)
                raise
            pause = start_pause(versuch, e)
            laut, unterdrueckt = _meldetakt.melden(START_KANAL, _klassenname(e), uhr())
            if laut:
                log.error("Telegram-Start fehlgeschlagen (Versuch %d, %s: %s) — neuer "
                          "Versuch in %.0f s. Telegram-Befehle sind bis dahin AUS; "
                          "Dashboard, Aufnahme, Restream und Discord laufen weiter. "
                          "Haeufig: api.telegram.org nicht erreichbar, Netz/Proxy "
                          "(RECORD_PROXY/Tunnel).%s", versuch, _klassenname(e), e,
                          pause, _meldetakt.zusatz(unterdrueckt),
                          exc_info=(versuch == 1))
            await schlafen(pause)
            continue
        if versuch > 1:
            log.warning("Telegram-Start nach %d Versuchen gelungen — Befehle wieder "
                        "empfangsbereit.", versuch)
        _meldetakt.zuruecksetzen(START_KANAL)
        return versuch


def zuruecksetzen() -> None:
    """Die Konflikt-Straehne vergessen. Nach einem sauberen Start oder in der
       Pruefung — ohne das traegt ein Testlauf den Zustand in den naechsten."""
    STRAEHNE["seit"] = None
    STRAEHNE["zuletzt"] = None


def dauer_text(dauer_s: float) -> str:
    """Die Dauer als Klartext fuer die Meldung. Ohne Nachkommastellen: es geht
       um 'seit zwei Minuten', nicht um 127,4 Sekunden."""
    s = int(max(0.0, float(dauer_s or 0.0)))
    if s < 120:
        return "%d s" % s
    if s < 7200:
        return "%d min" % (s // 60)
    return "%d h" % (s // 3600)


# ═════════════════════════════════════════════════════════════════════════
# v4.2-W132: Ist das ueberhaupt eine Telegram-Chat-ID?
# ═════════════════════════════════════════════════════════════════════════
#
# Im Log vom 30.10. gingen ueber eine Stunde lang Aufnahmen an den "Chat"
# 1521964594653036677 — jedesmal 'chat not found', jedesmal nach einem
# vollstaendigen ffmpeg-Zerlegen von bis zu 1,5 GB auf einer Box, die
# ohnehin bei Load 7,9 stand. Die Zahl ist keine Telegram-ID, sondern eine
# Discord-Guild: `/track` in Discord legt das Tracking unter
# `DISCORD_TRACK_GROUP_ID or inter.guild_id` an, und ohne den Schalter ist
# das die Guild. Der Upload faechert danach ueber ALLE Trackings des Nutzers
# auf, also auch an diese "Gruppe".
#
# Telegram sagt dazu selbst: eine Chat-ID hat "at most 52 significant bits"
# (Bot-API, Feld `Chat.id`). Discord-Snowflakes liegen seit Mitte 2015 jenseits
# von 2**56. Die Grenze trennt also sauber, ohne eine Liste zu pflegen.
TELEGRAM_ID_BITS = 52


def ist_telegram_chat(chat_id) -> bool:
    """Kann `chat_id` eine Telegram-Chat-ID sein?

    0 und Nicht-Zahlen sind keine — `added_by=0` und `group_id=0` (Discord
    ohne Guild) landen sonst als Ziel im Versand. Ein `@kanalname` ist fuer
    die Bot-API zulaessig und bleibt durchgelassen.
    """
    # Ohne try/except: "keine Zahl" ist hier die Antwort, kein Fehler.
    if isinstance(chat_id, bool):
        return False                    # bool ist ein int — aber kein Chat
    if isinstance(chat_id, str):
        s = chat_id.strip()
        if s.startswith("@"):
            return len(s) > 1
        ziffern = s[1:] if s.startswith("-") else s
        if not _ziffern(ziffern):
            return False
        chat_id = int(s)
    if not isinstance(chat_id, int):
        return False
    n = chat_id
    return n != 0 and abs(n) < (1 << TELEGRAM_ID_BITS)


# ═════════════════════════════════════════════════════════════════════════
# v4.2-W167: wohin der Upload einer Discord-Aufnahme geht
# ═════════════════════════════════════════════════════════════════════════
#
# Gemeldet am 07.11.: „Telegram uploads funktionieren nicht mehr". Im Log
# derselben Nacht: @jazzlegrande_ — per Discord-/track angelegt — hatte als
# einziges Ziel die Guild 1521964594653036677. Der Upload wurde aufgeschoben,
# im Fenster als „keine Telegram-Chat-ID" verworfen, und die Aufnahme kam
# nie in Telegram an. W132 hat das laut gemacht, aber nicht geloest: die
# Abhilfe war, jedes Tracking von Hand neu anzulegen.


def ersatz(track_gruppe, erlaubte):
    """Die Telegram-Gruppe, die eine Discord-Aufnahme bekommt — oder None.

    Zuerst DISCORD_TRACK_GROUP_ID (`track_gruppe`), dann die freigeschalteten
    Chats (ALLOWED_CHAT_IDS), Gruppen (negative IDs) vor Einzelchats und
    sortiert — damit es bei jedem Start dieselbe ist."""
    if ist_telegram_chat(track_gruppe):
        return track_gruppe
    liste = sorted((k for k in (erlaubte or ()) if ist_telegram_chat(k)),
                   key=lambda k: (int(k) >= 0, int(k)))
    return liste[0] if liste else None


def nur_telegram(roh):
    """Fan-out-Ziele -> (Telegram-Ziele ohne Doppel, ausgelassene Discord-IDs).

    v4.2-W168: ersetzt `ziele()` aus W167. Dort bekam ein Discord-/track-
    Tracking ersatzweise eine Telegram-Gruppe — entschieden am 07.11.: diese
    Nutzer sind NUR Discord. Ihre Aufnahmen gehen in den Clip-Kanal, nicht
    nach Telegram. Ausgelassen wird laut (der Aufrufer meldet die IDs)."""
    aus, discord = [], []
    for z in roh or ():
        if not ist_telegram_chat(z):
            if z not in discord:
                discord.append(z)
            continue
        if z not in aus:
            aus.append(z)
    return aus, discord


# ═════════════════════════════════════════════════════════════════════════
# v4.2-W168: die Standardgruppe des Dashboards ist eine TELEGRAM-Gruppe
# ═════════════════════════════════════════════════════════════════════════
#
# Gemeldet am 07.11.: „User die per Dashboard hinzugefuegt werden, werden als
# Default im Discord angelegt und auch so behandelt." Die Aufloesung nahm die
# meistgenutzte group_id — bei vielen Discord-/track-Eintraegen die Guild —
# und als Rueckfall ausdruecklich DISCORD_GUILD_ID. Ein Dashboard-Nutzer bekam
# damit die Guild als Ziel, und seine Aufnahmen gingen nie nach Telegram.


def standardgruppe(dashboard_gid=0, tages_gid=0, meistgenutzt=(), discord_track_gid=0,
                   erlaubte=()):
    """Die Telegram-Gruppe fuer Trackings aus dem Dashboard — oder 0.

    Reihenfolge: DASHBOARD_TRACK_GROUP_ID, DAILY_SUMMARY_CHAT_ID, die
    meistgenutzte TELEGRAM-Gruppe der Trackings (`meistgenutzt` absteigend),
    DISCORD_TRACK_GROUP_ID, dann die freigeschalteten Chats (Gruppen zuerst).
    Eine Discord-Guild ist nie eine Antwort."""
    for k in (dashboard_gid, tages_gid, *(meistgenutzt or ()), discord_track_gid):
        if ist_telegram_chat(k):
            return int(k)
    return int(ersatz(0, erlaubte) or 0)


def dashboard_umzug(zeilen, ziel, vorhanden_im_ziel):
    """Plan fuer Dashboard-Trackings (added_by=0), die noch an einer
    Discord-Guild haengen. -> (umziehen: [id], doppelt: [id])

    `zeilen`: [(id, username, group_id)]; `vorhanden_im_ziel`: Namen, die in
    der Zielgruppe schon getrackt werden — die Guild-Zeile ist dann eine
    Dublette und wird entfernt statt umgezogen (sonst UNIQUE-Bruch oder zwei
    Aufnahmen desselben Nutzers)."""
    umziehen, doppelt = [], []
    if not ist_telegram_chat(ziel):
        return umziehen, doppelt
    gesehen = {(u or "").lower() for u in vorhanden_im_ziel or ()}
    for tid, username, gid in zeilen or ():
        if ist_telegram_chat(gid):
            continue
        key = (username or "").lower()
        if key in gesehen:
            doppelt.append(tid)
        else:
            gesehen.add(key)
            umziehen.append(tid)
    return umziehen, doppelt


# ═════════════════════════════════════════════════════════════════════════
# v4.2-W175: einfache Gruppe -> Supergruppe (ChatMigrated)
# ═════════════════════════════════════════════════════════════════════════
#
# Wandelt Telegram eine Gruppe in eine Supergruppe um (Forum einschalten,
# oeffentlicher Link, >200 Mitglieder, Admin-Rechte geaendert), bekommt sie
# eine NEUE Chat-ID. Die alte antwortet auf jeden Versand mit `ChatMigrated`
# — und das fing bis hier niemand: `_safe_send` landete im allgemeinen
# `TelegramError`-Zweig auf warning, der Video-Versand meldete „Telegram: …"
# je Teil, und `_is_authorized` liess Befehle aus der neuen Gruppe still
# fallen, weil ALLOWED_CHAT_IDS die alte ID traegt. Nichts stuerzte ab — es
# kam bloss nichts mehr an.


def migration_plan(zeilen, alt, neu):
    """Plan fuer die Trackings einer migrierten Gruppe. -> (umziehen, doppelt)

    `zeilen`: [(id, username, group_id)] — alle Trackings mit group_id alt
    ODER neu. Steht ein Nutzer schon unter der neuen ID (jemand hat ihn dort
    nach der Umwandlung neu angelegt), ist die alte Zeile eine Dublette:
    UNIQUE(group_id, username) verbietet das Umschreiben, und zwei Zeilen
    hiessen zwei Aufnahmen desselben Nutzers. Dieselbe Regel wie
    `dashboard_umzug`."""
    umziehen, doppelt = [], []
    if not ist_telegram_chat(alt) or not ist_telegram_chat(neu) or alt == neu:
        return umziehen, doppelt
    gesehen = {(u or "").lower() for _t, u, g in zeilen or () if g == neu}
    for tid, username, gid in zeilen or ():
        if gid != alt:
            continue
        key = (username or "").lower()
        if key in gesehen:
            doppelt.append(tid)
        else:
            gesehen.add(key)
            umziehen.append(tid)
    return umziehen, doppelt


def migriert_erlaubt(chat_id, erlaubte, abbildung) -> bool:
    """Ist `chat_id` die neue ID eines freigeschalteten Chats?

    ALLOWED_CHAT_IDS steht in der .env und kann sich zur Laufzeit nicht
    selbst nachziehen. Bis der Betreiber sie anpasst, gilt die neue ID einer
    freigeschalteten alten — sonst sperrt eine Umwandlung, die Telegram
    ausloest, die eigene Gruppe aus."""
    if chat_id is None:
        return False
    return any(abbildung.get(alt) == chat_id for alt in (erlaubte or ()))
