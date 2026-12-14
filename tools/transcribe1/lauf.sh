#!/bin/bash
# KaiScribe: Mitlauf Transcribe 1 (bis 22.12.) – vom Cron: eigene Arbeitskopie auf origin/main, dann Läufer.
#   lauf.sh lauf | bericht | loeschen     (kaiscribe-transcribe1-mitlauf-n1, Notschalter: Datei aus.txt hier)
W="$HOME/cj/work/kaiscribe-transcribe1-mitlauf"
[ -e "$W/aus.txt" ] && { echo "Mitlauf per aus.txt abgeschaltet"; exit 0; }
export PATH="/usr/local/bin:/usr/bin:/bin"
CMD="${1:-lauf}"
exec 9>"$W/lauf.lock"
if [ "$CMD" = "lauf" ]; then flock -n 9 || exit 0; else flock -w 2400 9 || { echo "Mitlauf Transcribe 1: Sperre nach 40 min noch belegt – $CMD nicht gelaufen"; exit 1; }; fi
[ -d "$W/repo/.git" ] || git clone -q https://github.com/drpeterkalmar/RaKScribe26.git "$W/repo" >/dev/null 2>&1
git -C "$W/repo" fetch -q origin main && git -C "$W/repo" checkout -q -B mitlauf origin/main && git -C "$W/repo" reset -q --hard origin/main
shift
if [ "$CMD" = "lauf" ]; then
  /usr/bin/timeout 3000 /usr/bin/python3 "$W/repo/tools/transcribe1/mitlauf.py" lauf "$@" >> "$W/cron.log" 2>&1
  rc=$?; [ $rc -ne 0 ] && { echo "Mitlauf Transcribe 1: Lauf rc=$rc – siehe $W/cron.log"; tail -5 "$W/cron.log"; }
  exit $rc   # Erfolg = still (Ausgabe nur ins cron.log)
fi
exec /usr/bin/timeout 1800 /usr/bin/python3 "$W/repo/tools/transcribe1/mitlauf.py" "$CMD" "$@"
