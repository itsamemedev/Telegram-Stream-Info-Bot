"""nc.tgmeldung — so sehen die Benachrichtigungen in Telegram aus. (bot-frei)

v5.45. Jede Meldung war von Hand gebaut: die LIVE-Meldung nannte nur den Namen
und eine Uhrzeit, obwohl Titel, Zuschauer und Startzeit schon in TikToks Antwort
standen, das Abo-Live kam in einem gemalten Kasten, der auf dem Handy umbricht.
Jetzt gilt EIN Aufbau:

    Symbol, Art und Name            fett, der Name ist ein Link
    Titel des Streams               kursiv
    | Zahlen und Zeiten             als Zitatblock
    Was der Bot daraus macht        kursiv

Zwei Regeln. Was nicht feststeht, fehlt — eine Zeile „Zuschauer: 0" zu einem
Stream, dessen Zahl TikTok nicht nennt, waere falsch. Und alles Fremde wird HIER
maskiert: Telegram verwirft eine Nachricht mit einem losen „<" ganz (v5.27).
"""

import html
import re
import time

from nc import ortszeit
from nc.fmt import fmt_duration, fmt_size_mb
from nc.i18n import aktuelle_sprache, t
from nc.textutil import safe

TITEL_MAX = 200
_HANDLE = re.compile(r"[A-Za-z0-9_.]{2,24}")
# TikToks Kuerzel fuer die Qualitaetsstufen, wie sein eigener Player sie nennt.
_QUALITAET = {"origin": "Original", "uhd": "1080p", "hd": "720p", "sd": "540p", "ld": "360p"}

_BILDSERVER = re.compile(r"https://[a-z0-9-]+\.tiktokcdn(?:-[a-z]{2})?\.com/\S+\Z")


# ── Bausteine ───────────────────────────────────────────────────────────────

def wer(name) -> str:
    """„@name" als Link aufs Profil; was kein TikTok-Name sein kann, ohne Link."""
    n = str(name or "").lstrip("@")
    if not _HANDLE.fullmatch(n):
        return "@" + safe(n, "?")
    return '<a href="https://www.tiktok.com/@%s">@%s</a>' % (n, n)


def kopf(symbol, art, name=None) -> str:
    """Die erste Zeile. `art` ist unser Text, kein fremder."""
    return "%s <b>%s%s</b>" % (symbol, art, " · " + wer(name) if name else "")


def kasten(zeilen, klappbar=False) -> str:
    """Zitatblock aus den Zeilen, die etwas sagen; ohne eine einzige: ''."""
    da = [z for z in zeilen if z]
    return "<blockquote%s>%s</blockquote>" % (" expandable" if klappbar else "",
                                              "\n".join(da)) if da else ""


def nachricht(*teile) -> str:
    return "\n".join(x for x in teile if x)


def zahl(n) -> str:
    """12345 -> „12.345", auf Englisch „12,345"."""
    text = format(int(n), ",")
    return text if aktuelle_sprache() == "en" else text.replace(",", ".")


def balken(prozent, felder=12) -> str:
    """Fuellstand als Balken. Voll ist er erst bei 100 %, leer erst bei 0."""
    p = max(0.0, min(100.0, float(prozent)))
    voll = int(p / 100 * felder)
    if p > 0:
        voll = max(1, voll)
    return "▰" * voll + "▱" * (felder - voll)


def titel(text) -> str:
    """Der Titel des Streams, gekuerzt VOR dem Maskieren: danach schnitte man
    mitten in ein „&amp;"."""
    roh = " ".join(str(text or "").split())
    if not roh:
        return ""
    if len(roh) > TITEL_MAX:
        roh = roh[:TITEL_MAX - 1].rstrip() + "…"
    return "<i>„%s“</i>" % html.escape(roh)


def qualitaet(info) -> str:
    """„720p · H.264 · HLS" aus dem, was der Resolver gewaehlt hat."""
    i = info or {}
    codec = str(i.get("vcodec") or "").lower()
    teile = [_QUALITAET.get(i.get("quality"), ""),
             "H.265" if re.search(r"265|hevc|bytevc1|hvc|hev", codec) else
             "H.264" if re.search(r"264|avc", codec) else "",
             "HLS" if i.get("hls_url") else "FLV" if i.get("flv_url") else ""]
    return " · ".join(x for x in teile if x)


def titelbild(stand) -> str:
    """Adresse des Titelbilds — oder '', wenn es keines gibt oder keines geben darf.

    Telegram holt das Bild selbst; der Bot laedt nichts und wartet auf nichts. Zu
    einem privaten Live geht keine Adresse hinaus. Und nur TikToks Bildserver: die
    Adresse kommt aus einer fremden Antwort."""
    url = (stand or {}).get("bild") or ""
    if (stand or {}).get("privat"):
        return ""
    return url if _BILDSERVER.match(url) else ""


