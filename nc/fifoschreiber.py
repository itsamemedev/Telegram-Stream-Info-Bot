"""nc.fifoschreiber — v5.13.1: Bilder im festen Takt in eine FIFO schreiben.

Herausgeloest aus dem Avatar-Feeder in bot.py (_restream_avatar_feeder_start),
weil zwei Eigenschaften dazukamen, die sich nur am VERHALTEN pruefen lassen:

* WIEDEROEFFNEN. Der Pausen-Fueller der Sendebruecke liest AZRAELs Bilder
  aus einer FIFO (nc/restreamcmd.fueller). Die Fueller-Wache startet ihn neu
  — nach einem Absturz, nach einem neuen Pausenbild aus dem Deck. Endete der
  Writer mit dem alten Leser, wartete der neue Fueller ewig auf sein erstes
  Bild, und die Pause stuende schwarz. Der Writer des SENDERS endet weiterhin
  mit seinem Leser: stirbt der Sender, baut der Restream neu auf und startet
  einen neuen Feeder.

* ABSOLUTER TAKT (`takt_weiter`). Vorher wartete der Writer `takt` NACH jedem
  Schreiben; jedes Bild kam um die Schreibzeit zu spaet, der Strom lief
  langsamer als seine Zeitstempel (n / fps), und overlay wartet auf ihn.

Und ein Riegel: ist der Pfad beim (Wieder-)Oeffnen KEINE FIFO mehr — geloescht
beim Abbau, oder von etwas anderem ersetzt —, endet der Writer. `open(p, "wb")`
auf einen fehlenden Pfad legt eine gewoehnliche Datei an, und ein Writer im
10-fps-Takt schriebe die Platte voll.

Bot-frei: der Bot reicht die Bildquelle und die Fehlermeldung herein.
"""

import os
import stat
import time


def takt_weiter(naechst, takt, jetzt, aufholen_max=1.0):
    """Der naechste Schreibzeitpunkt. -> (naechst, warten_s)

    Liegt der Plan nach einem Haenger mehr als `aufholen_max` zurueck, beginnt
    er bei jetzt neu: nachholen hiesse, Dutzende Bilder auf einmal zu
    schreiben."""
    naechst = naechst + takt
    if naechst < jetzt - aufholen_max:
        naechst = jetzt
    return naechst, max(0.0, naechst - jetzt)


def wieder_oeffnen(rolle) -> bool:
    """Wer seinen Leser ueberlebt: der Pausen-Fueller ja (die Fueller-Wache
    startet ihn neu), der Sender nein (sein Ende baut den Restream neu auf)."""
    return rolle != "sender"


def ist_fifo(pfad) -> bool:
    # Ohne except: verschwindet der Pfad zwischen exists und stat (Abbau),
    # wirft stat — und der Aufrufer meldet es, statt es zu raten.
    return os.path.exists(pfad) and stat.S_ISFIFO(os.stat(pfad).st_mode)


def schreiben(fifo, stop, takt, bild, wieder_oeffnen=False, melden=None,
              uhr=time.monotonic, ruht=None):
    """Schreibt `bild()` je Takt in `fifo`, bis `stop` gesetzt ist.

    `bild()` liefert die Bytes des naechsten Bilds; wirft es, meldet
    `melden(exc)` (gedrosselt beim Aufrufer), und der Takt laeuft weiter —
    ein stallender Eingang stallt den ganzen ffmpeg (BH-9). Ohne
    `wieder_oeffnen` endet der Writer, sobald der Leser weg ist. -> Grund
    des Endes: 'stop', 'leser_weg' oder 'keine_fifo'.

    `ruht()` -> True (v5.30): der Leser haelt gerade an (das Pausenbild ruht,
    waehrend die Quelle sendet). Dann wird nicht geschrieben: die Bilder
    stapelten sich in seinem Eingang, und die Figur liefe danach um genau
    diesen Stapel hinter der Stimme her.

    Ein abgerissener Leser (BrokenPipe) ist kein Fehler, sondern der Normalfall
    eines Fueller-Neustarts — er wird nicht gemeldet. Jeder andere OSError
    (open scheitert, Platte) schon."""
    while not stop.is_set():
        if not ist_fifo(fifo):
            return "keine_fifo"
        try:
            with open(fifo, "wb") as f:
                naechst = uhr()
                while not stop.is_set():
                    if ruht is not None and ruht():
                        stop.wait(takt)
                        naechst = uhr()
                        continue
                    try:
                        f.write(bild())
                        f.flush()
                    except Exception as e:
                        if isinstance(e, OSError):
                            break                              # Leser weg
                        if melden is not None:
                            melden(e)
                    naechst, warten = takt_weiter(naechst, takt, uhr())
                    stop.wait(warten)
        except OSError as e:
            # close() nach einem abgerissenen Leser wirft BrokenPipe — kein
            # Befund. Alles andere (open scheitert) schon.
            if not isinstance(e, BrokenPipeError) and melden is not None:
                melden(e)
        if not wieder_oeffnen:
            return "leser_weg"
    return "stop"
