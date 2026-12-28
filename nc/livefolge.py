"""nc.livefolge — was aus einem Live-Signal folgt (v4.2-W20).

Drei Entscheidungen aus `_handle_single_tracking`, die reine Rechnung sind und
trotzdem in einer 380-Zeilen-Funktion steckten, die eine Datenbank, einen
Scraper und einen Recorder braucht — also hier nie ausgefuehrt wurde:

1. **Ist "offline" wirklich offline?** TikTok liefert Aussetzer. Ein einzelner
   verpasster Live-Ping darf keine OFFLINE-Meldung ausloesen und keine
   laufende Aufnahme beenden. Zwei Schwellen muessen BEIDE fallen: genug
   aufeinanderfolgende Beobachtungen (Debounce) UND lange genug offline
   (Pause-Grace). Faellt nur eine, ist es eine Pause — der Streamer kommt
   zurueck, und die Aufnahme laeuft ohne neue LIVE-Meldung weiter.
2. **Ist gerade Ruhezeit?** Ein Fenster ueber Mitternacht (22-7) ist die
   Standardfalle: `start <= h < ende` ist dort immer falsch.
3. **Wann wird das naechste Mal geschaut?** Der Grundabstand nach Status.

Keine Uhr aus dem Modul: die Zeit kommt als Parameter. Die Register kommen
als Woerterbuecher und werden in place fortgeschrieben — dieselben Objekte,
die der Bot und das Brain-Panel lesen.

**Die Uhr ist MONOTON.** Die Pause-Grace misst eine Dauer, keinen Zeitpunkt.
Mit der Wanduhr haette eine Zeitumstellung oder ein NTP-Sprung mitten in
einem Stream entweder sofort "offline" gemeldet oder eine Stunde lang gar
nicht — dieselbe Falle wie beim Stream-Tod-Backoff (W18).
"""


def live_gesehen(zaehler, seit, tid):
    """Der Streamer ist (wieder) da: beide Offline-Register fuer ihn raeumen.

    Rueckgabe True, wenn ueberhaupt etwas anhaengig war — der Bot loggt nur
    dann. Ohne das Zuruecksetzen zaehlte ein Aussetzer von vor Stunden noch
    auf die Debounce-Schwelle von heute Abend.

    **VERHALTENSKORREKTUR (v4.2-W20).** Im Monolithen stand hier

        if _PENDING_OFFLINE_COUNT.pop(tid, None) or _PENDING_OFFLINE_SINCE.pop(tid, None):

    — ein `or` mit Kurzschluss. War ein Zaehler gesetzt (der Normalfall,
    sobald ueberhaupt ein Aussetzer beobachtet wurde), wurde der ZWEITE pop
    nie ausgefuehrt: der Startzeitpunkt der Offline-Phase blieb stehen.

    Folge: beim naechsten Aussetzer misst die Pause-Grace ab dem ERSTEN
    Aussetzer der Sitzung, nicht ab jetzt. `offline_for` ist dann sofort
    riesig, die Grace-Schwelle faellt augenblicklich, und es entscheidet
    allein der Debounce-Zaehler. Genau der Schutz, fuer den es die Grace
    gibt — "Live pausiert" nicht als Stream-Ende zu lesen — war ab dem
    zweiten Aussetzer einer Sitzung wirkungslos.

    Die vier anderen Reset-Stellen im Monolithen raeumen beide Register in
    zwei getrennten Zeilen; nur diese eine nicht. Hier wird es getrennt
    ausgewertet, damit der Kurzschluss nicht wiederkommen kann.
    """
    war_zaehler = zaehler.pop(tid, None)
    war_seit = seit.pop(tid, None)
    return bool(war_zaehler or war_seit)


NEUSTART_S = 40.0            # so lange nach einem belegten Ende auf einen neuen Raum warten


def offline_bestaetigt(zaehler, seit, tid, jetzt_mono, *, debounce, grace_s, belegt=False):
    """Eine Offline-Beobachtung. Zaehlt und entscheidet, ob es eine echte
    Transition ist.

    `jetzt_mono` ist MONOTONE Zeit (siehe Modul-Text). Rueckgabe:
        {"pending": n, "offline_for": sekunden, "bestaetigt": bool}

    Bei `bestaetigt` sind beide Register geraeumt: der naechste Offline-Lauf
    beginnt sauber bei 1. Bleiben sie stehen, waere die naechste Sitzung
    sofort "bestaetigt offline", noch bevor sie richtig begonnen hat.

    `belegt` (v5.41-W29): TikTok hat den Raum geschlossen, zwei Wege sagen es
    fuer denselben Raum. Das ist keine Pause: von 40 gemessenen geschlossenen
    Raeumen lebte keiner wieder auf. Drei Streamer machten aber binnen 45 s einen
    NEUEN auf; deshalb NEUSTART_S warten, statt „offline" und „live" hintereinander
    zu melden. Die langen Schwellen gelten nur, wo das Offline eine einzelne
    Antwort ist.
    """
    n = zaehler.get(tid, 0) + 1
    zaehler[tid] = n
    beginn = seit.get(tid)
    if beginn is None:
        beginn = jetzt_mono
        seit[tid] = beginn
    dauer = jetzt_mono - beginn
    # BEIDE Schwellen. Ein `or` haette gereicht, um die haeufigste Stoerung
    # durchzulassen: zwei schnelle Ticks hintereinander (Debounce erfuellt,
    # Grace nicht) sind genau das Bild eines TikTok-Aussetzers.
    if (dauer < min(grace_s, NEUSTART_S)) if belegt else (n < debounce or dauer < grace_s):
        return {"pending": n, "offline_for": dauer, "bestaetigt": False}
    zaehler.pop(tid, None)
    seit.pop(tid, None)
    return {"pending": n, "offline_for": dauer, "bestaetigt": True}


