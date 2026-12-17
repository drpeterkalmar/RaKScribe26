#!/bin/bash
# SM-Fehler-Melder (sm-runtimeerror-rg-n1): Hetzner-crontab Mo–Fr alle 20 min 07:00–18:40, no-agent.
# Ruhezeit 23:00–06:30 und ordifreie Tage überspringt das Skript selbst. Log: ~/cj/work/kaiscribe-fehlermelder/lauf.log
# Die Skripte liegen als Kopie in ~/cj/work/kaiscribe-fehlermelder/prog (Arbeitskopien der Queue werden weggeräumt).
P="$HOME/cj/work/kaiscribe-fehlermelder/prog"
exec /usr/bin/timeout 9m /usr/bin/python3 "$P/sm_fehler_melder.py" --senden "$@"
