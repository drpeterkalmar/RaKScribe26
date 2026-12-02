#!/bin/bash
# Morgen-Check SM-Wächter (kaiscribe-autostart-ueberall-n1): Hetzner-crontab Mo–Fr 07:45 + 08:15, no-agent.
# Ordifreie Tage überspringt das Skript selbst. Log: ~/cj/work/kaiscribe-morgencheck/lauf.log
# Das Skript liegt als Kopie in ~/cj/work/kaiscribe-morgencheck/prog (Arbeitskopien der Queue werden weggeräumt).
P="$HOME/cj/work/kaiscribe-morgencheck/prog"
exec /usr/bin/timeout 9m /usr/bin/python3 "$P/waechter_morgencheck.py" --senden "$@"
