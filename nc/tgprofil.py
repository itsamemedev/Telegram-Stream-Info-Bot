"""nc.tgprofil — v5.40-W28: /userinfo, das Telegram-Profil einer Person (bot-frei).

Was ein Bot ueber eine Person erfaehrt, haengt daran, wie man sie ihm nennt
(nachgesehen in der Bot-API 10.0 und an t.me gemessen, nicht vermutet):

* **Nutzer-ID** (Antwort auf eine Nachricht, Weiterleitung, Kontakt, Auswahl
  ueber Telegrams eigenen Knopf): `getChat` liefert das ganze Profil — aber nur,
  wenn der Bot die Person schon gesehen hat. Sonst lehnt Telegram ab.
* **@name**: `getChat` loest nur Kanaele und Gruppen auf, keine Personen. Zu
  einem Namen gibt es deshalb die oeffentliche Seite t.me/name mit Name, Bio und
  Bild — ohne ID. Gibt es den Namen nicht, antwortet die Seite trotzdem mit 200:
  dieselbe Kontaktseite, nur ohne Titelblock. Reservierte und unmoegliche Namen
  leitet sie nach telegram.org um.

Drei Ausgaenge, die nie gleich aussehen duerfen: gefunden, gibt es nicht, und
„Telegram hat nicht geantwortet".

In einer Gruppe darf die Auskunft niemanden anpingen: ein `@name` im Text und
ein Verweis auf tg://user benachrichtigen die Person, nach der gefragt wurde.
Der Name steht deshalb in <code>, jedes andere @ wird unterbrochen.
"""

import asyncio
import html
import logging
import re
import unicodedata
from collections import OrderedDict, namedtuple
from urllib.parse import urlsplit

from nc import httpsitzung, tgantwort
from nc.envnum import ziffern

log = logging.getLogger("TikTokBot")

AUSWAHL_ID = 28                  # request_id des Knopfs „Person auswaehlen"
_GESEHEN_MAX = 2000
_GESEHEN = OrderedDict()         # name (klein) -> User; nur im Speicher, nie auf der Platte

_NAME = r"[A-Za-z][A-Za-z0-9_]{3,31}"
_ANGABE = re.compile(r"(?:(?:https?://)?(?:www\.)?(?:t|telegram)\.me/(?:s/)?|@)?(%s)/?(?:\?\S*)?" % _NAME,
                     re.IGNORECASE)
_ID_LINK = re.compile(r"(?:tg://user\?id=)?(-?)([0-9]+)", re.IGNORECASE)

# art: selbst | person | id | name | chat | verborgen | unklar
Ziel = namedtuple("Ziel", "art wert")
Befund = namedtuple("Befund", "text foto")


def _t(text):
    """Markiert Benutzertext fuer tools/i18n_extract.py."""
    return text


# ── Wer ist gemeint? ──────────────────────────────────────────────────────

def gesehen(nutzer):
    """Merkt sich, zu welcher Person ein @name gehoert. Nur so laesst sich ein
    Name spaeter einer ID zuordnen."""
    name = getattr(nutzer, "username", None)
    if isinstance(name, str) and name:
        _GESEHEN[name.lower()] = nutzer
        _GESEHEN.move_to_end(name.lower())
        while len(_GESEHEN) > _GESEHEN_MAX:
            _GESEHEN.popitem(last=False)


def _aus_angabe(roh):
    m = _ID_LINK.fullmatch(roh)
    if m and ziffern(m.group(2)) and int(m.group(2)):
        return Ziel("id", int(m.group(1) + m.group(2)))
    m = _ANGABE.fullmatch(roh)
    return Ziel("name", m.group(1)) if m else Ziel("unklar", roh)


def _aus_bezug(bezug, privat):
    kontakt = getattr(bezug, "contact", None)
    if kontakt is not None:
        return Ziel("person", kontakt)
    # Im privaten Chat hat der Fragende selbst weitergeleitet, gemeint ist also
    # der urspruengliche Absender. In einer Gruppe ist es der, der geschrieben hat.
    herkunft = getattr(bezug, "forward_origin", None) if privat else None
    if herkunft is not None:
        if getattr(herkunft, "sender_user", None) is not None:
            return Ziel("person", herkunft.sender_user)
        if getattr(herkunft, "sender_user_name", None):
            return Ziel("verborgen", herkunft.sender_user_name)
        return Ziel("chat", getattr(herkunft, "chat", None) or herkunft.sender_chat)
    if getattr(bezug, "sender_chat", None) is not None:      # Kanal oder anonymer Admin
        return Ziel("chat", bezug.sender_chat)
    return Ziel("person", bezug.from_user)


