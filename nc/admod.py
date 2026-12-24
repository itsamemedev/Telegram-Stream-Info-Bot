"""nc.admod — v4.0-W56: der Allowlist-Bauer für die Werbe-Moderation, seit v5.36
auch die Erkennung selbst (`erkennen`).

Aus _ad_allowlist herausgelöst: baut die Menge der EIGENEN Domains/Kanalnamen,
die nicht als Fremdwerbung gewertet werden. Rein — Kanal-URL, Kanalnamen und der
Domain-Regex rein, das Set raus; das Lesen der Env-Variablen bleibt beim Aufrufer.
Bitgenau gegen den Monolithen geprüft.
"""

import re

# eigene Plattform-Domains gelten immer als erlaubt — samt Unterdomains
# (www., clips., m., vm.), die bis v5.35 als fremd zaehlten.
_OWN_PLATFORMS = ("kick.com", "twitch.tv", "youtube.com", "youtu.be", "tiktok.com")


def build_allowlist(channel_url, channel_names, url_re=None):
    """Eigene Domains/Kanalnamen, die NICHT als Fremdwerbung gelten.
       channel_url: eigene Adressen (Kanal, Webseite …), beliebig viele;
       channel_names: iterierbare Kanalnamen (#/@ und Whitespace werden entfernt);
       url_re: eigener Domain-Regex mit der Domain in Gruppe 1, sonst URL_RE."""
    allow = set()
    v = (channel_url or "").strip().lower()
    gruppe = 1 if url_re else 2
    for m in (url_re or URL_RE).finditer(v):
        allow.add(m.group(gruppe).removeprefix("www."))
    for name in channel_names:
        v = (name or "").strip().lstrip("#@").lower()
        if v:
            allow.add(v)
    allow.update(_OWN_PLATFORMS)
    return allow


# ── v5.36-W24: Fremdwerbung erkennen ─────────────────────────────────────
#
# Bis v5.35 war jedes „wort.wort" ein Link: „gut gemacht.weiter so",
# „hab den clip.mp4 gesehen", „stimmt.er hat recht". Eine nackte Domain zaehlt
# deshalb nur noch mit einer Endung, die im Deutschen kein Wort ist; mit
# https://, www. oder einem Pfad dahinter genuegt jede bekannte.
_ENDUNG_NACKT = frozenset("com net org de tv gg io eu ch biz xyz ru cc".split())
_ENDUNG_MIT_PFAD = _ENDUNG_NACKT | frozenset(
    "at me ly to be co us uk fr nl pl it es tk ml ga cf pw ws su ua cz se no dk fi pt br in is so sh gl ai "
    "app dev link live online shop store site info club fun top pro vip bet casino game games stream video "
    "chat space tech world website page wiki news media agency network cloud digital zone team money "
    "example".split())
URL_RE = re.compile(r"(https?://)?((?:[a-z0-9-]+\.)+[a-z]{2,24})(?![a-z0-9@])(/\S*)?", re.I)
EINLADUNG_RE = re.compile(r"(?:discord\.gg|discord\.com/invite|discordapp\.com/invite|t\.me|telegram\.me)/\S+", re.I)
_EINLADUNG_DOMAINS = ("discord.gg", "discord.com", "discordapp.com", "t.me", "telegram.me")

# Eine Aufforderung MIT Ziel. „mein kanal ist noch klein" und „follow me war
# ein guter song" sind keine.
_ZIEL = (r"(?:kanal|channel|stream|discord|profil|page|seite|insta\w*|tiktok|twitch|kick|yt|youtube|"
         r"twitter|snap\w*|onlyfans|facebook|telegram)")
AUFRUF_RE = re.compile(
    r"\bfolg(?:t|e|en)?\s+(?:mir|mia)\b.{0,20}?(?:@\w|\b(?:auf|bei|on)\s+(?:@|\w*\s?" + _ZIEL + r"\b))|"
    r"\bfollow\s+me\b.{0,20}?(?:@\w|\bon\s+\w*\s?" + _ZIEL + r"\b)|"
    r"\b(?:check(?:t)?|schau(?:t)?|besuch(?:t|e)?|abonn?ier(?:t|e|en)?)\b[^.!?]{0,20}?"
    r"\bmein(?:en|em|e|s)?\s+(?:neuen?\s+|eigenen?\s+)?" + _ZIEL + r"\b|"
    # „geht mein stream bei euch auch nicht?" fragt — „kommt auf meinen" wirbt.
    r"\b(?:kommt?|geh(?:t)?)\b[^.!?]{0,20}?\b(?:auf|in|zu|bei)\s+mein(?:en|em|e|s)?\s+(?:neuen?\s+|eigenen?\s+)?"
    + _ZIEL + r"\b|"
    r"\b(?:sub(?:scribe)?\s+to|check\s+out|visit)\s+my\s+" + _ZIEL + r"\b", re.I)


def eigene_domain(domain, erlaubt) -> bool:
    """Gehoert der Host zu einer erlaubten Domain? Verglichen wird das ENDE —
    „kick.com.boese.ru" traegt kick.com im Namen und gehoert nicht dazu."""
    d = (domain or "").lower().rstrip(".")
    return any(d == e or d.endswith("." + e) for e in erlaubt if e)


def _ist_link(schema, domain, pfad) -> bool:
    d = domain.lower()
    if schema or d.startswith("www."):
        return True
    endung = d.rsplit(".", 1)[-1]
    return endung in (_ENDUNG_MIT_PFAD if pfad else _ENDUNG_NACKT)


def erkennen(text, erlaubt, eigene_einladungen=()):
    """-> Grund bei Fremdwerbung, sonst None."""
    t = (text or "").lower()
    for m in EINLADUNG_RE.finditer(t):
        seg = m.group(0).rstrip("/")
        if not any(seg.startswith(e) or e in seg for e in eigene_einladungen):
            return "Fremdwerbung (Invite-Link)"
    for m in URL_RE.finditer(t):
        if not _ist_link(*m.groups()) or eigene_domain(m.group(2), erlaubt) \
                or eigene_domain(m.group(2), _EINLADUNG_DOMAINS):
            continue
        return "Fremdwerbung (Link)"
    if AUFRUF_RE.search(t):
        ziele = re.findall(r"@([a-z0-9_.]{3,})", t)
        if not ziele or any(z.rstrip(".") not in erlaubt for z in ziele):
            return "Fremdwerbung (Eigenwerbung)"
    return None