# ── Live ────────────────────────────────────────────────────────────────────

def _live_seit(stand, jetzt) -> str:
    beginn = stand.get("beginn")
    if not beginn:
        return ""
    zeile = "🕒 " + t("Live seit: {zeit}", zeit=ortszeit.text(beginn, "%d.%m. %H:%M"))
    dauer = (time.time() if jetzt is None else jetzt) - beginn
    return zeile + (" · " + t("läuft seit {dauer}", dauer=fmt_duration(dauer)) if dauer >= 60 else "")


def _bisher(frueher) -> str:
    f = frueher or {}
    if not f:
        return ""                          # nicht nachgesehen ist nicht „noch nie"
    if not f.get("anzahl"):
        return "📂 " + t("Erste Aufnahme von diesem Konto")
    zeile = "📂 " + t("Bisher: {zahl} Aufnahme(n)", zahl=zahl(f["anzahl"]))
    wann = ortszeit.text(f.get("zuletzt"), "%d.%m.%Y")
    return zeile + (" · " + t("zuletzt {zeit}", zeit=wann) if wann else "")


def _zahlen(stand, info, frueher, jetzt) -> list:
    s = stand or {}
    return [
        "📛 " + safe(s["nick"]) if s.get("nick") else "",
        _live_seit(s, jetzt),
        "👀 " + t("Zuschauer: {zahl}", zahl=zahl(s["zuschauer"])) if s.get("zuschauer") else "",
        "⭐ " + t("Follower: {zahl}", zahl=zahl(s["follower"])) if s.get("follower") else "",
        "🎞 " + t("Qualität: {wert}", wert=qualitaet(info)) if qualitaet(info) else "",
        _bisher(frueher)]


def _erkannt() -> str:
    return "<code>%s: %s</code>" % (t("Erkannt"), ortszeit.uhr())


def live(name, stand, info=None, frueher=None, jetzt=None) -> str:
    return nachricht(
        kopf("🔴", "LIVE", name), titel((stand or {}).get("titel")),
        kasten(_zahlen(stand, info, frueher, jetzt)),
        "⏺ <i>" + t("Die Aufnahme startet.") + "</i>", _erkannt())


def abo(name, stand, frueher=None, jetzt=None) -> str:
    return nachricht(
        kopf("🔑", t("ABO-LIVE"), name), titel((stand or {}).get("titel")),
        kasten(_zahlen(stand, None, frueher, jetzt)),
        "💎 <i>" + t("Nur für Abonnenten — Restream ist gesperrt; Aufnahme nur, wenn das "
                     "Bot-Konto abonniert ist.") + "</i>", _erkannt())


def privat(name, stand, zugang, folge, jetzt=None) -> str:
    """`zugang` und `folge` kommen aus nc.raumsperre, schon uebersetzt."""
    return nachricht(
        kopf("🔒", t("Privates Live"), name), titel((stand or {}).get("titel")),
        kasten([safe(zugang, "")] + _zahlen(stand, None, None, jetzt)),
        "<i>" + safe(folge, "") + "</i>" if folge else "", _erkannt())


