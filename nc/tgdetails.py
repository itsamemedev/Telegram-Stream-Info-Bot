"""nc.tgdetails — v5.41-W29: die Einzelheiten hinter /userinfo (bot-frei).

nc/tgprofil.py findet heraus, WER gemeint ist und was Telegram dazu herausgibt;
hier wird daraus Text, in Abschnitten: Konto, Profil, Geschaeftlich, Privatsphaere,
Gruppe, Chat. Was Telegram nicht geliefert hat, fehlt einfach — nie steht hier
etwas Geratenes ohne das Wort „etwa" davor.

Zwei Angaben stehen in keinem Feld der Bot-API:

* **Wie alt ist das Konto?** Telegram vergibt Kennungen ungefaehr der Reihe nach.
  Die Stuetzpunkte sind aus github.com/wjclub/telegram-bot-getids (src/ages.json).
  Nachgerechnet, indem jeder Punkt einmal weggelassen wurde: meist unter 50 Tagen
  daneben, einzelne ueber 100. Deshalb nur Jahre, und an der Grenze zwei.
* **Rechenzentrum**: die file_id eines Profilbilds traegt es (tdlib,
  `FullRemoteFileLocation::store`: erst die Art, dann `dc_id`).
"""

import base64
import html
import re
import unicodedata
from datetime import date, datetime, timezone

from nc import ortszeit


def _t(text):
    """Markiert Benutzertext fuer tools/i18n_extract.py."""
    return text


def sauber(text, gruppe, laenge=300):
    """Fremder Text fuer die Ausgabe: ohne Steuer- und Richtungszeichen (ein
    U+202E im Namen dreht die ganze Zeile um), gekuerzt, maskiert, ohne Ping."""
    s = "".join(" " if z in "\r\n\t" else z for z in str(text or "")
                if z in "\r\n\t\u200d" or unicodedata.category(z) not in ("Cc", "Cf", "Cs"))
    s = " ".join(s.split())
    s = html.escape(s[:laenge - 1] + "…" if len(s) > laenge else s, quote=False)
    return s.replace("@", "@\u2060") if gruppe else s


def _e(text):
    return html.escape(text, quote=False)


def _sekunden(wert):
    """python-telegram-bot liefert Dauern je nach Fassung als Zahl oder timedelta."""
    return int(wert.total_seconds()) if hasattr(wert, "total_seconds") else wert


class Blatt:
    """Sammelt Zeilen; eine Ueberschrift erscheint nur, wenn etwas darunter steht."""

    def __init__(self, t):
        self.t, self.z, self._kopf = t, [], None

    def abschnitt(self, titel):
        self._kopf = titel

    def frei(self, text):
        if self._kopf:
            self.z.append("\n<b>%s</b>" % _e(self.t(self._kopf)))
            self._kopf = None
        self.z.append(text)

    def zeile(self, label, wert):
        if wert:
            self.frei("<b>%s:</b> %s" % (_e(self.t(label)), wert))


# ── Kontoalter und Rechenzentrum ──────────────────────────────────────────

# (Kennung, Tag) — ausgeduennt auf eine steigende Folge
_ALTER = ((2768409, "2013-11-01"), (7679610, "2013-12-31"), (15835244, "2014-02-21"),
          (44634663, "2014-05-06"), (54845238, "2014-09-21"), (63263518, "2014-10-28"),
          (101260938, "2015-03-03"), (111220210, "2015-04-21"), (122600695, "2015-07-25"),
          (130029930, "2015-09-04"), (143445125, "2015-12-01"), (152079341, "2016-01-22"),
          (171295414, "2016-03-09"), (222021233, "2016-06-08"), (278941742, "2016-09-10"),
          (297621225, "2016-12-16"), (337808429, "2017-02-21"), (369669043, "2017-03-31"),
          (400169472, "2017-07-31"), (805158066, "2019-07-15"), (1974255900, "2021-10-12"),
          (5795034000, "2022-09-02"), (6227468000, "2023-03-20"), (7583599300, "2025-02-16"),
          (7947063900, "2025-08-02"), (8235679900, "2025-09-25"))