def ruhezeit(stunde, start, ende):
    """True, wenn `stunde` im Ruhefenster liegt.

    `start == ende` schaltet das Fenster AB — sonst waere "0 bis 0" entweder
    keine oder eine volle Ruhe, und beide Lesarten hat schon jemand gemeint.
    Ist `ende` kleiner als `start`, laeuft das Fenster ueber Mitternacht
    (22-7): der naive Vergleich `start <= h < ende` ist dort IMMER falsch,
    und die Ruhezeit haette schlicht nicht existiert.
    """
    if start == ende:
        return False
    if start < ende:
        return start <= stunde < ende
    return stunde >= start or stunde < ende


def poll_abstand(status, war_live, intervalle):
    """Der Grund-Abstand bis zur naechsten Pruefung, in Sekunden.

    Der Sonderfall ist `just_went_offline`: direkt nach einem Live-Ende wird
    kuerzer nachgeschaut, weil genau dann die Unterscheidung zwischen Pause
    und echtem Ende faellt. Ein unbekannter Status ist NICHT offline — er
    bedeutet, dass die Abfrage selbst nicht durchkam, und bekommt sein
    eigenes Intervall.

    Was hier herauskommt, darf von Prioritaet und Brain-Hinweisen nur noch
    VERKUERZT werden, nie verlaengert (X3/M5). Diese Richtung ist die
    eigentliche Zusicherung: ein Hinweis, der verlaengern darf, kann ein
    Tracking still einschlafen lassen.
    """
    if status == "live":
        return intervalle["live"]
    if status == "offline":
        return intervalle["just_went_offline"] if war_live else intervalle["offline"]
    return intervalle["unknown"]


def braucht_url_nachschlag(status, info) -> bool:
    """Muss nach der Webcast-API noch ein zweiter Weg nach der Stream-URL suchen?

    v4.2-W51. Bis hierher lief der HTML-Weg NUR bei `unknown`. Damit
    uebersprang er ausgerechnet den haeufigsten Fall. Gemessen am 11.09., 84
    Aufloesungen in zehn Minuten:

        60x  webcast-api: status=live ohne Stream-URL -> live
        24x  webcast-api resolved (hls=yes, flv=yes)

    71 % melden „live", liefern aber keine URL — TikTok gibt sie einer
    Datacenter-IP nicht heraus. Der Bot gab ("live", None) zurueck und kehrte
    SOFORT zurueck; der Weg, der die URL haette liefern koennen, lief nie. Der
    Recorder startete blind und quittierte mit „The channel is not currently
    live" (28x im selben Zeitraum).

    Warum nicht auch bei „offline" nachschlagen: sagt die API klar offline,
    glauben wir das. Ein zweiter Rundlauf pro Poll und Nutzer kostet nur
    Anfragen bei einem Dienst, der uns ohnehin schon rate-limitet.

    **v4.2-W102 — KORREKTUR.** Hier stand: „Warum yt-dlp hier NICHT hilft:
    `_resolve_via_ytdlp` gibt auch bei ,live` grundsaetzlich info=None zurueck
    — es beantwortet die Frage ,sendet er?`, nicht ,wohin greife ich?`. Nur
    der HTML-Weg traegt eine URL."

    Das war eine Aussage ueber die HUELLE, nicht ueber yt-dlp, und sie war
    selbsterfuellend. `--dump-single-json` liefert `manifest_url`, `url` und
    `formats` — die Adresse stand im JSON, und `_resolve_via_ytdlp` las genau
    diese drei Schluessel als Ja/Nein-Frage und gab `info=None` zurueck. Seit
    W102 traegt der yt-dlp-Weg die URL (`nc/ytdlpurl.urls_aus_json`), und er
    laeuft als ZWEITER Nachschlag, wenn HTML leer ausgeht. Das ist gerade in
    dieser Lage der aussichtsreiche Weg: yt-dlp signiert selbst und kommt
    durch, wo die Datacenter-IP 403 bekommt.

    Diese Funktion bleibt unveraendert — sie beantwortet nur, OB nachgeschlagen
    werden muss. Wer nachschlaegt, entscheidet der Aufrufer.
    """
    if status == "unknown":
        return True
    if status != "live":
        return False
    return not hat_stream_url(info)


