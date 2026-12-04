"""nc.avatarloop — v4.2-W62: welche Avatar-Schleife gehoert gerade ins Bild?

Der Bestand kannte zwei Zustaende, und die Entscheidung dazwischen stand als
eine Zeile mitten im Writer-Thread des Frame-Feeders:

    jetzt = _azrael_spricht()

Damit gab es genau zwei Bilder von AZRAEL: er redet, oder er steht in seiner
Drei-Sekunden-Schleife. Der Betreiber hat den fehlenden dritten benannt: „Der
Avatar braucht idle/afk Animationen." Eine Figur, die stundenlang dieselben
drei Sekunden abspielt, waehrend im Chat nichts passiert, liest sich als
eingefrorenes Standbild — und ein eingefrorener Avatar sieht genauso aus wie
ein abgestuerzter Restream.

WARUM ALS EIGENES MODUL und nicht als zweite Zeile im Writer: der Writer
laeuft in einem Thread, dessen Ausgabe eine FIFO ist. Was dort entschieden
wird, laesst sich nicht pruefen, ohne ffmpeg zu starten. Hier steht dieselbe
Entscheidung als reine Funktion — kein Zustand, keine Uhr, kein Import aus
bot.py. Dieselbe Bauart wie nc/livefolge.py (W51) und nc/audiotap.py (W55),
und aus demselben Grund: die schwierige Haelfte ist die Entscheidung, nicht
das Abspielen.
"""

import math

# Die drei Zustaende. Sie sind zugleich die DATEINAMEN der Schleifen
# (ruhe.webm, sprich.webm, afk.webm) und die Schluessel im Frame-Feeder —
# genau eine Schreibweise, damit ein Tippfehler nicht still auf die
# Ruheschleife zurueckfaellt.
RUHE = "ruhe"
SPRICH = "sprich"
AFK = "afk"
ZUSTAENDE = (RUHE, SPRICH, AFK)

# Nach so vielen Sekunden ohne Chat und ohne AZRAEL geht die Figur in die
# AFK-Schleife. 90 s ist bewusst lang: in einem lebhaften Stream soll sie nie
# greifen, sonst wechselt der Avatar staendig die Haltung und das ist
# unruhiger als eine Schleife, die sich wiederholt.
AFK_NACH_S = 90.0


def ruhe_seit(jetzt, *stempel):
    """Sekunden seit der juengsten Aktivitaet. -> float, nie negativ.

    `stempel` sind Zeitpunkte derselben Uhr wie `jetzt` — die letzte
    Chat-Nachricht, AZRAELs letzte Reaktion, und der Start des Feeders.

    DER FEEDER-START MUSS MIT HINEIN. Ohne ihn stuende die Figur beim
    Stream-Beginn sofort in AFK, weil noch niemand etwas geschrieben hat: das
    Sendebild ginge mit einem schlafenden Avatar auf Sendung. Ein leeres
    `stempel` (nichts bekannt) gilt deshalb als „gerade eben", nicht als „seit
    jeher nichts".

    Nie negativ: die Stempel kommen aus zwei Quellen, und eine Uhr, die um
    Millisekunden vorlaeuft, wuerde sonst eine negative Ruhezeit liefern —
    harmlos hier, aber ein negativer Wert in einem Vergleich ist die Art
    Kleinigkeit, die spaeter jemand eine Stunde kostet.
    """
    echte = [s for s in stempel if s]
    if not echte:
        return 0.0
    return max(0.0, float(jetzt) - max(echte))


def zustand(spricht, ruhe_s, afk_nach_s=AFK_NACH_S):
    """Welche Schleife jetzt? -> "sprich" | "ruhe" | "afk"

    Sprechen gewinnt immer: sagt AZRAEL gerade etwas, ist er per Definition
    nicht abwesend, egal wie lange der Chat davor still war.

    `afk_nach_s <= 0` schaltet den dritten Zustand ab — dann verhaelt sich
    alles wie vor W62. Das ist der Rueckweg fuer den Fall, dass die
    AFK-Haltung im Betrieb nicht gefaellt: eine Zahl in der .env, kein
    Codeeingriff.
    """
    if spricht:
        return SPRICH
    if afk_nach_s > 0 and float(ruhe_s) >= float(afk_nach_s):
        return AFK
    return RUHE


