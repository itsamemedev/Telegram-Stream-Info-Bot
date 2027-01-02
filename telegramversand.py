"""telegramversand.py — der Versandweg der Aufnahmen (v4.2-W19).

381 Zeilen, die eine fertige Aufnahme nach Telegram bringen: teilen, hochladen,
auf Sperren und Fehler reagieren, das Thema im Forum treffen, tote Chats
merken. Zusammen mit nc/videoteil.py (W11, das ffmpeg-Teilen) ist das der
komplette Weg von der Datei zum Abonnenten.

**Warum bot-seitig und nicht unter nc/** — dieselbe Grenze wie bei
discordbot.py (W15): die Datei faengt `telegram.error`-Ausnahmen ab und
braucht die echten Klassen zur Laufzeit. `nc/*` bleibt bot-frei, und der
Vertrags-Job der CI installiert dort nur wenige Pakete; ein
`from telegram.error import …` unter nc/ haette ihn an einem nackten
ImportError sterben lassen, ohne dass ein einziger Vertrag laeuft.
Die Grenze in die andere Richtung gilt auch hier: **kein `from bot import`.**

Der Rumpf ist ZEICHENGLEICH aus bot.py uebernommen; die fuenf Helfer, die
dort bleiben, werden als Modul-Globale belegt. Begruendung wie in W15/W16/W17:
ein Umschreiben auf Attributzugriffe haette jede Zeile zu einer moeglichen
Regression gemacht, fuer einen Pfad, den hier nichts wirklich ausfuehren kann
— es gibt weder ffmpeg noch einen Telegram-Server.

**Was dieser Pfad im Betrieb schon gekostet hat:** eine Chat-ID, die Telegram
mit `chat not found` beantwortet, laesst jeden Upload scheitern. Ohne die
Tot-Markierung unten laeuft der Bot dann fuer JEDE Aufnahme durch die
komplette Teil- und Retry-Kette, bevor er aufgibt.
"""

import asyncio
import logging
import os
import re
import time

from telegram.constants import ParseMode
from telegram.error import (
    BadRequest, ChatMigrated, Forbidden, NetworkError, RetryAfter, TelegramError,
)

from nc import meldetakt as _nc_meldetakt
from nc import tgmeldung as _nc_tgmeldung
from nc import uploadschlange as _nc_uschlange
from nc import videosteckbrief as _nc_steckbrief
from nc import videoteil as _nc_videoteil
from nc.i18n import t
from nc.textmore import _video_caption
from nc.textutil import safe

log = logging.getLogger("TikTokBot")

# ══════════════════════════════════════════════════════════════════════════
# Vom Bot belegt — siehe konfiguriere(). Vorher None: ein Zugriff davor soll
# krachen und nicht still eine Aufnahme verschlucken.
# ══════════════════════════════════════════════════════════════════════════
_chat_migriert = None   # v4.2-W175: Gruppe wurde Supergruppe -> Trackings umschreiben
_ensure_topic = None    # legt das Forum-Thema des Users an bzw. findet es
_is_dead = None         # ist dieser Chat als unerreichbar gemerkt?
_mark_dead = None       # Chat als unerreichbar merken
_safe_send = None       # Textversand mit denselben Sperr-/Fehlerregeln
_topic_forget = None    # gemerktes Thema verwerfen (Forum geloescht/umgebaut)

_PFLICHT = ("chat_migriert", "ensure_topic", "is_dead", "mark_dead", "safe_send",
            "topic_forget")


def konfiguriere(**kw):
    """Der Bot reicht seine fuenf Helfer einmal beim Start herein.

    Unbekannte UND fehlende Schluessel sind ein Fehler: ein stiller None
    hiesse hier, dass eine fertige Aufnahme beim Versand mit
    `NoneType is not callable` verschwindet — nach der Aufnahme, also genau
    dann, wenn die Daten schon da sind und nur noch rausgehen muessen.
    """
    unbekannt = sorted(set(kw) - set(_PFLICHT))
    fehlt = sorted(set(_PFLICHT) - set(kw))
    if unbekannt or fehlt:
        raise ValueError(
            "telegramversand.konfiguriere: unbekannt=%s fehlt=%s" % (unbekannt, fehlt))
    g = globals()
    for k, v in kw.items():
        g["_" + k] = v


# Laenger wartet ein Teil nicht auf Telegrams Drossel. Bis v5.42 wurden daraus
# hoechstens 120 s und EIN Versuch: verlangte Telegram 300 s, war der Teil weg.
# Jetzt merkt sich der Eintrag den Zeitpunkt, und die Warteschlange kommt danach.
DROSSEL_MAX_S = 120
NETZ_ABBRUCH = 2          # so viele Teile in Folge am Netz gescheitert -> Rest spaeter


