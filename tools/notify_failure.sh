#!/usr/bin/env bash
#
# Totmann-Meldung: systemd ruft das auf, wenn der Dienst scheitert.
#
# WARUM ES DAS GIBT
# Der eingebaute Watchdog erkennt Stillstand — aber nur, solange der Prozess
# lebt. Stirbt bot.py ganz (OOM-Killer, Absturz beim Start, kaputter Build),
# meldet sich NIEMAND. Bei einem unbeaufsichtigten Dienst ist genau das die
# Ausfallart, die einen kalt erwischt: der Bot ist weg, und man merkt es
# Stunden spaeter am fehlenden Stream.
#
# EINRICHTEN (einmalig, auf dem Server)
#   1) Skript ablegen und ausfuehrbar machen:
#        chmod +x ~/tiktok-bot/tools/notify_failure.sh
#   2) In der Unit verdrahten:
#        sudo systemctl edit tiktok-bot
#      und dort eintragen:
#        [Unit]
#        OnFailure=nightcrawler-notify@%n.service
#   3) Die Melder-Unit anlegen:
#        sudo tee /etc/systemd/system/nightcrawler-notify@.service <<'EOF'
#        [Unit]
#        Description=NIGHTCRAWLER Totmann-Meldung fuer %i
#        [Service]
#        Type=oneshot
#        User=ubuntu
#        EnvironmentFile=/home/ubuntu/tiktok-bot/.env
#        ExecStart=/home/ubuntu/tiktok-bot/tools/notify_failure.sh %i
#        EOF
#        sudo systemctl daemon-reload
#   4) Testen — MUSS eine Nachricht ausloesen:
#        systemctl start nightcrawler-notify@tiktok-bot.service
#
# WIE OFT (v5.33-W21)
# systemd ruft das bei JEDEM gescheiterten Versuch auf, nicht erst beim letzten:
# mit Restart=always geht die Unit zwischen zwei Versuchen kurz auf „failed", und
# schon das loest OnFailure= aus (gemessen an systemd 255). Ein Bot, der nicht
# hochkommt, schickte damit alle paar Sekunden eine Nachricht, die ganze Nacht
# lang. Seither: die erste sofort, solange es weitergeht alle 30 Minuten eine
# (NOTIFY_RUHE_S), mit der Zahl der Versuche dazwischen. Liegen fuenf Minuten
# ohne Ausfall dazwischen, ist es ein neuer Vorfall und wird sofort gemeldet.
#
# Nutzt BOT_TOKEN + ALLOWED_USER_IDS bzw. DISCORD_WEBHOOK_URL aus der .env —
# also die Namen, die dort ohnehin stehen. Nichts zusaetzlich einzutragen.
# Faellt ein Kanal aus, wird der andere trotzdem versucht.

set -uo pipefail   # bewusst KEIN -e: eine gescheiterte Meldung darf die
                   # zweite nicht verhindern.

EINHEIT="${1:-tiktok-bot.service}"
WURZEL="$(cd "$(dirname "$0")/.." && pwd)"
WANN="$(date '+%F %H:%M:%S %Z')"
RECHNER="$(hostname)"

# WARUM DIESE ABLEITUNG
# Dieses Skript las bisher TELEGRAM_TOKEN, TELEGRAM_CHAT_ID und
# DISCORD_WEBHOOK. Diese drei Namen kommen in der .env des Bots NICHT vor —
# dort heissen sie BOT_TOKEN, ALLOWED_USER_IDS und DISCORD_WEBHOOK_URL. Wer
# die Einrichtung aus docs/START_HIER.txt befolgte, bekam deshalb NIE eine
# Meldung: das Skript fand keinen Kanal und beendete sich mit Code 1. Und ein
# fehlgeschlagener OnFailure-Dienst faellt niemandem auf — die Totmann-Meldung
# war selbst tot, ausgerechnet.
# Die alten Namen behalten Vorrang, damit bestehende Einrichtungen, die sie
# eigens gesetzt haben, unveraendert weiterlaufen.
TG_TOKEN="${TELEGRAM_TOKEN:-${BOT_TOKEN:-}}"
TG_CHAT="${TELEGRAM_CHAT_ID:-}"
if [ -z "$TG_CHAT" ]; then
  # ALLOWED_USER_IDS ist eine Liste; der erste Eintrag ist der Betreiber.
  TG_CHAT="$(printf '%s' "${ALLOWED_USER_IDS:-}" | cut -d, -f1 | tr -d '[:space:]\"')"
fi
DC_HOOK="${DISCORD_WEBHOOK:-${DISCORD_WEBHOOK_URL:-}}"

