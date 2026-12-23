#!/usr/bin/env python3
"""Die letzte Aktualisierung zuruecknehmen — ohne laufenden Bot (v5.33-W21).

    python3 tools/zurueck.py            zeigen, wohin es zurueckginge, und fragen
    python3 tools/zurueck.py --ja       ohne Rueckfrage zurueckspielen
    python3 tools/zurueck.py --liste    alle Sicherungen der Update-Funktion

Zurueckrollen ging bis dahin nur ueber das Deck und ueber Telegram. Beide sind
der Bot: startet er nach einem Update nicht mehr, fehlt der Rueckweg genau dann,
wenn man ihn braucht. Dieses Programm benutzt dieselbe Funktion
(nc.updater.rollback) und braucht nur die Standardbibliothek, laeuft also auch
mit dem python3 des Systems, wenn die venv kaputt ist.

EXITCODES
  0  zurueckgespielt (oder nur gezeigt)
  1  ging nicht, es steht dabei warum
  2  Aufruf falsch, falscher Nutzer oder nc/updater.py selbst nicht lesbar
"""

import argparse
import os
import sys

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _zeile(b):
    st = b["stand"]
    ziel = " ".join(x for x in (st["short"], st["date"][:10], st["message"]) if x)
    return "%s  (%d Dateien)  zurück auf: %s" % (
        b["name"], b["files"], ziel or "den Stand vor der ersten Aktualisierung")


def _falscher_nutzer():
    """-> der Befehl als richtiger Nutzer, sonst None.

    Als root eingespielt, gehoerten neue Ordner danach root, und die
    Update-Funktion des Dienstes scheiterte dort beim naechsten Mal (dieselbe
    Lage wie bei der venv in v5.24.1)."""
    if not hasattr(os, "geteuid"):
        return None
    uid = os.stat(os.path.join(WURZEL, "bot.py")).st_uid
    if uid == os.geteuid():
        return None
    import pwd
    name = next((p.pw_name for p in pwd.getpwall() if p.pw_uid == uid), "#%d" % uid)
    return "sudo -u %s python3 %s %s" % (name, os.path.abspath(__file__),
                                         " ".join(sys.argv[1:]))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Die letzte Aktualisierung zurücknehmen.")
    ap.add_argument("--ja", action="store_true", help="ohne Rückfrage")
    ap.add_argument("--liste", action="store_true", help="alle Sicherungen zeigen")
    a = ap.parse_args(argv)
    sys.path.insert(0, WURZEL)
    try:
        from nc import updater
    except Exception as e:
        # Auch der Updater kann das sein, was kaputt ist.
        print("nc/updater.py lässt sich nicht laden: %s: %s" % (type(e).__name__, e))
        print("Von Hand, das neueste Backup zuerst:\n"
              "  ls -r %s/backups/nc_update_*.zip\n"
              "  unzip -o <datei> -x _manifest.json -d %s" % (WURZEL, WURZEL))
        return 2
    updater.configure(root=WURZEL)
    sicherungen = updater.list_backups()
    if a.liste:
        for b in sicherungen:
            print(_zeile(b))
        print("%d Sicherung(en)" % len(sicherungen))
        return 0
    name = updater.rueckweg()
    b = next((x for x in sicherungen if x["name"] == name), None)
    if b is None:
        print("Kein Weg zurück: für den laufenden Stand gibt es keine Sicherung.")
        return 1
    print(_zeile(b))
    befehl = _falscher_nutzer()
    if befehl:
        print("Der Bot gehört einem anderen Nutzer. Bitte so:\n  %s" % befehl)
        return 2
    if not a.ja:
        if not sys.stdin.isatty():
            print("Nichts geändert. Zum Ausführen: python3 %s --ja" % os.path.abspath(__file__))
            return 0
        if input("Zurückspielen? [j/N] ").strip().lower() not in ("j", "ja", "y", "yes"):
            print("Nichts geändert.")
            return 0
    r = updater.rollback(name)
    if not r["ok"]:
        print("Ging nicht: %s" % (r.get("error") or r.get("summary")))
        if r.get("unveraendert"):
            print(updater.NICHTS)
        for f in r.get("failed") or []:
            print("  nicht zurückgespielt: %s" % f)
        return 1
    print(r["summary"])
    print("  sudo systemctl restart %s" % (os.getenv("SERVICE_NAME") or "tiktok-bot"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