def direktstream(url, rest_s=None) -> str:
    """Die Adresse fuer VLC, eingeklappt: signiert ist sie mehrere Zeilen lang."""
    art = "HLS" if ".m3u8" in url.lower() else "FLV"
    zeile = t("📺 <b>Direkt-Stream ({art})</b> — in VLC öffnen", art=art)
    if rest_s is not None and rest_s < 300:
        zeile += " ⏳ " + t("läuft in ~{zahl}min ab", zahl=max(0, rest_s // 60))
    return kasten([zeile, "<code>%s</code>" % html.escape(url)], klappbar=True)


# ── Offline ─────────────────────────────────────────────────────────────────

def _bilanz(b) -> list:
    b = b or {}
    if not b.get("recs"):
        return []
    teile = [t("Aufnahmen: {zahl}", zahl=zahl(b["recs"]))]
    if b.get("rec_secs"):
        teile.append(fmt_duration(b["rec_secs"]))
    if b.get("size_mb"):
        teile.append(fmt_size_mb(b["size_mb"]))
    return ["🎬 " + " · ".join(teile),
            "✨ " + t("Höhepunkte: {zahl}", zahl=zahl(b["moments"])) if b.get("moments") else ""]


def offline(name, stand, bilanz=None, zusatz="") -> str:
    """`zusatz`: was mit der letzten Aufnahme geschieht (Upload), fertiger Text."""
    s = stand or {}
    beginn, ende = s.get("beginn"), s.get("ende")
    satz = t("Stream beendet")
    if ende:
        satz = t("Stream beendet um {zeit}", zeit=ortszeit.text(ende, "%H:%M"))
        if beginn and ende > beginn:
            satz += " · " + t("lief {dauer}", dauer=fmt_duration(ende - beginn))
    return nachricht(
        kopf("⚫", "OFFLINE", name), titel(s.get("titel")),
        kasten(["🏁 " + satz,
                "🕒 " + t("Begonnen: {zeit}", zeit=ortszeit.text(beginn, "%d.%m. %H:%M"))
                if beginn else "",
                "👥 " + t("Besucher insgesamt: {zahl}", zahl=zahl(s["besucher"]))
                if s.get("besucher") else ""] + _bilanz(bilanz)),
        "⬆️ <i>" + safe(zusatz) + "</i>" if zusatz else "")


# ── Aufnahmen und Uploads ───────────────────────────────────────────────────

def aufnahme(name, beginn, ende, size_mb, teil=None, teile=None) -> str:
    """Die Unterschrift unter einem Video (Telegram: hoechstens 1024 Zeichen)."""
    oben = kopf("🎥", t("Aufnahme"), name)
    if teil and teile:
        oben += " · " + t("Teil {i}/{n}", i=teil, n=teile)
    zeit = ""
    if beginn:
        zeit = "🕒 " + ortszeit.text(beginn)
        if ende:
            zeit += " – " + ortszeit.text(ende, "%H:%M")
    dauer = (ende - beginn).total_seconds() if beginn and ende else None
    return nachricht(oben, kasten([
        zeit, " · ".join(x for x in (
            "⏱ " + fmt_duration(dauer) if dauer is not None else "",
            "💾 " + fmt_size_mb(size_mb) if size_mb is not None else "") if x)]))


def uploadfehler(ueberschrift, name, *zeilen) -> str:
    return nachricht(kopf("⚠️", ueberschrift, name), kasten(zeilen))


# ── Betrieb ─────────────────────────────────────────────────────────────────

def platte_voll(pct, grenze, frei_gb, aufnahmen_mb, tage) -> str:
    return nachricht(
        kopf("🚨", t("DISK-ALARM")),
        kasten([balken(pct) + " <b>%d%%</b>" % pct,
                "📏 " + t("Warnschwelle: {grenze}%", grenze=grenze),
                "💽 " + t("Frei: {gb} GB", gb=frei_gb),
                "🎬 " + t("Aufnahmen: {groesse}", groesse=fmt_size_mb(aufnahmen_mb))]),
        "<i>" + (t("Auto-Cleanup aktiv: {tage}d Retention.", tage=tage) if tage else
                 t("Tipp: RECORDINGS_RETAIN_DAYS in .env setzen für automatisches Cleanup, "
                   "oder im Dashboard manuell Cleanup ausführen.")) + "</i>")


def platte_gut(pct) -> str:
    return nachricht(kopf("✅", t("Disk wieder OK")),
                     kasten([balken(pct) + " <b>%d%%</b>" % pct]))


def umbenannt(alt, neu) -> str:
    return nachricht(
        kopf("✏️", t("Neuer Name"), neu),
        kasten(["<s>@%s</s> → <b>@%s</b>" % (safe(alt, "?"), safe(neu, "?"))]),
        "<i>" + t("Dieses Konto hat auf TikTok seinen Namen geändert. Das Tracking läuft "
                  "unter dem neuen Namen weiter, die bisherigen Aufnahmen bleiben unter "
                  "dem alten.") + "</i>")


def fremdes_konto(name) -> str:
    return nachricht(
        kopf("⚠️", t("Anderes Konto"), name),
        "<i>" + t("Hinter diesem Namen steht auf TikTok jetzt ein anderes Konto. Wenn das "
                  "nicht gemeint ist, bitte das Tracking entfernen.") + "</i>")


def pausiert(name, anzahl) -> str:
    return nachricht(
        kopf("🛑", t("TRACKING PAUSIERT"), name),
        kasten([t("{zahl}× in Folge lieferte der Stream keine Daten mehr.", zahl=anzahl),
                t("Bot hat das Tracking automatisch pausiert um Ressourcen zu sparen.")]),
        "<i>" + t("Manuell prüfen + dann /resume @{user} um wieder anzustellen.",
                  user=safe(name, "?")) + "</i>")


def gestartet(seit, trackings) -> str:
    return nachricht(
        kopf("🟢", t("BOT GESTARTET")),
        kasten(["🕒 " + ortszeit.text(seit, "%d.%m.%Y %H:%M:%S %Z") if seit else "",
                "📡 " + t("{zahl} Trackings geladen, Polling aktiv.", zahl=trackings)]))


def beendet(laufzeit_s, aufnahmen) -> str:
    return nachricht(
        kopf("🔴", t("BOT WIRD BEENDET")),
        kasten(["⏱ " + t("Laufzeit: {dauer}", dauer=fmt_duration(laufzeit_s)) if laufzeit_s else "",
                "🎬 " + t("{zahl} Aufnahme(n) gesichert, ausstehende Uploads folgen nach "
                          "dem Neustart.", zahl=aufnahmen) if aufnahmen else ""]))