def strom(fh):
    """Die offene Datei als Strom an Telegram, statt sie vorher ganz zu lesen.

    v5.43-W31: python-telegram-bot liest eine Datei sonst schon beim Aufruf
    komplett ein, auf dem Event-Loop. Gemessen mit Teilen zu 43 MB: drei Gruppen
    gleichzeitig 870 MB Arbeitsspeicher und 175 ms Stillstand, als Strom 1 MB
    und 1 ms. Den Schalter gibt es seit python-telegram-bot 21.5."""
    from telegram import InputFile
    try:
        return InputFile(fh, read_file_handle=False)
    except TypeError:
        laut, weg = _nc_meldetakt.melden("tg-strom", "alt", time.monotonic(), abstand_s=6 * 3600)
        if laut:
            log.warning("python-telegram-bot ist aelter als 21.5 — jeder Upload liegt ganz im "
                        "Arbeitsspeicher. Abhilfe: pip install -U python-telegram-bot%s",
                        _nc_meldetakt.zusatz(weg))
        return fh


class _Quelle:
    """Ein Teil, den mehrere Gruppen bekommen. Hochgeladen wird er EINMAL.

    v5.43: bis hier lud jede Gruppe dieselben Teile selbst hoch. Die Leitung
    teilt sich die Box mit der Sendung; drei Gruppen brauchten dreimal so lange
    und dreimal so viel davon. Telegram gibt nach dem ersten Upload eine
    Kennung (`file_id`) zurueck, und damit geht der Teil sofort in jede weitere."""

    def __init__(self, pfad):
        self.pfad = pfad
        self.sperre = asyncio.Lock()
        self.file_id = None
        self._angaben = None

    async def angaben(self):
        if self._angaben is None:
            self._angaben = await _nc_steckbrief.lesen(self.pfad)
        return self._angaben


def _wartezeit(e):
    """Telegrams „warte n Sekunden" aus einer Ablehnung — None, wenn es keine ist.

    B46, aus dem Live-Log: „BadRequest: Too many requests: retry after 8" — die
    429 kommt nicht immer als RetryAfter an."""
    if isinstance(e, RetryAfter):
        s = getattr(e, "retry_after", 30)
        return float(s.total_seconds() if hasattr(s, "total_seconds") else s)
    text = str(e).lower()
    if "too many requests" not in text and "retry after" not in text:
        return None
    m = re.search(r"retry after (\d+)", text)
    return float(m.group(1)) if m else 15.0


def _zu_gross(text):
    return any(w in text for w in ("file is too big", "too large", "413"))


