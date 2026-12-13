"""nc.tghtml — Telegrams HTML-Parser nachgebaut, um Ablehnungen VOR dem Senden zu sehen.

v5.27-W15: fast jede Antwort des Bots geht mit ``parse_mode=HTML`` raus, und
Telegram lehnt die GANZE Nachricht ab, sobald der Text ein ``<`` enthaelt,
das keinen erlaubten Tag beginnt — ``I <3 you`` aus einem Stream-Titel,
``<class 'OSError'>`` aus einer Fehlermeldung, ``a < b`` aus einer
KI-Antwort. Der Befehl bleibt dann stumm, und ``_safe_send`` meldete das auf
``warning``: im ERROR-Log stand nie etwas (W81, eine Schicht hoeher).

Die Regeln sind nicht geraten, sondern aus ``parse_html`` in tdlib
(``td/telegram/MessageEntity.cpp``) abgeschrieben — der Bot-API-Server ist
tdlib. Zwei davon waeren beim Selberbauen falsch ausgefallen:

  * Ein loses ``&`` ist KEIN Fehler. ``decode_html_entity`` liefert 0 fuer
    ``&``, ``&foo;`` oder ``&#0;``, und das Zeichen bleibt woertlich stehen.
    Nur ``&lt;``, ``&gt;``, ``&amp;``, ``&quot;`` und numerische Verweise
    werden umgesetzt.
  * JEDES ``<``, das keinen Tag aus der Liste beginnt, ist ein Fehler — auch
    ``a < b`` (leerer Tag-Name) und ``<3``. Ein ``>`` allein ist harmlos.

Die Laengengrenze zaehlt Codepoints NACH dem Parsen (``utf8_length`` in
``MessageContent.cpp``): 4096 fuer Text, 1024 fuer Bildunterschriften.
"""

from __future__ import annotations

import re

TEXT_MAX = 4096
CAPTION_MAX = 1024

# Aus parse_html, woertlich. Was hier fehlt, lehnt Telegram ab.
TAGS = frozenset(("a", "b", "strong", "i", "em", "s", "strike", "del", "u", "ins",
                  "tg-spoiler", "tg-emoji", "tg-time", "span", "pre", "code",
                  "blockquote"))

# td::is_space zaehlt das Stringende mit; hier steht dafuer das Ende von s.
_LEER = " \t\r\n\v"


class Abgelehnt(ValueError):
    """So wuerde Telegram antworten (``400 Bad Request: can't parse entities: …``)."""


def _entity(s, pos):
    """decode_html_entity: (Codepoint oder 0, neue Position)."""
    n = len(s)
    end = pos + 1
    res = 0
    if end < n and s[end] == "#":
        end += 1
        if end < n and s[end] in "xX":
            end += 1
            while end < n and s[end] in "0123456789abcdefABCDEF":
                res = res * 16 + int(s[end], 16)
                end += 1
        else:
            while end < n and "0" <= s[end] <= "9":
                res = res * 10 + ord(s[end]) - 48
                end += 1
        if res == 0 or res >= 0x10FFFF or end - pos >= 10:
            return 0, pos
    else:
        while end < n and s[end].isascii() and s[end].isalpha():
            end += 1
        name = s[pos + 1:end]
        res = {"lt": 60, "gt": 62, "amp": 38, "quot": 34}.get(name, 0)
        if not res:
            return 0, pos
    if end < n and s[end] == ";":
        end += 1
    return res, end


# to_integer_safe<int64> in tdlib schreibt die Zahl zurueck und vergleicht:
# keine fuehrende Null, kein „+“, kein Leerraum, kein Ueberlauf. 0 lehnt
# parse_html danach selbst ab. Ein int() nahm „007“, „+5“ und „ 5 “.
_EMOJI_ID = re.compile(r"-?[1-9][0-9]{0,18}\Z")


def _leer_weg(s, i):
    """Leerraum ab ``i`` ueberspringen -> neue Position."""
    while i < len(s) and s[i] in _LEER:
        i += 1
    return i


def _attributwert(s, i):
    """Wert hinter dem ``=`` ab ``i`` -> (wert, neue Position).

    Ungequotet ein Namens-Token (Buchstaben, Ziffern, ``.-``), klein
    geschrieben; gequotet bis zum gleichen Zeichen, mit Entities."""
    n = len(s)
    if s[i] not in "'\"":
        t0 = i
        while i < n and (s[i].isascii() and s[i].isalnum() or s[i] in ".-"):
            i += 1
        if i < n and s[i] not in _LEER and s[i] != ">":
            raise Abgelehnt("Unexpected end of name token at byte offset %d" % t0)
        return s[t0:i].lower(), i
    ende = s[i]
    i += 1
    teile = []
    while i < n and s[i] != ende:
        if s[i] == "&":
            code, neu = _entity(s, i)
            if code:
                teile.append(chr(code))
                i = neu
                continue
        teile.append(s[i])
        i += 1
    if i < n:
        i += 1
    return "".join(teile), i