def ziel(msg, args, privat):
    """Reihenfolge: erwaehnte Person ohne @name, Angabe hinter dem Befehl,
    Antwort auf eine Nachricht, sonst man selbst."""
    for e in getattr(msg, "entities", None) or ():
        if e.type == "text_mention" and getattr(e, "user", None) is not None:
            return Ziel("person", e.user)
    roh = " ".join(args or ()).strip()
    if roh:
        return _aus_angabe(roh)
    bezug = tgantwort.echte_antwort(msg)
    if bezug is not None:
        return _aus_bezug(bezug, privat)
    if getattr(msg, "sender_chat", None) is not None:
        return Ziel("chat", msg.sender_chat)
    return Ziel("selbst", msg.from_user)


# ── Die oeffentliche Seite ────────────────────────────────────────────────

def _roh(stueck):
    return html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", "\n", stueck))).strip()


def seite_lesen(quelle):
    """Name, Bio und Bild von t.me/name — oder None: diesen Namen gibt es nicht.
    „Gibt es nicht" braucht einen Beleg, naemlich Telegrams eigene Kontaktseite.
    Am 28.12. kam zu @BotFather einmal etwas anderes als das Profil; das ist
    ein Ausfall, keine Auskunft ueber die Person."""
    titel = re.search(r'<div class="tgme_page_title"[^>]*>\s*<span[^>]*>(.*?)</span>', quelle, re.S)
    if titel is None:
        if re.search(r"<title>\s*Telegram: [^<]*@", quelle):
            return None
        raise ValueError("t.me: unbekannte Seite")
    bio = re.search(r'<div class="tgme_page_description[^"]*"[^>]*>(.*?)</div>', quelle, re.S)
    bild = re.search(r'<img class="tgme_page_photo_image" src="(https://[^"]+)"', quelle)
    return {"name": _roh(titel.group(1)), "bio": _roh(bio.group(1)) if bio else "",
            "foto": html.unescape(bild.group(1)) if bild else None,
            "bot": ">Start Bot<" in quelle}


async def seite_laden(name):
    import aiohttp
    sitzung, eigen = httpsitzung.sitzung()
    try:
        async with sitzung.get("https://t.me/" + name, allow_redirects=False,
                               timeout=aiohttp.ClientTimeout(total=10)) as r:
            if r.status == 302 and urlsplit(r.headers.get("Location", "")).hostname == "telegram.org":
                return None
            if r.status != 200:
                raise ValueError("t.me: HTTP %d" % r.status)
            return seite_lesen(await r.text())
    finally:
        if eigen:
            await sitzung.close()


# ── Nachsehen ─────────────────────────────────────────────────────────────

def _id(wer):
    """User und Chat haben `id`, geteilte Personen und Kontakte `user_id`."""
    return getattr(wer, "id", None) or getattr(wer, "user_id", None)


async def _oder(aufruf, abgelehnt, sonst=None):
    """Telegrams Nein („chat not found", „user not found") ist hier eine Antwort: der
    Bot darf es nicht sehen. Ein Netzfehler ist keine und geht durch."""
    try:
        return await aufruf
    except abgelehnt:
        return sonst


async def _bild(bot, wer_id, person, chat, seite, abgelehnt):
    """(Bild, Anzahl). Profilbilder lassen sich ueber ihre file_id weiterschicken,
    das Bild eines Chats laut Bot-API nur herunterladen."""
    anzahl = 0
    if wer_id is not None and (chat is None or chat.type == "private"):
        alle = await _oder(bot.get_user_profile_photos(wer_id, limit=1), abgelehnt)
        anzahl = alle.total_count if alle else 0
        if anzahl and alle.photos:
            return alle.photos[0][-1].file_id, anzahl
    if getattr(chat, "photo", None) is not None:
        datei = await bot.get_file(chat.photo.big_file_id)
        return bytes(await datei.download_as_bytearray()), anzahl
    geteilt = getattr(person, "photo", None)
    return (geteilt[-1].file_id if geteilt else (seite or {}).get("foto")), anzahl