class _Versand:
    """Eine Gruppe und was beim Senden dorthin gilt.

    `art` sagt, woran der letzte Fehlschlag lag (nc.uploadschlange.NETZ),
    `fruehestens`, ab wann Telegram wieder etwas annimmt."""

    def __init__(self, chat_id, bot, username, thema, fremdes_thema):
        self.chat_id = chat_id        # v4.2-W175: aendert sich, wenn die Gruppe umzieht
        self.bot = bot
        self.username = username
        self.fremd = fremdes_thema    # v5.32-W20: nicht das Thema des Streamers
        self.art = None
        self.fruehestens = 0.0
        # F28: write_timeout ist bei python-telegram-bot 20 s — zu kurz fuer 50 MB
        # auf einem normalen Anschluss. Mit Reserve.
        self.optionen = dict(read_timeout=120, write_timeout=600, connect_timeout=30,
                             pool_timeout=10)
        # Forum-Thema je Nutzer: steckt in JEDEM Versand, auch in Wiederholungen.
        if thema:
            self.optionen["message_thread_id"] = thema

    async def _abschicken(self, quelle, text):
        """Ein Aufruf an Telegram: beim ersten Mal die Datei, danach ihre Kennung."""
        optionen = dict(self.optionen, caption=text, parse_mode=ParseMode.HTML,
                        supports_streaming=True)
        async with quelle.sperre:
            if quelle.file_id is None:
                angaben = await quelle.angaben()
                with open(quelle.pfad, "rb") as fh:                          # C5
                    antwort = await self.bot.send_video(self.chat_id, strom(fh),
                                                        **angaben, **optionen)
                quelle.file_id = getattr(getattr(antwort, "video", None), "file_id", None)
                return
        await self.bot.send_video(self.chat_id, quelle.file_id, **optionen)

    async def teil(self, quelle, text):
        """Einen Teil senden, mit Telegrams eigenen Regeln. -> (ok, Grund)"""
        netz = gewartet = 0
        umgezogen = False
        self.art = None
        while True:
            # V37-B97: die Sperre lesen, bevor gesendet wird — im Log standen
            # 176 gleiche Fehler in einer Nacht.
            if _is_dead(self.chat_id):
                self.art = "chat"
                return False, ("Chat-ID gesperrt (zuvor 'chat not found') — "
                               "Upload übersprungen. TELEGRAM_CHAT_ID prüfen: der Bot "
                               "muss Mitglied des Chats sein und ihn einmal gesehen haben.")
            try:
                await self._abschicken(quelle, text)
                return True, None
            except Forbidden as e:
                # User hat den Bot blockiert oder Chat ist nicht erreichbar
                _mark_dead(self.chat_id)
                self.art = "chat"
                return False, f"Chat verloren (Forbidden): {e}"
            except (RetryAfter, BadRequest) as e:
                warte = _wartezeit(e)
                if warte is None:
                    grund = self._abgelehnt(e, quelle)
                    if grund:
                        return False, grund
                elif warte > DROSSEL_MAX_S or gewartet >= 3:
                    self.art, self.fruehestens = "drossel", time.time() + warte + 1
                    return False, f"Telegram bremst: {e}"
                else:
                    gewartet += 1
                    log.warning(f"Telegram bremst, {warte:.0f}s — warte und versuche erneut")
                    await asyncio.sleep(warte + 1)
            except (NetworkError, asyncio.TimeoutError) as e:
                if _zu_gross(str(e).lower()):
                    self.art = "groesse"
                    return False, f"Datei zu groß für Telegram (limit 50 MB für Bots): {e}"
                self.art = "netz"
                if netz:
                    return False, f"Netzwerk/Timeout (auch nach Retry): {e}"
                netz = 1
                # Ein Timeout kann auch heissen: angekommen, nur die Antwort
                # nicht. Nachsehen kann ein Bot das nicht. Lieber doppelt als keins.
                log.warning(f"Upload Netzwerk/Timeout ({e}) — Retry in 8s")
                await asyncio.sleep(8)
            except ChatMigrated as e:
                # v4.2-W175: bisher „Telegram: …" je Teil, und das fuer jede
                # Aufnahme — die alte Gruppen-ID nimmt nie wieder etwas an.
                alt, neu = self.chat_id, getattr(e, "new_chat_id", None)
                if not neu or umgezogen:
                    return False, f"Chat migriert, neue ID unbekannt: {e}"
                umgezogen = True
                await _chat_migriert(alt, neu)
                self.chat_id = neu
                self.optionen.pop("message_thread_id", None)   # Thema der alten Gruppe
            except TelegramError as e:
                self.art = "telegram"
                return False, f"Telegram: {e}"

    def _abgelehnt(self, e, quelle):
        """BadRequest: endgueltig (-> Grund) oder behebbar (-> "", noch einmal)?"""
        msg = str(e).lower()
        if quelle.file_id is not None and "file" in msg and "identifier" in msg:
            log.warning("Telegram nimmt die Kennung eines Teils nicht an (%s) — er wird neu "
                        "hochgeladen.", e)
            quelle.file_id = None
            return ""
        if _zu_gross(msg):
            self.art = "groesse"
            return f"Datei zu groß für Telegram (limit 50 MB für Bots): {e}"
        if "chat not found" in msg or "peer_id_invalid" in msg:
            _mark_dead(self.chat_id)
            self.art = "chat"
            return f"Chat-ID ungültig: {e}"
        if self.optionen.get("message_thread_id") and any(w in msg for w in (
                "thread not found", "message thread", "topic_deleted", "topic was deleted",
                "topic_closed", "topic is closed")):
            # Topic geloescht/geschlossen → Mapping verwerfen und OHNE Thread in
            # den Haupt-Chat senden, statt den Upload zu verlieren.
            if not self.fremd:
                _topic_forget(self.chat_id, self.username)
            self.optionen.pop("message_thread_id", None)
            log.info(f"Topic für @{self.username} weg → Upload geht in den Haupt-Chat")
            return ""
        self.art = "telegram"
        return f"BadRequest: {e}"

    async def erreichbar(self):
        """Vor dem Zerlegen: antwortet Telegram, und gibt es die Gruppe noch? -> Grund oder ""

        v5.43: ohne Netz zerlegte der Bot jede Aufnahme (noch einmal ihre Groesse
        auf der Platte) und scheiterte dann an jedem Teil. „sendet ein Video …"
        in der Gruppe kostet einen Aufruf und sagt dasselbe vorher."""
        for versuch in (1, 2):
            try:
                await self.bot.send_chat_action(self.chat_id, "upload_video")
                break
            except (Forbidden, BadRequest) as e:
                if isinstance(e, Forbidden) or "chat not found" in str(e).lower():
                    _mark_dead(self.chat_id)
                    self.art = "chat"
                    return f"Chat verloren: {e}"
                break
            except (NetworkError, asyncio.TimeoutError) as e:
                if versuch == 2:
                    self.art = "netz"
                    return f"Telegram nicht erreichbar: {e}"
                await asyncio.sleep(8)
            except TelegramError as e:
                log.info("Upload @%s: Vorabfrage an %s unklar (%s)", self.username, self.chat_id, e)
                break
        return ""                   # alles andere klaert der Versand selbst


