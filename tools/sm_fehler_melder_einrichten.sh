#!/bin/bash
# SM-Fehler-Melder einrichten (sm-runtimeerror-rg-n1). Kopiert die Skripte nach ~/cj/work/kaiscribe-fehlermelder/prog, lädt
# den Leseteil auf die Automaten-VM (dexa-rakauto, C:\RaK\einrichtung\frogdiag, dort liegt auch x_lauf_huelle.ps1) und
# trägt eine Zeile in die Hetzner-crontab ein (vorher Sicherung). Bis EXE 3.35.40 gibt es keine Fehler-Dateien → still.
# Rückweg: tools/sm_fehler_melder_einrichten.sh zurueck
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
W="$HOME/cj/work/kaiscribe-fehlermelder"
MARKE="# kaiscribe-fehlermelder"
if [ "${1:-}" = "zurueck" ]; then
  crontab -l | grep -v "$MARKE" | crontab -
  echo "crontab-Zeile entfernt (Sicherung: $(ls -1t "$W"/crontab.bak-* 2>/dev/null | head -1))"
  exit 0
fi
mkdir -p "$W/prog/vm"
cp "$R/tools/sm_fehler_melder.py" "$R/tools/sm_fehler_melder_cron.sh" "$R/tools/waechter_morgencheck.py" "$W/prog/"
cp "$R/tools/vm/x_lauf_hetzner.py" "$R/tools/vm/sm_fehler_melder_vm.py" "$W/prog/vm/"
chmod +x "$W/prog/sm_fehler_melder_cron.sh"
scp -q "$R/tools/vm/sm_fehler_melder_vm.py" 'dexa-rakauto:C:/RaK/einrichtung/frogdiag/'
crontab -l > "$W/crontab.bak-$(date +%Y%m%d-%H%M)" 2>/dev/null || true
{ crontab -l 2>/dev/null | grep -v "$MARKE"
  echo "*/20 7-18 * * 1-5 /bin/bash $W/prog/sm_fehler_melder_cron.sh >> $W/cron.log 2>&1  $MARKE (SM-Wächter ≥3 Fehler in Folge → 1 Zeile RaK Senf je PC/Tag)"
} | crontab -
crontab -l | grep "$MARKE"
echo "Probe ohne Senden: python3 $W/prog/sm_fehler_melder.py"
