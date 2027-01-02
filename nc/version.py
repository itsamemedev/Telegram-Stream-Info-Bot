"""nc.version — zentrale Versions- und Changelog-Quelle (bot-frei).

Eine einzige Wahrheit für die Versionsanzeige (Dashboard-Footer, /api/version,
„Was ist neu"-Panel). Reine Daten + kleine Helfer, voll testbar.
"""

VERSION = "5.45.1"
CODENAME = "Wer wirklich sendet"
RELEASE = "2027.01"


def build_stamp():
    """Die EINE Vorgabe für den Build-Stempel.

    v4.2: vorher stand die Zeichenkette "2026.08 · v4.1" wörtlich an vier
    Stellen — bot.py, nc/routes/brain.py und zweimal im Footer von
    dashboard.html. Genau deshalb zeigte das Deck im September noch August an:
    wer nc/version.py hochzählt, bewegt den Footer nicht mit. Ein Modul, das
    sich "eine einzige Wahrheit" nennt, darf keine Kopien haben.
    """
    return f"{RELEASE} · v{VERSION}"

# Meilenstein-Changelog, neueste Version zuerst. highlights = kurze, ehrliche
# Stichpunkte dessen, was die Version bringt.
CHANGELOG = [
    {
        "version": "5.45.1",
        "date": "2027-01",
        "title": "Wer wirklich sendet",
        "highlights": [
            "Automatisch pausierte Nutzer blieben fuer immer als LIVE stehen, in Discord, in den Zaehlern und im Tagesbericht; beim Pausieren geht live jetzt immer mit zurueck",
            "Alte Eintraege dieser Art berichtigt der Bot beim naechsten Start selbst",
            "Nennt TikTok einen Raum noch live, der nachweislich geschlossen ist, gilt das Konto als offline; gefragt wird vorher noch einmal",
            "Die Notbremse greift auch bei einem Nutzer, der nach einer frueheren Pause mit /unpause wieder angestellt wurde",
            "War ein Nutzer schon pausiert, kommt keine zweite Meldung darueber",
        ],
    },
    {
        "version": "5.45.0",
        "date": "2027-01",
        "title": "Auf einen Blick",
        "highlights": [
            "LIVE in Telegram: Titel, Titelbild, Zuschauer, Startzeit mit Dauer, Follower, Qualitaet und die bisherigen Aufnahmen; die lange Stream-Adresse ist eingeklappt",
            "OFFLINE nennt Beginn, Ende und Dauer, wie viele Besucher da waren, und was aufgenommen wurde: Anzahl, Spielzeit, Groesse und Hoehepunkte",
            "Ein Aufbau fuer alles: Abo- und privates Live, Aufnahmen, Upload-Probleme, Umbenennung, Platten-, Cookie- und Brain-Alarm, Tagesbericht, Start und Stopp",
            "Nichts davon haelt die Aufnahme auf: der Text entsteht in der Zustellung, und das Titelbild holt Telegram selbst; zu privaten Lives geht kein Bild hinaus",
            "Behoben: eine nach dem Upload geloeschte Datei zaehlte in der Bilanz als Aufnahme, fehlte aber in der Groesse; die Upload-Meldungen kamen in Englisch und Spanisch noch deutsch an",
        ],
    },
    {
        "version": "5.44.1",
        "date": "2027-01",
        "title": "Jede Antwort übersetzt",
        "highlights": [
            "Telegram antwortet in der Sprache der Oberflaeche: rund 300 Texte kamen in Englisch und Spanisch noch deutsch an, darunter Start, Diagnose, Tracking, Cookies, Einnahmen und die Live-Meldungen",
            "Behoben: ein Satz mit Code oder Fettschrift darin fehlte im Katalog, ohne dass die Pruefung es meldete",
            "Auch die Gruende dahinter sind uebersetzt: Cookie-Befund, Platten-Alarm, Tagesbericht, Update-Fehler und die Meldungen des Einnahmen-Journals",
            "Ein neuer Vertrag faellt, sobald eine Telegram-Antwort am Katalog vorbeigeht oder eine Uebersetzung Markup oder einen Wert verliert",
        ],
    },
    {
        "version": "5.44.0",
        "date": "2027-01",
        "title": "Zeile für Zeile",
        "highlights": [
            "Sicherheit: das Statusbild beim Login konnte Befehle als root ausfuehren, die ein anderer Nutzer des Servers in eine Zwischendatei geschrieben hatte; nach dem Update einmal sudo bash tools/motd.sh --install ausfuehren",
            "Behoben: einen Claude-Schluessel im Deck speichern oder entfernen tat nichts und meldete Erfolg, und mit Schluessel blieb die gestreamte KI-Antwort fuer immer haengen",
            "Behoben: ein Backup, dessen Ziel voll oder weg war, scheiterte still; jetzt steht der Grund im Log",
            "Behoben: tools/deploy.sh rollte einen gesunden Bot zurueck, wenn das Deck selbst TLS spricht, und nginx wies jeden Upload ueber 1 MB ab",
            "Discord: /daily zahlte bei einem Doppelklick zweimal, und die KI-Moderation buchte Auszeiten, die Discord abgelehnt hatte",
            "Rund 110 Antworten des Bots blieben in der englischen und spanischen Oberflaeche deutsch, weil ein Name oder eine Zahl mitten im Satz stand",
            "Unlesbar ist nicht mehr leer: Archivpruefung und Streamer-Personas brechen ab, statt ein heiles Archiv zu melden oder die Datei zu ueberschreiben",
        ],
    },
    {
        "version": "5.43.1",
        "date": "2027-01",
        "title": "Schlüssel passt",
        "highlights": [
            "Behoben: CrowdSec wurde trotz Schluessel nicht erkannt; ein im Deck gesetzter Schluessel galt erst nach einem Neustart, und Fehler der Verbindung hiessen im Deck, CrowdSec sei nicht installiert",
            "Steht CrowdSec auf einem anderen ueblichen Port als eingetragen, findet der Bot es selbst und sagt, welcher Port es ist",
            "Gezaehlt wird auf jedem Weg nur, was dieser Server selbst gesperrt hat; mit der Community-Liste brauchte eine Abfrage 9 Sekunden Rechenzeit",
            "Behoben: eine Anfrage an die Brain-Seite mit einer riesigen Stundenzahl nahm den ganzen Arbeitsspeicher, bis das System den Bot beendete; elf weitere Felder antworteten mit einem Fehler",
            "Behoben: eine unlesbare Zahl oder Log-Stufe in den Einstellungen verhinderte den naechsten Start; ein Komma wie in 0,92 gilt jetzt",
        ],
    },
    {
        "version": "5.43.0",
        "date": "2026-12",
        "title": "Angekommen",
        "highlights": [
            "Behoben: scheiterte nach der Aufnahme ein Teil des Uploads, war er fuer immer weg; jetzt schickt der Bot von selbst nach, was fehlt, und nur das",
            "Ein Netzausfall kostet keine Aufnahme mehr: der Bot versucht es bis zu zwei Tage weiter, vorher war nach fuenf Versuchen Schluss; verlangt Telegram eine Pause, haelt er sie ein",
            "Ein Neustart mitten im Upload schickt nichts mehr doppelt, weder in Telegram noch in Discord",
            "Bekommen mehrere Gruppen dieselbe Aufnahme, laedt der Bot sie nur noch einmal hoch; bei drei Gruppen sind das 0,5 statt 1,5 GB, und der Arbeitsspeicher bleibt bei 90 MB statt bis zu 1 GB",
            "Videos kommen in Telegram mit Vorschaubild, Laenge und richtigem Seitenverhaeltnis an statt als leere Kachel mit 0:00",
            "Behoben: war in das erste Stueck einer Sitzung schon der Chat eingebrannt, lief der Rest der zusammengefuegten Datei sechsmal zu langsam",
            "Neu im Deck: wartende Uploads mit Stand und Grund, Aufnahmen noch einmal senden, zusammengefuegte Dateien herunterladen, senden und loeschen",
        ],
    },
    {
        "version": "5.42.0",
        "date": "2026-12",
        "title": "Hinter der Tür",
        "highlights": [
            "Behoben: private Lives der getrackten Nutzer blieben unentdeckt, weil TikTok jedem Fremden dafuer dieselbe leere Antwort gibt wie bei offline; der Bot fragt jetzt den Raum-Server, der den Unterschied kennt",
            "Auch Lives nur fuer Freunde werden erkannt; ein oeffentliches Konto fragt der Bot dafuer alle zwei Minuten ein zweites Mal",
            "Die Telegram-Meldung sagt, dass das Live privat ist, ob der Bot hineinkommt und was dafuer fehlt",
            "Der Bot prueft jede Stunde, ob seine TikTok-Anmeldung noch gilt, und sagt es in /cookies, im Deck, im Selbsttest und im Log, wenn sie abgelaufen ist",
            "Neues Feld im Deck, Eingeschraenkte Lives: wer gerade privat sendet, ob der Bot Zugang hat, und der Schalter zum Aufnehmen (Vorgabe aus)",
            "Private Lives gehen nie in den Restream und nie nach Discord, auf die Website, zu YouTube oder Twitch; auch /suche, /clips und /recstatus zeigen sie in Discord nicht",
            "Neu: tools/zugang_mess.py zeigt am Server, welche Trackings privat sind und was TikTok dem Bot dort antwortet",
        ],
    },
    {
        "version": "5.41.0",
        "date": "2026-12",
        "title": "Klartext",
        "highlights": [
            "TikTok-Status: ein Ende faellt nach etwa 50 Sekunden auf statt nach zwei bis drei Minuten, weil der Bot die laufenden Raeume alle 10 Sekunden gesammelt abfragt",
            "Ein neuer Live wird frueher bemerkt: bei 40 Trackings alle 40 statt alle 90 Sekunden, bei wenigen alle 20",
            "Behoben: Namen, die noch nie live waren, standen fuer immer auf unbekannt und kosteten bei jeder Pruefung drei Umwege; das betraf mehr als die Haelfte der gemessenen Namen",
            "Behoben: TikToks Drossel galt als Fehler, und der Bot fragte dann noch mehr; jetzt wird er von selbst langsamer",
            "Aendert ein Streamer seinen Namen, zieht das Tracking mit, samt Restream, Sperrliste und geplanten Fenstern",
            "Deck, /live und /track sagen, wenn es einen Namen bei TikTok nicht gibt oder das Konto privat ist, und zeigen live seit und letzter Stream bis",
            "/userinfo zeigt viel mehr: etwa seit wann es das Konto gibt, Rechenzentrum, Geburtstag mit Alter, Status, Profilmusik, Geschenke, Oeffnungszeiten, Privatsphaere, Rechte in der Gruppe und was der Bot selbst ueber die Person weiss",
            "Bei Gruppen und Kanaelen kommen Administratoren, Inhaber, verknuepfter Kanal, Regeln und Rechte dazu",
        ],
    },
    {
        "version": "5.40.0",
        "date": "2026-12",
        "title": "Steckbrief",
        "highlights": [
            "Neu: /userinfo zeigt in Telegram das Profil einer Person: Name, ID, Benutzername, Bio, Geburtstag, eigener Kanal, Premium, Profilbild und in Gruppen die Rolle",
            "Eine Person laesst sich nennen, wie es gerade passt: als Antwort auf ihre Nachricht, weitergeleitet, als Kontakt, per ID, @name oder t.me-Link, oder im privaten Chat ueber den Knopf \"Person auswaehlen\"",
            "Zu einem @name gibt Telegram einem Bot keine ID; dann kommen Name, Bio und Bild von der oeffentlichen Seite, und die Antwort sagt, wie man den Rest bekommt",
            "Antwortet Telegram nicht, steht das auch so da, und nie, dass es die Person nicht gibt",
            "Fremde Profile sieht nur, wer freigeschaltet ist; in Gruppen wird die Person nicht angepingt, und gespeichert wird nichts",
            "Behoben: die Bildunterschriften der Aufnahmen in Discord blieben auch auf Englisch und Spanisch deutsch",
        ],
    },
    {
        "version": "5.39.0",
        "date": "2026-12",
        "title": "Nahtlos",
        "highlights": [
            "Aufnahmen haben keine Luecken mehr: die naechste Datei laeuft schon, bevor die alte endet; bisher fehlten alle 28 Minuten 4 bis 5 Sekunden und in geplanten Fenstern bis zu 60",
            "Behoben: eine Aufnahme aus dem Deck endete, sobald TikToks Adresse ablief, also nach hoechstens 30 Minuten; jetzt laeuft sie so lange wie eingestellt",
            "Behoben: haengt die Quelle, geht eine Aufnahme aus Deck oder Zeitplan nach einer halben Minute mit einer neuen Datei weiter statt bis zum Ende leer zu laufen",
            "Beim Zusammenfuegen einer Sitzung laufen die doppelten Sekunden nur einmal; geschnitten wird auf das Bild genau",
            "Behoben: der Recorder schrieb bei ruhigem Bild erst nach 26 Sekunden auf die Platte; ein Absturz kostete so viel, jetzt hoechstens 2",
            "Das Deck ist auf dem Handy benutzbar, auch quer: nichts ragt mehr aus dem Bild, die Schrift ist lesbar, und jeder Knopf laesst sich treffen",
            "Behoben: auf dem iPhone zoomte das Deck bei jeder Eingabe hinein, und als App lag die Sendeleiste unter der Uhr",
            "Behoben: LIVE stand im hellen Thema in Weiss auf Weiss",
        ],
    },
    {
        "version": "5.38.0",
        "date": "2026-12",
        "title": "Ortszeit",
        "highlights": [
            "Behoben: viele Zeiten im Deck standen in UTC, also eine Stunde daneben und im Sommer zwei, und aus vor 5 Minuten wurde vor 1 Stunde; jetzt gilt ueberall deine Ortszeit",
            "Behoben: im Deck geplante Aufnahmefenster wurden gespeichert, aber nie aufgenommen; jetzt nehmen sie auf, und die Liste zeigt den naechsten Beginn",
            "Behoben: Tagesbericht und Sicherung liefen in der Nacht der Zeitumstellung doppelt und fielen aus, wenn der Bot genau dann neu startete",
            "Behoben: der Wochenrueckblick fiel aus, wenn Discord am Sonntagabend nicht erreichbar war; er wird bis zu 24 Stunden nachgeholt",
            "Behoben: der Alarm Hohe Fehlerquote zaehlte zwei Stunden als eine, im Sommer drei, und schlug deshalb zu frueh an",
            "Heute beginnt um Mitternacht hier und nicht mehr um eins: Statistik, beste Sendezeiten, Spendenziel und Steuerjahr rechnen in Ortszeit",
            "Behoben: eine Spende mit unlesbarem Datum wurde still auf heute gebucht; jetzt wird sie abgelehnt",
            "AZRAEL weiss, welcher Tag und wie spaet es ist; bisher erfand er auf Nachfrage eine Uhrzeit",
            "Zeiten fuer Discord-Ereignisse gelten in Ortszeit statt in UTC",
            "Neu: ZEITZONE legt im Deck oder in der .env fest, welche Zone gilt; ohne sie die des Servers",
        ],
    },
    {
        "version": "5.37.1",
        "date": "2026-12",
        "title": "Frisch gestartet",
        "highlights": [
            "Behoben: nach einem Neustart des Servers schwiegen Alarme bis zu einer Stunde, darunter Platte voll und hohe Fehlerquote; der erste Alarm geht jetzt immer sofort hinaus",
            "Behoben: in den ersten Minuten danach blieben auch Clips, der Streamtitel, Antworten von AZRAEL und der Discord-Fehlerkanal aus",
            "Behoben: der Discord-Befehl /clip meldete kurz nach dem Serverstart eine Wartezeit, obwohl ihn noch niemand benutzt hatte",
            "Behoben: das Clip-Archiv im Deck blieb nach dem Laden der Seite eine halbe Minute leer",
        ],
    },
    {
        "version": "5.37.0",
        "date": "2026-12",
        "title": "Eigene Stimme",
        "highlights": [
            "AZRAEL laesst sich keine Hetze, Werbung oder Bot-Befehle mehr in den Mund legen: was er sagt, wird geprueft, bevor es in Chat, Stimme, Sendebild oder Discord steht",
            "Behoben: ein Zuschauer konnte AZRAEL allein ueber seinen Anzeigenamen Anweisungen geben und ihn seinen kompletten Auftrag vorlesen lassen",
            "Namen, die Hetze oder Werbung enthalten, erscheinen im Sendebild, im Dank und in Antworten als Zuschauer",
            "Behoben: der TikTok-Chat lief ungeprueft ins Sendebild; Hetze daraus wird jetzt ausgeblendet",
            "Neu: verschluckt AZRAEL eine Antwort, steht sie mit Grund im Deck unter Moderation",
            "Behoben: Alarme an Discord, ntfy, Pushover und eigene Webhooks galten als zugestellt, auch wenn der Dienst sie ablehnte; jetzt steht der Grund im Log",
            "Deck, Brain und Overlay laden keine fremden Skripte mehr und schicken nichts an fremde Server",
            "Behoben: eine Chatzeile mit Zeilenumbruch konnte im Log wie eine eigene Fehlermeldung aussehen",
        ],
    },
    {
        "version": "5.36.0",
        "date": "2026-12",
        "title": "Hausrecht",
        "highlights": [
            "Kick, Twitch und YouTube werden jetzt gleich moderiert: Hetze fuehrt ueberall sofort zur Auszeit, Fremdwerbung zur Verwarnung und dann zur Auszeit; bisher tat das nur Kick",
            "Der Filter trifft weniger Unschuldige: von 144 harmlosen Chatzeilen schlug er bei 64 an, jetzt bei 6, und er erkennt mehr von dem, was wirklich raus muss",
            "Wer verwarnt wird, hat Zeit zu reagieren; bisher kam die Auszeit manchmal 0,1 Sekunden nach der Verwarnung",
            "Neu: Verstoesse werden aus dem Chat geloescht, abschaltbar im Deck",
            "Behoben: die Schalter der Moderation gingen bei jedem Neustart verloren; bitte die Auto-Moderation nach diesem Update einmal einschalten, danach bleibt sie an",
            "Behoben: AZRAEL antwortete auf Kick sich selbst, und jede Antwort stand zusaetzlich ohne Anrede in allen Chats",
            "Behoben: solange die KI nachdachte, waren Twitch und YouTube bis zu 50 Sekunden unbeaufsichtigt, und die Antwort ging oft verloren",
            "Behoben: im hellen Thema war vieles im Deck dunkel auf dunkel, und die Anzeigen oben rechts (LIVE, REC, HP) waren leere Ovale",
            "Gesendet heisst jetzt angenommen: lehnt eine Plattform eine Zeile oder eine Auszeit ab, stehen Grund und Abhilfe im Log und im Deck",
        ],
    },
    {
        "version": "5.35.0",
        "date": "2026-12",
        "title": "Ausdauer",
        "highlights": [
            "Faellt die Leitung zu einer Plattform aus, senden die anderen weiter, und das ausgefallene Ziel verbindet sich selbst neu; bisher riss ein Aussetzer bei Twitch nach rund 30 Sekunden auch Kick mit",
            "Nach einem kompletten Netzausfall ist die Sendung nach rund 5 statt 25 Sekunden wieder da",
            "Neu im Deck: je Ziel steht, was dort wirklich ankommt, wie lange die Leitung schon weg ist und warum",
            "Ist eine Leitung auf Dauer zu eng, sagt das Log es mit Abhilfe, und die Drossel spart; bisher fiel es nicht auf, weil der Encoder normal weiterlief",
            "Behoben: war Telegram gerade nicht erreichbar, ging die LIVE-Meldung verloren und die Aufnahme begann rund 17 Sekunden spaeter; jetzt startet sie sofort, und die Meldung kommt nach",
            "Behoben: die Aufbewahrungsfristen im Deck galten nur, wenn jemand /cleanup schrieb. Jetzt raeumt der Bot taeglich selbst auf, in kleinen Stuecken und ohne die Datenbank zu blockieren",
            "Grosse Bestaende laden schneller: mit einem Jahr Daten braucht die Beobachtungsliste 0,03 statt 2 Sekunden",
        ],
    },
    {
        "version": "5.34.0",
        "date": "2026-12",
        "title": "Nahtlos",
        "highlights": [
            "Ein Neustart kostet keine Aufnahme mehr: was gerade laeuft, wird gesichert und nach dem Start an alle Gruppen und Discord geschickt; bisher wurde es hart beendet und kam oft nie an",
            "Nach einem Absturz ebenso: die Datei lag bis hierher ohne Eintrag im Ordner und stand unter den verwaisten Dateien zum Loeschen",
            "Die Sendung ist nach dem Start nach rund 8 statt 38 Sekunden wieder da, die 24/7-Pause nach 5 statt 53",
            "Behoben: rund alle 28 Minuten meldete der Bot OFFLINE und Sekunden spaeter LIVE mit Klingeln, obwohl weitergesendet wurde; das war nur der geplante Wechsel der Stream-Adresse",
            "Behoben: der zweite Stream eines Streamers seit dem Botstart kam in Discord nicht als LIVE an, und Bilanz, Gedaechtnis und Kapiteltitel am Ende eines Streams fielen fast immer aus",
            "Vor dem Neustart sagen Deck und /update, welche Aufnahmen gerade laufen und was mit ihnen passiert",
        ],
    },
    {
        "version": "5.33.0",
        "date": "2026-12",
        "title": "Generalprobe",
        "highlights": [
            "Vor jedem Update startet der neue Stand zur Probe in einem eigenen Ordner; startet er auf diesem Rechner nicht, wird nichts geschrieben, und das Deck nennt den Grund und den Befehl dagegen",
            "Das Deck und /update zeigen vor dem Einspielen, was neu ist, und ob die Pruefungen bei GitHub bestanden sind",
            "Geschrieben wird in zwei Schritten: ist die Platte voll, bleibt der alte Stand vollstaendig stehen, statt halb ersetzt zu sein",
            "Zurueckrollen geht jetzt Schritt fuer Schritt weiter zurueck; bisher spielte der zweite Versuch dasselbe Backup noch einmal ein",
            "Neu: tools/zurueck.py rollt zurueck, wenn der Bot nicht mehr startet und Deck und Telegram weg sind",
            "Behoben: kam der Bot nicht hoch, schickte die Totmann-Meldung alle zehn Sekunden eine Nachricht; jetzt sofort eine, danach hoechstens alle 30 Minuten mit der Zahl der Versuche",
            "Behoben: blieb ein Update unvollstaendig, zeigte das Deck weder die fehlenden Dateien noch Backup und Neustart; und Zurueckrollen und Dienst neu starten standen auch da, wenn es nichts dafuer gab",
        ],
    },
    {
        "version": "5.32.0",
        "date": "2026-12",
        "title": "Weitergesagt",
        "highlights": [
            "Ein Suchtreffer geht als Clip an Telegram: unter /suche steht je Fundstelle ein Knopf, der Ausschnitt kommt in den Chat und in das Thema, in dem gefragt wurde",
            "Dasselbe im Deck: neben dem Video steht, an wie viele Gruppen der Clip geht, und hinterher, ob er angekommen ist und warum nicht",
            "Unter dem Clip stehen Streamer, Tag, Stelle und der gefundene Satz",
            "Geschnitten wird als Kopie, ohne den Encoder neben der laufenden Sendung zu belasten; ist der Ausschnitt fuer Telegram zu gross, wird er kuerzer statt schlechter",
            "Hoechstens zwei Clips zugleich, ein Doppelklick ist einer, und derselbe Clip kommt in einem Chat fruehestens nach zehn Minuten wieder",
            "Behoben: hinter dem Ende einer Aufnahme zeigte das Deck deren letzte zwei Sekunden, als waeren sie die gesuchte Stelle",
            "Behoben: ist ein Chat gesperrt, nennt die Upload-Liste das jetzt als Grund",
        ],
    },
    {
        "version": "5.31.0",
        "date": "2026-12",
        "title": "Fundstelle",
        "highlights": [
            "Neu in der Uebersicht: die Suche ueber alle Aufnahmen — was gesprochen und was im Chat geschrieben wurde, dazu Notizen, Marken und Kapitel; mehrere Woerter muessen innerhalb einer Minute fallen, in Anfuehrungszeichen genau so hintereinander",
            "Ein Klick auf den Treffer zeigt das Video ab dieser Stelle und den Text drumherum, nach einer halben Sekunde statt nach dem Laden der ganzen Datei",
            "Neuer Befehl in Telegram und Discord: /suche ‹worte› [@name]",
            "Die Suche kostet im Leerlauf nichts: kein Index laeuft mit, und der Text entsteht ohnehin — bisher wurde er nach 40 Zeilen weggeworfen. Durchsuchbar ist, was ab dieser Fassung aufgenommen wird",
            "Wird eine Aufnahme geloescht, geht ihr Text mit — Transkripte des Archivs blieben bisher fuer immer liegen",
            "Behoben: die Befehlsleiste oben im Deck suchte, aber ihre Trefferliste war seit November abgeschnitten und unsichtbar",
            "Behoben: der Archiv-Indexer brach unter SQLite in jeder Runde ab und blieb an der ersten Aufnahme ohne Datei fuer immer haengen; ein Ausfall von Whisper galt als „niemand hat gesprochen“",
        ],
    },
    {
        "version": "5.30.0",
        "date": "2026-12",
        "title": "Sparflamme",
        # Erst gemessen, dann gebaut: jede Zahl ist CPU-Zeit je Sekunde Sendung
        # auf derselben Maschine, alt und neu im Wechsel.
        "highlights": [
            "Der Restream im Studio-Layout braucht rund 30 Prozent weniger Prozessor: Rahmen und Flaechen werden einmal gezeichnet statt dreissigmal je Sekunde, und der Encoder arbeitet mit billigeren Threads — die gezeichnete Oberflaeche ist Bild fuer Bild dieselbe",
            "Das Pausenbild ruht, solange die Quelle sendet: 0,37 Kerne mit bewegtem AZRAEL werden 0, und endet die Quelle, ist es ohne Luecke wieder da",
            "Der Browser hinter dem HTML-Overlay rechnet nur noch fuer das Bild, das wirklich geholt wird: 1,2 Kerne werden 0,13, die Bewegungen laufen weiter nach der Uhr",
            "Behoben: wechselte die Quelle zwischen Hoch- und Querformat, ging das neue Bild verzerrt hinaus, in allen Layouts — jetzt behaelt es seine Form",
            "Die Figur liegt nur noch einmal im Speicher statt zweimal, das spart 60 bis 80 MB",
            "Die Drosselstufen rechnen mit neu gemessenen Kosten; Stufe 1 und 2 standen bisher ungemessen als „spart nichts“ da — wer am Limit startet, bekommt jetzt die kleinste Stufe, die reicht",
            "Das Release-Archiv galt immer als „unfestgeschriebene Aenderungen“, weil der Release-Text im Arbeitsbaum lag — die Warnung im Deck war falsch",
        ],
    },
    {
        "version": "5.29.0",
        "date": "2026-12",
        "title": "Ernstfall",
        # Die Suiten laufen gegen echte MariaDB-Server (10.11 und 11.8), bei
        # jeder Aenderung — und die Sicherung wird dabei wirklich eingespielt.
        "highlights": [
            "Die taegliche MariaDB-Sicherung laesst sich zurueckholen: tools/dbwiederher.py baut daraus eine neue Datenbank neben der laufenden, zeigt die Zeilen je Tabelle und stellt mit --umstellen um, auch wieder zurueck — bis dahin konnte kein Werkzeug des Projekts die Datei lesen",
            "Der Datenbank-Import kuerzt nicht mehr still: ein Wert, der nicht in die Spalte passt, wird mit Grund gemeldet und nichts uebernommen — vorher standen dort 255 Zeichen und „ok“",
            "Ein abgerissener Export wird abgelehnt, statt Tabellen zu leeren und halb zu fuellen; Anweisungen, die sich nicht zurueckrollen lassen, fallen vor dem ersten Schreiben",
            "Eine Tabelle, die sich beim Export nicht lesen laesst, bricht ihn ab — sie stand als „0 Zeilen“ darin, und das Einspielen haette sie geleert",
            "Ranglisten springen nicht mehr: bei Gleichstand entschied die Datenbank, wer vorne steht, unter MariaDB von Abruf zu Abruf anders — 33 Abfragen haben jetzt einen zweiten Schluessel",
            "Ein nicht gespeicherter Discord-Zustand steht im Log, statt dass derselbe Thread spaeter zweimal auftaucht",
            "Alle Vertraege und der Rauchtest laufen bei jeder Aenderung auch gegen MariaDB, dazu ein Vergleich von 284 Antworten des Decks ueber dieselben Zeilen in beiden Datenbanken",
        ],
    },
    {
        "version": "5.28.0",
        "date": "2026-12",
        "title": "Bestandsaufnahme",
        # Vollstaendige Programmanalyse: dieselben Daten gegen SQLite UND
        # MariaDB, 57 kaputte Antworten gegen jede fremde API, Deck im Browser.
        "highlights": [
            "Der Datenbank-Export geht unter MariaDB: er brach dort nach dem Kopf ab — 608 Bytes, „UNVOLLSTAENDIG“, HTTP 200 —, weil der Huelle fetchmany und description fehlten; Hin- und Rueckweg jetzt gegen einen echten Server geprueft, 47 Tabellen und 957 Zeilen gleich",
            "Die Systemsicherung enthaelt unter MariaDB wieder das Gedaechtnis der KI: brain.db ist immer SQLite und fehlte in jedem Archiv ohne eine Zeile; der naechtliche Dump sperrt die Tabellen nicht mehr und kennt mariadb-dump",
            "Ein gescheiterter Update-Lauf blockiert den naechsten nicht mehr: bis dahin hiess jeder weitere Klick „Es laeuft bereits ein Update“, bis zum Neustart",
            "Twitch, YouTube und Kick: ein Fehlerstatus hiess „nicht live, 0 Zuschauer“ — jetzt steht der Grund da, auch bei leerem Kontingent, und beim Verbinden mit YouTube passt der Rat zum Fehler statt immer „Zugriff entziehen“ zu sagen",
            "Geplante Ankuendigungen werden bis 15 Minuten nachgeholt, wenn der Bot in ihrer Minute neu startete, auch ueber Mitternacht — und genau einmal",
            "AZRAELs Stimme, Modell, Tempo und Schalter aus dem Deck ueberstehen den Neustart; der Test-Knopf sagt denselben Satz auch zweimal",
            "Die KI-Formulierung der Website-News und der Marketing-Satz sind nie erschienen (das Paar aus Text und Fehler galt als Text) — sie tun es jetzt, und der Code prueft vorher auf Aufnahme-Hinweise, erfundene Zahlen und Adressen",
            "„Die letzten 7 Tage“ meint in beiden Datenbanken dasselbe, neue Trackings landen bei Gleichstand immer in derselben Gruppe, und /health, /diag und die Speicheranzeige kennen MariaDB",
            "Ein laufendes lokales Modell zaehlt in /health und im Selbsttest: die Frage danach rief eine Methode, die es nicht gab",
        ],
    },
    {
        "version": "5.27.0",
        "date": "2026-12",
        "title": "Gegenstelle",
        # Telegram lehnt HTML mit einem losen „<" oder ueber 4096 Zeichen ganz
        # ab — nachgebaut statt angenommen, und der Push-Weg verliert nichts mehr.
        "highlights": [
            "nc/tghtml baut Telegrams HTML-Pruefung nach (tdlib parse_html): erlaubte Tags, Verschachtelung, Entities, Laenge nach dem Parsen — der Befehls-Fuzz aus W10 lief gegen eine Attrappe, die alles annahm, und konnte so keine Ablehnung finden",
            "Was Telegram ablehnen wuerde, geht nicht mehr verloren: _safe_send prueft vorher, schickt den Inhalt als Klartext (zu lang: geteilt) und meldet die Quelle auf ERROR — bis dahin endete ein Live-Hinweis mit „<3“ im Titel auf einer Warnzeile, und es kam nichts an",
            "Lehnt Telegram strenger ab als der Nachbau, gilt dieselbe Folge — ein BadRequest wegen des Textes wird nicht mehr mit einem toten Chat verwechselt",
            "pre_table maskiert selbst: /diag zeigte Fehlertexte, Modellnamen und Pfade ungeprueft, und ein „<urlopen error …>“ verwarf die ganze Diagnose; die Profilanalyse maskiert dafuer nicht mehr doppelt (aus „&“ wurde „&amp;amp;“)",
            "/logs misst die maskierte Zeile: ein Log voller „<module>“ und Anfuehrungszeichen landete nach dem Maskieren ueber 4096 Zeichen, und der Hinweis „weitere Zeilen abgeschnitten“ stand als „&lt;i&gt;“ im Text",
            "Der Befehls-Fuzz faehrt jetzt mit feindlicher Datenbank (jede Textspalte „Titel <3 & Co“), Fehlertexten mit „<“ und freigeschalteten Admin-Befehlen — 638 Aufrufe ohne eine Ablehnung, der Rauchtest haelt das fest",
        ],
    },
    {
        "version": "5.26.0",
        "date": "2026-12",
        "title": "Gegenprobe",
        # Ein Test, der das Gegenteil des Codes behauptete und deshalb nirgends
        # lief, und 503-Antworten, die „voruebergehend" sagten, wo es nicht so war.
        "highlights": [
            "brain/test_m6 prueft die KI-Kette, statt ihr Gegenteil zu behaupten: er erwartete seit B120, dass die Cloud-Reserve nicht antwortet, war nur ohne Netz gruen und lief deshalb in keiner CI — jetzt mit freeai-Attrappe, in beide Richtungen, mit und ohne Netz gleich",
            "Die CI faehrt M6 und test_bughunt mit, und ein Vertrag haelt fest, dass jede brain/test_*.py dort steht",
            "Restream- und Kick-Start melden einen echten Fehler als Fehler: bis dahin hiess jeder RuntimeError „Event-Loop nicht bereit“, und das Deck riet zum Warten",
            "Kanalstatus und Kick-Kanal nennen nur den hochfahrenden Loop „voruebergehend“ — ein echter Fehler wurde dort als transient im Deck verschluckt; fuenf Antworten, die „startet noch“ sagten, tragen jetzt das Kennzeichen",
            "Stream-Pruefung und Profilabfrage trennen nach Art (503 Startfenster, 504 Frist, 502 Gegenstelle, 500 Programmfehler) statt alles zu 503 zu machen, und das ERROR-Log ist nach einem Neustart nicht mehr rot: transiente 503 stehen auf INFO",
            "Der Rauchtest faehrt die 36 GET-Routen mit Parametern mit (112 Aufrufe mit Grenzwerten, Unicode und Ueberlaenge), die er bisher uebersprang; webcast/room/info ist gemessen und hier nicht nachstellbar — der Einbau wartet auf den Lauf am Server",
        ],
    },
    {
        "version": "5.25.0",
        "date": "2026-12",
        "title": "Klartext",
        # Die Ansichten des Decks entstehen als mehrzeilige Template-Literale,
        # und der Extraktor las sie nur einzeilig: ihr Text blieb englisch
        # gelesen deutsch. Dazu die Messung, die CLAUDE.md seit W105 verlangt.
        "highlights": [
            "Das Deck ist vollstaendig uebersetzbar: der Extraktor zerlegt jetzt mehrzeilige Template-Literale (72 Stueck in Deck und Brain-Seite) und findet 647 Texte mehr — 2789 statt 2142 Eintraege je Sprache, Englisch und Spanisch ohne Luecke",
            "Ein eigener Zerleger kennt verschachtelte ${…}, Regex-Literale, Kommentare und Escapes; statischer Text mit Platzhaltern wird zum Muster mit {0}, und Werte wie Umgebungsnamen, OAuth-Scopes und Hosts bleiben draussen; Namen und Kennungen (Browser, Log-Stufen, Stimmen) markiert data-i18n-skip an der Quelle, das jetzt auch der Extraktor beachtet",
            "Drei Statuszeilen standen in der deutschen Oberflaeche englisch (Wellenform, Cookie-Alter, fehlende cookies.txt) — jetzt deutsch an der Quelle und damit in jeder Sprache richtig; DB-Import und Agentenzeile der Brain-Seite laufen ueber T()",
            "Neues Messwerkzeug tools/livedetail_mess.py: fragt fuer jedes Tracking Hauptweg, webcast/room/info und /api/live/detail ab, prueft gefundene Adressen per ffprobe und nennt je Nutzer, welcher Weg eine spielbare Adresse liefert",
            "Gemessen am 13.12.: /api/live/detail/ antwortet mit HTTP 400 und statusCode 10201 „live detail API is deprecated“ — der Einbau ist damit vom Tisch, der verbleibende Kandidat fuer „live, aber keine Adresse“ ist webcast/room/info",
            "Das Werkzeug liest die SQLite-Datenbank, ohne -wal und -shm daneben liegen zu lassen (immutable=1, wenn kein Journal existiert), und nimmt ohne --proxy keinen Proxy aus der Umgebung — gemessen wird der Weg des Bots",
        ],
    },
    {
        "version": "5.24.1",
        "date": "2026-12",
        "title": "Eigner",
        # Der Befehl aus der 5.24.0-Abhilfe scheiterte beim Betreiber an
        # „Permission denied": Pakete, die als root in die venv gekommen waren.
        "highlights": [
            "Die Abhilfe der Paketlage laeuft als Dienstnutzer (sudo -H -u …): der nackte pip-Befehl scheiterte beim Betreiber mit „Permission denied“ auf filelock und orjson, weil irgendwann als root in die venv des Dienstes installiert worden war",
            "Gehoert ein Ordner eines betroffenen Pakets nicht dem Dienst, nennt der Befund ihn samt Eigner, und der Befehl gibt die venv vorher per chown -hR zurueck — nur die venv, nie sys.prefix eines System-Pythons",
            "update.sh ruft pip als Eigner der venv, nicht als der Nutzer, der es startet: `sudo bash tools/update.sh` legte bisher root-eigene Pakete hinein, die der Dienst danach nie wieder aendern konnte",
            "update.sh erkennt Fremdes in der venv beim Abgleich (nur lesend) und plant den chown als eigenen Schritt vor jedem pip; ohne sudo und runuser laeuft pip lieber gar nicht als unter dem falschen Nutzer",
        ],
    },
    {
        "version": "5.24.0",
        "date": "2026-12",
        "title": "Bordmittel",
        # orjson raus (drei Luecken ohne Fix), filelock angehoben (30 Luecken),
        # und der Bot sagt selbst, wenn eine Grenze den Server nicht erreicht.
        "highlights": [
            "Das Deck liest und schreibt JSON mit der Standardbibliothek statt mit orjson: fuer die drei Luecken vom 10.12. (Use-after-free und Schluesselcache in loads(), Pufferueberlauf in dumps()) gibt es keine behobene Fassung, und loads() las jeden fremden Koerper",
            "discord.py laeuft ebenfalls ohne orjson, auch wenn es installiert ist — es nahm orjson bisher von selbst und las damit jede Gateway-Nachricht",
            "Der Tausch lockert nichts: NaN, Infinity, 1e400, einzelne Surrogate und zu tiefe Verschachtelung bleiben 400 statt Datenbank- oder Rekursionsfehler (500); NaN in Antworten wird wie bisher null, datetime ISO 8601; gemessen rund dreimal langsamer, 480 KB in 3,7 statt 1,1 ms",
            "filelock >= 4.3.0 (30 bekannte Luecken in 4.2.5) als Sicherheitsgrenze fuer ein mitgezogenes Paket; update.sh hebt es an und entfernt das abgeloeste orjson, wenn nichts es verlangt",
            "Neu: Paketlage — die Update-Funktion fuehrt kein pip aus, also meldet der Bot beim Start (ERROR) und im Selbsttest, wenn ein installiertes Paket unter seiner Grenze aus requirements.txt liegt, jeweils mit dem Befehl",
        ],
    },
    {
        "version": "5.23.0",
        "date": "2026-12",
        "title": "Antwort",
        # Die Discord-Haelfte der Befehls-Fehlersuche: jeder eigene Slash-Befehl
        # gegen Attrappen, die so ablehnen wie Discord.
        "highlights": [
            "Ein Fuzz ueber alle 41 eigenen Discord-Befehle (1196 Aufrufe) fand keine Ausnahme und keinen stummen Befehl — aber siebzehn Antworten, die nicht stimmten; die Attrappen lehnen jetzt ab wie Discord (2000 Zeichen, Embed-Grenzen, Namen bis 100, Audit-Grund bis 512, @everyone und Integrationsrollen)",
            "/kick, /ban und /warn kappen den Grund auf 400 Zeichen: vorher geschah die Tat, und die Bestaetigung scheiterte an Discords 2000 Zeichen — der Moderator las „Fehler“; ein langer /warn-Grund machte /warnings fuer dieses Mitglied dauerhaft unbrauchbar",
            "/create_channel, /create_voice, /create_category, /create_role und /create_group pruefen Namen (1–100) und Farbe vorher: eine falsche Farbe legte die Rolle still ohne Farbe an, ein zu langer Kanalname hinterliess eine leere Kategorie",
            "/assign_role und /remove_role sagen vorher, warum es nicht geht (@everyone, Integrationsrolle, Rolle ueber dem Bot) statt „Fehler: 403“; /untrack, /unfollow und /clearwarns melden nur noch Erfolg, wenn es etwas zu beenden gab — auch Telegram-/untrack",
            "/clips fand Clips von Namen mit Punkt oder Unterstrich nie und zeigte zu „max“ auch die von „maxi“; /event lehnt vergangene, zu ferne und titellose Termine ab, bevor etwas gespeichert ist",
        ],
    },
    {
        "version": "5.22.0",
        "date": "2026-12",
        "title": "Befehle",
        # Fehlersuche an der Befehlsflaeche: jeder Telegram-Befehl mit kaputten
        # Argumenten, Netz und Subprozesse gesperrt.
        "highlights": [
            "Ein Fuzz ueber alle Telegram-Befehle (609 Aufrufe mit leeren, ueberlangen, nicht-ASCII- und Pfad-Argumenten) fand keine Ausnahme und keinen Befehl ohne Antwort — aber /track und /bulkadd legten Trackings fuer Namen an, die TikTok nicht vergeben kann",
            "/track, /bulkadd und die Sammelanlage im Deck nehmen nur noch echte TikTok-Handles (2–24 Zeichen, Buchstaben, Ziffern, Punkt, Unterstrich): `-1`, `x`, 40 Ziffern oder `<b>x</b>` (wurde zu @b) wurden jede Runde aufgeloest und fanden nie etwas — /track_exact und Discord lehnten dieselben Namen laengst ab",
            "/bulkadd nennt die abgelehnten Namen statt nur „3 ungueltig“, und add_tracking sperrt als letzte Stelle jeden Namen, den ein kuenftiger Aufrufer ungeprueft durchreicht",
            "Discord-/timeout und /purge haben eine Grenze in der Eingabemaske (app_commands.Range): Discord nimmt hoechstens 28 Tage, jede groessere Zahl kam als „Fehler: 400 Bad Request“ zurueck, ab ~10^12 Minuten starb schon timedelta",
            "Evolution schreibt learned_state.json und das Schnappschuss-Manifest atomar: ein Abbruch mitten im Schreiben leerte die Versionsliste im Deck still, weil ein unlesbares Manifest zur leeren Liste wird",
        ],
    },
    {
        "version": "5.21.0",
        "date": "2026-12",
        "title": "Grenze",
        # Fehlersuche in der Nachbarklasse von W8: Zahlen, die SQLite nicht
        # halten kann, Ziffern, die keine sind, und Loeschen ohne gesehene Liste.
        "highlights": [
            "Geloescht wird nur, was die Vorschau gezeigt hat — jetzt auch bei Wartungs-Retention, Speicher-Aufraeumen und verwaisten Dateien: der Knopf schickt die Liste aus der Vorschau zurueck, und was seither dazugekommen ist, bleibt liegen und wird als „nicht bestaetigt“ gemeldet",
            "Eine Loeschschleife fuer beide Retentionen (nc/retention.loeschen): Datei, dann Zeile, je Datei committet, Abbruch beim ersten Datenbankfehler — die Wartungs-Retention committete bis dahin erst am Ende und verwarf bei einem Fehler in der Mitte jede Zeile, waehrend die Dateien schon weg waren",
            "Eine unlesbare Datenbank ist bei der Wartungs-Retention 503 statt „0 Treffer“: ein stiller except meldete „nichts aelter als 30 Tage“, wo niemand nachgesehen hatte",
            "Pfadnummern mit der Grenze von SQLite: /download/100000000000000000000 starb an WHERE id=? mit OverflowError — 33 Routen, je 500 mit ERROR-Zeile; jetzt 404. Koerperfelder ebenso (400), und der Co-Host speichert keine Zahl mehr, an der danach jede Antwort starb",
            "„²“ ist keine Ziffer: 38 Aufrufe von str.isdigit() in 29 Dateien durch nc.envnum.ziffern() ersetzt, eine Sperre im Syntaxbaum haelt es fest — ein Anmelde-Cookie `nc_auth=².x` machte aus jeder Anfrage eines nicht angemeldeten Clients ein 500",
            "Stille except-Bloecke 1023 -> 1020: der Co-Host verwarf „abc“ still, jetzt 400 mit Feldname",
        ],
    },
    {
        "version": "5.20.0",
        "date": "2026-12",
        "title": "Eingang",
        # Intensive Fehlersuche an den Eingaengen des Decks: Eingabefehler
        # sind 400 mit Grund, nie 500 — und eine unlesbare Regel loescht nichts.
        "highlights": [
            "Regel-Retention liest streng: „abc“ oder ein leeres Feld als Altersgrenze hiess bis dahin 0 Tage, also „ohne Altersgrenze“ — Anwenden haette jede nicht markierte Aufnahme geloescht; jetzt 400 mit Grund, und eine Regel ganz ohne Filter wird abgelehnt",
            "Geloescht wird nur, was die Vorschau gezeigt hat: Anwenden traegt die bestaetigte Anzahl mit (erwartet); trifft die Regel inzwischen mehr Aufnahmen, ist das 409 und nichts wird geloescht",
            "Ein Riegel vor jeder schreibenden Route: ein JSON-Koerper, der kein Objekt ist (Liste, Text, Zahl), kein gueltiges JSON ist oder NaN/Infinity traegt, ist 400 — 74 Routen starben vorher mit 500 und ERROR-Zeile, und kaputtes JSON lief bei manchen als leeres Update durch (die Ruhezeiten speicherten still ihre Vorgaben)",
            "Feldtypen statt Absturz (nc/koerper.py): 123, true oder [..] als Text, 1.5 oder 1e400 als Anzahl sind 400 mit Feldname; rund 40 Routen starben vorher an .strip() oder int(inf), und eine Sperre im Syntaxbaum haelt ueber 102 Routen fest, dass kein Feld mehr roh als Text benutzt wird",
            "Wartung mit Obergrenze: days ueber 36500 starb mit OverflowError, „²“ galt als Ziffer und int(\"²\") warf, Saetze mit Platzhalter starben an einer lokalen Uebersetzungshuelle ohne Parameter — alles 500, jetzt 400 mit Satz",
            "Die Pruefsuiten weichen beim Aufraeumen ins Temp-Verzeichnis aus statt ins Repo: nach einem gefallenen Rauchtest oeffnete ein spaeter Waechter-Thread dort tiktok_bot.db — auf dem Server die echte Datenbank",
        ],
    },
    {
        "version": "5.19.0",
        "date": "2026-12",
        "title": "Wechsel",
        # Der Knopf im Leitstand: AZRAELs Figur (2D/3D) sofort, dauerhaft und
        # ohne die Sendung zu unterbrechen.
        "highlights": [
            "Knopf „3D-Avatar aktivieren / deaktivieren“ im Leitstand der Uebersicht (Kopf von SENDUNG · LIVE): er benennt sein Ergebnis, nicht seinen Zustand, und der Tooltip sagt, welche Figur gerade auf Sendung ist",
            "Der Wechsel greift sofort und unterbricht nichts: der neue Bildsatz wird EINMAL geladen und im laufenden Writer zwischen zwei Bildern getauscht — dieselbe FIFO, ffmpeg merkt nichts; ein Neustart des Feeders haette die FIFO neu angelegt und die Sendung beendet",
            "Dauerhaft ueber die Deck-Einstellungen (AVATAR_FIGUR, Deck > .env > Vorgabe) und an allen vier Stellen, die Pfade halten: Modul-Werte fuer den naechsten Start, Kommandobauer, Pausenbild-Vorgabe, laufende Feeder; der Fueller startet nur dort neu, wo kein getauschter Pausen-Feeder die Figur schon traegt (ein Neustart ist ein Ruck)",
            "Geprueft VOR dem Speichern: fehlt der Figur die Ruheschleife, die Maske oder das Standbild, lehnt der Server ab und nennt Datei und Erzeuger-Befehl; fehlen nur Sprechen, AFK oder Mundblatt, faellt der Feeder zurueck — die ausgelieferte 2D-Figur hat keine AFK-Schleife, und der Rueckweg bleibt offen",
            "Eine .env-Zeile mit RESTREAM_AVATAR_* ueberstimmt die Figur — das Deck sagt es jetzt; und eine fehlende Ruheschleife beim Feeder-Start steht gedrosselt im Log statt still auf das Standbild zu fallen",
        ],
    },
    {
        "version": "5.18.0",
        "date": "2026-12",
        "title": "Gestalt",
        # AZRAEL als 3D-Figur: selbst gebautes VRM-Modell, aus der Datei
        # gerendert, per AVATAR_FIGUR=3d im Sendebild. Vorgabe bleibt 2D.
        "highlights": [
            "AZRAEL als 3D-Figur, aus Code gebaut statt geladen: Kopf mit Steinrissen und Glutaugen, Kapuze, Stachelruestung, Klinge — als VRM 1.0 (assets/azrael3d/azrael.vrm) mit Skelett in T-Pose, den fuenfzehn Pflichtknochen, den Mundbildern aa/ih/ou/ee/oh und dem Lidschlag als Morph-Ziele; laedt in VSeeFace, Warudo oder VMagicMirror",
            "Die Schleifen fuer das Sendebild werden AUS DER DATEI gerendert (tools/azrael3d.py): Skin, Gelenke, Morph-Ziele, Texturen, drei Schattenkarten — haette der Schreiber einen Fehler, stuende er in jedem Bild; die Figur ist damit der Rundweg-Beweis, dass die Datei traegt",
            "AVATAR_FIGUR=3d schaltet die Figur um, Vorgabe bleibt 2d: beide Generatoren schreiben dieselben Dateien (Ruhe, Sprechen, AFK, Alpha, Mundstufen), also bleiben Feeder, Mundpegel aus v5.17 und Pausenbild unveraendert; ein ausdruecklich gesetzter RESTREAM_AVATAR_*-Pfad gewinnt weiter",
            "Der 3D-Mund spricht in Vokalen (aa, oh, ee) und folgt im Pausenbild dem Stimmpegel ueber drei Mundstufen aus dem Kiefer-Morph; AFK ist eine Haltung — Kinn auf der Brust, Lider halb zu, Glut gedimmt",
            "tools/vrm.py prueft jede VRM-Datei ohne Fremdpaket (Pflichtknochen, Elternkette, Gewichte, Morph-Ziele, Ausdruecke, Lizenzangaben): python3 tools/vrm.py datei.vrm; ein unbekannter AVATAR_FIGUR-Wert und jedes fehlende Mundblatt stehen mit dem Befehl der richtigen Figur im Log",
        ],
    },
    {
        "version": "5.17.0",
        "date": "2026-12",
        "title": "Lippe",
        # Der Mund folgt der Stimme: Pegel aus dem TTS-Feeder, ohne Stimme der
        # Text, Mundstufen aus der Ruheschleife. Traegt spaeter die 3D-Figur.
        "highlights": [
            "AZRAELs Mund folgt der eigenen Stimme: der Pegel kommt aus dem Ton, der wirklich in die Sendung geht, in drei Stufen und gemessen an der Spitze der letzten Sekunde — ein leiser Satz bleibt nicht fast zu, ein lauter steht nicht dauernd ganz offen, und Pausen zwischen Woertern schliessen ihn",
            "Ohne Stimme im Mix (TTS aus) spricht der Mund den Text: Vokale oeffnen, m/b/p schliessen die Lippen, Komma und Satzende sind Pausen — und er hoert auf, sobald die Zeile aus dem Bild ist",
            "Mundstufen statt Sprechschleife: der Koerper bleibt in der Ruhe-Bewegung, nur der Mund wechselt — kein Zucken an den Schleifenanfang bei jeder Silbe; die Kacheln entstehen aus der gelieferten Ruheschleife (tools/azrael_frames.py --mund), ohne Vorlage",
            "Signalton und Testton oeffnen den Mund nicht mehr — AZRAEL „sagt“ den Piepton nicht",
            "AVATAR_MUND=auto|text|schleife (schleife = wie bis v5.16), AVATAR_MUND_VERSATZ_MS schiebt den Mund nach, falls er dem Ton vorauslaeuft; ein fehlendes oder unpassendes Mundblatt steht mit dem Befehl zum Neuerzeugen im Log",
        ],
    },
    {
        "version": "5.16.0",
        "date": "2026-12",
        "title": "Austausch",
        # Vier Bausteine getauscht, jeder mit Rueckweg: YouTube-Chat als Strom,
        # Parakeet, Kokoro, das MoE-Sprachmodell. Dazu das Messwerkzeug.
        "highlights": [
            "YouTube-Chat als Strom (liveChatMessages.streamList) statt einer Abfrage alle 3–5 s. YouTube schliesst jede Verbindung nach ~10 s; ein Takt verteilt das Restkontingent bis Mitternacht Pazifik (YT_CHAT_TAKT_MAX_S), der Chat bleibt den ganzen Tag lesbar. Die Abfrage bleibt als Rueckweg, laut und auf eine Stunde begrenzt",
            "Jeder YouTube-Abbruch wartet vor dem Neuaufbau, und die Seite des Chats ueberlebt ihn — bis v5.15 fragte ein Fehler sofort wieder (Kontingent weg), und nach einem Neuaufbau konnte jede Nachricht ein zweites Mal beantwortet werden; /healthz nennt Weg und Kontingentverbrauch des Chats",
            "Transkript ueber Parakeet in einem eigenen Prozess, das Modell bleibt geladen; ohne Paket, beim Start oder bei einem Ausfall uebernimmt Whisper wie bisher — nur ein Zeitlimit verwirft den Abschnitt, statt Whisper zusaetzlich auf die volle Box zu laden",
            "Zweite Stimme Kokoro neben Piper (TTS_ENGINE): gewaehlt nur, wenn die Modelldateien abgelegt sind, Regler und Regie-Faktor wirken auf beide gleich, bei jedem Fehlschlag spricht Piper",
            "Lokales MoE-Sprachmodell Qwen3.5-35B-A3B im Installer (LLM_MODELL_PROFIL): ab rund 29 GB RAM die Vorgabe, ein schon liegendes Modell gewinnt — ein Update laedt niemandem ungefragt 22 GB nach; die RAM-Rechnung folgt dem Modell, das wirklich geladen wird",
            "tools/modellmessung.py misst die Tausche auf der eigenen Box (Token/s, Echtzeitfaktor, erkannter Text nebeneinander) — gemessen wird vor dem Umstellen",
            ".env.example kennt sechs Zahlen, die der Generator hinter einem Alias uebersah (Threads, Zeitlimit und nice von Parakeet und Kokoro), und Unsinn in einer Zahl steht einmal im Log statt je Abruf",
        ],
    },
    {
        "version": "5.15.0",
        "date": "2026-12",
        "title": "Signal",
        # Die Übersicht im Stil des Videos vom 03.12.: Netz, Lagematrix,
        # Sendung · live, Prüfzeile, Thema Signal.
        "highlights": [
            "Netz der Verbindungen: Quelle, Nutzer, Sendebruecke, Kick/Twitch/YouTube, AZRAEL, Discord, Stationen und Waechter — bewegt ist nur die Kante, ueber die gerade Daten fliessen; ein gestoerter Restream ist eine Kante ohne Fluss",
            "Lagematrix der letzten 30 Minuten je Tab: jede Zelle traegt die schlechteste Lage ihrer Minute, ungesehene Minuten bleiben leer, der Stoeranteil zaehlt nur ueber Gesehenes; ein Klick springt zum Tab",
            "Sendung · live: Zuschauer aller drei Plattformen mit Stundenkurve, Chat je Minute, Antwortquote von AZRAEL, laufende Sendungen, Latenz des Event-Loops und belegte KI-Plaetze — keine Zahl ist nicht null",
            "Pruefzeile ueber der Lieferkette: wie viele Quellen die Uebersicht lesen konnte und welche nicht",
            "Neues Thema „Signal“: Orange auf Schwarz mit gefuellten Titelleisten, jede Farbe mindestens AA, Rot vom Orange getrennt",
            "Auf dem Handy war die Uebersicht ab dem Software-Stand leer (jedes Panel 2 px breit, seit W208) — behoben",
        ],
    },
    {
        "version": "5.14.0",
        "date": "2026-12",
        "title": "Gleichstand",
        # Twitch und YouTube auf Kick-Stand, drei neue Waechter (17.–19.).
        "highlights": [
            "Living-Title und Pausentitel auf Kick, Twitch und YouTube — YouTube hoechstens alle 30 Minuten, weil jede Titelaenderung 52 Einheiten vom Tageskontingent kostet",
            "Twitch-Titel kommt wieder an: der Deck-Knopf „Titel auf allen Plattformen“ fragte einen Statusschluessel ab, den es nicht gibt, und hielt Twitch fuer immer getrennt",
            "Zuschauerkurve, /metrics und Tagesbericht zaehlen Kick, Twitch und YouTube (YouTube alle 5 Minuten) statt nur Kick",
            "Twitch und YouTube wie Kick: AZRAEL beantwortet Fragen im Chat auch ohne Ansprache (auto_reply), toxische Zeilen bekommen eine Auszeit (auto_moderate), Chat-Hype und Meme-Erkennung clippen aus allen drei Chats",
            "YouTube Super Chats, Super Sticker, neue Mitglieder und verschenkte Mitgliedschaften: Overlay, Chat-Ereignis und Dank — im API-Weg kamen sie als gewoehnliche Zeile an, Systemzeilen standen als Zuschauertext im Sendebild",
            "Eine Auszeit, die auf Twitch oder YouTube nicht greift, ist eine Warnung mit Abhilfe statt einer debug-Zeile",
            "Drei neue Waechter: Lastwache (wer belegt die Kerne — Whisper, Sprachmodell, Encodes, Chromium — mit Abhilfe, auch in der Drossel-Meldung der Sendung), Antwortwache (AZRAEL angesprochen, aber keine Antwort, je Plattform mit Grund), Plattformwache (Titel oder Zuschauer scheitern in Folge, mit Abhilfe)",
            "Dead-Air-Kommentar wartet auf Stille in allen Chats, nicht nur auf Kick",
        ],
    },
    {
        "version": "5.13.1",
        "date": "2026-12",
        "title": "Lebenszeichen",
        # Patch-Fassung: die Fehler aus den Logs vom 02./03.12. und der
        # Selbsttest, der 18 Stunden auf „kaputt" stand.
        "highlights": [
            "AZRAEL bewegt sich in der Pause: der Fueller zeichnet die bewegte Figur (Ruhe, Sprechen, AFK) selbst — vorher stand dort das Standbild, und die Drossel nahm die bewegte Figur bei voller Box ganz heraus",
            "AZRAEL antwortet wieder im Kick-, Twitch- und YouTube-Chat: Fragen an ihn haben Vorrang vor den Live-Kommentaren, die das Stundenbudget des lokalen Modells aufgebraucht hatten; auf Kick haengt „@azrael“ nicht mehr an einem vorgeschalteten LLM-Aufruf; der Selbsttest nennt einen Deckel, der Antworten ablehnt",
            "Selbsttest: eine Schleife gilt nur als gestoert, solange ihr letzter Fehler frisch ist — ein einzelner Kick-Timeout hielt das Urteil 18 Stunden auf „kaputt“",
            "Keine Absage des Modells mehr als Kanaltitel („I'm sorry, but I cannot assist…“ stand auf Kick) und keine vorgelesene Absage als Reaktion",
            "Meme-Zusammenschnitt: die Clip-Retention loescht keine Clips mehr, die ein wartender Zusammenschnitt noch braucht („Impossible to open“)",
            "Uploads mit Ton, der mitten in der Aufnahme kaputt ist (NaN-Samples, „42 Kanaele“): zweiter Lauf mit Stille statt fuenf gescheiterter Versuche",
            "Error-Log: TikTokLive-Payload-Dumps einmal je Ereignistyp, „tee-Ziel unbekannt“ heisst jetzt „alle“, Chat-Einbrennen mit Rueckweg ist eine Warnung; sieben Platten-/DB-Zugriffe vom Event-Loop in Threads",
        ],
    },
    {
        "version": "5.13.0",
        "date": "2026-11",
        "title": "Nachtwache",
        # Minor-Fassung: 24/7-Sendung mit Pausenbild (gewuenscht am 27.11.) und
        # die Reparatur der unlesbaren Tonkoepfe vom 21.-23.11.
        "highlights": [
            "24/7-Sendung (RESTREAM_DAUERSENDUNG=1): ist kein getrackter Nutzer live, sendet der Restream ein Pausenbild statt zu enden — im Standard- und im Text-Modus, mit allen Overlays; kommt derselbe Nutzer zurueck, schaltet die Sendebruecke nahtlos, ein anderer uebernimmt nach kurzem Neuaufbau",
            "Pausenbild: AZRAEL als Vorgabe, ein eigenes PNG/JPEG im Deck hochladbar — vor dem Ablegen geprueft und sofort in jeder laufenden Sendung, ohne sie zu beenden; „Zurueck zu AZRAEL“ stellt die Vorgabe wieder her",
            "Deck: Kasten „24/7-Sendung — Pausenbild“ im Restream-Reiter mit Schalter (wirkt ohne Neustart), Vorschau im Sendeformat 9:16 und den laufenden Pausen",
            "Waehrend der Pause: Kanaltitel aus RESTREAM_PAUSE_TITEL und kein Live-Ping an die Community — der kommt erst, wenn wirklich jemand sendet",
            "Die Sendebruecke startet einen abgestuerzten Fueller selbst neu; bisher hielt das Pausenbild hoechstens zwei Minuten, und ein Absturz fiel nie auf",
            "Tonspuren zurueck: Aufnahmen mit unlesbarem AAC-Kopf (21.–23.11.) werden am Ende jeder Aufnahme und vor jedem Upload repariert — nur die Bytes des Tonkopfs, gepruefte Wahl per Dekodierprobe; tools/tonspur_reparieren.py repariert den Bestand ohne Bot, Stille nur noch, wenn nichts hilft",
        ],
    },
    {
        "version": "5.12.1",
        "date": "2026-11",
        "title": "Tonprobe",
        # Patch-Fassung: die Fehler aus dem Log vom 26./27.11. — Upload-Split,
        # Teilgroessen, Fehlermeldungen, Chat ohne Bild, Cookie-Datei, Event-Loop.
        "highlights": [
            "Aufnahmen mit einer Tonspur, deren Decoder nicht aufgeht, scheiterten bei jedem Upload: ffprobe gab auf, jeder Teil galt als kaputt, und das Neukodieren brach nach bis zu 40 min Wartezeit ab — jetzt Laufzeit aus ffmpeg -i und Stille statt des Tons in den Teilen; das Original bleibt unangetastet",
            "Neu kodierte Teile hielten die Grenze nicht („Teil 76/86 bleibt 10.9 MB > 9 MB“): Deckel jetzt gleich der Zielrate mit 1 s Puffer, der erste Teil ist wieder 15 statt 23 s lang (segment_time_delta), und ein zu grosser Teil wird einzeln nachgeteilt",
            "Discord-Upload kodiert erst nach dem Zeitstempel-Re-Mux neu wie Telegram („Conversion failed!“), und die Meldung nennt den Rat nach der Ursache — „Fehlt dem Bot das Recht …?“ nur noch bei 403/Missing Permissions",
            "Chat-Einarbeiten ueberspringt reine Tonaufnahmen statt zweimal mit „Stream map '0:v:0' matches no streams“ zu scheitern; bei kaputtem Ton stimmt die Laufzeit (vorher 0 und damit ein Zeitlimit von 15 min)",
            "Die Cookie-Pruefung laesst eine Datei in Ruhe, die yt-dlp gerade zurueckschreibt — vorher ERROR „ungueltig UND keine Cookies“, und ein halber Stand waere „repariert“ worden",
            "Event-Loop: Loeschen der Upload-Teile und das Speichern der Twitch-/YouTube-Tokens laufen im Thread (bis 6,1 s Stillstand im Log)",
            "Discord-Warteschlange: ein wiederholter Upload sendet nur die Teile, die beim letzten Versuch fehlten — vorher kamen 71 von 86 Teilen bei jedem Versuch noch einmal in den Kanal",
            "KI: ein beim Anbieter abgeschaltetes Modell (llm7 gpt-4.1-nano, seit August) bleibt wachsend laenger gesperrt statt alle 15 Minuten einen Versuch zu kosten",
        ],
    },
    {
        "version": "5.12.0",
        "date": "2026-11",
        "title": "Gleichstart",
        # Minor-Fassung: Aufnahme-Uploads an alle Ziele gleichzeitig.
        "highlights": [
            "Aufnahme-Uploads starten auf allen Telegram-Gruppen und allen Discord-Servern gleichzeitig — bisher nacheinander, die letzte Gruppe wartete, bis jede vorige alle Teile hatte, und Discord kam zuletzt",
            "Discord: jeder Server, in dem der Bot ist, bekommt die Aufnahme — bisher nur DISCORD_GUILD_ID bzw. der erste; jeder Server in Teilen nach der Grenze seiner Boost-Stufe",
            "Telegram: die Aufnahme wird einmal geteilt (Teile bis 45 MB, Bot-Limit 50 MB) und von allen Gruppen gemeinsam genutzt — bisher teilte jede Gruppe neu",
            "Pause zwischen zwei Teilen an dieselbe Gruppe 3 statt 5 s, einstellbar ueber UPLOAD_TEIL_PAUSE_S (mindestens 1 s)",
            "Aufgeschobene Uploads (Upload-Fenster, Neustart) gehen je Aufnahme ebenfalls gleichzeitig raus; ein Discord-Eintrag wiederholt nur die Server, auf denen es scheiterte",
            "Hochgeladen wird nur, wo der Nutzer getrackt wird: Telegram-Gruppen mit aktivem Tracking (Gross-/Kleinschreibung egal, pausiert bekommt kein Video), Discord der Hauptserver und jeder Server, der den Nutzer trackt; dieselbe Regel fuer Meme-Zusammenschnitt und Stern-Highlight",
        ],
    },
    {
        "version": "5.11.4",
        "date": "2026-11",
        "title": "Rangordnung",
        # Patch-Fassung: der eigene Bughunt (Welle 4) — Discord-Rechte und
        # -Lebenszyklus, Live-Erkennung, Archiv, Betrieb, Deck.
        "highlights": [
            "Discord: /assign_role, /kick, /ban, /timeout, /warn und /set_channel_perms pruefen die Rangfolge des Aufrufers — vorher reichten die Rechte des Bots, und eine selbst angelegte Rolle mit dem Admin-Namen genuegte; der Bot pingt per Vorgabe niemanden mehr",
            "Discord: /track prueft den Namen wie Telegram und deckelt je Mitglied (DISCORD_TRACK_MAX_JE_MITGLIED, Vorgabe 5); Shim-Befehle und /track arbeiten auf derselben Liste; Sprachnachrichten mit Abklingzeit, Laengengrenze und Live-Vorrang",
            "Telegram- und Discord-Start ueberstehen einen Netzausfall: Wiederanlauf mit Pause statt Aufgeben; ein abgelehntes BOT_TOKEN beendet den Dienst laut (Exitcode 4); das Stern-Highlight geht genau einmal nach Telegram",
            "Proxy-Zugangsdaten stehen nicht mehr im Klartext im Log (jeder Aufnahmestart); yt-dlp-Nachschlag nimmt das beste statt des schlechtesten Formats; Combo-Gifts zaehlen einmal statt je Zwischenschritt",
            "Pausieren beendet den Live-Zustand; „MaxMuster“ und „maxmuster“ sind ein Nutzer (keine Doppelaufnahme, kein doppelter LIVE-Post)",
            "Archiv: Kopie atomar und einmal je Aufnahme, manuelle Aufnahmen sind keine Waisen mehr, ein Join hinterlaesst keine halbe Datei, Zaehler ohne Papierkorb und eine Erfolgsquote fuer alle Ansichten",
            "Betrieb: die MOTD laedt nichts mehr aus dem Bot-Ordner (Weg vom Bot zu root), mysqldump ohne Passwort in der Prozessliste, ein teilweise eingespieltes Update meldet sich laut, deploy.sh sichert und schreibt nur Code",
            "Deck: Login-Ziel ohne Steuerzeichen, OBS-Stimme und Uebersetzer ohne Token, Service Worker cacht nur die Shell, Moderations- und Agentenzahlen stimmen",
        ],
    },
    {
        "version": "5.11.3",
        "date": "2026-11",
        "title": "Kehrwoche",
        # Patch-Fassung: der eigene Bughunt (Welle 3) — Aufraeumer, Restream-
        # Lebenszyklus, Geld, Wiederherstellung.
        "highlights": [
            "Der taegliche Aufraeumer loeschte bei gesetztem RECORDINGS_RETAIN_DAYS jede alte Datei im Aufnahmeordner — auch die OAuth-Tokens von YouTube und Twitch und die Telegram-Themenliste; jetzt nur noch Videodateien",
            "„Reste aufraeumen“ und /cleanup erkennen Teil-Dateien am exakten Muster: ein Nutzername mit _part oder re_ riss vorher jede Aufnahme mit, auch die laufende; Teile eines laufenden Uploads und eine zusammengefuegte Sitzung bleiben stehen",
            "Ein Stop waehrend eines laufenden Restream-Starts gilt — vorher ging der Restream trotzdem auf Sendung und kam nach jedem Neustart wieder; „Alle stoppen“ erreicht auch Restreams im Backoff",
            "Beim Stopp im Durchreicher-Modus blieben yt-dlp und ffmpeg als Waisen haengen (je Stopp); die Zubringer-Gruppe wird jetzt ganz beendet",
            "„Test-Donation“ bucht keine 5 € echte Kick-Einnahme mehr; „Leeren“ laesst manuell erfasste Spenden stehen; eine Spende, die nicht gespeichert werden kann, steht mit allen Angaben im Fehlerlog",
            "Datenbank-Wiederherstellung nimmt nur eine vorbereitete, heile Sicherung an (integrity_check); der Config-Snapshot schwaerzt Schluessel und Tokens",
            "Archiv-Dubletten werden nur geloescht, wenn eine byteweise gleiche zweite Kopie bleibt; die Aufbewahrungsregel hinterlaesst keine verschwundenen Aufnahmen mehr",
        ],
    },
    {
        "version": "5.11.2",
        "date": "2026-11",
        "title": "Gegenprobe",
        # Patch-Fassung: Chat im Studio-Sendebild bei TLS am Deck (W211) und der
        # zweite Bughunt-Durchgang (BH-1 bis BH-13).
        "highlights": [
            "Studio-Sendebild: statt des Chats stand bei TLS am Deck Chromiums Fehlerseite — der Bot ruft sein Deck jetzt mit dem Schema auf, unter dem es wirklich laeuft, und eine Fehlerseite wird nie mehr gesendet (Rueckfall auf den Text-Chat, laut im Log)",
            "Mehrere Restreams gleichzeitig: jedes Sendebild zeigt seine Quelle, seine AZRAEL-Reaktion, seine Follower-Zahl und seinen TikTok-Alert — bisher bekamen alle die des zuletzt gestarteten; das HTML-Overlay hat je Restream eine eigene Seite",
            "Cookies: ein abgelaufener Wert schlaegt den gueltigen nicht mehr (auch beim Import wurde der gueltige bisher geloescht); eine abgelaufene Anmeldung meldet das Deck rot",
            "Highlight-Clips tragen immer eine Tonspur — ein stummer erster Clip machte den ganzen Zusammenschnitt stumm",
            "Das Pausenbild wartet bis 45 s auf die Quelle — eine spaet startende 1080x1920-Quelle lief sonst die ganze Sitzung als 720x1280",
            "Studio-Chat: Gross-/Kleinschreibung des Quellnamens leert den Kasten nicht mehr, Begruessung und Rangaufstieg stehen im richtigen Kasten, der Chat-Ring verliert beim zweiten Start keine Zeilen",
            "Ein Fehlstart der Sendebruecke gilt als Fehlstart (vorher Status live, Ping und Wiederanlauf-Budget); der Discord-Ping nennt die Ziele DIESES Restreams",
            "Overlay- und Avatar-Schreiber melden ein kaputtes Bild statt still einzufrieren; ein Server-Hinweis im Deck wird escaped",
        ],
    },
    {
        "version": "5.11.1",
        "date": "2026-11",
        "title": "Türschild",
        # Patch-Fassung: das Login-Statusbild als Leitstand, und nur noch einmal (W210).
        "highlights": [
            "Das Login-Statusbild (MOTD) sieht aus wie die Uebersicht: Kopf mit Ampel und ON AIR, fuenf Kennzahl-Kacheln, Lieferkette, die neun Tafeln mit Lage, Ereignisstrom — in den Farben des Leitstand-Themas",
            "Dieselbe Quelle wie das Deck (/api/leitstand ueber Loopback) — damit stehen die Zahlen auch unter MariaDB da; bisher hiess es dort nur 'Zahlen nur im Dashboard'",
            "Doppelte Anzeige: fuenf Ursachen werden erkannt (Verweis /etc/motd, alte Kopie, zweites Stueck, Shell-Startdatei, pam_motd zweimal); --install raeumt weg, was der MOTD gehoert, --doctor und das Statusbild selbst nennen den Rest mit Abhilfe",
            "Die installierte Kopie meldet, wenn im Bestand eine neuere Fassung liegt (die Update-Funktion erreicht /etc/update-motd.d nie)",
            "Der Kopf nennt die Fassung wieder (las BUILD_STAMP als Literal aus bot.py, dort steht seit v5 ein Funktionsaufruf)",
        ],
    },
    {
        "version": "5.11.0",
        "date": "2026-11",
        "title": "Heimkehr",
        # Nebenversion: Discord-Bereiche je Nutzer zurueck (W209).
        "highlights": [
            "Discord: jeder getrackte Nutzer hat wieder seinen Bereich — 🎯 name mit -aufnahmen, -chat und -hype; ganze Aufnahmen und Hype-Clips gehen dorthin",
            "/setup_community legt die Nutzer-Bereiche mit an, der Abgleich alle zehn Minuten ergaenzt neue Trackings",
            "Nichts wird mehr automatisch geloescht: ein Bereich ohne getrackten Nutzer bleibt stehen und wird gemeldet — bisher zog ein Automat jeden Bereich nach #clips und loeschte ihn",
            "/setup_targets sortiert, was seit dem Umzug in #clips liegt, in die Bereiche ein (Aufnahmen und Highlights getrennt, nichts doppelt, in #clips wird nichts geloescht)",
            "Geht ein Clip doch nach #clips (Recht fehlt, Server voll), sagt das Log warum und was zu tun ist",
            "⭐-Highlights gehen nicht mehr ungefragt nach Telegram (CLIP_HIGHLIGHT_TO_TG Vorgabe 0)",
        ],
    },
    {
        "version": "5.10.0",
        "date": "2026-11",
        "title": "Leitstand",
        # Nebenversion: die Übersicht als Leitstand (W207), alles auf einer Seite (W208).
        "highlights": [
            "Alles auf einer Seite: die Übersicht ist die ganze Oberflaeche — jede Ansicht ein Bereich mit Kopf, Lage-Tafel und allen ihren Panels, dicht im Mauerwerk-Raster; die Tab-Leiste springt nur noch",
            "Bereiche laden beim Naeherkommen und pollen nur, solange sie sichtbar sind — nicht alles beim Seitenaufruf",
            "Jede Tafel zeigt Lage, Hauptwert und eine kleine Live-Ansicht ihres Bereichs; ein Glied der Lieferkette springt zu dem Bereich, der es fuehrt",
            "Live-Ansichten je Tafel: Restream-Spuren mit Tempo-Verlauf, Live-Wand mit REC, Chat-Puls, CPU/RAM/Platte samt groessten CPU-Fressern, Waechternetz mit KI-Wahl, Dienste-Schlangen, 14 Tage Aufnahmen, Konfigurationsstand, MCP",
            "Die Lieferkette einer Sendung als Leiste: Erfassen, Live, Aufnahme, Kodieren, Versand, Restream, Archiv — jedes Glied mit Zahl und Lage",
            "Ereignisstrom live ueber den Push; Warnungen, Fehler, ein gestarteter Restream und ein Hype-Clip springen als Schluesselmoment auf und lassen ihre Tafel aufleuchten",
            "Bewegung mit Bedeutung: Lichtstroeme werden mit der Last dichter, die Waechter fliegen als Drohnen zu der Tafel, an der sie arbeiten; „Ruhig“ haelt alles an, reduzierte Bewegung und Kontrast-Thema stehen von selbst",
            "Neues Thema „Leitstand“: Leuchtblau und Violett auf Nachtblau, jede Farbe mindestens AA",
            "Eine Quelle, die nicht antwortet, zeigt ihre Tafel als „unbekannt“, nie als ruhig — und meldet sich im Log",
        ],
    },
    {
        "version": "5.9.0",
        "date": "2026-11",
        "title": "Schaltpult",
        # Nebenversion: Telegram-Antworten (W200), eine KI-Wahl mit Herkunft
        # (W201), mehrere Inferenz-Plaetze ohne Stundendeckel (W202),
        # Sendebild ohne Kaestchen (W203). 5.8.1 wurde nie veroeffentlicht.
        "highlights": [
            "Eine KI-Wahl fuer alles: Lokal, Free oder Auto im KI-Cockpit des Decks — gilt fuer Deck, Telegram und AZRAEL im Stream; „Lokal“ heisst nur das Modell auf dem Server, ohne stillen Wechsel in die Cloud",
            "Jede KI-Antwort sagt, woher sie kommt: Abzeichen lokal / free / Claude im Deck-Chat, in Bericht, Datenfrage, Diagnose und KI-Log; in Telegram steht es im Fuss",
            "AZRAEL spricht in Telegram ueber denselben Weg wie im Stream — vorher landete Telegram still bei der freien Cloud-KI",
            "Mehrere Inferenz-Plaetze: das lokale Modell rechnet bis zu vier Antworten zugleich (LLM_PLAETZE, llama-server --parallel); /brain wartet auf einen freien Platz statt „Slot belegt“, die Warteschlange ist begrenzt",
            "Kein Stundendeckel mehr per Vorgabe (war 30/h, beim Betreiber 894 Ablehnungen) — die Plaetze begrenzen; die Cloud wartet nicht mehr hinter dem lokalen Platz",
            "freeai-Fehler mit Abhilfe: „auth“ nennt jetzt LLM7_TOKEN (kostenlos, token.llm7.io), die Brain-Seite zeigt eine gestoerte Cloud-Reserve statt „UP“",
            "Antwort auf eine /brain-Antwort geht zurueck an das Brain, mit Zusammenhang; der @-Name des Bots zaehlt als Ansprache",
            "Emoji im Restream-Chat farbig: den Chat-Kasten des Studio-Sendebilds zeichnet jetzt Chromium (ffmpeg kannte nur eine Schrift, jedes Emoji war ein Kaestchen); ohne Chromium faellt er auf Text zurueck, ohne Kaestchen",
            "Emoji in Aufnahmen lesbar: Installer und update.sh ziehen die Emoji-Schriften nach (fonts-noto-color-emoji, fonts-symbola), der Bot sagt laut, wenn sie fehlen",
            "Getrackte Nutzer aus Telegram und Discord landen automatisch in der Restream-Auto-Liste (Kick, YouTube, Twitch) — im Deck geloeschte bleiben draussen, nicht mehr getrackte ruhen",
            "Restream bricht nicht mehr alle sechs Minuten ab: ging YouTube nicht live, baute der Waechter den ganzen Multistream neu auf und riss Kick und Twitch mit; jetzt hoechstens einmal, danach bleibt YouTube aufgegeben (mit Abhilfe im Log)",
            "AZRAEL antwortet in Telegram wieder auf Antworten: eine Antwort auf seine Nachricht brauchte bisher einen Verlauf in Redis — ohne Redis, nach einer Stunde oder bei einem anderen Nutzer blieb es still",
            "In Themen-Gruppen galt jede Nachricht als Antwort auf den Bot (Bezug auf den Themen-Kopf) — dort antwortete AZRAEL weder auf Antworten noch auf „@Azrael …“",
            "Eine Antwort auf einen anderen Nutzer mit „@Azrael …“ wird jetzt beantwortet",
            "Die beantwortete Nachricht geht als Zusammenhang mit, auch ohne gespeicherten Verlauf",
            "Antworten auf Live- und Aufnahme-Meldungen des Bots bleiben still, außer AZRAEL wird angesprochen oder es ist der Privatchat",
        ],
    },
    {
        "version": "5.8.0",
        "date": "2026-11",
        "title": "Nachlese",
        # Nebenversion: Bughunt + Security, Aufraeumen, Monolith-Abtrag (W199).
        "highlights": [
            "Zeitplaene und Konfiguration im Deck gehen bei gesperrter Datenbank nicht mehr verloren: sieben Routen lasen nachsichtig und schrieben zurueck — jetzt streng gelesen, unter Sperre geschrieben, sonst 503",
            "build/ waechst nicht mehr ohne Ende: jeder Lernzyklus legte eine volle Kopie des Monolithen ab (rund 2 GB im Jahr, in jeder Systemsicherung) — jetzt hoechstens 20",
            "Caches nehmen die Uhr nach der Sonde; die GeoIP-Ruhezeit gilt auch nach einem Fehlschlag",
            "Link-Video sendet nur Dateien aus seinem eigenen Arbeitsordner",
            "Der Highlights-&-Memes-Zusammenschnitt geht nur noch nach Discord — in die Telegram-Gruppen nur mit MEME_REEL_TELEGRAM=1 (war ungefragt an)",
            "Aufgeraeumt: 27 tote Weiterleitungen, ein totes Modul und leere Abschnitte im Monolithen; neun Dokumente im Doku-Index nachgetragen",
            "Monolith: Sperrliste und SSH-Angriffe nach nc/abwehrlage.py, die Proxy-GeoIP nach nc/geocache.py — bot.py 27.956 → 27.312 Zeilen",
        ],
    },
    {
        "version": "5.7.0",
        "date": "2026-11",
        "title": "Werkzeugkasten",
        # Nebenversion: MCP-Server im Deck verwalten (W198).
        "highlights": [
            "Neuer Reiter „09 MCP“: MCP-Server anlegen, bearbeiten, aktiv schalten und loeschen — der Token verlaesst den Server nie, nicht in Antworten, nicht im Log",
            "Verbindungstest mit echtem MCP-Handshake (Streamable HTTP, JSON und SSE): Protokoll, Servername und Werkzeugliste — oder der Grund mit Abhilfe (401, falsche Adresse, Umleitung, Zeitueberschreitung)",
            "Export als mcp_server.json, mit Token nur nach Rueckfrage; die llama-Oberflaeche fuehrt ihre eigene Liste im Browser",
            "Lage der llama-Oberflaeche im Reiter: ob --webui llamacpp und der MCP-Proxy laufen, mit Abhilfe und Tunnel-Hinweis",
            "Einstellungen bleiben nach dem Neuladen nicht mehr leer, wenn sie der zuletzt offene Reiter waren",
        ],
    },
    {
        "version": "5.6.0",
        "date": "2026-11",
        "title": "Kehraus",
        # Nebenversion: Bughunt, Aufraeumen, Monolith-Abtrag, Cookie-Knopf (W197).
        "highlights": [
            "KI-Abfrage im Deck: Frist von 15 s unter SQLite und MariaDB, Zeilendeckel auch bei innerem LIMIT, und unter MariaDB ueberhaupt lauffaehig — vier von sechs Regel-Abfragen sprachen SQLite",
            "yt-dlp- und Piper-Arbeiter starten nach einem Fehlstart nicht mehr bei jedem Aufruf neu (die Ersparnis kostete sonst doppelt); ein yt-dlp-Update hebt die Ruhezeit sofort auf",
            "Cookie-Pruefung im System-Tab: Knopf „Bereinigen“ entfernt abgelaufene Cookies und die Domain-Varianten, die der Bot nicht sendet — mit Vorschau, Backup und ohne je die Anmeldung zu verlieren",
            "--selfcheck stirbt nicht mehr an der Diagnose einer unlesbaren Datenbank (KeyError im Bericht); der Selbsttest ist in benannte Abschnitte zerlegt",
            "Monolith: stats.json-Erzeuger und Tagesbericht nach nc/, tote Huellen und veraltete Patches entfernt, bot.py 28.831 → 27.954 Zeilen",
            "llama-server zeigt wieder die Oberflaeche mit dem Reiter „MCP“ (--webui llamacpp, LLM_WEBUI); der CORS-Proxy fuer MCP-Server nur mit LLM_WEBUI_MCP_PROXY=1",
        ],
    },
    {
        "version": "5.5.0",
        "date": "2026-11",
        "title": "Stimme",
        # Nebenversion: AZRAEL an das lokale Qwen gebunden (W196).
        "highlights": [
            "AZRAEL spricht mit Persona ueber das lokale Qwen3-14B — ohne Claude davor und ohne stillen Wechsel in die Cloud (AZRAEL_LLM, Vorgabe lokal mit Server)",
            "Telegram, Discord und !ask bekamen die Persona gar nicht: jetzt beginnen alle Wege mit derselben, im Deck gesetzten Persona",
            "Prompt-Cache: die Persona steht vorn und wird einmal eingelesen statt bei jeder Nachricht — bei 7,8 Token/s Einlesen der groesste Teil der Wartezeit",
            "Ein Platz mit Vorrang statt Sofort-Abbruch: Gespraeche warten und ueberholen Reaktionen, Eigeninitiative faellt bei Stau weg und laesst Gespraechen eine Reserve im Stundenbudget",
            "Sichtbar statt still: /healthz nennt, wer AZRAEL antwortet, die Zeiten der letzten Antwort und den Cache-Anteil; jeder Rueckfall in die Cloud steht im Log",
        ],
    },
    {
        "version": "5.4.0",
        "date": "2026-11",
        "title": "Schlüsselbund",
        # Nebenversion: Cookies vom Telefon, 18+-Erkennung, frisches yt-dlp (W195).
        "highlights": [
            "Cookies vom Telefon: Header-String aus Cookie-Editor, Datei waehlen im Deck oder als Telegram-Dokument mit /cookies — ein gemeinsamer Weg, unter der Schreibsperre, mit 0600",
            "18+-Lives beim Namen: TikTok-Code 4003110 wird erkannt und mit Abhilfe gemeldet, statt „Abo oder Sitzung/IP“ zu raten",
            "Die Cookie-Anzeige sagt, wenn nur Gast-Tokens hinterlegt sind — dann bleiben 18+- und Abo-Lives zu",
            "Der Bot benutzt das yt-dlp und streamlink seiner venv (wie immer sie heisst) und meldet Alter und fehlendes curl_cffi; update.sh haelt beide frisch",
            "Reconnects loesen „live ohne Adresse“ nicht mehr mehrmals je Sekunde neu auf, und die Zeile dazu ist gedrosselt",
            "17 als Benutzertext markierte Telegram- und Discord-Texte fehlten im Uebersetzungskatalog und erschienen auf Englisch und Spanisch deutsch — jetzt erfasst und uebersetzt",
        ],
    },
    {
        "version": "5.3.1",
        "date": "2026-11",
        "title": "Leichtgewicht",
        # Patch-Fassung: MariaDB als Installer-Vorgabe (W194).
        "highlights": [
            "MariaDB ist die Vorgabe fuer neue Installationen: der Installer richtet Server, Datenbank, Nutzer, C-Treiber und Einstellungen von sich aus ein",
            "SQLite bleibt, wo MariaDB nicht sicher einzurichten ist: schon Daten in SQLite, kein Paketmanager, unter 1 GB RAM — oder SQLite steht ausdruecklich in der .env",
            "Laesst sich der Server nicht einrichten, faellt die neue Installation auf SQLite zurueck und sagt es — statt den Bot gegen einen fehlenden Server starten zu lassen",
            "Bestehende SQLite-Installationen werden nie still umgestellt: update.sh empfiehlt den Umzug (Vorgabe Ja) und macht ihn nur auf Nachfrage oder mit --mariadb",
            "Die Anleitung nannte fuer MariaDB DB_HOST/DB_NAME/DB_USER/DB_PASS — Variablen, die der Bot nie gelesen hat; jetzt die echten MARIADB_*",
        ],
    },
    {
        "version": "5.3.0",
        "date": "2026-11",
        "title": "Leichtgewicht",
        # Nebenversion: zehn Bausteine getauscht oder geteilt (W193).
        "highlights": [
            "Ein Chromium fuer alle Restream-Overlays statt einer je Restream: drei Restreams 1076 -> 530 MB, jeder weitere kostet rund 25 statt 300 MB",
            "yt-dlp und Piper laufen als dauerhafte Arbeiter: ein yt-dlp-Nachschlag 0,83 -> 0,067 CPU-Sekunden, Piper laedt die Stimme einmal statt je Satz — abschiessbar bei Haengern wie vorher",
            "MariaDB mit dem C-Treiber mysqlclient (3-7x weniger CPU je Abfrage, PyMySQL bleibt Rueckweg) und eigenen Server-Einstellungen: kein DNS je Verbindung, Commit 329 -> 177 us",
            "Whisper wird nach 15 Minuten ohne Sprache entladen und der Speicher zurueckgegeben; Discord laedt keine komplette Mitgliederliste mehr",
            "ik_llama.cpp mit quantisiertem KV-Cache (rechnerisch 0,6 GB weniger), nur wenn das Programm die Schalter kennt — sonst automatisch ohne",
            "Kick-API ueber eine geteilte Verbindung; ein Chat, der still am Tunnel vorbei liefe, meldet sich jetzt laut",
        ],
    },
    {
        "version": "5.2.1",
        "date": "2026-11",
        "title": "Sparflamme",
        # Patch-Fassung: der MariaDB-Pfad (W192) — der Betrieb laeuft auf MariaDB.
        "highlights": [
            "MariaDB-Zugriff fast doppelt so schnell: 233 statt rund 130 Mikrosekunden je db_conn(), gemessen gegen MariaDB 10.11 — der Verbindungsvorrat aus 5.2.0 galt nur fuer SQLite",
            "Kein ping mehr bei jedem Ausleihen (nur nach 30 s Leerlauf, MARIADB_PRUEFEN_NACH_S) und kein ueberfluessiges rollback nach einem erfolgreichen commit",
            "Server-Neustart ohne gescheiterten Aufruf: die erste Anweisung auf einer abgerissenen Verbindung laeuft einmal neu an, tote Verbindungen fliegen aus dem Pool",
            "Ein gescheiterter commit (Deadlock) rollt zurueck, bevor die Verbindung zurueck in den Pool geht; ein Abriss gibt seinen Slot frei",
            "/healthz zeigt den MariaDB-Pool: offen, belegt, frei, gespart, gewartet, erschoepft, verloren — die Poolgroesse laesst sich jetzt an Zahlen beurteilen",
        ],
    },
    {
        "version": "5.2.0",
        "date": "2026-11",
        "title": "Sparflamme",
        # Nebenversion: Stabilitaet und Ressourcen (W191), Konzept in
        # docs/KONZEPT_SPARFLAMME.md.
        "highlights": [
            "SQLite-Verbindungen werden wiederverwendet: 2 statt 180 Mikrosekunden je Datenbankzugriff, und der 8-MB-Seiten-Cache wird endlich warm (DB_VORRAT, Vorgabe 4, 0 = aus)",
            "Der Vorrat gibt nie eine Verbindung auf eine getauschte Datei, einen alten Pfad oder mit offener Transaktion heraus; die Wiederherstellung leert ihn vor dem Tausch",
            "Speicher geht an das System zurueck: zwei glibc-Arenen statt bis zu 64 und alle zehn Minuten malloc_trim — gemessen 861 MB Rest-RSS nach einer Lastspitze statt rund 105 MB",
            "/healthz zeigt beides: Vorrat (neu/wiederverwendet/verworfen) und Heap (zurueckgegebene MB)",
            "Abschaltbar ohne Codeaenderung: DB_VORRAT=0, SPEICHER_ARENEN=0, SPEICHER_TRIM_MIN=0",
        ],
    },
    {
        "version": "5.1.1",
        "date": "2026-11",
        "title": "Hausrecht",
        # Patch-Fassung: Sicherheits-Durchgang (W190).
        "highlights": [
            "DNS-Rebinding geschlossen: eine fremde Seite im Browser konnte ihren Namen auf 127.0.0.1 umbiegen und das Deck ueber den SSH-Tunnel ohne Anmeldung bedienen — der Tunnel gilt jetzt nur noch mit lokalem Host-Kopf (DASHBOARD_HOSTNAMEN fuer eigene Namen)",
            "PIN-Cookie mit Serverschluessel: ein abgegriffenes Cookie verriet die PIN per Offline-Probe in Sekunden, danach liessen sich Sitzungen ohne Ablauf faelschen",
            "Offener Telegram-Modus: ohne ALLOWED_USER_IDS konnte jeder Fremde /logs lesen, /diag abrufen, Cookies beziehen und /update ausloesen — diese vier brauchen jetzt eine Freischaltliste",
            "/healthz zeigt Fremden von aussen nur noch ok/degradiert statt Commit-Stand, Tunnel-Lage und Prozesszahlen",
            "PIN-Sperre zusaetzlich global (wechselnde IPv6-Adressen umgingen die Sperre je Adresse); Kick-OAuth-State zeitkonstant und mit Frist",
            "Deck: Restream-Quellnamen werden escaped; ikllama.sh nimmt SHA-256 auch gross geschrieben und prueft vor dem 9-GB-Download auf Hex",
        ],
    },
    {
        "version": "5.1.0",
        "date": "2026-11",
        "title": "Hellhörig",
        # Nebenversion: lokales LLM auf ik_llama.cpp (W181), Befunde aus dem
        # Produktionslog vom 11.11. (W180, W182–W187).
        "highlights": [
            "Lokales LLM jetzt ik_llama.cpp mit Qwen3-14B-Uncensored: tools/ikllama.sh entfernt ein vorhandenes llama.cpp zuerst, baut, laedt mit Pruefsumme und richtet den Dienst ein — Installer und update.sh (--ik-llama) rufen dasselbe Werkzeug",
            "Qwen3 denkt nicht laut: Denkmodus aus, <think>-Bloecke werden entfernt, eine reine Denk-Antwort geht an die Cloud statt leer in den Chat",
            "Live-Pruefung staut nicht mehr: jedes Tracking hoechstens einmal in der Schlange, jede Pruefung mit Frist, Prozessstart hat Vorrang vor Whisper",
            "Whisper-Modellwechsel prueft den freien Speicher — der Sprung auf 4,5 GB RSS kam vom Umschalten auf medium, nicht von einem Leck",
            "Cookie-Bezug ohne Desktop sagt den Grund statt HTTP 502; keine Telegram-Aufrufe mehr fuer Discord-Server-IDs; leere TikTok-Room-ID wird erklaert statt int('')",
            "Lagebild im Deck zeigt Encode- und Upload-Schlange, Discord-Aufnahme, Overlay-Browser, Tunnelwache, Kick-Chat und Spendenziel",
        ],
    },
    {
        "version": "5.0.0",
        "date": "2026-11",
        "title": "Gleichtakt",
        # Hauptversion: Tiefengrund-Bughunt ueber alle Bereiche (W174–W179).
        "highlights": [
            "Restream bricht nicht mehr auf allen Zielen zugleich weg: der Waechter hielt bei Plattenlast den gesunden Sender fuer tot, weil das Text-Overlay den Fortschrittsleser blockierte",
            "Zeitstempel-Glaettung in Aufnahme und Restream: Spruenge und Ruecklaeufe der TikTok-Quelle zerlegen keine Aufnahme mehr (Standbild, Ton weg) und trennen kein Ziel mehr",
            "Encode-Warteschlange: Clips, Memes, Chat-Einbrennen und Verkleinern laufen nacheinander und nur, wenn die Maschine Luft hat — Aufnahme und Restream haben Vorrang",
            "Telegram: wieder ein Thema je Nutzer; Gruppenwechsel zur Supergruppe wird erkannt und nachgezogen; Uploads gehen bei Neustart nicht mehr verloren und werden wiederholt",
            "Discord bekommt die ganze Aufnahme in hochladbaren Teilen (DISCORD_AUFNAHME_UPLOAD), nicht nur Highlights und Memes",
            "AZRAEL ist mit dem Brain verbunden: Antworten im Kick-Chat kennen Sendezeiten, Gewohnheiten und die letzte Sendung des Streamers; das Brain lernt keine Schein-Sitzungen mehr",
            "Kick-Chat ueber Centrifugo, /spenden in Telegram und Discord, ein Spendenziel fuer Website, Overlay, Sendebild und Chat — mit Bits, Superchats und Subs in Euro",
            "Sicherheit: Deck lehnt Schreibanfragen fremder Seiten ab (CSRF), LD_PRELOAD/PATH & Co. sind nicht mehr aus dem Deck setzbar",
            "Platz-Waechter loescht nur noch Gesichertes und Unmarkiertes; keine doppelten Live-Meldungen, keine doppelte Aufnahme, Pruefschleife mit Lebenszeichen",
        ],
    },
    {
        "version": "4.6.23",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: ein Spendenziel (W173).
        "highlights": [
            "Ein Spendenziel für Website, Stream-Overlay, Sendebild und /spenden — dasselbe Ziel, derselbe Stand, derselbe Zeitraum",
            "Der Stand zählt jede Spende auf eigenen Kanälen (Kick, Twitch, YouTube, im Deck erfasst) im laufenden Monat; TikTok-Gifts nie",
            "Vorher zählte die Website nur manuell erfasste Spenden, das Overlay nur ab Stream-Start und gegen ein eigenes Ziel (Vorgabe: aus)",
            "/spenden zeigt jetzt auch den Stand: „120 € von 500 € (24 %) · monatlich\"",
            "Das Ziel im Overlay-Formular gilt überall und überlebt einen Neustart; leere Felder lassen es unverändert",
        ],
    },
    {
        "version": "4.6.22",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: /spenden (W172).
        "highlights": [
            "Neuer Befehl /spenden auf Telegram und Discord: PayPal mit Spenden-Link, alle eingetragenen Krypto-Adressen und das Spendenziel",
            "Für jeden: Zuschauer stehen in keiner Freischaltliste, die Antwort enthält nur, was auch die Website zeigt",
            "Eine Quelle für Website, Deck und Chat — eine im Deck geänderte Adresse gilt sofort, ohne Neustart",
            "Ist nichts eingetragen, sagt der Bot das mit den Variablennamen, statt still zu schweigen",
            "Neu: DONATION_LINK für einen zusätzlichen Link (z. B. die Spendenseite); README mit Abschnitt „Unterstützen\"",
        ],
    },
    {
        "version": "4.6.21",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: Kick-Chat ueber Centrifugo (W171).
        "highlights": [
            "Kick-Chat läuft wieder: Kick hat den Chat im Oktober von Pusher auf Centrifugo umgestellt, jeder Pusher-Key wurde mit 4001 abgewiesen",
            "Neuer Weg wie im Web-Client von kick.com: Gast-Token ohne Login, Websocket-Adresse von Kick erfragt statt fest verdrahtet, Token wird vor Ablauf erneuert",
            "Moderation, AZRAEL, Overlay und Sub-/Gift-Dank laufen unverändert — Kick liefert in beide Wege dieselben Ereignisse",
            "Prüfen auf dem Server: venv/bin/python tools/kickchat.py zeigt Anmeldung, Abo und eingehende Nachrichten",
            "Schalter KICK_CHAT_WEG (centrifugo, Vorgabe; pusher als Rückweg, falls Kick zurückwechselt)",
        ],
    },
    {
        "version": "4.6.20",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: ein Chromium je Restream statt je Bild (W170).
        "highlights": [
            "HTML-Overlay: ein dauerhaft laufender Chromium je Restream statt eines Kaltstarts für jedes Overlay-Bild — gemessen 0,08 statt 0,86 CPU-Sekunden je Bild",
            "Der Overlay-Browser läuft mit nice (FFMPEG_NICE_BG) und tritt hinter den Transcode zurück; ein verspätetes Overlay-Bild wiederholt nur das letzte",
            "Sprechblasen und Alerts im Overlay laufen jetzt wirklich: die Seite bleibt offen, statt für jedes Bild neu geladen zu werden",
            "Stirbt oder hängt der Browser, wird er beendet und nach 30 s neu gestartet; startet er gar nicht, bleibt der alte Einzelschuss und das Log sagt es auf error",
        ],
    },
    {
        "version": "4.6.19",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: Link gepostet, Video als Antwort (W169).
        "highlights": [
            "YouTube- oder TikTok-Link in Telegram oder Discord gepostet: der Bot lädt das Video und antwortet direkt darauf mit der Datei",
            "Passt das Video nicht ins Upload-Limit (Telegram 48 MB, Discord je nach Boost-Stufe), wird erst eine kleinere Fassung gewählt und sonst neu kodiert",
            "Scheitert der Download, antwortet der Bot mit dem Grund — privat, zu lang, YouTube-Anmeldesperre, 403 — statt still nichts zu tun",
            "Live-Links bleiben außen vor; höchstens drei Links je Nachricht, Abklingzeit je Absender, ein Download zur Zeit (LINK_VIDEO_PARALLEL)",
            "Schalter: LINK_VIDEO (an), LINK_VIDEO_MAX_MIN (20), LINK_VIDEO_COOLDOWN_S (15), LINK_VIDEO_YT_COOKIES_PATH für YouTube-Cookies",
        ],
    },
    {
        "version": "4.6.18",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: ein Thema, ein Kanal (W168).
        "highlights": [
            "Telegram: EIN Upload-Thema je Gruppe („🎬 Aufnahmen“, TELEGRAM_UPLOAD_TOPIC_NAME) statt eines @name-Themas je getracktem Nutzer",
            "Die alten @name-Themen werden umgezogen: jede noch vorhandene Aufnahme wird ins Upload-Thema nachgeladen, erst danach wird das alte Thema gelöscht — mit gemerktem Fortschritt, ohne Doppel nach einem Neustart",
            "Discord: EIN Clip-Kanal (#clips, DISCORD_CLIP_CHANNEL) statt einer Kategorie mit drei Kanälen je Nutzer; die alten 🎯-Bereiche werden umkopiert und gelöscht, von Hand angelegte bleiben tabu",
            "Per Discord-/track angelegte Nutzer sind nur Discord — ihre Aufnahmen gehen nicht mehr ersatzweise nach Telegram",
            "Dashboard: neue Trackings landen in der Telegram-Gruppe statt in der Discord-Guild; bestehende Dashboard-Trackings an der Guild werden beim Start umgezogen (Dubletten entfernt)",
            "Offline-Meldung: die Zuordnung Tracking ↔ Chat konnte bei zwei Trackings in derselben Gruppe verrutschen",
        ],
    },
    {
        "version": "4.6.17",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: Befunde aus den Logs vom 06./07.11. (W167).
        "highlights": [
            "Telegram-Uploads: Aufnahmen von Nutzern, die per Discord-/track angelegt wurden, gingen an die Discord-Guild und wurden verworfen — jetzt an DISCORD_TRACK_GROUP_ID, sonst an die erste freigeschaltete Telegram-Gruppe",
            "Der Upload wartet nicht mehr auf das Einbrennen des Chats (bis zu viermal die Aufnahmedauer) — der Chat kommt danach im Hintergrund in die gespeicherte Aufnahme",
            "Restream-Durchreicher: scheitert yt-dlp mit „not currently live\", wird jetzt auch streamlink versucht",
            "Kick-Chat: lehnt jeder Cluster den eingestellten Pusher-Key ab, probiert der Bot die bekannten Keys und sagt, welcher in die .env gehört — und meldet das einmal statt die ganze Nacht alle 15 Minuten",
            "Cookie-Datei wird nicht mehr auf dem Event-Loop geparst (gemessen: 1,8 s Stillstand)",
        ],
    },
    {
        "version": "4.6.16",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: der Grund steht im Panel (W166).
        "highlights": [
            "Restream-Ziel „keine spielbare Quell-URL\": das Deck sagt jetzt auch, warum der Durchreicher ebenfalls nichts brachte",
            "Bisher stand dieser Grund nur gedrosselt im Log — im Panel blieb die halbe Auskunft",
            "Mögliche Gründe mit Abhilfe: Ruhezeit nach gescheiterten Aufnahmen, kein yt-dlp/streamlink, Sendebrücke aus, Multi-Modus independent",
            "Die Fehlermeldung eines Ziels wird bis 600 statt 300 Zeichen gespeichert, damit die Abhilfe nicht abgeschnitten wird",
            "Die Einordnung des Wächters bleibt dieselbe: „live, aber ohne Adresse\" wird weiter von „offline\" unterschieden",
        ],
    },
    {
        "version": "4.6.15",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: alte Beilagen einsammeln, manuelle Spenden (W164),
        # Durchreicher nach der Ruhezeit (W165).
        "highlights": [
            "Alte .ass-Beilagen neben Aufnahmen sammelt der Bot beim Start selbst ein: der Chat darin wird in die Aufnahme eingearbeitet, die Datei verschwindet",
            "Eine Beilage ohne zugehörige Aufnahme wird entfernt; fremde Untertiteldateien bleiben unangetastet",
            "Im Deck eingetragene Spenden (PayPal, Krypto) zählen jetzt im Spendenziel des Overlays, in den Spendenlisten und in der Gegenprobe des Steuer-Journals",
            "Ursache: die Einnahmenliste nannte „manuell\", gespeichert wurde „manual\" — der Eintrag traf nie eine Zeile",
            "Die Website-Summe rechnet manuelle Spenden weiterhin getrennt — nichts wird doppelt gezählt; im Overlay tragen sie das Abzeichen DIREKT",
            "Restream ohne Bild bei laufendem TikTok-Live: nach drei gescheiterten Aufnahmeversuchen blieb der Durchreicher für das ganze Live gesperrt — jetzt nur für die Ruhezeit von 2 bis 10 Minuten",
        ],
    },
    {
        "version": "4.6.14",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: Chat-Nachtrag statt Beilage (W163).
        "highlights": [
            "Eine beim Stopp gesicherte Aufnahme bekommt ihren Chat jetzt wie jede andere: eingebrannt oder als Untertitelspur, beim nächsten Start nachgetragen",
            "Bisher lag er als .ass-Datei daneben — Telegram und das Deck sahen ihn nie, kein Löschweg kannte die Datei, und das Archiv ließ sie zurück",
            "Beim Stopp kostet das einen Datenbankeintrag statt Minuten Einbrennen — das Herunterfahren bleibt schnell",
            "Die Größe im Deck folgt der Datei nach dem Einarbeiten; ein Eintrag, der dreimal scheitert, wird aufgegeben statt jeden Start zu belasten",
            "Die neue Tabelle steht im Schema und zieht beim Umzug nach MariaDB mit",
        ],
    },
    {
        "version": "4.6.13",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: zweiter Bughunt-Durchgang (W162).
        "highlights": [
            "Der Highlights-&-Memes-Zusammenschnitt ging sofort an Telegram, auch außerhalb des Upload-Fensters — oft mitten in der Nacht und vor der Aufnahme selbst",
            "Außerhalb des Fensters wandert er jetzt in dieselbe Warteschlange wie die Aufnahmen",
            "Steuer-Journal: ein unlesbarer Kurs oder Originalbetrag brach die Buchung mit HTTP 500 ab statt mit einer Meldung",
            "„nan\" und „inf\" als Kurs oder Originalbetrag wurden gebucht und standen so in der CSV fürs Steuerbüro — jetzt abgelehnt",
            "Ein Kurs von 0 bleibt „kein Kurs\", wie bisher",
        ],
    },
    {
        "version": "4.6.12",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: Tiefengrund-Bughunt ueber W150-W160 (W161).
        "highlights": [
            "Kick-Chat: zog Kick den Key nach einem gefundenen Cluster erneut um, blieb die Suche am nächsten unerreichbaren Kandidaten hängen — „bestätigt\" gilt jetzt je Cluster",
            "Ein verschlossener Raum (live ohne Stream-Adresse) blieb über das Ende des Lives hinaus markiert und sperrte beim nächsten, öffentlichen Live den Durchreicher des Restreams",
            "Der Chat-Empfang einer Aufnahme lief nach deren Ende bis zum Ende des Lives weiter und verbrauchte Sign-Quota — jetzt endet er mit der Aufnahme, ein Segmentwechsel bleibt überbrückt",
            "Ein Clip kurz vor dem Aufnahmeende konnte aus der Fassung mit eingebranntem Chat schneiden und einen zweiten Chat darüberlegen — das Einarbeiten wartet jetzt auf offene Clips",
            "Discord: der automatische Abgleich löscht eine 🎯-Kategorie nur noch, wenn sie ausschließlich die Kanäle trägt, die der Bot selbst anlegt — eine von Hand angelegte bleibt samt Verlauf stehen",
        ],
    },
    {
        "version": "4.6.11",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: HTML-Modus traegt die Quelle (W160).
        "highlights": [
            "Restream im HTML-Modus: Quellbild und Quellton kamen nicht an, gesendet wurden nur Overlay, Chat und AZRAEL — gemessen und behoben",
            "Ursache: der Sender tastete beim Start die Overlay-FIFO sekundenlang ab, die Sendebrücke hielt den Rückstau für eine stumme Quelle und schoss den gesunden Zubringer ab; danach stand das Quellbild eingefroren",
            "Die Sendebrücke unterscheidet jetzt Rückstau beim Sender von einer stummen Quelle",
            "Die Overlay-FIFO öffnet ohne Abtastpause — jede der beiden Korrekturen behebt den Fehler für sich",
            "Neuer Vertrag: ein echter Lauf im HTML-Modus mit Overlay, Stimme und Avatar misst Quellbild, Bewegung und Quellton im Ausgang",
        ],
    },
    {
        "version": "4.6.10",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: Restream weicht aus, Memes, Chat im Clip (W159).
        "highlights": [
            "Restream ohne Quellbild: liefert die Quelle drei Minuten lang kein Bild, wechselt der Restream auf ein Ziel der Auto-Liste, das eine echte Stream-Adresse hat — bisher gab es den Wechsel nur bei „offline\"",
            "Gibt es kein solches Ziel, bleibt der Restream mit AZRAEL und Chat stehen und sagt das im Log, statt stumm Pausenbild zu senden",
            "Der Hype-Director schneidet die Clips einer Aufnahme nach dem Ende zu einem Highlights-&-Memes-Video zusammen und schickt es an Discord und die Telegram-Gruppen",
            "Jeder Highlight-Clip trägt jetzt den Chat seines Zeitfensters, eingebrannt wie in der Aufnahme",
            "Neue Stellschrauben: RESTREAM_OHNE_BILD_S, MEME_REEL, MEME_REEL_MIN, MEME_REEL_MAX, MEME_REEL_TELEGRAM",
        ],
    },
    {
        "version": "4.6.9",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: der Chat kommt in die Aufnahme (W158).
        "highlights": [
            "Aufnahmen tragen jetzt den TikTok-Chat — eingebrannt unten links wie im Restream, sichtbar auch im Telegram-Player",
            "Für jede laufende Aufnahme läuft ein Chat-Empfang; bisher gab es ihn nur für Restreams und Live-React-Nutzer, und viele Aufnahmen hatten gar keinen Chat",
            "AUFNAHME_CHAT=einbrennen|untertitel|aus — „untertitel\" legt den Chat als abschaltbare Spur ab, ohne neu zu kodieren",
            "Das Einbrennen läuft mit niedrigster Priorität nach der Aufnahme; scheitert es, bleibt die Aufnahme ohne Chat erhalten statt verloren",
            "Chattext kann keine Untertitel-Formatierung einschleusen, und doppelte Nachrichten zweier Empfänger erscheinen nur einmal",
        ],
    },
    {
        "version": "4.6.8",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: Befunde aus dem Log vom 06.11. mittags (W157).
        "highlights": [
            "Kick-Chat: die Cluster-Suche probierte „us1\", das es bei Pusher nicht gibt, und blieb dort am DNS-Fehler hängen — jetzt nur echte Cluster, und ein unerreichbarer Kandidat wird verlassen",
            "Restream-Statuswechsel schreiben neben dem Event-Loop: ein MariaDB-Commit hielt den Loop eine Sekunde an",
            "Die Warnung „Stream-Auflösung ergebnislos\" flutete das Log (290 Zeilen in 36 Minuten): jeder gesunde Nutzer leerte die Drossel für die kranken",
            "Räume ohne Stream-Adresse: die Meldung behauptet nicht mehr „Abo/18+\", sondern nennt beide möglichen Ursachen und was die Abo-Erkennung sagt",
            "Kürzere Ruhezeit für solche Räume (2 bis 10 statt 5 bis 30 Minuten) — ein wieder offener Raum wird schneller aufgenommen",
        ],
    },
    {
        "version": "4.6.7",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: das Lagebild als Radarschirm (W156).
        "highlights": [
            "Das Lagebild der Übersicht ist ein Radarschirm: Entfernungsringe, Gradskala, Plotterraster und ein Strahl, der die Live-Ziele beim Überstreichen aufleuchten lässt",
            "Stationen als Glasmodule mit Blendenkante und Schatten, der Kern als Metallscheibe mit drehender Skala und Statusring",
            "Auf Leitungen mit Restream laufen Datenpakete — schnell, wenn gesund, zäh, wenn langsam, keine, wenn gestört",
            "Live-Ziele als Radarkontakte mit Welle und Hof, Aufnahme mit blinkendem REC-Punkt, Namen auf Schildern mit Führungslinie",
            "Bei reduzierter Bewegung und im Kontrast-Thema steht alles still und leuchtet nichts — auf dem Handy skaliert das Bild mit",
        ],
    },
    {
        "version": "4.6.6",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: Restream zeigte dauerhaft das Pausenbild (W155).
        "highlights": [
            "Restream ohne Bild: lieferte der Zubringer Daten, an denen die Weiche nicht umschalten konnte, blieb das Pausenbild für immer stehen — ohne eine einzige Logzeile",
            "Die Sendebrücke erkennt diese Lage jetzt nach der Anlaufzeit, nennt den Grund (keine PMT, kein Bildstrom, kein Keyframe-Merker) und startet den Zubringer neu kodierend",
            "Bleibt das Bild auch neu kodiert aus, endet die Brücke nach der Grenze mit einer ERROR-Zeile statt still weiterzusenden",
            "Der Vertrag speist dafür einen echten ffmpeg-Strom ein — einmal gesund, einmal ohne Keyframe-Merker",
            "Vertrag geschärft: eine Zusicherung prüfte nur ein Wort, das auch der falsche Satz enthielt — die Mutationsprobe hat es gefangen",
        ],
    },
    {
        "version": "4.6.5",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: Befunde aus dem Log des Betreibers (W154).
        "highlights": [
            "Abo- und 18+-Lives werden erkannt: statt alle 20 Sekunden einen sterbenden yt-dlp zu starten, ruht der Bot und sagt einmal laut, dass Cookies eines berechtigten Kontos fehlen — nicht der Proxy",
            "Ein Restream, dessen Quelle nie ein Bild liefert, stand bisher stumm auf dem Pausenbild; jetzt meldet die Sendebrücke den Grund und beendet nach der Grenze, statt ewig dunkel zu senden",
            "Kick-Chat: lehnt Pusher den Key mit 4001 ab, probiert der Bot die Cluster selbst durch, statt 15 Minuten zu warten — und sagt, welcher Wert in die .env gehört",
            "MariaDB: Summen und Mittelwerte kommen als Zahl wie unter SQLite — „Object of type Decimal is not JSON serializable\" brach das Lernen der Evolution ab",
            "tools/kickpusher.py und der Bot probieren dieselbe Cluster-Liste",
        ],
    },
    {
        "version": "4.6.4",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: zweite Runde des Bughunts (W152).
        "highlights": [
            "PIN- und Token-Cookie tragen hinter dem HTTPS-Proxy des Installers jetzt Secure — vorher reichte ein Aufruf über http://, und sie gingen im Klartext über die Leitung",
            "Ein Umlaut im PIN-Feld brachte den Login mit HTTP 500 zum Absturz und zählte nicht als Fehlversuch",
            "Ein Rollback kann nicht mehr neben einem laufenden Update schreiben — beide zusammen hinterließen einen Stand, der weder alt noch neu war",
            "Die Spendenliste im Deck las nach einem Fehler das Ergebnis der vorigen Abfrage",
            "Discord: jeder getrackte User bekommt seinen Bereich von selbst, und der eines nicht mehr getrackten wird gelöscht — alle zehn Minuten, ohne /setup_targets",
        ],
    },
    {
        "version": "4.6.3",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: MariaDB vergleicht bytegenau wie SQLite (W151).
        "highlights": [
            "Der Umzug nach MariaDB brach an doppelten Treuepunkte-Schlüsseln ab: MariaDB hielt Nora und nora, ängie und angie oder ｊａｎａ und jana für denselben Zuschauer — SQLite nicht",
            "Alle Tabellen vergleichen jetzt bytegenau wie SQLite (utf8mb4_nopad_bin); auch Leerzeichen am Ende zählen, wie in SQLite",
            "Schon angelegte Tabellen — etwa aus dem abgebrochenen Umzug — werden beim Umzug und beim Start angeglichen",
            "Im laufenden Betrieb auf MariaDB hätte dieselbe Regel die Punkte zweier Zuschauer still zusammengelegt",
            "Die Suche bleibt unverändert: sie vergleicht ohnehin in Kleinbuchstaben",
        ],
    },
    {
        "version": "4.6.2",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: der Umzug nach MariaDB (W150), gegen eine
        # echte MariaDB 10.11 nachgefahren.
        "highlights": [
            "Der Umzug nach MariaDB brach an „unbekannten Tabellen“ ab: Steuer-Journal und Stream-Archiv stehen jetzt im Schema und ziehen mit — die Hash-Kette bleibt intakt",
            "Das Steuer-Journal ließ sich unter MariaDB gar nicht anlegen; es hat jetzt eine eigene MariaDB-Fassung",
            "Ein Prozentzeichen in einem Datensatz ließ den MariaDB-Import scheitern, und das Stream-Archiv schickte unter MariaDB keine gültige Abfrage — beides behoben",
            "Reste einer Rettung mit sqlite3 .recover blockieren den Umzug nicht mehr: sie bleiben mit Hinweis in der SQLite-Datei",
            "Gegen eine echte MariaDB 10.11 nachgefahren: Umzug, Buchen, Storno, Kettenprüfung und Archivsuche",
        ],
    },
    {
        "version": "4.6.1",
        "date": "2026-11",
        "title": "Leitstand",
        # Patch-Fassung von 4.6: Tiefengrund-Bughunt (W149), elf Befunde,
        # drei davon Sicherheit.
        "highlights": [
            "Hinter dem nginx des Installers war das Deck ohne Anmeldung offen: jede Anfrage kam als 127.0.0.1 an und galt als SSH-Tunnel — jetzt zählt nur Loopback ohne Weiterleitungskopf, und X-Forwarded-For wird von rechts gelesen",
            "Der OAuth-Rückruf von Twitch und YouTube tauschte ohne laufende Anmeldung jeden Code — ein Fremder konnte sein Konto an den Bot binden; der state ist jetzt Pflicht und gilt einmal",
            "Steuer-Journal: jede Storno-Buchung aus dem Deck meldete die Hash-Kette als gebrochen; nan, inf, ungültige Daten und Storno auf fehlende Buchungen werden abgelehnt",
            "Retention und stündliches Aufräumen lassen markierte Aufnahmen stehen, days=0 löscht nicht mehr mit 30 Tagen, und kein Löschweg greift mehr außerhalb seines Ordners",
            "Die .env wird so geschrieben, wie dotenv sie liest, und das Update spielt genau den Commit ein, den es meldet",
        ],
    },
    {
        "version": "4.6",
        "date": "2026-11",
        "title": "Leitstand",
        # v4.6 traegt W144 bis W148: alles im Deck einstellbar, alles
        # beobachtet — Einstellungen in der Datenbank, Prometheus/Grafana
        # vollstaendig und bewacht, der Datenbank-Waechter, das neue
        # Lagebild, der Durchreicher und das Ausfuehrungsrecht beim Update.
        "highlights": [
            "Einstellungen im Deck: alle rund 571 Variablen durchsuchbar, gespeichert in der Datenbank und vor der .env geladen — Zugang, Befehle, Pfade und die Datenbank-Verbindung bleiben geschützt in der .env",
            "Prometheus und Grafana vollständig: jeder Messwert hat ein Panel, 16 Alarmregeln mit Tests, die .env trägt PROMETHEUS_URL und GRAFANA_*, und Grafana bekommt ein erzeugtes Passwort statt admin/admin",
            "Der vierzehnte Wächter beobachtet die Datenbank — Antwortzeit, Zuwachs, Journal, Schema und ob die Einstellungen geladen wurden",
            "Das Lagebild der Übersicht neu gezeichnet: Kern, sieben Stationen mit Status-LED, Wächter an festen Plätzen — in jedem Thema lesbar und ab dem ersten Laden sichtbar",
            "Log-Verluste sind für /healthz und Prometheus sichtbar; vorher stand der Zähler Millisekunden nach dem Verlust wieder auf 0",
            "Zwei neue Wächter für Prometheus und Grafana: sie melden feuernde Alarme, gescheiterte Regeln und eine leere Datenquelle, starten einen hängenden Dienst neu, und das Deck steuert beide über drei feste Befehle",
            "Restream ohne ziehbare Adresse: gibt TikTok weder FLV noch HLS heraus, holt yt-dlp den Stream selbst und reicht ihn an die Sendebrücke durch",
            "sudo ./update.sh scheiterte mit „Permission denied“: die Update-Funktion übernimmt jetzt das Ausführungsrecht aus dem Archiv und setzt es auch für unveränderte Dateien",
        ],
    },
    {
        "version": "4.5.3",
        "date": "2026-11",
        "title": "Vielstimmig",
        # Dritte Patch-Fassung von 4.5: update.sh fragt nach, was fehlt, und
        # zieht die Datenbank auf Wunsch nach MariaDB um (W143).
        "highlights": [
            "bash tools/update.sh fragt im geführten Modus nach allem, was fehlt: Prometheus, Grafana, optionale Pakete und den Umzug nach MariaDB — ein Zeitplan löst davon nie etwas aus",
            "SQLite → MariaDB in einem Schritt: Server, Datenbank und Nutzer anlegen, Bot kurz stoppen, jede Tabelle umziehen, nachzählen und erst dann DB_BACKEND=mariadb in die .env schreiben — die SQLite-Datei bleibt als Rückweg liegen",
            "Das MariaDB-Schema war nie lauffähig: zwei reservierte Spaltennamen (lines, trigger) und neun indizierte TEXT-Spalten brachen jeden Start; gegen einen echten MariaDB-Server gemessen und behoben",
            "Treuepunkte und der Discord-Tagesbonus buchten auf MariaDB still nie — ON CONFLICT ist SQLite; beide Upserts sprechen jetzt beide Dialekte",
            "Der Installer schaltete auf eine leere MariaDB um, obwohl die Daten in SQLite lagen; jetzt bleibt er auf SQLite und verweist auf den Umzug",
        ],
    },
    {
        "version": "4.5.2",
        "date": "2026-11",
        "title": "Vielstimmig",
        # Zweite Patch-Fassung von 4.5: zehn Verbesserungen quer durch das
        # Projekt (W142).
        "highlights": [
            "/quelle ‹name› in Telegram und Discord: die Quellprobe misst vom Handy aus jeden Weg zu einem Live-Stream und nennt die Abhilfe — ohne SSH",
            "/tracklist zeigt wie das Deck „unbekannt“, „ausstehend“ und „überfällig“ statt eines alten LIVE, und /healthz zählt dasselbe ohne Nutzernamen",
            "Fällt ein Tracking aus der Abfrage, meldet der Bot das selbst als Fehler mit den Namen — vorher sah man es nur, wenn man im Deck hinsah",
            "Die Systemsicherung wird beim Sichern geprüft: ohne mysqldump meldete sie bisher Erfolg mit einer Platzhalterzeile statt der Datenbank",
            "Releases tragen SHA256SUMS, das Deck zeigt die Herkunft der Stream-Adressen, und Profil-Schnappschüsse wachsen nicht mehr mit jedem Klick",
        ],
    },
    {
        "version": "4.5.1",
        "date": "2026-11",
        "title": "Vielstimmig",
        # Erste Patch-Fassung von 4.5: der Befund vom 05.11. — sieben Nutzer
        # live, kein Restream, „weder FLV noch HLS" (W141).
        "highlights": [
            "Sieben Nutzer live und kein Restream, weil „weder FLV noch HLS“: die Kette kannte genau diese zwei Formen und verwarf alles andere. TikToks stream_data wird jetzt auch auf CMAF und DASH gelesen, und yt-dlp-Formate als DASH-Manifest oder MP4 werden nicht mehr weggeworfen — als letzte Quelle für Restream und Aufnahme",
            "tools/quellprobe.py misst auf dem Server für einen Live-Nutzer jeden Weg: alle yt-dlp-Formate, die Adressen der Live-Seite, ffprobe auf jede Adresse und yt-dlp als Durchreicher — und nennt die Abhilfe",
            "Lief nur die FLV-Adresse bald ab, verwarf der yt-dlp-Weg auch eine HLS-Adresse mit einer Stunde Laufzeit; jetzt wird einzeln gestrichen",
            "Warum ein Restream nicht startet, steht jetzt im Deck unter dem Ziel, und /healthz zählt je Weg, woher die Adressen der letzten Stunde kamen und wie oft keine kam",
            "Zwei verschluckte Fehler im Restream-Pfad werden gemeldet, und das Schreiben des Panel-Status läuft neben dem Event-Loop",
        ],
    },
    {
        "version": "4.5",
        "date": "2026-11",
        "title": "Vielstimmig",
        # v4.5 traegt W134 bis W140: das Technologie-Audit (Lieferkette,
        # Lockfile, Python 3.14 in der CI), den Kick-Chat, der nie lief, und
        # die Oberflaeche — drei Sprachen, vier Themen, Profile, die etwas
        # sagen, und ein Deck, das „unbekannt" nicht mehr als „live" zeigt.
        "highlights": [
            "Spanisch als dritte Sprache: alle 1557 Texte in Deck, Brain-Seite, Overlay, Telegram und Discord; ein Browser mit es-* bekommt sie von selbst, und ein Vertrag hält Platzhalter und Nähte auf dem Stand des Englischen",
            "Zwei neue Deck-Themen: „Kontrast“ erreicht für jede Farbe WCAG AAA und wählt sich bei „mehr Kontrast“ im System von selbst, „Phosphor“ ist grüner Bildschirmphosphor für den Leitstand bei Nacht — beide aus den Farbwerten nachgerechnet",
            "Das TikTok-Profil im Deck lud nie: die Route rief die Profilabfrage auf der HTTP-Session statt auf dem Scraper auf. Jetzt lädt es, und Deck, Telegram und Discord zeigen Verhältnisse, Follower-Verlauf über 24 h und 7 Tage, Kontoart, Sprache und Bio-Link — oder, wenn TikTok ablehnt, den Grund mit Abhilfe",
            "Online/Offline ehrlich: wer seit über zehn Minuten nur „unbekannt“ liefert, steht als „? unbekannt“ da statt mit seinem alten Wert; nie geprüfte und überfällige Trackings sind sichtbar, jede Zeile nennt „geprüft vor …“",
            "Discord zeigt die Telegram-Auswertungen lesbar: Tabellen als Codeblöcke statt Fettdruck, Links und Zitate übersetzt, geschnitten an Absatzgrenzen",
            "Der Kick-Chat lief nie — Pusher lehnte den App-Key ab und der Bot versuchte es alle zehn Sekunden wieder. Schließcodes 4000–4099 warten jetzt 15 Minuten, und tools/kickpusher.py klärt Key und Cluster am Server",
            "Lieferkette: Untergrenzen, die 69 bekannte Schwachstellen erlaubten, sind angehoben; der Produktionsstand liegt als requirements.lock.txt im Repo und wird in jedem CI-Lauf mit pip-audit geprüft, Python 3.14 läuft in der CI mit, Dependabot ist eingerichtet",
        ],
    },
    {
        "version": "4.4.1",
        "date": "2026-10",
        "title": "Wachsam",
        # Erste Patch-Fassung von 4.4: die Befunde aus dem Log vom 31.10.,
        # dem ersten Lauf auf 4.4. Eigener Tag statt Ueberschreiben — der
        # Release-Workflow verschiebt beim zweiten Lauf den Tag nicht.
        "highlights": [
            "Der Kick-Chat baute knapp jede Sekunde neu auf — 11975-mal in dreieinhalb Stunden: schloss Pusher die Verbindung ordentlich, endete die Leseschleife ohne Ausnahme, und der Bot verband sofort wieder, am Flatter-Wächter vorbei. Jetzt ist auch das ordentliche Ende eine Trennung mit Backoff, und eine pusher:error-Meldung steht im Log",
            "Ein Neustart hing neun Minuten: nach dem Aufräumen wartete das Beenden auf einen Arbeiter-Thread in einem KI-Aufruf, der mit AI_TIMEOUT=0 bis zu einer Stunde dauern darf. Eine Abschiedswache beendet den Prozess jetzt nach 20 Sekunden (ABSCHIED_FRIST_S) mit dem vorgesehenen Exitcode und nennt die hängenden Threads; der Loop-Wächter meldet das Ende nicht mehr als eingefrorenen Loop",
            "Eine beschädigte brain.db stand nur als Warnung im Log, und die Sicherung enthielt sie stillschweigend nicht — jetzt ein Fehler mit dem Rettungsweg über sqlite3 .recover",
            "Die CrowdSec-Meldung ist gedrosselt (106 gleiche Zeilen in 3,5 Stunden) und nennt die Abhilfe; ein HTTP/2-Scanner steht nicht mehr im Fehlerlog",
            "Drei Plattenzugriffe laufen neben dem Event-Loop statt darauf: die Piper-Stimmensuche (4,3 s gemessen), der Token-Zähler und die Upload-Warteschlange",
        ],
    },
    {
        "version": "4.4",
        "date": "2026-10",
        "title": "Wachsam",
        # v4.4 traegt die Wellen W81 bis W132. Das gemeinsame Thema ist nicht
        # eine Funktion, sondern eine Eigenschaft: was schiefgeht, sagt es.
        # Stille Rueckgaben, stille except-Bloecke, ein Log, das den Loop
        # anhielt, Sperren, die selbst blind waren — und am Ende ein Bot, der
        # beim Neustart, beim Update und beim Tunnel meldet, woran er ist.
        "highlights": [
            "Der Event-Loop steht nicht mehr an der Logdatei: bis zu 176 Sekunden eingefrorener Bot kamen nicht aus dem Netz, sondern aus den Log-Handlern unter Plattenlast. Seit W97 schreibt ein eigener Thread, die Schlange ist begrenzt, und jeder Verlust wird gemeldet. Die Stellen, an denen der Loop sonst noch steht, nennt der Bot jetzt selbst mit Datei und Zeile",
            "Der Restream reißt beim Quellwechsel nicht mehr ab: die Sendebrücke hält die Verbindung zu Kick, Twitch und YouTube über jeden Wechsel der TikTok-Adresse und füllt die Lücke mit einem Pausenbild, statt die Plattform-Sitzung neu aufzubauen",
            "Aufnahmen verlieren beim Schnitt und beim Hänger weniger Minuten: die Sperre wird frei, sobald ffmpeg endet, nicht erst nach dem Telegram-Upload, und ein Hänger fällt nach 25 statt bis zu 105 Sekunden auf",
            "„Reste aufräumen“ konnte alle Aufnahmen löschen — ein gesperrtes SQLite genügte, und jede Datei galt als verwaist. Jetzt bricht die Funktion ab, wenn sie den Bestand nicht kennt, und die laufende Aufnahme zählt nie als Rest",
            "Ein Stream ohne Tonspur stirbt nicht mehr in einer Reconnect-Schleife: jeder ffmpeg-Bauer mappt ausdrücklich, der Restream sendet bei tonloser Quelle mit Stille, und Preflight wie Selbsttest prüfen die Ton-Garantie",
            "yt-dlp hatte die Stream-Adresse und wir lasen sie als Ja/Nein: 71 % der Auflösungen meldeten „live“ ohne Adresse. Die Adresse wird jetzt gelesen, in allen drei Formen, in denen TikTok sie liefert, und ein Wörterbuch gilt nicht mehr als URL",
            "Eine beschädigte Datenbank wird erklärt statt mit einem Einzeiler quittiert: Pfad, Größe, Kopf als Hex, Deutung und Abhilfe — und der Start legt keine leere Datenbank an. Wiederherstellung geht im Deck und ohne Bot, das WAL wird dabei mitgetauscht",
            "Das Deck bindet nicht mehr offen, wenn weder Token noch PIN gesetzt sind, läuft auf waitress statt auf dem Entwicklungsserver, und der Token verschwindet nach dem Login aus der Adresszeile",
            "Ein Update über das Deck meldet, dass es erst nach dem Neustart wirkt — in /healthz und gedrosselt im Fehlerlog, bis der Prozess wirklich neu gestartet ist",
            "Das Lagebild der Übersicht zeigt in Echtzeit, was die dreizehn Wächter gerade tun; Prometheus und Grafana sind angebunden, und der Polen-Tunnel wird alle zehn Minuten geprüft statt nur auf Knopfdruck",
            "Telegram und Discord teilen ein Befehlsverzeichnis, das lokale llama.cpp wird bevorzugt, und der Installer fragt erst, bevor er handelt — mit sechs Paketmanagern, Nutzungsprofilen und Windows-Dienst",
            "Die Prüfwerkzeuge sind selbst gegen Blindheit gesichert: stille except-Blöcke, stille Rückgaben, Riesenfunktionen, Event-Loop-Blocker, Importzeit-Lesungen der .env und Testmüll werden gezählt und dürfen nicht wachsen; die Überdeckung ist gemessen und jede neue Aussage per Mutationsprobe gegengeprüft",
            "Der Telegram-Bot-Token steht nicht mehr im Log: httpx schrieb ihn auf INFO mit jeder Anfrage in debug.log. Er wird jetzt in jeder Zeile und im Discord-Fehlerspiegel geschwärzt, ebenso ein Redis-Passwort in der Form redis://:pw@",
            "Aufnahmen gingen an eine Discord-Guild statt an Telegram, und jede wurde vorher bis 1,5 GB zerlegt, um dann an „chat not found“ zu scheitern. Nicht-Telegram-IDs werden jetzt erkannt, und ein gesperrter Chat kostet kein Zerlegen mehr",
            "Ein Restream startete zweimal gleichzeitig auf denselben Key und warf sich selbst von Kick und Twitch: jetzt läuft je Ziel nur ein Start, und der Einzel-Slot sieht auch Starts, die gerade laufen",
        ],
    },
    {
        "version": "4.3.1",
        "date": "2026-09",
        "title": "Freie Sicht",
        # Erste Patch-Fassung. 4.3 stand keinen halben Tag, dann kamen drei
        # Befunde dazu, die jeder fuer sich das Archiv erneuern rechtfertigen:
        # AZRAELs taubes Ohr, eine Funktion ohne Knopf und eine Plattform, die
        # haerter bestraft als die anderen. Eigener Tag statt Ueberschreiben —
        # der Release-Workflow verschiebt beim zweiten Lauf den Tag NICHT, das
        # Archiv haette sonst nicht mehr zu seiner Marke gepasst.
        "highlights": [
            "Der Aufnahmeschluss ist von 616 auf 455 Zeilen und von 141 auf 113 Verzweigungen — vier Blöcke in vier getrennten Wellen heraus, jeder einzeln geprüft. Der letzte war der heikelste: er wartet und schreibt in die Datenbank, und ein vergessenes await hätte die Notbremse still abgeschaltet",
            "Der Aufnahmeschluss ist von 616 auf 503 Zeilen und von 141 auf 119 Verzweigungen — drei Blöcke heraus, jeder einzeln daraufhin gemessen, dass er ohne Wirkung auf den Aufrufer ist. Die Freigabe des einen galt dabei nicht für den nächsten: derselbe Kurzname sah erst nach dem vorigen Schnitt folgenlos aus",
            "Erster Schnitt an der heikelsten Funktion des Bestands: der Aufnahmeschluss (616 Zeilen) ist auf 537 herunter. Bewusst nicht der größte Block zuerst, sondern der folgenloseste — beide herausgelösten Stücke haben nachgemessen keine Wirkung auf den Aufrufer. Der Auto-Abschalt-Block blieb ausdrücklich drin: er wartet auf Netz und schreibt in die Datenbank",
            "Die Discord-Dauerläufer sprachen nach einem Reconnect einen toten Client an: Liveboard, Wochen-Digest und Clip der Woche starten laut B120 einmalig über alle Sitzungen hinweg, hielten dabei aber die Client-Referenz der ERSTEN Sitzung fest — deren HTTP-Verbindung ist längst geschlossen. Es ist derselbe Fehler, den B120 für den Guard behoben und für die Referenz stehen gelassen hat. Sie holen ihn jetzt aus dem Register, das genau dafür da ist",
            "main() war zur Hälfte Brain-Bridge-Verdrahtung: ein einziger try-Block machte 245 der 504 Zeilen aus. Zehn Rückrufe brauchten von main keine einzige Variable und stehen jetzt auf Modulebene — 504/135 Verzweigungen wurden 293/59. Die Schattenprüfung war dabei zuerst ein Fehlalarm und hätte den Umzug verboten: das Messskript zählte Variablen innerer Funktionen der äußeren zu",
            "Das Maß für „zu große Funktion“ zeigte aufs falsche Ziel: ganz oben stand die Schema-Erzeugung mit 718 Zeilen — ausgerechnet die einfachste Funktion des Bestands, eine Liste aus 42 CREATE TABLE mit einer Verzweigung je 40 Zeilen, während jede andere Riesenfunktion eine je drei bis fünf hat. Gemessen wird jetzt beides, und die Rangliste führt die Verzweigungen an. Die Schema-Funktion bleibt bewusst ganz",
            "15 Slash-Commands waren unsichtbar: der Bot bietet 60 an, gezählt und dokumentiert waren 45. Die sys_*-Befehle entstehen in einer Schleife statt über einen Dekorator, und das Prüfwerkzeug sah nur Dekoratoren — im README standen sie in keiner Liste, obwohl eine Fußnote sie erwähnte. Wäre die Schleife weggefallen, hätte das kein Werkzeug bemerkt",
            "Die 45 Discord-Befehle haben eine Registrierung bekommen: elf kleine Funktionen statt einer Closure mit allem drin. _discord_run_once ist damit von 1730 auf 716 Zeilen (−59 %). Zwei Werkzeuge haben den Umbau unterwegs korrigiert — pyflakes stoppte ihn mit 25 Meldungen, weil app_commands entgegen der Messung gar kein Modul-Name war, und die Riesen-Sperre aus W70 meldete zwei zu groß geratene Sammelfunktionen. Beide wurden geteilt statt die Grundlinie hochzusetzen",
            "Die größte Funktion des Bestands ist zum ersten Mal kleiner geworden: _discord_run_once von 1730 auf 1560 Zeilen. Heraus gingen die Rang-Rechnung (Stufen, XP-Kurve, Kanal-Slug — jetzt bot- und discord-frei in nc/discordrang.py, die XP-Kurve stand vorher dreimal im Code) und neun Helfer, die keine einzige Closure-Variable brauchten. Dass der Umzug nichts verändert hat, ist bewiesen und nicht gehofft: die Rümpfe sind vor und nach dem Heben strukturell identisch",
            "Der Plan wollte den Monolithen zerlegen und zeigte damit auf die falsche Arbeit: in den drei genannten Riesen ist fast nichts mehr zu holen (bot.py ruft schon 674-mal in nc/ hinein), und die größte Funktion des Bestands steht gar nicht in bot.py, sondern mit 1730 Zeilen in discordbot.py — der Datei, die genau gegen dieses Problem aus bot.py herausgelöst wurde. Die Masse ist umgezogen, nicht geschrumpft. Gemessen wird jetzt der ganze Produktionscode, und keine neue Riesenfunktion kommt mehr dazu",
            "Das Diagnose-Kommando für die KI-Kette log über die Schlüssel: es stand an acht Stellen ohne load_dotenv() und zeigte deshalb IMMER „keyless“, auch bei sauber gesetzten Schlüsseln — nc/freeai ist bot-frei und lädt die .env nie selbst. Ausgerechnet die Frage, für die man es aufruft, hat es falsch beantwortet",
            "Keines der 17 Fremdpakete hatte eine Untergrenze — pip durfte auf einer älteren Maschine irgendeine Fassung auflösen, und der Fehler kam dann nicht als klare Ansage, sondern als AttributeError tief im Code an. Jede Grenze ist jetzt nachgesehen statt geschätzt: für die sechs mit API-Zwang wurde das Paket der Fassung darunter geladen und geprüft, dass die benutzte Schnittstelle dort fehlt. Dazu ein Prüfer, der Importe auch in FUNKTIONEN sieht — dort stecken boto3, redis, pymysql und httpx, und für die gab es bisher gar keine Prüfung",
            "Die API-Schlüssel aus der .env haben nie einen Request gesehen: nc/freeai.py baute seine Basen-Liste beim Import, und weil drei nc-Module das Modul in die Import-Reihe ziehen, geschah das vor load_dotenv(). Dazu strich bot.py den Katalog bedingungslos auf eine einzige Base zusammen — die Rotation gab es also gar nicht, und als Pollinations „budget exceeded“ meldete, war deshalb kein Ausweichziel da. Statt einer keylosen Base laufen jetzt vier mit ihren Schlüsseln",
            "Elf Verträge standen kurz vorm Kippen, ohne dass jemand davon wusste: sie prüfen ein Fenster fester Länge im Quelltext, und das war randvoll — der nächste Zuwachs hätte sie fallen lassen, obwohl der Code stimmt. Gemessen wurde das, indem jedes Fenster einzeln verkleinert und die Suite gefahren wurde; die elf engen laufen jetzt auf einem mitwachsenden Anker",
            "Der „Hauptfeind“ ist zum ersten Mal gezählt: 1746 except-Blöcke, davon 1086 ohne jede Meldung — jede Welle von W51 bis W64 kam aus genau dieser Klasse. Ein Werkzeug sortiert sie jetzt (Aufräumpfade und Abbruch-Signale sind legitim still) und die CI verhindert, dass die Zahl wächst",
            "AZRAEL sagte die Rechnung des KI-Anbieters im Chat auf: Pollinations meldet ein erschöpftes Budget nicht als Fehlercode, sondern als HTTP 200 mit dem Fehlertext als Antwort — samt der URL, die die Kennung des Keys trägt. Der Bot hielt das für eine Antwort, schaltete deshalb nie auf eine freie Base um und schickte den Text in den öffentlichen Chat. Jetzt wird die Meldung erkannt, die Base gesperrt und rotiert",
            "Eine manuelle Aufnahme war nach dem Start unsichtbar und nicht abbrechbar: sie liegt in einer eigenen Tabelle, das Panel AKTIVE AUFNAHMEN liest aber eine andere — das Deck antwortete auf einen erfolgreichen Start mit „Keine laufende Aufnahme.“. Jetzt gibt es eine Liste mit Zustand, Größe und Stop-Knopf",
            "AZRAEL hat eine dritte Haltung: bleibt der Chat anderthalb Minuten still, senkt er Kinn und Klingenspitze, dimmt die Glut und blinzelt alle drei Sekunden. Vorher kannte er genau zwei Bilder von sich — reden oder dieselben drei Sekunden, stundenlang, und das sieht im Sendebild aus wie ein abgestürzter Restream",
            "Muss die Notbremse doch etwas aus dem Bild nehmen, dann den Avatar — nie das Panel: der Chat läuft weiter, AZRAELs Antwort steht weiter im Wortlaut da und seine Stimme bleibt hörbar. Weg ist nur das Gesicht dazu. Gemessen bringt der Schritt 14 Prozentpunkte, die Leinwandverkleinerung davor null — deshalb steht der Avatar jetzt vor ihr",
            "Aus dem Sendebild fällt nichts mehr heraus: die Notbremse gegen Encode-Rückstand warf ab ihrer dritten Stufe das komplette Panel weg — Chat, Titel, Quelle — und behielt ausgerechnet den Avatar, der gemessen mehr kostet als sämtliche Texte zusammen. Sie regelt jetzt nur noch Preset, Bitrate, Bildrate und Leinwandgröße",
            "AZRAEL antwortet wieder auf jeder Plattform: alle drei Chats teilten sich EINEN Antwort-Cooldown, eine Frage auf Kick verschluckte damit die Fragen auf Twitch und YouTube für zwanzig Sekunden — stumm, ohne Log",
            "AZRAELs Ohr war aus demselben Grund taub wie der Recorder blind: ohne Stream-URL kein Audio-Abgriff, ohne Abgriff kein Transkript — gemeldet hat das Log davon nur „audio=False“, ein Wort für drei mögliche Ursachen. Jetzt nennt es die Ursache und meldet sie als Warnung statt als Beiwerk",
            "Aufnahme-Sitzungen haben endlich eine Oberfläche: die Funktion, die einen zerstückelten Stream auf Knopfdruck zu einer Datei zusammenfügt, gab es seit W44 nur als Schnittstelle — der versprochene Knopf fehlte. Jetzt zeigt die Betrieb-Ansicht je Sitzung Segmente, Nahtlücken und Abdeckung, und fügt auf Klick zusammen",
            "Auf YouTube gab es für denselben Verstoß sofort eine Auszeit, während Kick und Twitch erst verwarnen — die Moderation läuft auf allen drei Plattformen, nur dieser eine Schritt fehlte dort",
        ],
    },
    {
        "version": "4.3",
        "date": "2026-09",
        "title": "Freie Sicht",
        # v4.3 ist die Fassung, in der der Bot den Stream ueberhaupt erst
        # zuverlaessig FINDET und das Sendebild wieder LESBAR ist. 4.2 hatte
        # den Monolithen zerlegt — an der Oberflaeche sah der Betreiber davon
        # nichts. Hier sieht er es: zwei von drei Live-Erkennungen liefen ins
        # Leere, der Chat lag unter dem Avatar, die Notbremse trat aufs Gas.
        "highlights": [
            "Ein Stream ist wieder EIN Stream: die sechs bis zehn Dateien, in die ein dreistündiger Live-Auftritt zerfällt (Ablauf der signierten TikTok-URL alle ~30 Minuten, dazu je eine nach 403 oder Abriss), tragen jetzt eine gemeinsame Sitzungs-Kennung mit Start- und Endzeit — das Deck zeigt Abdeckung und die echten Nahtlücken, und auf Knopfdruck werden die Segmente ohne Neukodierung zu einer Datei zusammengefügt",
            "Die Live-Ankündigung nach Discord kommt wieder einmal pro Stream statt einmal pro Reparatur-Neustart — und sie trägt den Namen und die Rolle aus der Konfiguration, nicht mehr den danebenstehenden Kommentar",
            "Der Audio-Abgriff der Live-Reaktion sagt jetzt, warum er gestorben ist: er starb im Betrieb 57 Mal je eine Sekunde nach dem Start, warf den Grund aber jedes Mal weg — AZRAEL reagierte deshalb auf den gesendeten TikTok-Stream kein einziges Mal, sondern nur noch auf die Plattform-Chats",
            "AZRAELs Live-Reaktion bleibt am Stream: der Worker starb im Betrieb alle vier Sekunden, weil er seinen TikTok-Chat ohne laufenden Audio-Abgriff gar nicht neu verbinden konnte — und warf bei jedem Ende sein Gedächtnis über den Stream weg. Statt 328 Verbindungsversuchen pro Stunde sind es jetzt 17",
            "Kein Wiederholungs-Sturm mehr gegen Kanäle, die gar nicht senden: der Bot las yt-dlps „The channel is not currently live“ als frühen Abriss und versuchte es fünfmal erneut — und das Sendebild-Overlay fällt nicht mehr ganz aus, wenn die eingestellte Schrift fehlt, sondern nimmt eine Ersatzschrift",
            "Die Notbremse gegen Encode-Rückstand trat bisher aufs Gas: ihre erste Stufe schaltete auf ein LANGSAMERES x264-Preset, wodurch der Rückstand wuchs, bis auf der höchsten Stufe das ganze Sendebild fiel — Chat und Avatar gleich mit. Der Avatar hängt jetzt nicht mehr an der Schriftdatei, und ein leeres Anthropic-Guthaben wird als das gemeldet, was es ist, statt als Programmierfehler",
            "Der Avatar bleibt im Sendebild, auch wenn die Notbremse den eingebrannten Text abwirft — und eine Zeile im Log nennt bei jedem Start, ob Text und Avatar an sind und welche Bedingung sonst fehlt",
            "Zwei von drei Live-Erkennungen liefen bisher ohne Stream-URL weiter: die TikTok-API meldet einer Server-IP zwar „sendet“, rückt die Adresse aber nicht heraus — der Bot fragte den einzigen Weg, der sie noch liefert, ausgerechnet in diesem Fall nicht mehr ab und schickte den Recorder blind los",
            "Und der so gefundene Zugang wird nicht mehr verworfen, wenn er in der stabileren von zwei Formen kommt: die durchgehende Verbindung fiel durch die Prüfung, die nur die segmentierte kannte — dabei ist gerade die Kette signierter Segmente die, die im Betrieb abreißt",
            "AZRAEL steht nicht mehr da wie ein Standbild mit zuckendem Mund: Kopf, Hand und Schwert bewegen sich jetzt einzeln — die Klinge dreht um den Griff in der Faust statt um den Unterarm, und der Kopf neigt sich und hebt sich, ohne dass die Kapuze an der Schulter aufreißt",
            "Der Zweitversuch der Live-Abfrage nahm nicht, wie der Code behauptete, einen frischen Proxy, sondern bei fester Proxy-Einstellung immer denselben — jede Live-Prüfung war damit zwei gleiche Anfragen mit einer halben Sekunde Pause dazwischen, gegen einen Endpunkt, der ohnehin schon mit 502 ablehnte",
            "Wenn die Stream-Adresse nicht aufzulösen ist, steht jetzt im Log, WARUM: die Auflösung hatte elf Wege, ergebnislos zu enden, acht davon nur auf der Entwickler-Stufe und drei ganz wortlos — der Chat verband sich, der Recorder fand nichts, und die Ursache (meist eine geblockte Server-IP) war nicht zu ermitteln. Dasselbe für das leere Transkript: auch Whisper verschluckte jeden Fehler. Beides meldet sich jetzt im Klartext samt Abhilfe, aber gedrosselt — sonst wäre das Log nach einer Stunde unlesbar",
            "Der Chat steht im Sendebild wieder vorn: der Avatar lag über der halben rechten Spalte, und die Zeilen liefen zusätzlich rechts aus dem Bild, weil die Umbruchbreite eine feste Zahl für eine Schrift mit fester Zeichenbreite war — die Schrift ist aber proportional. Beides rechnet jetzt aus der Panel-Geometrie",
        ],
    },
    {
        "version": "4.2",
        "date": "2026-09",
        "title": "Zerlegter Kern",
        # Die Liste wandert mit den Wellen mit. Sie stand bis v4.2-W38 auf dem
        # Stand von W13 — Footer und „Was ist neu"-Panel lesen von hier, also
        # zeigte das Deck einen Funktionsstand, den es seit zwanzig Wellen nicht
        # mehr gab. Verwandte Wellen stehen bewusst in EINEM Stichpunkt: eine
        # Liste mit dreissig Zeilen liest niemand mehr durch.
        "highlights": [
            "Der Monolith ist zerlegt: rund 2.900 Zeilen weniger in bot.py — der gesamte Discord-Teil mit seinen 45 Slash-Commands und der Versandweg der Aufnahmen nach Telegram stehen in eigenen Dateien, ohne einen einzigen Rückgriff auf bot.py",
            "Sieben weitere Routengruppen aus dem Monolithen gelöst — Wartung, Abwehr, Auskunft, Beobachtung, Systemlage — ohne einen einzigen neuen Kontext-Eintrag; mit Preflight, Resilienz und Selbsttest steht dort jetzt keine System-Route mehr",
            "Zehn Rechenkerne des Betriebs liegen in eigenen Modulen und werden damit erstmals einzeln geprüft: Recorder-Kommandozeilen, die ffmpeg-Zeile des Relays, der Eskalations-Backoff, die Entscheidungen aus dem Live-Signal, die Cookie-Bewertung, die Sendebild-Texte, die Fehlerkategorien der Aufnahme und die Kick-REST-Aufrufe",
            "„Live pausiert“ wird nicht mehr als Stream-Ende gelesen: die Pause-Grace war ab dem zweiten Aussetzer einer Sitzung wirkungslos — jede Pause kostete eine OFFLINE-Meldung, das Ende der Aufnahme und eine neue LIVE-Meldung",
            "Der TikTok-Chat baut die Verbindung nicht mehr im 15-Sekunden-Takt neu auf: 122 Listener-Starts in 85 Minuten hatten die Sign-Quota verbrannt, bis TikTok den Bot aussperrte — jetzt 14 statt 194 Neuaufbauten pro Stunde",
            "Acht Fehlerbilder, an denen die Cookie-Datei bisher komplett unlesbar wurde, sind repariert — und der Bot holt sich die rotierenden Gast-Tokens selbst, statt wegen 403 Alarm zu schlagen",
            "Der gespeicherte OAuth-Zustand lügt nicht mehr: ein von Google abgelehnter YouTube-Token überlebte den Neustart und meldete weiter „verbunden“, während Twitch die Verbindung schon bei einem 500er wegwarf — das Panel nennt jetzt auch den Grund",
            "Der Auto-Clipper erkennt meme-würdige Momente über eine kostenlose KI-Rotation (kein Claude-Budget), schneidet und postet sie nach Discord, legt zusätzlich einen echten Twitch-Clip an und lädt den Clip als ungelistetes YouTube-Video hoch — alles per Default an, YouTube gedeckelt auf vier Uploads am Tag",
            "AZRAEL steht als animierte Figur im Sendebild: unten rechts, schwebend, mit Mundbewegung im Silbentakt, Schwertarm und atmender Aura — und der Mund geht genau dann, wenn er wirklich redet, auch bei seinen Antworten im Chat",
            "Das Auslieferungsarchiv war seit der Discord-Herauslösung unvollständig — ohne discordbot.py, telegramversand.py, Übersetzungskatalog und Avatar-Dateien waren Discord und der Aufnahme-Versand auf dem Server still tot; der Bau prüft jetzt selbst, was importiert wird, und bricht ab, statt ein halbes Archiv zu liefern",
            "Die MOTD beim Einloggen nennt den schlimmsten Befund in Zeile zwei, misst den Netzdurchsatz, zeigt den Fehlerverlauf über sieben Tage, meldet ein Dashboard mit TLS nicht länger fälschlich als tot — und läuft wie der Windows-Installer jetzt vollständig auf Englisch",
            "Das Dashboard spricht wirklich Englisch: die Abdeckung stieg von 18 % auf 89 %, und Sätze, die ein Inline-Tag zerschneidet, verfallen nicht mehr als Bruchstücke — vorher meldete die Prüfung „0 fehlend“, weil sie nur zählte, was der Sammler überhaupt eingesammelt hatte",
            "Fehlermeldungen nach außen tragen keine Dateipfade, Zugangsdaten oder Stream-Schlüssel mehr — 22 Stellen, die die erste Runde durchgelassen hatte, sind zu, ein einheitlicher Riegel schließt ein echtes Symlink-Loch im Updater, und CodeQL meldet statt 242 nur noch 43 Befunde; ein offenes Dashboard ohne Token und PIN meldet sich zudem alle sechs Stunden auf Fehler-Ebene statt nur einmal beim Start",
            "Kein Dauerläufer blockiert mehr die Ereignisschleife: die Stillstände von 30 bis 68 Sekunden sind weg, Datenbankzugriffe laufen neben der Schleife",
            "Der Rauchtest führt bot.py in der CI wirklich aus — vorher stand er in der Pflichtliste, lief aber auf keiner Maschine automatisch",
            "Vorschläge des Evolutions-Kerns lassen sich gesammelt übernehmen oder verwerfen",
        ],
    },
    {
        "version": "4.1",
        "date": "2026-08",
        "title": "Öffentliche Stimme",
        "highlights": [
            "News auf der Website sind ausführliche Meldungen statt einer Statuszeile: Anreißer, Kennzahlen, Fließtext in Absätzen, Detailliste und Themen",
            "Der News-Agent liefert dafür ein Wochenbild — Sendungen und aktive Tage der letzten sieben Tage, eingerichtete Sende-Ziele, Moderations-Eingriffe, Chat-Antworten und Wissenszuwachs",
            "Kennzahlen und Detailpunkte stammen immer aus echten Fakten; die KI formuliert nur den Fließtext",
            "Website rendert die neuen Felder und bleibt für alte Einträge ohne sie fehlerfrei",
            "Dashboard-Vorschau zeigt vor dem Veröffentlichen, welche Zahlen nach außen gehen",
            "Öffentliche Texte in korrektem Deutsch statt in ae/oe/ue-Umschrift",
        ],
    },
    {
        "version": "4.0",
        "date": "2026-08",
        "title": "Multi-Plattform-Moderation & offener Kern",
        "highlights": [
            "Moderator überall: KI-Moderation auf Kick, Twitch und YouTube über eine geteilte Heuristik",
            "AZRAEL antwortet in alle drei Chats — adressiert an genau einen User im Restream",
            "Kick User-OAuth: Stream-Titel und Kategorie direkt aus dem Dashboard setzen",
            "News- & Marketing-Agent: eigene Kanäle und Website automatisch bewerben",
            "Sicherer Restream-Test-Push — Ziel prüfen ohne Broadcast-Risiko",
            "Modularer Kern: Schema, Moderations-Heuristik, Selbstanalyse und Stimmwahl in eigene Module gelöst",
            "Sentinel-Flotte: zwölf Wächter-Agenten mit Telegram-Alarmen",
        ],
    },
    {
        "version": "3.7",
        "date": "2026-07",
        "title": "Kontrollraum-Fundament",
        "highlights": [
            "Dreistufiger Recorder-Fallback, adaptives Polling, Anti-Flap",
            "Multi-Plattform-Restream (Kick / Twitch / YouTube)",
            "Wissensgraph-Gehirn mit Live-Visualisierung",
            "Abo-Stream-Erkennung mit eigenen Benachrichtigungen",
        ],
    },
]


def current():
    """Kompakter Versions-Datensatz."""
    return {"version": VERSION, "codename": CODENAME, "release": RELEASE}


def summary_line():
    return f"NIGHTCRAWLER v{VERSION} · {CODENAME}"


def latest():
    """Der neueste Changelog-Eintrag (die aktuelle Version)."""
    return CHANGELOG[0]


def changelog():
    return CHANGELOG