async def split_and_send_video(chat_id, filepath, bot_app, username,
                               started_at=None, ended_at=None, ergebnis=None,
                               unterschrift=None, thema=None, fortschritt=None, melden=True):
    """Eine Aufnahme nach Telegram, notfalls in Teilen. Wirft nicht (bis auf
    CancelledError) — was herauskam, steht in `ergebnis`: `gesendet`, `fehler`,
    `grund`, `art` und, solange etwas fehlt, `fortschritt` (der Stand je Teil).

    v5.32-W20: `unterschrift` (fertiges HTML) ersetzt die der Aufnahme — der
    Aufrufer schickt dann etwas Eigenes und meldet einen Fehlschlag selbst.
    `thema` None: das Forum-Thema des Streamers; sonst genau dieses, 0 heisst
    keines. v5.43-W31: `fortschritt` aus der Warteschlange beschraenkt auf die
    Teile, die noch fehlen; `melden=False` heisst, der Aufrufer sagt der Gruppe
    selbst, was fehlt und ob es nachkommt."""
    erg = {} if ergebnis is None else ergebnis
    melden = melden and not unterschrift

    async def _sagen(titel, *zeilen):
        # _safe_send kennt die Sperre selbst und wirft nie (Vertrag von bot._safe_send).
        if melden:
            await _safe_send(bot_app.bot, versand.chat_id if versand else chat_id,
                             _nc_tgmeldung.uploadfehler(titel, username, *zeilen),
                             parse_mode=ParseMode.HTML, disable_notification=True,
                             disable_web_page_preview=True)

    versand = None
    # v4.2-W132: die Sperre VOR dem Zerlegen fragen. Am 30.10. zerlegte die Box
    # Aufnahmen bis 1,5 GB, nur um beim ersten Teil "abgebrochen" zu melden, und
    # das bei Load 7,9 neben einem laufenden Restream.
    if _is_dead(chat_id):
        _grund = ("Chat-ID gesperrt (zuvor 'chat not found' oder keine "
                  "Telegram-ID) — Upload übersprungen. TELEGRAM_CHAT_ID bzw. "
                  "das Tracking prüfen.")
        log.error("Upload @%s fehlgeschlagen: %s Die Aufnahme bleibt auf dem "
                  "Server: %s", username, _grund, filepath)
        erg.update(grund=_grund, art="chat")
        await _sagen(t("UPLOAD FEHLGESCHLAGEN"), f"<code>{safe(_grund)}</code>")
        return
    # Forum-Topic (Sub-Channel) pro User: je User sortiert. Kein Forum / keine
    # Rechte → None, dann ganz normal in den Chat.
    versand = _Versand(chat_id, bot_app.bot, username,
                       await _ensure_topic(chat_id, username, bot_app.bot)
                       if thema is None else thema, thema is not None)
    # v4.2-W168/W175: gezaehlt wird JEDER Fehlschlag, auch einer vor dem ersten
    # Teil — sonst haelt die Warteschlange ihn fuer einen vollen Erfolg.
    erg.setdefault("gesendet", 0)
    erg.setdefault("fehler", 0)
    geholt = False
    try:
        groesse = os.path.getsize(filepath)
        size_mb = groesse / 1024 / 1024
        log.info(f"Upload @{username}: {filepath} ({size_mb:.1f} MB) → chat {chat_id}")
        if size_mb > _nc_videoteil.ZIEL_TEIL_MB:
            grund = await versand.erreichbar()
            if grund:
                log.error(f"Upload @{username} → {chat_id} nicht begonnen: {grund}")
                erg.update(fehler=erg["fehler"] + 1, grund=grund, art=versand.art)
                await _sagen(t("UPLOAD FEHLGESCHLAGEN"), f"<code>{safe(grund[:200])}</code>")
                return
        # Die Teile kommen aus der gemeinsamen Vorbereitung aller Chats.
        geholt = True
        vorbereitet = await _teile_holen(filepath, username)
        if vorbereitet.get("fehler"):
            erg.update(fehler=erg["fehler"] + 1, grund=vorbereitet["fehler"], art="teilen")
            await _sagen(*vorbereitet["meldung"])
            return
        quellen = vorbereitet["quellen"]

        def _text(i, mb):
            return unterschrift or (
                _video_caption(username, started_at, ended_at, mb) if len(quellen) == 1 else
                _video_caption(username, started_at, ended_at, mb, part=i,
                               total_parts=len(quellen)))
        await _teile_senden(versand, quellen, erg, groesse, fortschritt, _text, _sagen)
        log.info(f"Upload @{username} → {versand.chat_id}: {erg['gesendet']}/{len(quellen)} "
                 f"parts erfolgreich")
    except Exception as e:
        # Letzter Auffang — z.B. wenn os.path.getsize crasht
        log.error(f"Video-Splitting/-Upload crash: {e}", exc_info=True)
        erg.update(fehler=erg["fehler"] + 1, grund=f"Absturz: {e}", art="absturz")
    finally:
        # AUF-5: die Teile gehen auf JEDEM Ausstieg weg — seit v5.12, sobald der
        # letzte Chat dieser Aufnahme fertig (oder abgebrochen) ist.
        if geholt:
            _teile_freigeben(filepath)


