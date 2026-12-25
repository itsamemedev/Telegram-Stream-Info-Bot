"""Discord-Eingaben pruefen, BEVOR der Bot handelt (v5.23-W11).

Der Fuzz ueber alle 44 eigenen Slash-Befehle fand keine einzige Ausnahme und
keinen stummen Aufruf — und trotzdem siebzehn Befehle, die etwas Falsches
sagten. Discord lehnt eine Nachricht ueber 2000 Zeichen ab, einen
Embed-Titel ueber 256, einen Kanal- oder Rollennamen ueber 100. Jeder
Befehl fing das mit `except Exception` und antwortete „Fehler: 400 Bad
Request …" — bei /kick, /ban und /warn erst NACHDEM die Tat geschehen war.
Der Moderator las „Fehler" und hatte gerade jemanden gebannt.

Schlimmer waren die Faelle, in denen der Fehler gespeichert wurde: ein Grund
mit 5000 Zeichen in `discord_warns` machte /warnings fuer dieses Mitglied
DAUERHAFT unbrauchbar (jede Liste lag ueber 2000 Zeichen), und ein Event
ohne Titel brach /events fuer den ganzen Server. Es ist die Lehre aus v5.21
(Co-Host, 2**64 in app_config), eine Schicht weiter: wer etwas speichert,
prueft es vor dem Schreiben, nicht beim naechsten Lesen.

Bot-frei und ohne discord.py: geprueft wird Text, Zahl und Zeit, nicht das
Gateway. Die Saetze fuer den Nutzer stehen im Aufrufer (i18n).
"""
import re
from datetime import datetime, timedelta, timezone

NAME_MAX = 100        # Discord: Kanal, Kategorie und Rolle je 1–100 Zeichen
GRUND_MAX = 400       # Audit-Log nimmt 512 (X-Audit-Log-Reason); Luft fuer Kodierung
GRUND_ECHO = 200      # so viel von einem Grund steht je Zeile in /warnings
NAME_ECHO = 40        # ein abgelehnter Name wird nur angerissen zurueckgegeben
INHALT_MAX = 1900     # Discord: 2000 je Nachricht; Luft fuer Kopf und Rest-Zeile
EVENT_TITEL_MAX = 120
EVENT_TEXT_MAX = 500
EVENT_FELD_TEXT = 300  # /events: 10 Felder x (120 + 300 + Zeit) bleiben unter 6000
EVENT_TAGE_MAX = 366

# Was bot._clip_schneiden und der Memes-Zusammenschnitt in den Dateinamen
# schreiben. /clips las mit `slug(...) in name` — der Slug macht aus „.“ und
# „_“ einen Bindestrich, der Dateiname einen Unterstrich: fuer jeden Namen mit
# Punkt oder Unterstrich fand /clips nie einen Clip, und „/clips max“ fand die
# von „maxi“ mit. Seit W11 benutzen beide Seiten clip_stamm().
_CLIP_ZEICHEN = re.compile(r"[^A-Za-z0-9_]")
_CLIP_REST = r"_[0-9]{8}_[0-9]{6}\.mp4"


class Ungueltig(ValueError):
    """Die Eingabe passt nicht; `grund` sagt, warum (Schluessel, kein Satz)."""

    def __init__(self, grund):
        super().__init__(grund)
        self.grund = grund


def kuerzen(text, n):
    """Hoechstens n Zeichen, ein abgeschnittener Text endet auf „…“."""
    s = "" if text is None else str(text)
    return s if len(s) <= n else s[:max(0, n - 1)] + "…"


def name(text):
    """Kanal-, Kategorie- oder Rollenname: 1–100 Zeichen nach strip()."""
    s = (text or "").strip()
    if not s:
        raise Ungueltig("leer")
    if len(s) > NAME_MAX:
        raise Ungueltig("lang")
    return s


def farbe(text):
    """'#00ff9c', '00FF9C' oder 'fff' -> int; leer -> None (Discord-Vorgabe).

    Bis W11 stand hier `except Exception: pass` — „rot“ oder „12345678“ legte
    die Rolle stillschweigend ohne Farbe an und meldete „✅ angelegt“. Und
    int(..., 16) nahm auch „-1“ und Werte ueber 0xFFFFFF, die Discord ablehnt.
    """
    s = (text or "").strip()
    if not s:
        return None
    if s.startswith("#"):
        s = s[1:]          # ein „#“ allein ist ein Tippfehler, keine Vorgabe
    if re.fullmatch(r"[0-9A-Fa-f]{3}", s):
        s = "".join(c * 2 for c in s)
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", s):
        raise Ungueltig("farbe")
    return int(s, 16)


