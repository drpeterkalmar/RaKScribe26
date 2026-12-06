#!/bin/bash
# Fehlhör-Nachtlauf einrichten (kaiscribe-fehlhoer-lernen-n1, Peter 06.12.2026): Hetzner-crontab 04:00 (+ 05:15 nur falls
# der erste Lauf nicht ok war). Router-Neustart 02:10–03:40 und Kai-Abendlauf 19:00–20:30 bleiben frei; fertig lange vor
# Ordi-Beginn. Der Lauf arbeitet in einer eigenen Arbeitskopie ($W/repo, jeder Lauf auf origin/main).
#   tools/fehlhoer/einrichten.sh            einrichten (Sicherung der crontab vorher)
#   tools/fehlhoer/einrichten.sh zurueck    Cron-Zeilen entfernen (X:-Liste zurück: python3 $W/repo/tools/fehlhoer/nacht.py zurueck)
# Notschalter ohne Cron-Änderung: touch $W/aus.txt
set -euo pipefail
W="$HOME/cj/work/kaiscribe-fehlhoer-nacht"
MARKE="# kaiscribe-fehlhoer-nacht"
mkdir -p "$W"
if [ "${1:-}" = "zurueck" ]; then
  crontab -l | grep -v "$MARKE" | crontab -
  echo "Cron-Zeilen entfernt"; exit 0
fi
cat > "$W/nacht.sh" <<'EOS'
#!/bin/bash
# vom Cron: Arbeitskopie sicherstellen, dann den Nachtlauf aus origin/main starten
W="$HOME/cj/work/kaiscribe-fehlhoer-nacht"
export PATH="$HOME/.local/node/bin:/usr/local/bin:/usr/bin:/bin"
[ -d "$W/repo/.git" ] || git clone -q https://github.com/drpeterkalmar/RaKScribe26.git "$W/repo"
git -C "$W/repo" fetch -q origin main && git -C "$W/repo" checkout -q -B nacht origin/main && git -C "$W/repo" reset -q --hard origin/main
exec timeout 3000 /usr/bin/python3 "$W/repo/tools/fehlhoer/nacht.py" lauf "$@"
EOS
chmod +x "$W/nacht.sh"
crontab -l > "$W/crontab.bak-$(date +%Y%m%d-%H%M)" 2>/dev/null || true
{ crontab -l 2>/dev/null | grep -v "$MARKE"
  echo "0 4 * * * /bin/bash $W/nacht.sh >> $W/cron.log 2>&1  $MARKE 04:00 (Fehlhör-Liste lernt: VM nur lesen, Push, X: außerhalb Ordi-Zeit)"
  echo "15 5 * * * /bin/bash $W/nacht.sh --nur-wenn-offen >> $W/cron.log 2>&1  $MARKE 05:15 Wiederholung nur bei Fehler"
} | crontab -
crontab -l | grep "$MARKE"