async def _teile_senden(versand, quellen, erg, groesse, fortschritt, beschriften, sagen):
    """Die Teile nacheinander an EINE Gruppe.

    v5.43: `erg["fortschritt"]` traegt von Anfang an alles, was fehlt, und
    schrumpft mit jedem Teil. Er stimmt damit auch, wenn ein Neustart mitten
    hinein faellt, und ist weg, sobald nichts mehr fehlt."""
    total = len(quellen)
    nur = _nc_uschlange.nur_fehlende(fortschritt, total, _nc_videoteil.ZIEL_TEIL_MB, groesse)
    fehlend = sorted(nur) if nur else list(range(1, total + 1))
    if nur:
        log.info("Upload @%s → %s: %d von %d Teilen sind schon da, es gehen nur die %d "
                 "fehlenden raus.", versand.username, versand.chat_id, total - len(nur), total,
                 len(nur))
    erg["fortschritt"] = {"teile": total, "grenze": _nc_videoteil.ZIEL_TEIL_MB,
                          "bytes": groesse, "fehlend": fehlend}
    pause = teil_pause_s()
    in_folge = 0
    for i in list(fehlend):
        quelle = quellen[i - 1]
        mb = os.path.getsize(quelle.pfad) / 1024 / 1024
        # Letzter Safety-Check: über dem Hard-Limit käme nur 413 zurück.
        if mb > _nc_videoteil.TELEGRAM_HARD_MB:
            log.error(f"part {i}/{total} bleibt {mb:.1f} MB > "
                      f"{_nc_videoteil.TELEGRAM_HARD_MB} MB hard limit — skip")
            erg.update(fehler=erg["fehler"] + 1, art="groesse",
                       grund=f"Teil {i}/{total} bleibt {mb:.0f} MB")
            await sagen(t("TEIL {i}/{n} ÜBERSPRUNGEN", i=i, n=total),
                        t("Dieser Teil wäre {mb} MB groß, Telegram nimmt von Bots höchstens 50 MB.",
                          mb=f"{mb:.0f}"))
            continue
        ok, err = await versand.teil(quelle, beschriften(i, mb))
        if ok:
            erg["gesendet"] += 1
            fehlend.remove(i)
            in_folge = 0
        else:
            in_folge += 1
            erg.update(fehler=erg["fehler"] + 1, grund=err, art=versand.art)
            if versand.fruehestens:
                erg["fruehestens"] = versand.fruehestens
            # V37-B97: tote Chat-ID → EINMAL melden und abbrechen. Vorher
            # scheiterte jeder Part einzeln und schickte die Fehlermeldung
            # auch noch an genau den Chat, den es nicht gibt.
            if _is_dead(versand.chat_id):
                log.error("Upload @%s abgebrochen: %s nimmt nichts mehr an (%s). Kein Retry "
                          "für die restlichen %d Parts. Ist der Bot noch in der Gruppe, und "
                          "stimmt TELEGRAM_CHAT_ID?",
                          versand.username, versand.chat_id, err, total - i + 1)
                break
            log.error(f"Upload part {i}/{total} fehlgeschlagen: {err}")
            await sagen(t("TEIL {i}/{n} FEHLGESCHLAGEN", i=i, n=total) if total > 1 else
                        t("UPLOAD FEHLGESCHLAGEN"),
                        t("Die Aufnahme liegt vollständig auf dem Server ({mb} MB).",
                          mb=f"{groesse / 1048576:.0f}"),
                        f"<code>{safe((err or '')[:200])}</code>")
            # Bremst Telegram oder ist die Leitung weg, scheitert der naechste
            # Teil genauso; die Warteschlange holt den Rest nach.
            if versand.art == "drossel" or (versand.art == "netz" and in_folge >= NETZ_ABBRUCH):
                rest = [j for j in fehlend if j > i]
                erg["fehler"] += len(rest)
                if rest:
                    erg["grund"] += f" — Rest ({len(rest)} Teile) nicht versucht"
                break
        # F34: Pause zwischen Parts gegen FloodWait. v5.12: 3 statt 5 s,
        # einstellbar (teil_pause_s) — sie gilt je Chat.
        if any(j > i for j in fehlend):
            await asyncio.sleep(pause)
    if not fehlend:
        del erg["fortschritt"]


# ══════════════════════════════════════════════════════════════════════════
# v5.12: EINE Vorbereitung je Aufnahme, egal wie viele Chats.
# ══════════════════════════════════════════════════════════════════════════
# bot._aufnahme_verteilen startet die Uploads an alle Chats gleichzeitig. Bis
# dahin teilte jeder Chat die Aufnahme neu, unter DEMSELBEN Praefix
# `<datei>_part` — nacheinander ging das, gleichzeitig haette der zweite
# Split die Teile des ersten ueberschrieben und dessen Aufraeumen sie mitten im
# Upload geloescht. Dazu waere jeder ffmpeg-Durchgang N-mal gelaufen, auf einer
# Box, die ihn schon einmal kaum vertrug (W132: Load 7,9 neben einem Restream).
# Wer zuerst kommt, bereitet vor; alle anderen warten auf dasselbe Ergebnis;
# der letzte raeumt auf.
_GEMEINSAM = {}          # Aufnahmepfad -> {"aufgabe": Task, "halter": int}


