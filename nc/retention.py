"""nc.retention — v4.1-W24: Aufnahmen älter als N Tage finden und löschen.

Vorher stand das als `_retention_scan` im Monolithen und hatte zwei Aufrufer:
die Dauerschleife `_retention_loop` und die beiden Routen unter
`/api/retention`. Beim Herauslösen der Routen wäre daraus eine Kopie geworden
— und eine Kopie einer LÖSCHENDEN Funktion ist genau die Art Duplikat, die
irgendwann auseinanderläuft. Deshalb wandert die Logik hierher, und beide
Aufrufer rufen dieselbe Funktion.

════════════════════════════════════════════════════════════════════════
DIE HÄRTUNG IST DER KERN, NICHT BEIWERK
════════════════════════════════════════════════════════════════════════
`scan(..., delete=True)` löscht Dateien. Gelöscht wird ausschliesslich, was
per `os.path.abspath` nachweislich INNERHALB des Aufnahme-Verzeichnisses
liegt. Der Pfad kommt aus der Datenbank, und ein `filepath`, der dort
irgendwann mit `../` oder als absoluter Systempfad landet, würde sonst
mitgelöscht. Ein Vertrag hält die Prüfung fest — wer sie entfernt, baut aus
einer Aufräumfunktion ein Löschwerkzeug für das ganze Dateisystem.

Der Aufnahme-Ordner wird als Argument übergeben, nicht hier gelesen: der
Aufrufer weiss ihn schon, und ein zweiter os.getenv-Pfad wäre eine zweite
Wahrheit über das wichtigste Verzeichnis des Bestands.

════════════════════════════════════════════════════════════════════════
v5.21: EINE LÖSCHSCHLEIFE FÜR BEIDE RETENTIONEN
════════════════════════════════════════════════════════════════════════
Die Regel-Retention (/api/rec/retention/apply) hatte ihre eigene Schleife, und
AUF-6 hat nur dort behoben, was hier genauso stand: alle Dateien weg, dann EIN
`DELETE … IN (…)` — warf das „database is locked", blieben sämtliche Zeilen zu
gelöschten Dateien stehen, gemeldet auf `debug`. Gezählt wurde dazu, was
GETROFFEN war, nicht was weg ist: „12 Aufnahmen gelöscht, 40 GB frei", auch
wenn `os.remove` jedes Mal scheiterte. Genau die Kopie, vor der dieser Kopf
seit W24 warnt, nur eine Ebene tiefer. Jetzt löschen beide über `loeschen()`.

Und eine Datenbank, die nicht zu lesen ist, ist kein „nichts älter als N
Tage": `treffer()` wirft, die Route sagt 503, die Schleife meldet über
`_loop_fehler` (W99: nichts da ≠ nichts geladen).
"""

import logging
import os
from datetime import datetime, timedelta, timezone

from nc import ausschnitt as _ausschnitt
from nc import sicherpfad as _sicherpfad
from nc import volltext as _volltext
from nc.dbwrap import db_conn

# Arten, an denen eine Löschung scheitern kann — der Aufrufer macht daraus Text.
AUSSERHALB = "ausserhalb"   # filepath zeigt aus dem Aufnahmeordner heraus
DATEI = "datei"             # os.remove scheiterte: Datei UND Zeile bleiben
DATENBANK = "datenbank"     # Datei weg, Zeile nicht — Abbruch, bevor mehr fällt

log = logging.getLogger("TikTokBot")


def drinnen(wurzel, fp):
    """Liegt `fp` nachweislich IM Aufnahmeordner (Symlinks aufgeloest) und ist
    nicht der Ordner selbst? Der Pfad kommt aus der Datenbank; ein `filepath`
    mit `../` oder als Systempfad wuerde sonst mitgeloescht. Bis v5.21 stand
    hier `abspath(fp).startswith(rec_root + os.sep)` — ein Symlink im Ordner,
    der nach draussen zeigt, kam damit durch. Die Regel-Retention prueft seit
    W149 mit `unter()`, und das gilt jetzt fuer beide."""
    wurzel = os.path.realpath(wurzel)
    return (bool(fp) and _sicherpfad.unter(wurzel, fp)
            and os.path.realpath(fp) != wurzel)


def treffer(days, recordings_dir):
    """Aufnahmen aelter als `days` Tage, nicht markiert, als Datei im Ordner.

    -> [{"id", "filepath", "groesse"}]. Ein Datenbankfehler fliegt: „ich weiss
    nicht, was in der Datenbank steht" ist hier keine leere Liste."""
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    with db_conn() as conn:
        # Markierte Aufnahmen (starred) bleiben. Das Deck nennt den Stern
        # "behalten" — die Regel-Retention (nc/archive.py) hielt sich seit
        # jeher daran, `keep_starred` ist dort Vorgabe. Diese Schleife
        # loeschte sie bis v4.2-W149 nach RETENTION_DAYS trotzdem, ohne
        # Rueckfrage und ohne Spur: gerade die Aufnahme, die jemand
        # ausdruecklich aufheben wollte, war nach 30 Tagen weg.
        rows = conn.execute(
            "SELECT id, filepath FROM recordings WHERE created_at < ? "
            "AND COALESCE(starred, 0) = 0",
            (cutoff,)).fetchall()
    aus = []
    for r in rows:
        fp = r["filepath"] or ""
        # Nur echte Dateien im Aufnahme-Verzeichnis zaehlen. Siehe Modul-Kopf.
        if not (drinnen(recordings_dir, fp) and os.path.isfile(fp)):
            continue
        try:
            groesse = os.path.getsize(fp)
        except OSError:
            continue            # zwischen isfile und getsize verschwunden
        aus.append({"id": r["id"], "filepath": fp, "groesse": groesse})
    return aus


