"""Laedt einen Stand des Bots zur Probe (v5.33-W21).

Laeuft als eigenes Programm (`python nc/probearbeiter.py ORDNER`), nie
importiert; Aufrufer ist nc/probestart.py. Druckt genau eine Ergebniszeile
`NC-PROBE {…}` — bot.py schreibt beim Laden selbst auf stdout.
"""

import sys

if __name__ == "__main__":
    # Vor jedem weiteren Import: sonst steht nc/ vorn im Suchpfad, und dessen
    # Modulnamen verdecken fremde.
    sys.path[0] = sys.argv[1]

import importlib
import json
import os
import pkgutil
import traceback


def _ort(e, baum):
    """'nc/version.py:1' — die letzte Stelle des Tracebacks im geladenen Stand."""
    if isinstance(e, SyntaxError) and e.filename:
        return "%s:%s" % (os.path.relpath(e.filename, baum), e.lineno)
    ort = ""
    for r in traceback.extract_tb(e.__traceback__):
        if r.filename.startswith(baum + os.sep):
            ort = "%s:%s" % (os.path.relpath(r.filename, baum), r.lineno)
    return ort


def _module():
    """Alles, was der Bot im Betrieb laden kann, auch was er heute erst in einer
       Funktion importiert. Die `*arbeiter` sind eigene Programme."""
    import brain
    import nc
    namen = ["discordbot", "telegramversand", "brain_bridge"]
    for paket in (nc, brain):
        for m in pkgutil.walk_packages(paket.__path__, paket.__name__ + "."):
            if "_vendor" not in m.name and ".test_" not in m.name \
                    and not m.name.endswith("arbeiter"):
                namen.append(m.name)
    return namen


def laden(baum):
    """-> {"ok": True} oder woran es lag."""
    schritt = "bot"
    try:
        bot = importlib.import_module("bot")
        for schritt in _module():
            importlib.import_module(schritt)
        schritt = "init_db"
        bot.init_db()
        schritt = "Deck"
        antwort = bot.dashboard_app.test_client().get("/")
        if antwort.status_code >= 500:
            raise RuntimeError("das Deck antwortet mit HTTP %d" % antwort.status_code)
    except BaseException as e:       # auch SystemExit: dann beendet sich bot.py selbst
        return {"ok": False, "schritt": schritt, "art": type(e).__name__,
                "text": str(e).replace(baum + os.sep, "")[:400], "ort": _ort(e, baum)}
    return {"ok": True}


if __name__ == "__main__":
    if hasattr(os, "nice"):
        os.nice(10)              # der laufende Bot geht vor
    ergebnis = laden(sys.argv[1])
    sys.stdout.write("\nNC-PROBE " + json.dumps(ergebnis) + "\n")
    sys.stdout.flush()
    os._exit(0)                  # bot.py startet Threads, die sonst weiterliefen