def schleife(zust, vorrat):
    """Die Frames fuer `zust`, mit Rueckfall auf Ruhe. -> (frames, echter_zustand)

    `vorrat` ist {zustand: frames}. Fehlt eine Schleife — und die
    AFK-Schleife FEHLT in jedem Bestand, der den Bildergenerator seit W62
    nicht neu laufen liess —, dann spielt die Ruheschleife weiter, statt dass
    der Avatar verschwindet. Zurueck kommt auch, was tatsaechlich gespielt
    wird: nur so kann der Aufrufer melden, dass eine Schleife fehlt, statt
    stumm etwas anderes zu zeigen.
    """
    f = (vorrat or {}).get(zust)
    if f:
        return f, zust
    return (vorrat or {}).get(RUHE), RUHE


def blinzeln(t, periode, staerke=30.0, schaerfe=24):
    """Ein kurzes Zufallen der Augen. -> Abzug auf die Augenhelligkeit.

    Bewusst OHNE Modulo gerechnet. Der Naht-Vertrag aus W53 vergleicht
    bewegung(t) mit bewegung(t + Schleifenlaenge) auf 1e-9 genau; `t % p`
    liefert dort je nach Gleitkomma-Rest minimal andere Werte und der Vertrag
    kippt an einer Stelle, an der die Bewegung in Ordnung ist. Eine hohe
    Potenz des angehobenen Kosinus ist dagegen exakt periodisch und dabei
    genauso spitz: bei `schaerfe`=24 dauert das Zufallen rund ein Zehntel der
    Periode.

    Phase so gelegt, dass das Auge bei t=0 OFFEN ist — sonst begaenne jede
    Schleife mit einem geschlossenen Auge, und beim Umschalten von Ruhe auf
    AFK blinzelte die Figur genau im Moment des Wechsels.
    """
    return staerke * (0.5 - 0.5 * math.cos(2 * math.pi * t / periode)) ** schaerfe


# ---- v5.17: der Mund folgt der Stimme -------------------------------------
#
# MUND ist kein vierter Zustand der Schleifen, sondern eine Anzeige: der
# Koerper laeuft auf der RUHE-Zeitachse weiter, nur der Mund wechselt — aus
# einem Kachelblatt (tools/azrael_frames.py --mund), das genau fuer die Bilder
# der Ruheschleife gerechnet ist. Deshalb setzt ein Wechsel Ruhe <-> Mund den
# Bildzaehler NICHT zurueck (koerper()); ein Wechsel auf die Sprech- oder
# AFK-Schleife schon, weil dort ein anderer Koerper beginnt.
MUND = "mund"


def koerper(zust):
    """Auf welcher Schleife laeuft der Koerper? -> Zustand aus ZUSTAENDE"""
    return RUHE if zust == MUND else zust


# v5.18: zwei Generatoren schreiben Mundblaetter (2D aus der Bildvorlage, 3D
# aus dem VRM-Modell). Das Blatt nennt seinen Erzeuger; uebernommen wird der
# Name nur aus dieser Liste — eine Beschreibung aus einer Datei soll keinen
# beliebigen Text in eine Logzeile mit „neu erzeugen mit" schreiben koennen.
ERZEUGER_BEKANNT = ("tools/azrael_frames.py --mund", "tools/azrael3d.py")


def _erzeuger(meta):
    """Welcher Befehl dieses Blatt neu erzeugt (Vorgabe: der 2D-Generator)."""
    e = (meta or {}).get("erzeuger")
    return e if e in ERZEUGER_BEKANNT else ERZEUGER_BEKANNT[0]