def _attribut(s, i, tag, beginn):
    """Ein Attribut ab ``i`` -> (name, wert, neue Position).

    ``wert`` ist None, wenn kein ``=`` folgt (``<blockquote expandable>``)."""
    n = len(s)
    a0 = i
    while i < n and s[i] not in _LEER and s[i] not in "=>/\"'":
        i += 1
    attr = s[a0:i]
    if not attr:
        raise Abgelehnt('Empty attribute name in the tag "%s" at byte offset %d' % (tag, beginn))
    i = _leer_weg(s, i)
    if i >= n:
        raise Abgelehnt('Unclosed start tag "%s" at byte offset %d' % (tag, beginn))
    if s[i] != "=":
        return attr, None, i
    i = _leer_weg(s, i + 1)
    if i >= n:
        raise Abgelehnt('Unclosed start tag "%s" at byte offset %d' % (tag, beginn))
    wert, i = _attributwert(s, i)
    if i >= n:
        raise Abgelehnt("Unclosed start tag at byte offset %d" % beginn)
    return attr, wert, i


def _start_tag(s, i, beginn):
    """Ab ``i`` (hinter dem ``<``) bis hinter das ``>`` -> (tag, argument, neue Position).

    ``argument`` ist, was parse_html sich merkt: ``spoiler`` aus
    ``class="tg-spoiler"`` und die ``emoji-id``."""
    n = len(s)
    while i < n and s[i] not in _LEER and s[i] != ">":
        i += 1
    if i >= n:
        raise Abgelehnt("Unclosed start tag at byte offset %d" % beginn)
    tag = s[beginn + 1:i].lower()
    if tag not in TAGS:
        raise Abgelehnt('Unsupported start tag "%s" at byte offset %d' % (tag, beginn))
    argument = ""
    while i < n and s[i] != ">":
        i = _leer_weg(s, i)
        if i < n and s[i] == ">":
            break
        attr, wert, i = _attribut(s, i, tag, beginn)
        if wert is None:
            continue
        if tag == "span" and attr == "class" and wert.startswith("tg-"):
            argument = wert[3:]
        elif tag == "tg-emoji" and attr == "emoji-id":
            argument = wert
    if i >= n:
        raise Abgelehnt('Unclosed start tag "%s" at byte offset %d' % (tag, beginn))
    if tag == "span" and argument != "spoiler":
        raise Abgelehnt('Tag "span" must have class "tg-spoiler" at byte offset %d' % beginn)
    return tag, argument, i + 1


def _end_tag(s, i, beginn, offen, laenge):
    """Ab ``i`` (auf dem ``/``) bis hinter das ``>``; schliesst den letzten
    offenen Tag. ``laenge`` ist der Klartext bis hier -> neue Position."""
    n = len(s)
    if not offen:
        raise Abgelehnt("Unexpected end tag at byte offset %d" % beginn)
    while i < n and s[i] not in _LEER and s[i] != ">":
        i += 1
    end_tag = s[beginn + 2:i].lower()
    i = _leer_weg(s, i)
    if i >= n or s[i] != ">":
        raise Abgelehnt("Unclosed end tag at byte offset %d" % beginn)
    tag, ab, argument = offen.pop()
    if end_tag and end_tag != tag:
        raise Abgelehnt('Unmatched end tag at byte offset %d, expected "</%s>", found "</%s>"'
                        % (beginn, tag, end_tag))
    # Nur ein Emoji MIT Inhalt wird geprueft — so steht es in parse_html.
    if tag == "tg-emoji" and laenge > ab and not (
            _EMOJI_ID.match(argument) and -2 ** 63 <= int(argument) < 2 ** 63):
        raise Abgelehnt("Invalid custom emoji identifier specified")
    return i + 1


def parsen(s):
    """Liefert den Klartext, wie Telegram ihn nach dem Parsen sieht, oder wirft Abgelehnt.

    v5.27-W15: in benannten Schritten (Start-Tag, Attribut, Wert, End-Tag)
    statt in einer Schleife ueber 119 Zeilen — die Monolith-Sperre fiel zu
    Recht, und die Schritte sind dieselben wie in parse_html."""
    n = len(s)
    aus = []
    offen = []          # [Tag-Name, Laenge von aus beim Oeffnen, Argument]
    i = 0
    halbes_paar = False
    while i < n:
        c = s[i]
        if c == "&":
            code, neu = _entity(s, i)
            if code:
                halbes_paar = halbes_paar or 0xD800 <= code <= 0xDFFF
                aus.append(chr(code))
                i = neu
                continue
        if c != "<":
            aus.append(c)
            i += 1
            continue
        if i + 1 < n and s[i + 1] == "/":
            i = _end_tag(s, i + 1, i, offen, len(aus))
        else:
            tag, argument, i = _start_tag(s, i + 1, i)
            offen.append([tag, len(aus), argument])
    if offen:
        raise Abgelehnt('Can\'t find end tag corresponding to start tag "%s"' % offen[-1][0])
    if halbes_paar:
        raise Abgelehnt("Text contains invalid Unicode characters after decoding HTML entities")
    return "".join(aus)