async def _teile_holen(filepath, username):
    """Die Teile dieser Aufnahme — gemeinsam fuer alle Chats.

    Der Aufrufer ruft danach IMMER _teile_freigeben (auch beim Abbruch); der
    Halter-Zaehler steigt deshalb vor dem Warten. asyncio.shield: bricht EIN
    Chat ab, laeuft die Vorbereitung fuer die anderen weiter."""
    eintrag = _GEMEINSAM.get(filepath)
    if eintrag is None:
        eintrag = {"aufgabe": asyncio.ensure_future(_teile_bereiten(filepath, username)),
                   "halter": 0}
        _GEMEINSAM[filepath] = eintrag
    eintrag["halter"] += 1
    fertig = await asyncio.shield(eintrag["aufgabe"])
    if fertig.get("teile") and "quellen" not in fertig:
        fertig["quellen"] = [_Quelle(t) for t in fertig["teile"]]
    return fertig


def _teile_freigeben(filepath):
    """Ein Chat ist fertig. Der letzte raeumt die Teile weg (AUF-5)."""
    eintrag = _GEMEINSAM.get(filepath)
    if eintrag is None:
        return
    eintrag["halter"] -= 1
    if eintrag["halter"] > 0:
        return
    del _GEMEINSAM[filepath]
    aufgabe = eintrag["aufgabe"]
    if not aufgabe.done():
        # Alle Chats sind weg (Neustart) — die Vorbereitung raeumt im eigenen
        # finally auf, was sie schon angelegt hat.
        aufgabe.cancel()
        return
    if aufgabe.cancelled() or aufgabe.exception() is not None:
        return                          # ebenfalls dort schon geraeumt
    praefix = aufgabe.result().get("praefix")
    if not praefix:
        return                          # die Aufnahme ging ungeteilt raus
    # v5.13.1: im Thread. Synchron hielt das Loeschen von 86 Teilen auf voller
    # Platte den Event-Loop 5 s an (Log 02.12. 23:05). Abgegeben statt
    # abgewartet: wir stehen im finally des Versands, und ein await hier
    # wuerde bei einem Abbruch mittendrin selbst abgebrochen.
    try:
        asyncio.get_running_loop().run_in_executor(None, _nc_videoteil.teile_entfernen, praefix)
    except RuntimeError:
        _nc_videoteil.teile_entfernen(praefix)      # kein laufender Loop (Abbau)


def teil_pause_s(env=None) -> float:
    """Pause zwischen zwei Teilen an DENSELBEN Chat — UPLOAD_TEIL_PAUSE_S, Vorgabe 3.

    v5.12: 5 → 3 s auf Wunsch des Betreibers. Telegram nimmt in einer Gruppe
    rund 20 Nachrichten je Minute; mit 3 s Pause plus Uploadzeit bleibt jeder
    Chat darunter, und verschiedene Chats zaehlen getrennt. Unter 1 s nicht —
    dann kommt FloodWait, und das Warten darauf kostet mehr als es spart.
    Als Funktion gelesen: .env kommt teils erst nach dem Import (W67)."""
    roh = os.getenv("UPLOAD_TEIL_PAUSE_S", "3") if env is None else env
    try:
        wert = float(str(roh).strip() or "3")
    except ValueError:
        log.warning("UPLOAD_TEIL_PAUSE_S=%r ist keine Zahl — es gilt 3 s.", roh)
        return 3.0
    if wert < 1.0:
        log.warning("UPLOAD_TEIL_PAUSE_S=%s ist unter 1 s — es gilt 1 s (FloodWait).", roh)
        return 1.0
    return wert


def _fehler_meldung(grund, titel, text):
    """Ergebnis einer gescheiterten Vorbereitung: der Grund fuer die Zaehlung
    (W175) und die Zeile, die JEDER wartende Chat bekommt."""
    return {"fehler": grund, "meldung": (titel, text)}


