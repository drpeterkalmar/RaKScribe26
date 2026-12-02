#!/bin/bash
# Morgen-Check SM-Wächter einrichten (kaiscribe-autostart-ueberall-n1, TEIL 2 – erst nach dem Einspielen der EXE mit
# Lebenszeichen). Kopiert die Skripte nach ~/cj/work/kaiscribe-morgencheck/prog, lädt den Leseteil auf die Automaten-VM
# (dexa-rakauto, C:\RaK\einrichtung\frogdiag, dort liegt auch x_lauf_huelle.ps1) und trägt zwei Zeilen in die
# Hetzner-crontab ein (vorher Sicherung). Rückweg: tools/waechter_morgencheck_einrichten.sh zurueck
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
W="$HOME/cj/work/kaiscribe-morgencheck"
MARKE="# kaiscribe-morgencheck"
if [ "${1:-}" = "zurueck" ]; then
  crontab -l | grep -v "$MARKE" | crontab -
  echo "crontab-Zeilen entfernt (Sicherung: $(ls -1t "$W"/crontab.bak-autostart-* 2>/dev/null | head -1))"
  exit 0
fi
mkdir -p "$W/prog/vm"
cp "$R/tools/waechter_morgencheck.py" "$R/tools/waechter_morgencheck_cron.sh" "$W/prog/"
cp "$R/tools/vm/x_lauf_hetzner.py" "$R/tools/vm/waechter_morgencheck_vm.py" "$W/prog/vm/"
chmod +x "$W/prog/waechter_morgencheck_cron.sh"
scp -q "$R/tools/vm/waechter_morgencheck_vm.py" "$R/tools/vm/x_lauf_huelle.ps1" \
    'dexa-rakauto:C:/RaK/einrichtung/frogdiag/'
crontab -l > "$W/crontab.bak-autostart-20261202" 2>/dev/null || true
{ crontab -l 2>/dev/null | grep -v "$MARKE"
  echo "45 7 * * 1-5 /bin/bash $W/prog/waechter_morgencheck_cron.sh >> $W/cron.log 2>&1  $MARKE 07:45 (SM-Wächter-Lebenszeichen, RaK Senf nur bei Fehlen)"
  echo "15 8 * * 1-5 /bin/bash $W/prog/waechter_morgencheck_cron.sh >> $W/cron.log 2>&1  $MARKE 08:15"
} | crontab -
crontab -l | grep "$MARKE"
echo "Probe ohne Senden: python3 $W/prog/waechter_morgencheck.py"