def mund_pruefen(meta, breite, hoehe, bilder, stufen):
    """Passt das Mundblatt zur geladenen Ruheschleife? -> "" oder Grund.

    Ein Blatt aus einem anderen Generatorlauf setzt Kacheln in einen Koerper,
    der an dieser Stelle anders steht — dann klebt der Mund neben dem Kinn.
    Jeder Grund nennt die Abhilfe, denn der Feeder faellt still auf die
    Sprechschleife zurueck und das Sendebild zeigt keinen Fehler."""
    m = meta or {}
    abhilfe = " — neu erzeugen mit: python3 " + _erzeuger(m)
    if m.get("format") != 1:
        return "unbekanntes Format %r%s" % (m.get("format"), abhilfe)
    if list(m.get("groesse") or []) != [int(breite), int(hoehe)]:
        return "Blatt fuer %s, Ruheschleife ist %dx%d%s" % (
            m.get("groesse"), breite, hoehe, abhilfe)
    if m.get("bilder") != int(bilder):
        return "Blatt fuer %s Bilder, Ruheschleife hat %d%s" % (
            m.get("bilder"), bilder, abhilfe)
    if m.get("stufen") != int(stufen):
        return "Blatt mit %s Stufen, erwartet %d%s" % (m.get("stufen"), stufen, abhilfe)
    r = m.get("rechteck") or []
    if len(r) != 4 or min(r) < 0 or r[2] <= 0 or r[3] <= 0 \
            or r[0] + r[2] > breite or r[1] + r[3] > hoehe:
        return "Rechteck %r liegt nicht im Bild%s" % (r, abhilfe)
    return ""


def kacheln(blatt_rgb, meta):
    """Das Blatt (rohes RGB, 3 Byte je Pixel) in Kacheln zerlegen.
    -> {stufe: [kachel je Bild]}, jede Kachel als Liste von RGB-Zeilen.

    Spalten sind die Bilder der Ruheschleife, Zeilen die Stufen 1..n."""
    _x, _y, rw, rh = meta["rechteck"]
    n, stufen = int(meta["bilder"]), int(meta["stufen"])
    zeile_b = n * rw * 3
    # Genau, nicht „mindestens": ein Blatt anderer Breite ist laenger oder
    # kuerzer, und jede Kachel daraus waere ein schraeg verschobener Streifen.
    if len(blatt_rgb) != zeile_b * rh * stufen:
        raise ValueError("Mundblatt hat %d Byte, erwartet %d (%d Bilder x %d Stufen "
                         "zu %dx%d)" % (len(blatt_rgb), zeile_b * rh * stufen,
                                        n, stufen, rw, rh))
    aus = {}
    for s in range(stufen):
        reihe = []
        for i in range(n):
            reihe.append([bytes(blatt_rgb[(s * rh + j) * zeile_b + i * rw * 3:
                                          (s * rh + j) * zeile_b + (i + 1) * rw * 3])
                          for j in range(rh)])
        aus[s + 1] = reihe
    return aus


def zeilen(rahmen, breite, rechteck, kachel):
    """Die RGBA-Zeilen, die eine Kachel in `rahmen` ersetzt. -> [bytes]

    Farbe aus der Kachel, Transparenz aus dem Rahmen: das Blatt traegt kein
    Alpha, und die Maske (alpha.png) gehoert dem Bild, nicht dem Mund. Einmal
    beim Laden gerechnet — im Takt bleibt dann nur das Einsetzen."""
    x, y, rw, _rh = rechteck
    aus = []
    for j, rgb in enumerate(kachel):
        o = ((y + j) * int(breite) + x) * 4
        z = bytearray(rahmen[o:o + rw * 4])
        z[0::4], z[1::4], z[2::4] = rgb[0::3], rgb[1::3], rgb[2::3]
        aus.append(bytes(z))
    return aus


def einsetzen(rahmen, breite, rechteck, zeilen_rgba):
    """Den Mund ins Ruhebild setzen. -> bytearray, `rahmen` bleibt unberuehrt.

    Ausserhalb des Rechtecks Byte fuer Byte das Ruhebild — der Koerper ist
    derselbe, und genau das macht den Wechsel zwischen den Stufen nahtlos."""
    x, y, rw, _rh = rechteck
    aus = bytearray(rahmen)
    for j, z in enumerate(zeilen_rgba):
        o = ((y + j) * int(breite) + x) * 4
        aus[o:o + rw * 4] = z
    return aus