def hat_stream_url(info) -> bool:
    """Traegt dieses Info-Woerterbuch eine brauchbare Stream-URL?

    v4.2-W52. Es gab dafuer DREI Fassungen, und eine davon war enger als die
    anderen beiden: der Annahme-Test hinter dem HTML-Weg in bot.py verlangte
    `hls_url`, waehrend `braucht_url_nachschlag` und `reccmd._has_stream_url`
    beide Formen gelten liessen. Ein HTML-Treffer mit NUR flv_url wurde
    deshalb weggeworfen — und zwar ausgerechnet die stabilere Quelle:

        # nc/restreamcmd, sinngemaess: fuer den Restream FLV bevorzugen —
        # HLS ist segmentiert und reisst ab (rc=187, "mime type is not
        # rfc8216 compliant").

    FLV ist EINE fortlaufende Verbindung, HLS eine Kette signierter Segmente.
    Wer den FLV-Treffer verwirft und mit HLS weitermacht, tauscht die stabile
    Quelle gegen die bruechige. Seit W51 entscheidet dieser Test ueber rund
    zwei Drittel aller Aufloesungen statt ueber den seltenen `unknown`-Fall —
    die Enge faellt damit erst richtig ins Gewicht.

    Leere Zeichenketten zaehlen nicht: `{"hls_url": ""}` ist keine URL,
    sondern ein Resolver, der nichts gefunden hat.
    """
    d = info or {}
    # v4.2-W141: auch die dritte Form (cmaf/dash/mp4, siehe nc.streamsel).
    # Ohne sie hielte der Nachschlag eine gefundene Adresse fuer "keine" und
    # suchte weiter — und der Restream meldete "weder FLV noch HLS".
    return bool(d.get("hls_url") or d.get("flv_url") or d.get("other_url"))


def beste_url(info):
    """FLV vor HLS vor der dritten Form — die eine Reihenfolge fuer den Restream.

    FLV ist eine fortlaufende Verbindung, HLS eine Kette signierter Segmente
    (W52); die dritte Form ist ungemessen und deshalb zuletzt."""
    d = info or {}
    return d.get("flv_url") or d.get("hls_url") or d.get("other_url") or None


# v4.2-W119: Unter Last den Abstand dehnen — aber nur, wo es nichts kostet.
#
# Bis hierher pollte der Bot unter Last genauso wie ohne: lief die
# Pruef-Schlange voll (W118 meldet das jetzt), kamen die naechsten faelligen
# Pruefungen trotzdem im selben Takt nach, und die Schlange blieb voll. Das
# ist eine Rueckkopplung ohne Daempfung.
#
# Gedehnt werden nur `offline` und `unknown`: ein Nutzer, der seit Minuten
# offline ist, wird 90 s statt 180 s spaeter bemerkt — ein Live-Nutzer oder
# einer, der gerade offline ging, verliert dagegen Aufnahme oder die
# Unterscheidung Pause/Ende. Die beiden bleiben IMMER beim Grundabstand.
#
# Linear von 1,0 bei halber Schlange bis 2,0 bei voller: ein P-Regler ohne
# Sprung, damit die Dehnung nicht selbst zu schwingen anfaengt (volle
# Schlange -> alles doppelt so lang -> leere Schlange -> alles wieder
# normal -> volle Schlange).
LAST_AB = 0.5
LAST_HOECHSTENS = 2.0
GEDEHNT = ("offline", "unknown")


def last_dehnung(status, war_live, fuellung, maximum) -> float:
    """Faktor >= 1 fuer den Grundabstand aus `poll_abstand`.

    `fuellung`/`maximum` sind Fuellstand und Groesse der Pruef-Schlange;
    eine unbekannte Groesse (<= 0) dehnt nie."""
    if status not in GEDEHNT or (status == "offline" and war_live) or maximum <= 0:
        return 1.0
    anteil = max(0.0, min(1.0, float(fuellung) / float(maximum)))
    if anteil <= LAST_AB:
        return 1.0
    return 1.0 + (LAST_HOECHSTENS - 1.0) * (anteil - LAST_AB) / (1.0 - LAST_AB)


def offline_abstand(anzahl, je_s, decke, boden=20.0) -> float:
    """v5.41-W29: Abstand fuer Nutzer, die offline sind — so kurz, wie es das
    erlaubte Tempo fuer alle zusammen hergibt.

    Fest 90 s hiess: ein Live wurde im Mittel 45 s und im schlechten Fall 90 s zu
    spaet bemerkt, bei fuenf Trackings genauso wie bei achtzig. Die Haelfte des
    Tempos bleibt fuer alles andere frei (laufende Lives, Nachschlaege, /live).
    `je_s` ist das GERADE erlaubte Tempo: drosselt TikTok, wird der Abstand von
    selbst laenger, aber nie laenger als `decke`."""
    if je_s <= 0:
        return decke
    return max(min(boden, decke), min(decke, anzahl / (je_s * 0.5)))
