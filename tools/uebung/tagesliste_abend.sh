#!/bin/bash
# Abendliste „alter Wortlaut → Standard“ an Georg (kaiscribe-besprochenes-bauen-n3, Georg 12.12.2026: „am Ende des Tages
# schickst du uns eine Liste“). Läuft am MAC als Hermes-Cron (no-agent, Zustellung an RaK Sonstiges): holt über die
# Automaten-VM EINE Liste aus Übung (teil_b) + Ordi (X:\KaiScribe\Daten\tagesliste, von der EXE maskiert).
#   stdout = die Liste (leer = heute nichts → keine Nachricht); Fehler nur auf stderr + Exit ≠ 0 (Zustellung „local“).
# Einrichten (Werkbank-Stummel wie kaiscribe_uebung_auffrischen):
#   ln -sf ~/dev/RaKScribe26/tools/uebung/tagesliste_abend.sh ~/.hermes/scripts/kaiscribe_tagesliste_abend.sh
#   hermes cron create '30 20 * * 1-6' --name 'KaiScribe Tagesliste Wortlaute → Georg (Übung + Ordi)' --no-agent \
#     --script werkbank/mac__kaiscribe_tagesliste_abend.sh --deliver telegram:-5447406641 --failure-deliver local \
#     --no-wrap-response
set -u
cd "$HOME/dev/RaKScribe26" || { echo "Repo fehlt" >&2; exit 2; }
PY=/opt/homebrew/opt/python@3.14/libexec/bin/python3
[ -x "$PY" ] || PY=python3
exec "$PY" tools/uebung/vm_uebung.py tagesliste "$@"