async def _teile_bereiten(filepath, username):
    """Teilen, notfalls reparieren und neu kodieren. -> {"teile", "praefix"}
    oder {"fehler", "meldung"}. Laeuft je Aufnahme einmal (_teile_holen).
    Passt die Aufnahme in EINE Nachricht, ist sie selbst der einzige Teil.

    Der Rumpf ist der bisherige Mittelteil von split_and_send_video, nur ohne
    Chat: die Fehlermeldung geht an jeden wartenden Chat. Die Teile bleiben
    liegen, bis _teile_freigeben sie wegraeumt; Zwischendateien (.repaired,
    .remux) und die Teile eines gescheiterten Laufs raeumt das finally hier."""
    zwischen = []          # .repaired / .remux — auf jedem Pfad weg (B47, B70+, AUF-5)
    prefix = f"{filepath}_part"
    gelungen = False
    try:
        size_mb = os.path.getsize(filepath) / 1024 / 1024
        if size_mb <= _nc_videoteil.ZIEL_TEIL_MB:
            gelungen = True
            return {"teile": [filepath], "praefix": None}
        # B53: Pre-flight Disk-Check — sonst crasht ffmpeg mitten im Split mit
        # "No space left on device" und wir haben verstreute Half-Parts.
        disk_ok, disk_info = _nc_videoteil.platz_reicht(filepath)
        if not disk_ok:
            log.error(f"split @{username} abgebrochen: {disk_info}")
            return _fehler_meldung(
                f"zu wenig Platz: {disk_info}", t("ZERLEGEN ABGEBROCHEN"),
                t("Nicht genug freier Speicher: {info}.", info=safe(disk_info)) + "\n"
                + t("Die Aufnahme liegt vollständig auf dem Server ({mb} MB).", mb=f"{size_mb:.0f}"))
        part_files, split_err, repariert = await _teilen_oder_reparieren(
            filepath, prefix, username, size_mb)
        if repariert:
            zwischen.append(repariert)
            filepath = repariert            # die reparierte Datei ist die Quelle
        if part_files is None:
            log.error(f"ffmpeg split failed: {split_err}")
            return _fehler_meldung(
                "Split gescheitert", t("ZERLEGEN FEHLGESCHLAGEN"),
                t("Die Aufnahme liegt vollständig auf dem Server ({mb} MB).", mb=f"{size_mb:.0f}"))
        part_files, attempt = await _nachteilen(filepath, prefix, part_files)
        if part_files is None:
            # F42-Bug-Hunt-Fix B3: User-Notif beim Re-Split-Fail. Vorher
            # silent return — der User sah die OFFLINE-Notif "Upload läuft"
            # aber kein Upload kam. Jetzt klare Fehlermeldung.
            return _fehler_meldung(
                "Re-Split gescheitert", t("ZERLEGEN FEHLGESCHLAGEN"),
                t("Auch der {n}. Versuch, kleinere Teile zu schneiden, schlug fehl.", n=attempt) + "\n"
                + t("Die Aufnahme liegt vollständig auf dem Server ({mb} MB).", mb=f"{size_mb:.0f}"))
        if _nc_videoteil.zu_gross(part_files):
            part_files, re_err = await _neu_kodiert(filepath, prefix, part_files, zwischen)
            if not part_files:
                # BUG-FIX: part_files ist hier leer (alle Parts wurden geloescht).
                # Vorher lief die Versand-Schleife mit [] durch und das Video ging
                # lautlos verloren. Jetzt: explizite Notif + return.
                return _fehler_meldung(
                    "Neu-Kodieren gescheitert", t("UPLOAD NICHT MÖGLICH"),
                    t("Weder Zerlegen noch Neu-Kodieren hat geklappt.") + "\n"
                    + t("Die Aufnahme liegt vollständig auf dem Server ({mb} MB).",
                        mb=f"{size_mb:.0f}") + "\n" +
                    f"<code>{safe((re_err or '')[:200])}</code>")
        gelungen = True
        return {"teile": part_files, "praefix": prefix}
    finally:
        # Zwischendateien gehen auf JEDEM Pfad weg; die Teile nur, wenn die
        # Vorbereitung nicht gelang — sonst gehoeren sie den wartenden Chats,
        # bis _teile_freigeben sie raeumt. Seit v5.12 geht auch die B47-
        # Reparatur direkt nach dem Teilen weg: die Teile tragen den Inhalt.
        # v5.12.1: im Thread — .remux/.repaired sind so gross wie die
        # Aufnahme, und Loeschen auf voller Platte haelt sonst den Loop an.
        await asyncio.to_thread(_nc_videoteil.wegwerfen, zwischen)
        if not gelungen:
            await asyncio.to_thread(_nc_videoteil.teile_entfernen, prefix)


async def _teilen_oder_reparieren(filepath, prefix, username, size_mb):
    """Erster Split; bei kaputtem Container reparieren und noch einmal.
    -> (teile oder None, fehlertext, reparierte Datei oder None)

    B47: "moov atom not found" / "Invalid data found when processing input"
    → die Quelle ist korrupt (ffmpeg wurde mit SIGKILL beendet, bevor er das
    moov-atom schreiben konnte, z.B. durch unseren Stall-Watchdog). Repair:
    mit -err_detect ignore_err lesen und neu muxen. Die reparierte Datei
    (~Originalgroesse) blieb frueher nach dem Upload liegen — sie wird jetzt
    vom Aufrufer im finally entfernt."""
    part_files, split_err = await _nc_videoteil.kopier_teilen(
        filepath, prefix, _nc_videoteil.ZIEL_TEIL_MB)
    if part_files is not None or not _nc_videoteil.ist_kaputter_container(split_err):
        return part_files, split_err, None
    log.warning(f"split @{username}: moov-atom-Fehler erkannt — versuche MP4-Repair")
    repaired = filepath + ".repaired.mp4"
    rep_ok, rep_err = await _nc_videoteil.reparieren(filepath, repaired)
    if not rep_ok:
        log.error("B47 Repair fehlgeschlagen für @%s: %s", username, rep_err or "?")
        return None, split_err, None
    rep_size_mb = os.path.getsize(repaired) / 1024 / 1024
    log.warning(f"B47 Repair OK: {rep_size_mb:.1f} MB nach Repair "
                f"(Original war {size_mb:.1f} MB) — retry split")
    part_files, split_err = await _nc_videoteil.kopier_teilen(
        repaired, prefix, _nc_videoteil.ZIEL_TEIL_MB)
    return part_files, split_err, repaired


