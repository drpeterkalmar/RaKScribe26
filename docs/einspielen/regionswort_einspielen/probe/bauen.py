"""Fälle der Ordi-Abnahme (rg + kp-Gegenprobe) aus den Soll-Fällen bauen → faelle.json."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, "../../../../tests/regel_register/soll_faelle.json"), encoding="utf-8"))
S = {x["id"]: x for x in (d if isinstance(d, list) else d["faelle"])}
dk = lambda *t: [{"art": "diktat", "text": x} for x in t]
def fall(i, von, ev=None, k="rg", **extra):
    x = S[von]
    f = {"id": i, "kuerzel": k, "leistungen": x["leistungen"], "ereignisse": ev or x["ereignisse"], **extra}
    for n in ("senf", "ibl"):
        if x.get(n):
            f[n] = x[n]
    return f
R = "RH1-VORSCHLAG-EINARBEITEN-ALLE"
F = [
    fall("RH23", "A2512-RH23"), fall("RH3", "A2512-RH3-12"), fall("RH11", "A2512-RH11"),
    fall("CCD", "WL-RG-159B9198C4", dk("Mäßiggradige Coxarthrose rechts. Streiche den CCD-Winkel.")),
    fall("BWS", "WL-RG-F73494E6D5", dk("Flachbogig rechtskonvexe Skoliose. Harmonische Kyphose der Brustwirbelsäule.")),
    fall("RH1-UEBERNEHMEN", R, dk("Vorschlag übernehmen.", "Rückgängig.")),
    fall("RH1-EINARBEITEN", R, dk("Vorschlag einarbeiten.", "Rückgängig."), mind=60),
    fall("RH1-LEISTE", R, [{"art": "leiste", "text": "senf_einarbeiten"}]),
    fall("RETRO", R, dk("Geringe Retrolisthesis L4/L5.")),
    fall("KP-UEBERNEHMEN", "RH1-KOMPAKT-EINARBEITEN-KP", dk("Vorschlag übernehmen."), k="kp"),
    fall("KP-DIKTAT", "RH1-KOMPAKT-EINARBEITEN-KP", dk("Geringe Osteochondrose L4/L5."), k="kp"),
]
json.dump(F, open(os.path.join(H, "faelle.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(F))