_UNSICHER = 100                  # Tage


def alter(kennung, t) -> str:
    """„etwa 2019" aus der Kennung — oder "" bei allem, was kein Konto ist."""
    if not isinstance(kennung, int) or kennung <= 0:
        return ""
    punkte = [(k, date.fromisoformat(d).toordinal()) for k, d in _ALTER]
    if kennung < punkte[0][0]:
        return t(_t("2013 oder früher"))
    if kennung > punkte[-1][0]:
        return t(_t("Herbst 2025 oder später"))
    for (a, von), (b, bis) in zip(punkte, punkte[1:]):
        if kennung <= b:
            tag = von + (bis - von) * (kennung - a) / (b - a)
            jahre = sorted({date.fromordinal(int(tag + x)).year for x in (-_UNSICHER, _UNSICHER)})
            return t(_t("etwa")) + " " + "–".join(map(str, jahre))
    return ""


_ORTE = {1: "Miami", 2: "Amsterdam", 3: "Miami", 4: "Amsterdam", 5: _t("Singapur")}


def rechenzentrum(file_id):
    """Nummer des Rechenzentrums aus der file_id eines Fotos — oder None."""
    if not isinstance(file_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{16,}", file_id):
        return None                              # auch: die Adresse eines Bilds von t.me
    roh = base64.urlsafe_b64decode(file_id[:len(file_id) // 4 * 4])
    aus, i = bytearray(), 0
    while i < len(roh) and len(aus) < 8:         # Null-Folgen stehen als 00 + Anzahl
        if roh[i] == 0 and i + 1 < len(roh):
            aus += bytes(roh[i + 1])
            i += 2
        else:
            aus.append(roh[i])
            i += 1
    if len(aus) < 8:
        return None
    art = int.from_bytes(aus[:4], "little") & 0xFFFFFF     # oben: Merker fuer Web und Dateiverweis
    dc = int.from_bytes(aus[4:8], "little")
    return dc if art in (1, 2) and dc in _ORTE else None   # 1 = Profilbild, 2 = Foto


# ── Kleine Umformungen ────────────────────────────────────────────────────

_FARBEN = (_t("Rot"), _t("Orange"), _t("Violett"), _t("Grün"), _t("Türkis"), _t("Blau"), _t("Rosa"))
_TAGE = (_t("Mo"), _t("Di"), _t("Mi"), _t("Do"), _t("Fr"), _t("Sa"), _t("So"))


def geburtstag(g, t, heute=None) -> str:
    text = "%02d.%02d." % (g.day, g.month) + (str(g.year) if getattr(g, "year", None) else "")
    if getattr(g, "year", None):
        h = heute or ortszeit.jetzt().date()
        jahre = h.year - g.year - ((h.month, h.day) < (g.month, g.day))
        if 0 <= jahre < 130:
            text += " (%d)" % jahre
    return text


def zeiten(oeffnung, t) -> str:
    """„Mo–Fr 09:00–18:00, Sa 10:00–14:00 (Europe/Berlin)" aus Minuten der Woche."""
    je_tag = [[] for _ in range(7)]
    for s in oeffnung.opening_hours:
        a, b = s.opening_minute, s.closing_minute
        if b - a >= 7 * 1440:
            return t(_t("rund um die Uhr"))
        ende = b - a >= 1440 and "24:00" or "%02d:%02d" % (b // 60 % 24, b % 60)
        je_tag[a // 1440 % 7].append("%02d:%02d–%s" % (a // 60 % 24, a % 60, ende))
    aus, i = [], 0
    while i < 7:
        j = i
        while j + 1 < 7 and je_tag[j + 1] == je_tag[i]:
            j += 1
        if je_tag[i]:
            tage = t(_TAGE[i]) + ("–" + t(_TAGE[j]) if j > i else "")
            aus.append(tage + " " + " + ".join(je_tag[i]))
        i = j + 1
    return ", ".join(aus) + (" (%s)" % oeffnung.time_zone_name if aus else "")


def dauer(sek, t) -> str:
    sek = _sekunden(sek) or 0
    for teiler, eins, viele in ((86400, _t("1 Tag"), _t("Tage")), (3600, _t("1 Stunde"), _t("Stunden")),
                                (60, _t("1 Minute"), _t("Minuten"))):
        if sek >= teiler and sek % teiler == 0:
            return t(eins) if sek == teiler else "%d %s" % (sek // teiler, t(viele))
    return "%d s" % sek


def zahl(n) -> str:
    return "{:,}".format(n).replace(",", ".")


def _bis(wann) -> str:
    if isinstance(wann, datetime) and wann.tzinfo is None:
        wann = wann.replace(tzinfo=timezone.utc)
    return ortszeit.text(wann) if wann else ""


# ── Abschnitte ────────────────────────────────────────────────────────────

def konto(b, feld, wer_id, namen, dc, konto_):
    t = b.t
    b.zeile("ID", "<code>%s</code>" % wer_id if wer_id else "")
    b.zeile(_t("Benutzername"), " ".join("<code>@%s</code>" % sauber(n, None) for n in namen[:5] if n))
    b.zeile(_t("Konto seit"), _e(alter(wer_id, t)))
    b.zeile(_t("Rechenzentrum"), "DC%d (%s)" % (dc, _e(t(_ORTE[dc]))) if dc else "")
    b.zeile(_t("App-Sprache"), sauber(getattr(konto_, "language_code", None) or feld("language_code"), None, 20))


def profil(b, feld, q, gruppe):
    t = b.t
    b.abschnitt(_t("Profil"))
    b.zeile("Bio", sauber(feld("bio") or q.seite.get("bio"), gruppe))
    geburt = feld("birthdate")
    b.zeile(_t("Geburtstag"), geburt and geburtstag(geburt, t))
    if q.status_emoji or feld("emoji_status_custom_emoji_id"):
        bis = _bis(feld("emoji_status_expiration_date"))
        b.zeile(_t("Status"), (sauber(q.status_emoji, None, 8) or _e(t(_t("eigenes Emoji"))))
                + (" " + _e(t(_t("bis"))) + " " + bis if bis else ""))
    kanal = feld("personal_chat")
    b.zeile(_t("Eigener Kanal"), kanal and sauber(kanal.title, gruppe, 130) + (
        " <code>@%s</code>" % sauber(kanal.username, None) if kanal.username else "") + (
        " · %s %s" % (zahl(q.kanal_zahl), _e(t(_t("Abonnenten")))) if q.kanal_zahl else ""))
    b.zeile(_t("Profilbilder"), str(q.bilder) if q.bilder else "")
    musik = q.musik
    if musik is not None and musik.total_count:
        erstes = musik.audios[0] if musik.audios else None
        stueck = " – ".join(x for x in (getattr(erstes, "performer", None),
                                        getattr(erstes, "title", None) or getattr(erstes, "file_name", None)) if x)
        b.zeile(_t("Profilmusik"), "%d%s" % (musik.total_count,
                                             " · " + sauber(stueck, gruppe, 80) if stueck else ""))
    b.zeile(_t("Geschenke"), zahl(q.geschenke.total_count) if getattr(q.geschenke, "total_count", 0) else "")
    r = feld("rating")
    if getattr(r, "level", None) is not None:
        punkte = getattr(r, "rating", None)
        naechste = getattr(r, "next_level_rating", None)
        b.zeile(_t("Sterne-Stufe"), str(r.level) + (
            " · %s%s %s" % (zahl(punkte), " / " + zahl(naechste) if naechste else "", _e(t(_t("Punkte"))))
            if punkte is not None else ""))
    farbe = feld("accent_color_id")
    if isinstance(farbe, int) and farbe >= 0:
        b.zeile(_t("Namensfarbe"), _e(t(_FARBEN[farbe]) if farbe < 7 else t(_t("mehrfarbig"))))


def geschaeft(b, feld, gruppe):
    b.abschnitt(_t("Geschäftlich"))
    laden, ort, auf = feld("business_intro"), feld("business_location"), feld("business_opening_hours")
    b.zeile(_t("Begrüßung"), laden and sauber(" — ".join(x for x in (laden.title, laden.message) if x), gruppe))
    b.zeile(_t("Adresse"), ort and sauber(ort.address, gruppe))
    b.zeile(_t("Geöffnet"), auf and sauber(zeiten(auf, b.t), None))


def privates(b, feld, chat):
    """Was die Person anderen verwehrt. Steht nur im vollen Profil."""
    if chat is None:
        return
    t = b.t
    b.abschnitt(_t("Privatsphäre"))
    for name, satz in (("has_private_forwards", _t("Weiterleitungen führen nicht zum Profil")),
                       ("has_restricted_voice_and_video_messages",
                        _t("Sprach- und Videonachrichten sind nicht erlaubt"))):
        if feld(name):
            b.frei("• " + _e(t(satz)))
    sterne = feld("paid_message_star_count")
    if sterne:
        b.frei("• %s: %s ⭐" % (_e(t(_t("Eine Nachricht kostet Fremde"))), zahl(sterne)))
    arten = feld("accepted_gift_types")
    if arten is not None:
        nicht = [t(w) for n, w in (("unlimited_gifts", _t("normale")), ("limited_gifts", _t("limitierte")),
                                   ("unique_gifts", _t("einzigartige")),
                                   ("premium_subscription", _t("Premium-Abo"))) if getattr(arten, n, True) is False]
        if len(nicht) == 4:
            b.frei("• " + _e(t(_t("Nimmt keine Geschenke an"))))
        elif nicht:
            b.frei("• %s: %s" % (_e(t(_t("Nimmt diese Geschenke nicht an"))), _e(", ".join(nicht))))


_ROLLEN = {"creator": _t("Inhaber"), "administrator": _t("Administrator"), "member": _t("Mitglied"),
           "restricted": _t("eingeschränkt"), "left": _t("nicht dabei"), "kicked": _t("gesperrt")}
_AMT = (("can_change_info", _t("Gruppe bearbeiten")), ("can_delete_messages", _t("Nachrichten löschen")),
        ("can_restrict_members", _t("Mitglieder sperren")), ("can_invite_users", _t("einladen")),
        ("can_pin_messages", _t("anheften")), ("can_manage_topics", _t("Themen verwalten")),
        ("can_manage_video_chats", _t("Videochats leiten")), ("can_post_stories", _t("Storys posten")),
        ("can_promote_members", _t("Admins ernennen")))
_DARF = (("can_send_messages", _t("schreiben")), ("can_send_photos", _t("Fotos")),
         ("can_send_videos", _t("Videos")), ("can_send_audios", _t("Musik")),
         ("can_send_documents", _t("Dateien")), ("can_send_voice_notes", _t("Sprachnachrichten")),
         ("can_send_video_notes", _t("Videonachrichten")), ("can_send_polls", _t("Umfragen")),
         ("can_send_other_messages", _t("Sticker und GIFs")),
         ("can_add_web_page_previews", _t("Linkvorschau")), ("can_invite_users", _t("einladen")),
         ("can_pin_messages", _t("anheften")), ("can_change_info", _t("Gruppe bearbeiten")))


def _liste(wer, rechte, wert, t):
    return ", ".join(t(w) for n, w in rechte if getattr(wer, n, None) is wert)


def in_gruppe(b, m, boosts, gruppe):
    if m is None:
        return
    t = b.t
    b.abschnitt(_t("In dieser Gruppe"))
    amt = getattr(m, "custom_title", None) or getattr(m, "tag", None)
    art = str(getattr(m.status, "value", m.status))
    b.zeile(_t("Rolle"), _e(t(_ROLLEN.get(art, "")) or art)
            + (" „%s“" % sauber(amt, gruppe, 40) if amt else ""))
    if art == "administrator":
        b.zeile(_t("Darf"), _e(_liste(m, _AMT, True, t)))
        if getattr(m, "is_anonymous", False):
            b.frei("• " + _e(t(_t("schreibt anonym"))))
    elif art == "restricted":
        b.zeile(_t("Darf nicht"), _e(_liste(m, _DARF, False, t)))
    bis = getattr(m, "until_date", None)
    b.zeile(_t("Bis"), bis and _bis(bis))
    b.zeile("Boosts", str(len(boosts.boosts)) if getattr(boosts, "boosts", None) else "")


_ARTEN = {"channel": _t("Kanal"), "supergroup": _t("Supergruppe"), "group": _t("Gruppe")}


def gemeinschaft(b, feld, q, gruppe):
    """Gruppe oder Kanal."""
    t, art = b.t, getattr(q.chat, "type", "")
    art = str(getattr(art, "value", art))
    b.abschnitt(_t("Kanal") if art == "channel" else _t("Gruppe"))
    b.zeile(_t("Art"), _e(t(_ARTEN.get(art, "")) + (" · " + t(_t("mit Themen")) if feld("is_forum") else "")))
    b.zeile(_t("Beschreibung"), sauber(feld("description") or q.seite.get("bio"), gruppe))
    b.zeile(_t("Mitglieder"), zahl(q.mitglieder) if q.mitglieder else "")
    if q.leitung:
        chef = [m.user for m in q.leitung if str(getattr(m.status, "value", m.status)) == "creator"]
        b.zeile(_t("Administratoren"), str(len(q.leitung)) + (
            " · %s: %s" % (_e(t(_t("Inhaber"))), sauber(chef[0].first_name, gruppe, 64)) if chef else ""))
    if feld("linked_chat_id"):
        verb = q.verbunden
        b.zeile(_t("Verknüpft mit"), (sauber(verb.title, gruppe, 130) + " " if verb is not None else "")
                + "<code>%s</code>" % feld("linked_chat_id"))
    ort = feld("location")
    b.zeile(_t("Ort"), ort and sauber(getattr(ort, "address", ""), gruppe))
    b.zeile(_t("Langsamer Modus"), feld("slow_mode_delay") and _e(dauer(feld("slow_mode_delay"), t)))
    b.zeile(_t("Nachrichten verschwinden nach"),
            feld("message_auto_delete_time") and _e(dauer(feld("message_auto_delete_time"), t)))
    if feld("paid_message_star_count"):
        b.zeile(_t("Eine Nachricht kostet"), zahl(feld("paid_message_star_count")) + " ⭐")
    for name, satz in (("join_by_request", _t("Beitritt nur auf Antrag")),
                       ("join_to_send_messages", _t("Nur Mitglieder dürfen schreiben")),
                       ("has_protected_content", _t("Inhalte lassen sich nicht weiterleiten")),
                       ("has_hidden_members", _t("Die Mitgliederliste ist verborgen")),
                       ("has_aggressive_anti_spam_enabled", _t("Strenger Spamschutz ist an"))):
        if feld(name):
            b.frei("• " + _e(t(satz)))
    reaktionen = getattr(q.chat, "available_reactions", None)
    if reaktionen is not None:           # None heisst bei Telegram: alle erlaubt
        b.zeile(_t("Reaktionen"), str(len(reaktionen)) if reaktionen else _e(t(_t("keine erlaubt"))))
    rechte = feld("permissions")
    b.zeile(_t("Mitglieder dürfen nicht"), rechte and _e(_liste(rechte, _DARF, False, t)))