async def _nachteilen(filepath, prefix, part_files):
    """Zu grosse Teile mit halbiertem Ziel neu teilen. -> (teile oder None, versuch)

    F28-Bug-Fix B42: VBR-Streams haben Burst-Sections (z.B. Action-Szene in
    der Aufnahme) mit deutlich höherer Bitrate als der Durchschnitt; die
    avg_mb_per_sec-Rechnung produziert dann für genau diese Sections einen
    Part weit über target_mb. Im Live-Log gesehen: part 7/7 blieb 362.6 MB >
    50 MB nach einem Re-Split. Deshalb iterativ halbieren, bis alle Parts
    unter dem Limit sind oder target_mb < 5 (max 4 Halbierungen: 22, 11, 5, 2 MB)."""
    max_resplits = 4
    attempt = 0
    cur_target = _nc_videoteil.ZIEL_TEIL_MB
    while attempt < max_resplits:
        oversized = _nc_videoteil.zu_gross(part_files)
        if not oversized:
            break
        attempt += 1
        cur_target = max(5, cur_target // 2)
        log.warning(f"split: {len(oversized)} part(s) > "
                    f"{_nc_videoteil.TELEGRAM_HARD_MB} MB "
                    f"— re-split #{attempt} mit target={cur_target} MB")
        # Reste löschen + neuer Versuch (v5.12.1: im Thread, s. nc/videoteil)
        await asyncio.to_thread(_nc_videoteil.wegwerfen, part_files)
        part_files, split_err = await _nc_videoteil.kopier_teilen(
            filepath, prefix, cur_target)
        if part_files is None:
            log.error(f"re-split #{attempt} failed: {split_err}")
            return None, attempt
    return part_files, attempt


async def _neu_kodiert(filepath, prefix, part_files, zwischen):
    """B70: Copy-Split bekommt die Parts nicht klein genug (zu wenige Keyframes,
    Symptom "part 1/1 bleibt 68 MB") → Re-Encode mit erzwungenen Keyframes.
    -> (teile oder None, fehlertext). Die Re-Mux-Zwischendatei landet in
    `zwischen`, damit der Aufrufer sie auf jedem Pfad wegraeumt (AUF-5)."""
    log.warning(f"split: {len(_nc_videoteil.zu_gross(part_files))} part(s) weiterhin > "
                f"{_nc_videoteil.TELEGRAM_HARD_MB} MB nach Copy-Re-Splits — "
                f"Re-Encode-Fallback (erzwungene Keyframes)")
    await asyncio.to_thread(_nc_videoteil.wegwerfen, part_files)
    # BUG-FIX (B70+): Vor dem Re-Encode erst einen sauberen Re-Mux-Schritt
    # durchführen. Streams mit "pts has no value" / "Non-monotonic DTS"
    # (wie bei @xxxderspender88xxx im Log) bringen den Segment-Muxer in
    # _reencode_segment zum Absturz weil ffmpeg mit -f segment keine
    # kaputten Timestamps toleriert. Ein vorheriger Re-Mux mit
    # -fflags +genpts erzeugt saubere Timestamps → Re-Encode klappt dann.
    remux_path = filepath + ".remux.mp4"
    zwischen.append(remux_path)
    _remux_ok, _rm_err = await _nc_videoteil.zeitstempel_richten(filepath, remux_path)
    if _remux_ok:
        log.info("split: Re-Mux (genpts) OK → Re-Encode auf remuxed file")
    else:
        log.warning("split: Re-Mux fehlgeschlagen (%s) — Re-Encode direkt "
                    "auf Original", _rm_err or "?")
    re_parts, re_err = await _nc_videoteil.neu_kodieren(
        remux_path if _remux_ok else filepath, prefix, _nc_videoteil.ZIEL_TEIL_MB)
    if re_parts:
        log.info(f"split: Re-Encode-Fallback erzeugte {len(re_parts)} Parts")
        return re_parts, None
    log.error(f"split: Re-Encode-Fallback fehlgeschlagen: {re_err} — "
              f"Datei bleibt komplett auf Server")
    return None, re_err
