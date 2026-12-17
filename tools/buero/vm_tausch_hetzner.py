"""vm_tausch.py am Hetzner (kein Vaultwarden-Eintrag rakauto): Schritt als Interactive-Task statt alskonto. Aufruf: VM_SSH_HOST=dexa-vm-admin python3 tools/buero/vm_tausch_hetzner.py lage|exe|zurueck (Argumente wie vm_tausch.py)."""
import sys, os
sys.path.insert(0, os.path.expanduser('~/dev/ris-mods/automaten_vm/mac'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import abholer_vm as AV
HIER = os.path.dirname(os.path.abspath(__file__))
def alt(q, skript_vm, frist, argumente=''):
    return AV.ps(q, os.path.join(HIER, 'vm_tausch_task.ps1'), "-Skript '%s' -Frist %d" % (skript_vm, frist), '', frist + 120)
AV.alskonto = alt
import vm_tausch
sys.exit(vm_tausch.main(sys.argv[1:]))