def grund(text, vorgabe=""):
    """Moderationsgrund: gekuerzt auf GRUND_MAX, leer -> vorgabe."""
    s = (text or "").strip()
    return kuerzen(s, GRUND_MAX) if s else vorgabe


def zeilen(kopf, liste, rest, grenze=INHALT_MAX):
    """Kopf plus so viele Zeilen, wie in eine Nachricht passen.

    `rest` ist ein uebersetzter Satz mit {n} fuer die Zahl der weggelassenen
    Zeilen. Eine Liste ohne Grenze ist die /warnings-Falle: sie wird mit
    jedem Eintrag laenger, bis Discord sie ablehnt — und dann nie wieder
    annimmt.
    """
    out = str(kopf)
    reserve = len(rest) + 12
    for i, z in enumerate(liste):
        z = str(z)
        if len(out) + 1 + len(z) > grenze - reserve:
            return out + "\n" + rest.format(n=len(liste) - i)
        out += "\n" + z
    return out


def clip_stamm(username):
    """Der Namensteil im Clip-Dateinamen — wie ihn clip_moment schreibt."""
    return _CLIP_ZEICHEN.sub("_", (username or "").lstrip("@"))


def clip_gehoert(datei, username):
    """Gehoert diese Datei zu genau diesem Nutzer (clip_ oder memes_)?"""
    stamm = clip_stamm(username)
    if not stamm:
        return False
    muster = r"(?:clip|memes)_" + re.escape(stamm) + _CLIP_REST
    return re.fullmatch(muster, datei or "", re.IGNORECASE) is not None


# 'YYYY-MM-DD HH:MM', mit T statt Leerzeichen, optional :SS — dieselben drei
# Formen wie vor W11 per strptime, nur ASCII-Ziffern (strptime nimmt auch
# „２０２６“). Ein Muster statt einer Formatschleife: die Schleife brauchte
# einen stillen Fang je Fehlversuch.
_ZEITPUNKT = re.compile(
    r"([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})[T ]([0-9]{1,2}):([0-9]{1,2})(?::([0-9]{1,2}))?")


def event_zeit(wann, jetzt=None):
    """'+2h', '+30m', '+1d' oder 'YYYY-MM-DD HH:MM' -> datetime (UTC).

    v5.38: die Uhrzeit gilt in Ortszeit. Bis dahin galt sie in UTC, und wer
    20:00 eintippte, kuendigte 21:00 an (im Sommer 22:00) — gesagt wurde das
    nur in der Fehlermeldung.

    Ungueltig("format"), wenn nichts passt; ("vergangen"), wenn der Zeitpunkt
    nicht in der Zukunft liegt — ein Event von gestern stand bis W11 fuer
    immer unter „Kommende Events“; ("weit") ueber EVENT_TAGE_MAX. Vorher warf
    „+99999999999d“ einen OverflowError, der als „Fehler: …“ zurueckkam.
    """
    jetzt = jetzt or datetime.now(timezone.utc)
    w = (wann or "").strip()
    when = None
    m = re.fullmatch(r"\+([0-9]+)\s*([mhd])", w, re.IGNORECASE)
    if m:
        if len(m.group(1)) > 6:
            raise Ungueltig("weit")
        n = int(m.group(1))
        einheit = m.group(2).lower()
        delta = (timedelta(minutes=n) if einheit == "m"
                 else timedelta(hours=n) if einheit == "h" else timedelta(days=n))
        if delta > timedelta(days=EVENT_TAGE_MAX):
            raise Ungueltig("weit")
        when = jetzt + delta
    else:
        z = _ZEITPUNKT.fullmatch(w)
        if not z:
            raise Ungueltig("format")
        try:     # das Muster laesst „2026-02-30“ oder „25:00“ noch durch
            when = datetime(*(int(x) for x in z.groups(default="0"))).astimezone(timezone.utc)
        except (ValueError, OverflowError):
            raise Ungueltig("format") from None
    if when <= jetzt:
        raise Ungueltig("vergangen")
    if when - jetzt > timedelta(days=EVENT_TAGE_MAX):
        raise Ungueltig("weit")
    return when


def event_text(titel, beschreibung):
    """(titel, beschreibung) so gekuerzt, wie sie gespeichert UND gezeigt werden.

    Bis W11 wurde `titel[:120]` gespeichert, aber der volle Titel als
    Embed-Titel gesendet: ueber 256 Zeichen lehnte Discord ab — das Event
    stand da schon in der Datenbank, und der Admin las „Fehler“ und legte es
    ein zweites Mal an.
    """
    t = (titel or "").strip()
    if not t:
        raise Ungueltig("titel")
    return kuerzen(t, EVENT_TITEL_MAX), kuerzen((beschreibung or "").strip(), EVENT_TEXT_MAX)
