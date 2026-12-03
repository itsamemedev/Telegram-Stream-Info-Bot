"""nc.schleifenlage — v5.13.1: wie gestoert ist eine Dauerschleife wirklich?

DAS FEHLERBILD (Selbsttest vom 03.12.)
  „urteil: kaputt — _viewer_sample_loop ist gestoert (letzte Meldung vor
  64832s, 0 weitere unterdrueckt)". Ein einziger Timeout gegen die Kick-API,
  18 Stunden zuvor. `_LOOP_FEHLER` merkte sich jede Schleife, die je einen
  Fehler hatte, und vergass sie nie: kein Erfolgsweg setzte den Eintrag
  zurueck, und der Selbsttest las „steht im Register" als „klemmt jetzt".
  Ein Selbsttest, der dauerhaft rot ist, erzieht dazu, ihn nicht mehr zu
  lesen — dieselbe Begruendung wie W85 fuer Meldungen, die auf jeder
  Maschine rot sind.

DIE REGEL
  Ein Eintrag traegt neben der Meldedrossel (letzte Meldung, unterdrueckt)
  den Zeitpunkt des LETZTEN Fehlers und die Zahl aller Fehler. Daraus:
    * letzter Fehler juenger als FRISCH_S        -> rot   (klemmt gerade)
    * juenger als ERINNERUNG_S                   -> gelb  (war gestoert, seither ruhig)
    * aelter                                     -> keine Aussage mehr
  Eine Schleife, die nach einem Fehler wieder arbeitet, meldet das ueber
  `erholt()` — dann verschwindet sie sofort aus dem Selbsttest.

  Warum nicht nur `erholt()`: der Bot hat rund siebzig Aufrufstellen von
  `_loop_fehler`, und nicht jede Schleife hat einen klaren Erfolgspunkt.
  Die Zeitregel macht alle ehrlich, ohne siebzig Stellen anzufassen; die
  Rueckmeldung macht die haeufigen schneller.

Bot-frei: der Bot fuehrt das Register, der Selbsttest liest es.
"""

FRISCH_S = 3600.0
ERINNERUNG_S = 86400.0

# Feldnummern im Eintrag. Eine Liste statt eines Objekts: der Selbsttest liest
# das Register ueber den Kontext, und alte Eintraege [meldung, unterdrueckt]
# (vor v5.13.1) muessen lesbar bleiben.
MELDUNG, UNTERDRUECKT, LETZTER, ANZAHL = 0, 1, 2, 3


def neu(jetzt) -> list:
    """Der erste Fehler einer Schleife."""
    return [jetzt, 0, jetzt, 1]


def fehler(eintrag, jetzt) -> None:
    """Ein weiterer Fehler: Zeitpunkt und Zahl nachziehen (die Meldedrossel
    fuehrt der Aufrufer)."""
    if len(eintrag) < 4:
        # Alter Eintrag [meldung, unterdrueckt]: jede Unterdrueckung war ein Fehler.
        eintrag[:] = [eintrag[MELDUNG], eintrag[UNTERDRUECKT], eintrag[MELDUNG],
                      1 + int(eintrag[UNTERDRUECKT])]
    eintrag[LETZTER] = jetzt
    eintrag[ANZAHL] += 1


def lage(eintrag, jetzt):
    """-> (schwere, alter_s, anzahl) mit schwere 'rot', 'gelb' oder None.

    Alter ist die Zeit seit dem letzten FEHLER, nicht seit der letzten
    Meldung — die Drossel meldet hoechstens alle 15 Minuten, und eine
    gedrosselte, weiter klemmende Schleife ist trotzdem rot."""
    letzter = eintrag[LETZTER] if len(eintrag) > LETZTER else eintrag[MELDUNG]
    anzahl = eintrag[ANZAHL] if len(eintrag) > ANZAHL else 1 + int(eintrag[UNTERDRUECKT])
    alter = max(0.0, float(jetzt) - float(letzter))
    schwere = "rot" if alter < FRISCH_S else ("gelb" if alter < ERINNERUNG_S else None)
    return schwere, alter, anzahl
