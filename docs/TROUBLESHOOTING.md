# Fehlersuche

> 🌐 **Deutsch** · [English](en/TROUBLESHOOTING.md)

Die häufigen Störungsbilder und wo ihre Ursache wirklich liegt. Einstieg im
README: **[🩺 Fehlersuche](../README.md#-fehlersuche)**.

---

## Zuerst: den Bot selbst fragen

```bash
curl -s localhost:8050/api/selftest | python3 -m json.tool
```

Fasst zusammen, was sonst fünf verschiedene Log-Greps wären: tote Sendeziele,
YouTube-Grund, Abwehr-Rechte, gestörte Dauerschleifen, schweigende Kern-Loops,
Plattenfüllstand — **jeder Befund mit dem Befehl, der ihn behebt**.

---

## „Es geht nicht mehr" — stille `except`-Blöcke sind der Hauptfeind

Der Bot fängt großflächig ab und loggt auf `warning`/`debug`. Ein `log.warning`
erscheint in einem ERROR-Log **nie** — so blieb ein Discord-Gateway-Tod
monatelang unsichtbar. Wenn etwas „nicht mehr geht", suche zuerst das `except`,
das den Grund frisst.

Für periodische Schleifen gibt es `_loop_fehler(name, exc)`: erste Meldung
sofort auf `error` mit Traceback, danach höchstens alle 15 Minuten eine — mit
der Zahl der unterdrückten Fälle. Jeder Dauerläufer-Wächter gehört dorthin, nie
auf `log.debug` und nie auf `pass`.

Legitim still bleiben nur Aufräumpfade, deren Fehlschlag bedeutungslos ist
(`proc.terminate()` auf einen toten Prozess, `os.remove()` auf eine bereits
gelöschte Datei) und der Fehlerkanal selbst — dort erzeugt Loggen eine
Rekursion.

---

## Aufnahmen schlagen fehl

```
KEIN Recorder installiert — Aufnahmen werden FEHLSCHLAGEN.
```

```bash
sudo apt install ffmpeg        # empfohlen, für den nativen Pfad
pip install -U yt-dlp          # Fallback-Recorder
```

Der Recorder fällt in drei Stufen zurück: nativ (ffmpeg) → streamlink → yt-dlp.
Vor jedem Spawn läuft ein Preflight-GET, damit kein ffmpeg minutenlang gegen
eine 404 rennt.

---

## Ein privates Live wird gemeldet, aber nicht aufgenommen

Der Bot erkennt private Lives auch ohne Zugang. Für Bild und Ton braucht er zwei Dinge:

1. **Zugang.** Die Cookies eines TikTok-Kontos, dem der Streamer das Folgen erlaubt hat. `/cookies`
   nennt die Wege und sagt, ob die Anmeldung noch gilt.
2. **Den Schalter** „Private Lives aufnehmen" im Deck unter „Eingeschränkte Lives". Er ist aus, weil
   Mitschneiden ohne Erlaubnis des Streamers strafbar sein kann (§ 201 StGB).

```bash
venv/bin/python tools/zugang_mess.py --trackings   # oder einzelne Namen
```

Das zeigt je Tracking, ob das Konto privat ist und was TikTok dem Bot antwortet. In den Restream und
nach Discord gehen private Lives nie.

---

## KI antwortet nicht / Antworten sind abgeschnitten

```bash
python3 -c "from dotenv import load_dotenv; load_dotenv(); import nc.freeai as f; print(f.diagnose())"
```

Zeigt pro Backend: frei/gesperrt, Latenz, keyless/KEY, letzter Fehler. Bei
abgeschnittenen Antworten `BRAIN_LLM_MAX_TOKENS` erhöhen, bei Timeouts
`BRAIN_LLM_TIMEOUT_S` — beides hängt bei CPU-Inferenz zusammen.

`REACTION_AI_TIMEOUT` bleibt bewusst **kurz**: die Live-Reaktion muss snappy
sein, sonst schlägt der Watchdog Alarm.

---

## Konfiguration wird nicht übernommen

**Modul-Konstanten frieren `.env` ein.** Die `.env` wird teilweise erst nach den
ersten Imports geladen. Konfiguration deshalb immer als Funktion lesen
(`_backend_conf()`), nie als Modul-Konstante.

---

## „Online" heißt nicht „Prozess läuft"

Twitch und YouTube tragen im `tee`-Muxer `onfail=ignore` — damit ein klemmendes
Twitch nicht Kick mitreißt. Genau deshalb läuft ffmpeg weiter, wenn sie
wegbrechen: das Panel zeigte drei grüne Ziele, während auf zwei Plattformen
nichts ankam.

`_restream_verify_loop` fragt deshalb periodisch die **Plattformen selbst** ab
(Kick keyless, Twitch Helix, YouTube Data API). Die vier Regeln in
`nc/restream_guard.py` gegen Neustart-Schleifen stehen im README unter
**[📡 Restream](../README.md#-restream)**.

### Eine Plattform bekommt nichts, die anderen laufen

Seit v5.35 verbindet sich jedes Ziel selbst neu; der Sender läuft dabei weiter.
Unter *Control → Restream-Zustand* steht je Ziel, was ankommt:

| Anzeige | Bedeutung | Abhilfe |
|---|---|---|
| `Leitung weg, verbindet neu` | die Gegenstelle bestätigt nichts mehr | warten; der Grund steht daneben |
| `Leitung zu eng` | es kommt weniger an, als der Encoder erzeugt | `RESTREAM_BITRATE_K` senken |
| `aufgegeben` | dieses Ziel wird nicht mehr versucht | der Wächter baut den Sender neu auf |

„DNS kennt … nicht" ist ein Problem des Servers, nicht der Plattform. Das Verhalten
vor v5.35 stellt `RESTREAM_SELBSTHEILUNG=0` wieder her.

### Die Moderation tut nichts, oder das Falsche

Beim Start steht im Log, was gilt: `Moderation: an, Auto-Antwort aus, … (aus dem
Deck)`. Fehlt „aus dem Deck", hat dort noch niemand etwas gespeichert.

| Log oder Deck | Bedeutung | Abhilfe |
|---|---|---|
| `Auszeit fuer … greift nicht (HTTP 403 …)` | dem Bot fehlt das Recht | die Plattform im Deck neu verbinden; der genaue Name des Rechts steht daneben |
| `Zeile nicht angenommen (…)` | die Plattform hat abgelehnt, der Grund steht in der Klammer | meist eine Chat-Einstellung (Nur-Follower, langsamer Modus) |
| `Twitch … nur lesend` | das Token gilt nicht mehr | im Deck „Twitch verbinden" |
| Der eigene Shop oder der Kanal eines Freundes gilt als Werbung | die Adresse ist dem Bot unbekannt | `MOD_EIGENE_DOMAINS=shop.example twitch.tv/freund` |
| Gewöhnliche Wörter werden bestraft | sie stehen in der Sperrliste | das Deck nennt sie unter der Liste; dort streichen |
| `AZRAEL schweigt (…)` oder im Deck „AZRAEL schwieg" | das Modell wollte etwas sagen, das hier kein Zuschauer schreiben dürfte; der Grund steht dabei | den Wortlaut im Deck unter Moderation ansehen; bei „Sperrwort" das Wort aus der Liste nehmen, bei „Fremdwerbung" die Adresse in `MOD_EIGENE_DOMAINS` eintragen |
| `… hat eine Meldung nicht angenommen (HTTP …)` | Discord, ntfy, Pushover oder der eigene Webhook lehnt Alarme ab | die im Log genannte Variable prüfen; ein gelöschter Discord-Webhook antwortet 404 |

---

## Eine Sicherung zurückholen

Das tägliche Archiv `nightcrawler_sys_<datum>.tar.gz` (`LOCAL_BACKUP_DIR`) trägt
unter `db/` die Hauptdatenbank und das Gedächtnis des Brains. Der Weg ist für
SQLite und MariaDB derselbe Befehl:

    cd ~/tiktok-bot
    sudo venv/bin/python tools/dbwiederher.py /pfad/nightcrawler_sys_<datum>.tar.gz

- **MariaDB:** baut eine neue Datenbank `<name>_wh_<zeit>` **neben** der
  laufenden und zeigt die Zeilen je Tabelle. Sehen die Zahlen richtig aus,
  stellt `sudo venv/bin/python tools/dbwiederher.py --umstellen <name>_wh_<zeit>`
  die `.env` darauf um (vorher gesichert). Danach
  `sudo systemctl restart tiktok-bot`. Zurück geht es mit `--umstellen <name>`;
  gelöscht wird nichts.
- **SQLite:** baut eine neue Datei und nennt die Befehle zum Tauschen. `-wal`
  und `-shm` müssen mit zur Seite, sonst kommt der alte Stand zurück.
- **Gedächtnis des Brains** (immer SQLite): derselbe Befehl mit
  `--brain -o brain_neu.db`.

## Wenn ein Vertrag in `test_restream.py` kippt

Die statischen Verträge verankern sich an **wörtlichem Quelltext** von `bot.py`.
Ändert sich eine Signatur, kippt der Vertrag, obwohl der Code stimmt. Ebenso bei
Fenstern der Form `src[i:i + 3000]`: wächst eine Funktion darüber hinaus, meldet
der Test etwas als fehlend, das zwei Zeilen weiter unten steht.

**Vor jedem Fix am Code erst prüfen, ob der Vertrag oder nur sein Anker
gebrochen ist.**

---

Weiter: **[`DEPLOY.md`](DEPLOY.md)** (Ausrollen und Rollback) ·
**[`CROWDSEC.md`](CROWDSEC.md)** (Abwehr-Panel) ·
**[`START_HIER.txt`](START_HIER.txt)** (Erste Hilfe in einem Befehl)