async def nachsehen(bot, wen, *, gruppe=None, abgelehnt=(), t=str, seite=seite_laden):
    """-> Befund. `gruppe`: Kennung der Gruppe, in der gefragt wurde (None im
    privaten Chat). `abgelehnt`: die Fehler, mit denen Telegram Nein sagt — alles
    andere ist ein Ausfall und geht an den Aufrufer."""
    if wen.art == "unklar":
        return Befund(hilfe(t), None)
    if wen.art == "verborgen":
        return Befund("🔒 " + t("Diese Person hat ihr Profil bei Weiterleitungen verborgen. "
                                "Telegram nennt nur den Namen:") + " " + _sauber(wen.wert, gruppe), None)
    name = wen.wert if wen.art == "name" else None
    person = (_GESEHEN.get(name.lower()) if name else None if wen.art in ("id", "chat") else wen.wert)
    frage = wen.wert if wen.art == "id" else _id(person if name else wen.wert) or (name and "@" + name)
    if not frage:
        return Befund("📇 " + t("Dieser Kontakt hat kein Telegram-Konto, das der Bot sehen darf."), None)
    chat = await _oder(bot.get_chat(frage), abgelehnt)
    if chat is None and wen.art == "chat":
        chat = wen.wert              # privater Kanal: wenigstens, was in der Nachricht steht
    if name and person is not None and name.lower() not in _namen(chat):
        # Der gemerkte Name gehoert inzwischen jemand anderem, oder das Konto ist weg.
        _GESEHEN.pop(name.lower(), None)
        person, chat = None, await _oder(bot.get_chat("@" + name), abgelehnt)
    offen, oeffentlich = [], None
    rufname = name or getattr(person, "username", None)
    if chat is None and rufname:
        try:
            oeffentlich = await seite(rufname)
        except Exception as e:
            if person is None:
                raise
            log.info("/userinfo: t.me antwortet nicht (%s)", type(e).__name__)
            offen.append(_t("öffentliche Seite"))
    if chat is None and person is None and oeffentlich is None:
        return Befund("🤷 " + (
            t("Diesen Namen gibt es bei Telegram nicht.") if name else
            t("Zu dieser ID gibt Telegram dem Bot nichts heraus. Er sieht nur Personen, die ihm "
              "schon geschrieben haben oder mit ihm in einer Gruppe sind.")), None)

    wer_id = _id(chat) or _id(person)
    mensch = chat.type == "private" if chat is not None else True

    async def teil(was, aufruf, ersatz):
        try:
            return await _oder(aufruf, abgelehnt, ersatz)
        except Exception as e:
            log.info("/userinfo: %s nicht geladen (%s)", was, type(e).__name__)
            offen.append(was)
            return ersatz

    async def rolle():
        return await bot.get_chat_member(gruppe, wer_id) if gruppe and mensch and wer_id else None

    async def groesse():
        return None if mensch else await bot.get_chat_member_count(wer_id)

    (foto, bilder), mitglied, zahl = await asyncio.gather(
        teil(_t("Profilbild"), _bild(bot, wer_id, person, chat, oeffentlich, abgelehnt), (None, 0)),
        teil(_t("Rolle in dieser Gruppe"), rolle(), None),
        teil(_t("Mitgliederzahl"), groesse(), None))
    return Befund(_karte(chat, person, oeffentlich, mitglied, bilder, zahl, offen, wer_id, rufname,
                         mensch, gruppe, t), foto)


# ── Ausgabe ───────────────────────────────────────────────────────────────

_ROLLEN = {"creator": _t("Inhaber"), "administrator": _t("Administrator"), "member": _t("Mitglied"),
           "restricted": _t("eingeschränkt"), "left": _t("nicht dabei"), "kicked": _t("gesperrt")}


def _namen(wer):
    alle = [getattr(wer, "username", None)] + list(getattr(wer, "active_usernames", None) or ())
    return list(OrderedDict.fromkeys(n.lower() for n in alle if n))


def _sauber(text, gruppe, laenge=300):
    """Fremder Text fuer die Ausgabe: ohne Steuer- und Richtungszeichen (ein
    U+202E im Namen dreht die ganze Zeile um), gekuerzt, maskiert, ohne Ping."""
    s = "".join(" " if z in "\r\n\t" else z for z in str(text or "")
                if z in "\r\n\t\u200d" or unicodedata.category(z) not in ("Cc", "Cf", "Cs"))
    s = " ".join(s.split())
    s = html.escape(s[:laenge - 1] + "…" if len(s) > laenge else s, quote=False)
    return s.replace("@", "@\u2060") if gruppe else s


def _datum(g):
    return "%02d.%02d." % (g.day, g.month) + (str(g.year) if getattr(g, "year", None) else "")