def loeschen(conn, liste, recordings_dir):
    """Die Treffer loeschen — Datei, dann Zeile, je Datei committet.

    -> {"geloescht", "frei", "fehler": [{"id", "name", "art", "e"}]}

    Reihenfolge und Regeln (AUF-6, W91, W149), fuer beide Retentionen:
      * Ausserhalb des Ordners: Datei UND Zeile bleiben (AUSSERHALB).
      * Datei nicht loeschbar: auch die Zeile bleibt (DATEI) — sonst ist die
        Aufnahme unauffindbar statt nur uebrig, und das Deck meldete den
        Platz als frei.
      * Datei fehlt schon: nur die Zeile geht (ein frueherer Lauf brach ab).
      * Zeile nicht loeschbar: Abbruch (DATENBANK). Datei, dann Zeile heisst:
        faellt die Zeile, bleibt genau EIN Eintrag ohne Datei, und der
        naechste Lauf raeumt ihn weg. Andersherum bliebe eine Datei ohne
        Eintrag, die kein Lauf mehr findet.
    `conn` kommt vom Aufrufer, damit beide Routen ihre eigene Verbindung
    (und Vertraege ihre Attrappe) behalten."""
    geloescht, frei, fehler = 0, 0, []
    for t in liste:
        fp = t.get("filepath") or ""
        name = os.path.basename(fp)
        if fp and os.path.exists(fp) and not drinnen(recordings_dir, fp):
            fehler.append({"id": t["id"], "name": name, "art": AUSSERHALB, "e": None})
            continue
        if fp and os.path.exists(fp):
            try:
                groesse = os.path.getsize(fp)
                os.remove(fp)
            except OSError as e:
                fehler.append({"id": t["id"], "name": name, "art": DATEI, "e": e})
                continue
            frei += groesse
        try:
            _ausschnitt.vergessen(recordings_dir, t["id"])
            _volltext.entfernen(conn, t["id"])     # v5.31: was darin gesagt wurde
            conn.execute("DELETE FROM recordings WHERE id=?", (t["id"],))
            conn.commit()
        except Exception as e:
            fehler.append({"id": t["id"], "name": name, "art": DATENBANK, "e": e})
            break
        geloescht += 1
    return {"geloescht": geloescht, "frei": frei, "fehler": fehler}


def scan(days, recordings_dir, delete=False, bestaetigt=None):
    """Aufnahmen älter als `days` Tage zählen und optional löschen.

    Vorschau (delete=False): {"count", "freed_bytes", "ids"} — `ids` sind die
    Aufnahmen, die ein Löschen jetzt träfe; das Deck schickt sie als
    Bestätigung zurück.

    Löschen: {"count", "freed_bytes", "failed", "nicht_bestaetigt"} — `count`
    und `freed_bytes` zählen, was WIRKLICH weg ist. Mit `bestaetigt` (Menge von
    ids) fällt nur, was darin steht: eine Aufnahme, die seit der Vorschau über
    die Altersgrenze gerutscht ist, hat niemand gesehen (dieselbe Regel wie
    W8 an der Regel-Retention). Die Dauerschleife ruft ohne — sie entscheidet
    nach RETENTION_DAYS, nicht nach einer Vorschau.

    Ein Datenbankfehler beim Lesen fliegt (siehe `treffer`)."""
    liste = treffer(days, recordings_dir)
    if not delete:
        return {"count": len(liste), "freed_bytes": sum(t["groesse"] for t in liste),
                "ids": [t["id"] for t in liste]}
    offen = 0
    if bestaetigt is not None:
        ja = set(bestaetigt)
        offen = sum(1 for t in liste if t["id"] not in ja)
        liste = [t for t in liste if t["id"] in ja]
    with db_conn() as conn:
        erg = loeschen(conn, liste, recordings_dir)
    for f in erg["fehler"]:
        if f["art"] == DATENBANK:
            log.error("Retention: Datenbank nach %d Aufnahmen nicht mehr schreibbar "
                      "(%s) — abgebrochen. %s ist von der Platte, die Zeile steht "
                      "noch; der naechste Lauf raeumt sie weg.",
                      erg["geloescht"], f["e"], f["name"] or "#%s" % f["id"])
    liegen = [f for f in erg["fehler"] if f["art"] != DATENBANK]
    if liegen:
        log.warning("Retention: %d Aufnahmen blieben liegen und behalten ihren "
                    "Eintrag: %s", len(liegen),
                    ", ".join("%s (%s)" % (f["name"], f["e"] or f["art"])
                              for f in liegen[:5]))
    return {"count": erg["geloescht"], "freed_bytes": erg["frei"],
            "failed": len(erg["fehler"]), "nicht_bestaetigt": offen}