def pruefen(text, *, grenze=TEXT_MAX, html_modus=True):
    """Der Grund, aus dem Telegram ``text`` ablehnen wuerde, oder ``""``.

    ``grenze`` ist TEXT_MAX fuer Nachrichten, CAPTION_MAX fuer
    Bildunterschriften. Ohne HTML-Modus zaehlt nur Laenge und Leere."""
    if not isinstance(text, str):
        return "kein Text (%s)" % type(text).__name__
    if html_modus:
        try:
            klar = parsen(text)
        except Abgelehnt as e:
            # Kein Schlucken: der Fehler IST das Ergebnis dieser Funktion, und
            # der Aufrufer (bot._safe_send) meldet ihn laut, gedrosselt, mit
            # Textanfang. Hier zu loggen hiesse jede Ablehnung zweimal.
            return "can't parse entities: %s" % e
    else:
        klar = text
    klar = klar.strip()
    if not klar:
        return "Message text is empty"
    if len(klar) > grenze:
        return ("Message caption is too long" if grenze == CAPTION_MAX
                else "Message is too long") + " (%d > %d)" % (len(klar), grenze)
    return ""       # kein Befund: Telegram nimmt den Text an (kein Fehlerpfad)


_TAG_RE = re.compile(r"</?(?:%s)(?:\s[^<>]*)?>" % "|".join(sorted(map(re.escape, TAGS),
                                                                   key=len, reverse=True)),
                     re.IGNORECASE)


def klartext(text):
    """Nimmt einem HTML-Text die Formatierung, fuer den Versand OHNE parse_mode.

    Fuer den Rueckweg, wenn Telegram den Text abgelehnt haette: erlaubte Tags
    raus, Entities zurueck, ein loses ``<3`` bleibt woertlich stehen — ohne
    parse_mode ist es genau das, was der Text sagen wollte. Entities wie
    Telegram: nur die vier benannten und numerische (``html.unescape``
    machte auch aus ``&copy`` ein Zeichen, das Telegram stehen liesse)."""
    s = _TAG_RE.sub("", text)
    aus = []
    i = 0
    while i < len(s):
        if s[i] == "&":
            code, neu = _entity(s, i)
            if code and not 0xD800 <= code <= 0xDFFF:
                aus.append(chr(code))
                i = neu
                continue
        aus.append(s[i])
        i += 1
    return "".join(aus)


def teilen(text, grenze=TEXT_MAX):
    """Klartext auf Stuecke <= ``grenze`` verteilen, bevorzugt an Zeilen.

    Nur fuer Text OHNE parse_mode: ein Schnitt mitten durch ``<pre>…</pre>``
    hinterliesse HTML, das Telegram wieder ablehnt (siehe
    nc.textmore.pre_nachrichten fuer den HTML-Fall). Leere Stuecke fallen weg —
    Telegram lehnt auch die ab („Text must be non-empty")."""
    aus = []
    rest = text
    while rest:
        if len(rest) <= grenze:
            stueck, rest = rest, ""
        else:
            schnitt = rest.rfind("\n", 0, grenze)
            if schnitt < grenze // 2:
                schnitt = grenze
            stueck, rest = rest[:schnitt].rstrip("\n"), rest[schnitt:].lstrip("\n")
        if stueck.strip():
            aus.append(stueck)
    return aus


def vorbereiten(text, *, html_modus=True, grenze=TEXT_MAX):
    """Was tatsaechlich an Telegram geht -> ``(teile, html_modus, grund)``.

    Ohne Befund ist das ``([text], html_modus, "")`` — der Text geht
    unveraendert raus. Wuerde Telegram ihn ablehnen, steht der Grund in
    ``grund``, und die Teile sind Klartext OHNE parse_mode, auf ``grenze``
    verteilt. ``[]`` heisst: es bleibt nichts zu senden (leer).

    Bis v5.27 verwarf ``bot._safe_send`` eine abgelehnte Nachricht mit einer
    Warnzeile — ein Live-Hinweis, dessen Titel ein „<3" trug, kam nie an, und
    im ERROR-Log stand nichts (W81: ein log.warning erscheint dort nie). Der
    Inhalt ist das Wichtige, die Formatierung nicht."""
    grund = pruefen(text, grenze=grenze, html_modus=html_modus)
    if not grund:
        return [text], html_modus, ""
    if not isinstance(text, str):
        return [], False, grund
    klar = klartext(text) if html_modus else text
    return teilen(klar, grenze), False, grund