def _karte(chat, person, seite, mitglied, bilder, zahl, offen, wer_id, rufname, mensch, gruppe, t):
    seite = seite or {}
    # is_premium und language_code stehen nur am User, nicht im Profil aus getChat.
    konto = getattr(mitglied, "user", None) or person

    def feld(name):
        return getattr(chat, name, None) or getattr(person, name, None) or getattr(konto, name, None)

    ein_bot = bool(getattr(konto, "is_bot", False) or seite.get("bot"))
    titel = (" ".join(x for x in (feld("first_name"), feld("last_name")) if x) or feld("title")
             or seite.get("name") or t("Ohne Namen"))
    zeichen = "🤖" if ein_bot else "👤" if mensch else "📢" if chat.type == "channel" else "👥"
    z = ["%s <b>%s</b>%s" % (zeichen, _sauber(titel, gruppe, 130),
                             " ⭐ Premium" if getattr(konto, "is_premium", False) else "")]

    def zeile(label, wert):
        if wert:
            z.append("<b>%s:</b> %s" % (html.escape(t(label), quote=False), wert))

    namen = [getattr(chat or person, "username", None) or rufname]
    namen += [n for n in getattr(chat, "active_usernames", None) or () if n != namen[0]]
    zeile("ID", "<code>%s</code>" % wer_id if wer_id else "")
    zeile(_t("Benutzername"), " ".join("<code>@%s</code>" % _sauber(n, None) for n in namen[:5] if n))
    zeile("Bio" if mensch else _t("Beschreibung"),
          _sauber(feld("bio") or feld("description") or seite.get("bio"), gruppe))
    geburt = feld("birthdate")
    zeile(_t("Geburtstag"), geburt and _datum(geburt))
    kanal = feld("personal_chat")
    zeile(_t("Eigener Kanal"), kanal and _sauber(kanal.title, gruppe, 130) + (
        " <code>@%s</code>" % _sauber(kanal.username, None) if kanal.username else ""))
    laden, ort = feld("business_intro"), feld("business_location")
    zeile(_t("Geschäftlich"), laden and _sauber(
        " — ".join(x for x in (laden.title, laden.message) if x), gruppe))
    zeile(_t("Adresse"), ort and _sauber(ort.address, gruppe))
    zeile(_t("App-Sprache"), _sauber(feld("language_code"), gruppe, 20))
    stufe = getattr(feld("rating"), "level", None)
    zeile(_t("Sterne-Stufe"), "" if stufe is None else str(stufe))
    zeile(_t("Profilbilder"), str(bilder) if bilder else "")
    zeile(_t("Mitglieder"), str(zahl) if zahl else "")
    if mitglied is not None:
        amt = getattr(mitglied, "custom_title", None)
        zeile(_t("In dieser Gruppe"), html.escape(t(_ROLLEN.get(str(mitglied.status), "")) or str(mitglied.status))
              + (" „%s“" % _sauber(amt, gruppe, 40) if amt else ""))
    if namen[0]:
        z.append('<a href="https://t.me/%s">%s</a>' % (_sauber(namen[0], None), html.escape(t("Profil öffnen"))))
    elif mensch and wer_id and not gruppe:
        z.append('<a href="tg://user?id=%d">%s</a>' % (wer_id, html.escape(t("Profil öffnen"))))
    if offen:
        z.append("⚠️ <i>%s %s</i>" % (html.escape(t("Gerade nicht geladen:")),
                                      html.escape(", ".join(t(x) for x in offen))))
    if chat is None:
        z.append("<i>%s</i>" % html.escape(
            t("Mehr zeigt Telegram dem Bot erst, wenn die Person ihm schreibt oder mit ihm in einer "
              "Gruppe ist.") if wer_id else
            t("Eine ID gibt Telegram zu einem Namen nicht heraus. Dafür auf eine Nachricht der Person "
              "antworten oder sie im privaten Chat mit /userinfo auswählen."), quote=False))
    return "\n".join(z)


def hilfe(t):
    return ("👤 <b>/userinfo</b>\n" + "\n".join("• " + html.escape(t(x), quote=False) for x in (
        _t("allein: dein eigenes Profil, im privaten Chat mit Knopf zum Auswählen einer Person"),
        _t("als Antwort auf eine Nachricht, einen Kontakt oder etwas Weitergeleitetes"),
        _t("mit @name, t.me-Link oder ID"))))


async def antworten(msg, bot, wen, *, gruppe=None, abgelehnt=(), t=str, tasten=None, seite=seite_laden):
    """Nachsehen und antworten — mit Bild, wenn es eins gibt und Telegram es nimmt."""
    foto = None
    try:
        text, foto = await nachsehen(bot, wen, gruppe=gruppe, abgelehnt=abgelehnt, t=t, seite=seite)
    except Exception as e:
        log.warning("/userinfo: Abfrage gescheitert (%s: %s)", type(e).__name__, str(e)[:120])
        text = "⚠️ " + html.escape(t("Telegram hat gerade nicht geantwortet. Das heißt nicht, dass es "
                                     "die Person nicht gibt — bitte noch einmal versuchen."), quote=False)
    if foto:
        try:
            await msg.reply_photo(foto, caption=text, parse_mode="HTML", reply_markup=tasten)
            return
        except abgelehnt as e:       # Bild tot, oder der Text passt nicht unter ein Bild (1024 Zeichen)
            log.info("/userinfo: Bild nicht angenommen (%s) — nur Text", e)
    await msg.reply_text(text, parse_mode="HTML", disable_web_page_preview=True, reply_markup=tasten)
