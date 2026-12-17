# Bericht kaiscribe-nervensono-n1 – Nervendiktat im ganzen System (Konzept §15, Georg 17.12.2026)

Stand 17.12.2026 ~16:45 (Mac, Wiederaufnahme nach Kostenbremse). **v3.35.45 auf main.** Schalter `NERVENSONO`: rg an, kp aus
(Logik für beide Ärzte gleich, kein Arzt-Sonderweg).

## Was gebaut ist
- `source_code/nervensono.py`: usnerv/hnus/usnervkoch öffnen leer; je diktiertem Nerv ein eigener Abschnitt (Titel + Normaltext
  der Einzel-Vorlage, Seite je Nerv, bds. je Seite); Verhörer/Kurzformen („Ulnaris rechts“, „Peronäus“) erkannt.
- Blockade = eigener Abschnitt aus `ultraschall_gezielte_blockade`, nur diktierte Medikamente, Ergebnis „Ultraschall-gezielte
  Blockade des N. … <Seite> mit …“ statt „Unauffälliger Befund“. Diagnostik + Blockade = zwei Abschnitte. usnervbl gebucht →
  Blockade-Gerüst beim Öffnen.
- Unbekannter Nerv → Prüfzeile „Nerv nicht erkannt – bitte prüfen“, kein erfundener Normaltext.
- Ergebnis nur aus dem Diktat, ab 2 Punkten nummeriert; „unauffällig“ nur wenn diktiert („Rest unauffällig“ gilt).
  KTS/SUS: Diagnose ersetzt den Normalsatz. Ein Abschnitt mit Seite im Titel: Punkt, der den Nerv selbst nennt, ohne
  angehängte Seite (Parität `csa-patho-ergebnis`).
- Alle Wege: EXE Nur-Befund + klassisch, Kompakt, Übung (Browser), §16-verträglich (bereits befundete Nerv-Leistung nicht ins
  Gerüst, Hinweis bleibt).
- Regel `nervensono-system` + Soll-Fälle NS-1NERV, NS-3NERVEN, NS-BDS, NS-BLOCKADE-FOTO-1612, NS-DIAGNOSTIK-BLOCKADE,
  NS-UNBEKANNT (von Hand geprüft); Gate `tests/offline/test_nervensono.py`; Übungs-Sperre: nervensono ohne Netz.

## Vorher / Nachher (ohne Patientendaten)
1. Diktat „Blockade Nervus suralis links, 2 ml Xylonest 1 % und 1 ml Carbostezin.“ (Georgs Foto-Fall 16.12.)
   Vorher Ergebnis: „Unauffälliger Befund.“ – Nachher: „Ultraschall-gezielte Blockade des N. suralis links mit 2 ml Xylonest
   (1%) und 1 ml Carbostesin (0,5%) durchgeführt.“
2. Diktat „Nervus medianus rechts unauffällig. Ulnaris rechts: im Sulcus deutlich aufgetrieben. N. radialis rechts unauffällig.“
   Vorher: ein Text mit allgemeinem Normaltext. Nachher: drei Abschnitte (Medianus, Ulnaris, Radialis rechts), Ergebnis
   „1. Unauffälliger Befund am N. medianus rechts. 2. N. ulnaris rechts im Sulcus deutlich aufgetrieben. 3. Unauffälliger
   Befund am N. radialis rechts.“

## Tests
Alle 139 Offline-Gates + Web-Tests am Mac (Python 3.14) gelaufen: grün bis auf 8, die auf unverändertem main am Mac genauso rot
sind (Umgebung: fehlendes yaml u. a.: deploy_guard, ibl_altfall, ibl_nur_auffaellig, live_anzeige_aus, maske_ablauf,
sm_waechter_absturz, testkosten, untersuchungen_ruecklauf). Nach dem Rebase auf main (diagnose-beschreibung-n2, §16) war die
Parität `csa-patho-ergebnis` rot → behoben. GitHub-Actions (test.yml) läuft nach dem Push.

## Kürzel → Vorlage (Quelle)
- usnerv, hnus, usnervkoch → sonografie_nerv_allgemein, öffnet leer, Abschnitte je Nerv (kuerzel_vorlage.tsv)
- usnervbl → ultraschall_gezielte_blockade (kuerzel_vorlage.tsv)
- usbot50 → „Ultraschallgezielte Botulinumtoxin-Injektion (50 IE) <Region/Nerv, Seite>“ (ris-mods titel_katalog.tsv, Peter 19.10.)
- usbot100 → dito (100 IE) (titel_katalog.tsv)
- usinter → „Ultraschallgezielte Intervention: <Art, Region, Seite>“ (titel_katalog.tsv)
  Befund-Vorlage für usbot/usinter aus dem CAS-Standarddiktat: casdb nur über die VM ab 20:15 → Folgeauftrag.

## Offen → Folgeauftrag `kaiscribe-nervensono-n1-vm` (ab 20:15, Automaten-VM)
- Echte Ordi-Nervensonos 2026 (casdb SELECT, maskiert) als Diktat durchspielen, Gutachter-Check.
- usbot50/usbot100/usinter: Vorlage aus dem CAS-Standarddiktat übernehmen.
- Übung „Morgen“: wird abends aus main aufgefrischt (19:30); der Tausch-Job 04:00 nimmt 3.35.45 mit. Ordi nur nach Georgs Ok.
