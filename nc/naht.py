"""nc.naht — wo zwei Aufnahmestuecke dasselbe zeigen. (bot-frei)

v5.39. Seit die naechste Aufnahme startet, bevor die alte endet (nc/staffel.py),
tragen beide Dateien ein paar Sekunden doppelt. Beim Zusammenfuegen einer Sitzung
liefen diese Sekunden zweimal.

Geschnitten wird nicht nach der Uhr, die auf Sekunden genau ist, sondern nach dem
Inhalt: beide Dateien sind Kopien desselben Stroms, ihre Pakete also Byte fuer
Byte gleich. Gesucht wird, wo im Ende der alten Datei die Paketfolge steht, mit der
die neue beginnt. Das Bild eignet sich dafuer, solange es nicht neu kodiert wurde;
nach dem Einbrennen des Chats bleibt der Ton, der dabei kopiert wird.

Wird nichts oder mehreres gefunden (Standbild mit Stille), bleibt die Datei ganz:
ein paar doppelte Sekunden sind besser als ein Schnitt an der falschen Stelle.
"""

import json
import subprocess

ENDE_S = 120            # so weit vor dem Schluss der alten Datei wird gesucht
ANFANG_S = 3            # so viel vom Beginn der neuen
MINDESTENS = 12         # gleiche Pakete hintereinander, darunter ist es Zufall


def pakete_cmd(pfad, spur, ausschnitt):
    return ["ffprobe", "-v", "error", "-select_streams", spur, "-read_intervals", ausschnitt,
            "-show_packets", "-show_data_hash", "md5",
            "-show_entries", "packet=dts_time,data_hash", "-of", "json", pfad]


def pakete(ffprobe_json) -> list:
    """[(sekunde, pruefsumme)] — ohne Pakete, denen eine von beiden fehlt."""
    return [(float(p["dts_time"]), p["data_hash"])
            for p in json.loads(ffprobe_json).get("packets") or []
            if p.get("data_hash") and p.get("dts_time") not in (None, "N/A")]


def stelle(alt, neu):
    """Die Sekunde in `alt`, an der die Paketfolge beginnt, mit der `neu` anfaengt.
    None, wenn sie nicht oder mehr als einmal vorkommt. Ebenso, wenn schon `alt`
    selbst damit anfaengt: das ist keine Uebergabe, sondern zweimal derselbe
    Vorspann, und der Schnitt liesse von der alten Datei nichts uebrig."""
    kopf = [h for _t, h in neu[:MINDESTENS]]
    if len(kopf) < MINDESTENS:
        return None
    summen = [h for _t, h in alt]
    treffer = [i for i in range(len(summen) - MINDESTENS + 1)
               if summen[i] == kopf[0] and summen[i:i + MINDESTENS] == kopf]
    return alt[treffer[0]][0] if len(treffer) == 1 and treffer[0] else None


def _lies(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or "").strip()[-200:] or "rc=%s" % r.returncode)
    return r.stdout


def ende(alt_pfad, neu_pfad):
    """Bis zu welcher Sekunde `alt_pfad` gilt, wenn `neu_pfad` folgt; None = ganz.

    Wirft bei einer unlesbaren Datei — ob dann trotzdem zusammengefuegt wird,
    entscheidet der Aufrufer."""
    laenge = float(json.loads(_lies(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                     "-of", "json", alt_pfad]))["format"]["duration"])
    schluss = "%.3f%%" % max(0.0, laenge - ENDE_S)
    bild = pakete(_lies(pakete_cmd(neu_pfad, "v:0", "%%+%d" % ANFANG_S)))
    treffer = stelle(pakete(_lies(pakete_cmd(alt_pfad, "v:0", schluss))), bild)
    if treffer is not None:
        return treffer
    ton = pakete(_lies(pakete_cmd(neu_pfad, "a:0", "%%+%d" % ANFANG_S)))
    treffer = stelle(pakete(_lies(pakete_cmd(alt_pfad, "a:0", schluss))), ton)
    if treffer is None:
        return None
    # Der Versatz gilt fuer beide Spuren; geschnitten wird, wo das neue Bild beginnt.
    return max(0.0, treffer - ton[0][0] + (bild[0][0] if bild else ton[0][0]))