# ── Drossel ──────────────────────────────────────────────────────────────
# Laeuft der Dienst gerade, hat jemand den Melder von Hand gestartet (Test aus
# der Einrichtung oben) — dann geht die Nachricht immer raus. Laesst sich der
# Merker nicht schreiben, ebenso: lieber eine zu viel als keine.
VERSUCHE=""
MERKER=""
merken() { printf '%s %s %s %s\n' "$BEGINN" "$GESENDET" "$JETZT" "$ZAHL" 2>/dev/null > "$MERKER"; }
LAGE="$(systemctl show -p ActiveState --value "$EINHEIT" 2>/dev/null || echo '?')"
if [ "$LAGE" != "active" ]; then
  MERKER="$WURZEL/logs/.notify_$(printf '%s' "$EINHEIT" | tr -c 'A-Za-z0-9_.@-' '_')"
  JETZT="$(date +%s)"
  BEGINN=0; GESENDET=0; LETZTER=0; ZAHL=0
  [ -r "$MERKER" ] && read -r BEGINN GESENDET LETZTER ZAHL < "$MERKER"
  # Vier Zahlen oder nichts: bei voller Platte bleibt eine halbe Zeile stehen.
  [[ "$BEGINN $GESENDET $LETZTER $ZAHL" =~ ^[0-9]+\ [0-9]+\ [0-9]+\ [0-9]+$ ]] || LETZTER=0
  # Fuenf Minuten Ruhe sind ein neuer Vorfall. Ein Merker aus der Zukunft auch:
  # die Uhr wurde zurueckgestellt, und bis sie ihn einholt, bliebe es stumm.
  if [ $((JETZT - LETZTER)) -ge 300 ] || [ "$LETZTER" -gt "$JETZT" ]; then
    BEGINN=$JETZT; GESENDET=0; ZAHL=0
  fi
  ZAHL=$((ZAHL + 1))
  if merken; then
    if [ $((JETZT - GESENDET)) -lt "${NOTIFY_RUHE_S:-1800}" ]; then
      echo "Ausfall $ZAHL seit $(date -d "@$BEGINN" '+%H:%M' 2>/dev/null || echo "$BEGINN") — schon gemeldet."
      exit 0
    fi
  else
    echo "Merker $MERKER nicht schreibbar — es wird jedes Mal gemeldet." >&2
  fi
  [ "$ZAHL" -gt 1 ] && VERSUCHE="
Versuche: ${ZAHL}, seit $(date -d "@$BEGINN" '+%F %H:%M' 2>/dev/null || echo '?')"
fi

# Lag der Ausfall kurz nach einer Aktualisierung, ist der Weg zurueck die
# wichtigste Zeile der Meldung. Deck und Telegram-Befehle sind jetzt weg.
RUECK="$(python3 - "$WURZEL" <<'PY' 2>/dev/null
import json, sys, time
st = json.load(open(sys.argv[1] + "/.nc_update.json", encoding="utf-8"))
if st.get("backup") and 0 <= time.time() - float(st.get("applied_at") or 0) < 86400:
    print("Letzte Aktualisierung: %s %s" % (
        time.strftime("%d.%m. %H:%M", time.localtime(st["applied_at"])), st.get("message") or ""))
    print("Zurück:    python3 %s/tools/zurueck.py --ja" % sys.argv[1])
PY
)"
[ -n "$RUECK" ] && RUECK="
$RUECK"

# Die letzten Zeilen sind das Wertvollste an der Meldung — ohne sie weiss man
# nur DASS etwas kaputt ist, nicht WAS.
LOG="$(journalctl -u "$EINHEIT" -n 25 --no-pager 2>/dev/null | tail -c 1200)"
STATUS="$(systemctl show -p Result --value "$EINHEIT" 2>/dev/null || echo '?')"

TEXT="🔴 NIGHTCRAWLER AUSGEFALLEN
Dienst:  ${EINHEIT}
Rechner: ${RECHNER}
Zeit:    ${WANN}
Grund:   ${STATUS}${VERSUCHE}${RUECK}

Letzte Logzeilen:
${LOG}

Neustart:  sudo systemctl start ${EINHEIT}
Ansehen:   journalctl -u ${EINHEIT} -n 100 --no-pager"

gesendet=0

# ── Telegram ─────────────────────────────────────────────────────────────
if [ -n "$TG_TOKEN" ] && [ -n "$TG_CHAT" ]; then
  if curl -fsS -m 15 -o /dev/null \
      --data-urlencode "chat_id=${TG_CHAT}" \
      --data-urlencode "text=${TEXT}" \
      "https://api.telegram.org/bot${TG_TOKEN}/sendMessage"; then
    echo "Telegram-Meldung gesendet."
    gesendet=1
  else
    echo "Telegram-Meldung fehlgeschlagen." >&2
  fi
fi

# ── Discord ──────────────────────────────────────────────────────────────
if [ -n "$DC_HOOK" ]; then
  # Discord deckelt bei 2000 Zeichen; wir kuerzen defensiv auf 1900.
  KURZ="$(printf '%s' "$TEXT" | head -c 1900)"
  if printf '%s' "$KURZ" | python3 -c '
import json,sys
print(json.dumps({"content": "```\n" + sys.stdin.read() + "\n```"}))' \
      | curl -fsS -m 15 -o /dev/null -H "Content-Type: application/json" \
             -d @- "$DC_HOOK"; then
    echo "Discord-Meldung gesendet."
    gesendet=1
  else
    echo "Discord-Meldung fehlgeschlagen." >&2
  fi
fi

if [ "$gesendet" = "0" ]; then
  echo "KEIN Meldeweg konfiguriert oder alle fehlgeschlagen — in der .env " \
       "BOT_TOKEN + ALLOWED_USER_IDS (Telegram) oder DISCORD_WEBHOOK_URL pruefen." >&2
  exit 1
fi

# Erst jetzt zaehlt sie als gesendet. Vorher vermerkt, schwiege der Melder nach
# einem Netzausfall eine halbe Stunde lang ueber eine Nachricht, die nie ankam.
if [ -n "$MERKER" ]; then
  GESENDET=$JETZT
  merken || true
fi
