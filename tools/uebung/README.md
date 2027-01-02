# KaiScribe-Übungsmodus (kaiscribe-uebung-n1, 25.11.2026)

**Leitsatz (Georg Riegler 11.12.2026):** Der Arzt diktiert nur Befundsätze und Ergebnisse. Titel, Normaltext, Struktur,
Nummerierung, Seite und Datum der Voruntersuchung baut KaiScribe. „ES MUSS SO EINE UMGEBUNG WIE IN DER ORDINATION SEIN!!“ –
die Übung ist nur dann richtig, wenn sie für dieselben Eingaben denselben Befund liefert wie die Ordi (Punkt 14).

Georg 24./25.11.: „Man spiegelt einen Tag … nichts wird irgendwo hin geschickt.“ Peter 25.11.: „1a mit Senf, 2 rg und kp,
auch von zuhause mit der Web-App.“

## Ablauf

1. **Spiegel** (`spiegel.py`, VM, rakauto, nur SELECT): ein vergangener Tag → `C:\RaK\kaiscribe_uebung\daten\<JJJJMMTT>\`
   `anonym.json` (Pseudonym RH<Tageslisten-Nr.>, Alter, Geschlecht, CAS-Leistung, IB-Lab-Module, Senf ohne Vara,
   Vorbefund/Lösung maskiert), `haus.json` (wie CAS; nur für einen ausdrücklich eingeschalteten LAN-Zugang, Standard aus)
   und seit ordi-setting-n1 `roh.json` (nie ausgeliefert: Leistungen im Brücken-Format, Senf-Ablage, Nummer – Eingabe
   für das Gerüst). Danach rechnet der Spiegel gleich das Gerüst (Punkt 12).
2. **Übungsdienst** (`uebung_dienst.py`, VM, Aufgabe `\RaK\RaK KaiScribe Uebung`): liefert die Web-App + `/api/…` auf
   127.0.0.1:18555, im Tailnet über `tailscale serve` als **https://dexa.taild969f0.ts.net:8555/?uebung**.
   Anmeldung je Kürzel (kp/rg, Kennwörter in Vaultwarden „KaiScribe-Übung kp|rg“), über Tailscale immer „anonym“.
3. **Web-App** (`web_app/src/uebung.ts`): roter Dauerbalken, Fallliste links (alle Fälle des Tags, für kp UND rg),
   Fallkarte (Leistung, Alter, Ansicht, IB-Lab-Band, Senf nur wie in der Ordi, Vorbefund), **Gerüst wie in der Ordi steht
   beim Öffnen im Befundfeld** (Punkt 12), Diktat wie live ergänzt es (Browser-Mikro/Headset/SpeechMike, F10, Befund aus
   Text), **EOL/F12 = Abgabe** statt Kopieren. Danach „Lösung zeigen“ (damals vidierter Befund, maskiert, nur zum
   Nachlesen – ohne Vergleich) und „Word“.
4. **Ablage**: `X:\KaiScribe-Übung\<JJJJMMTT>\<kürzel>\<RH>_<kürzel>.docx` (CAS-Befundlayout, QR-Platzhalter) +
   `.html` (Abgabe + Diktat; seit ordi-setting-n1 ohne Vergleich mit damals). Weitere Versuche `_2`, `_3`. Ohne X: → `C:\RaK\kaiscribe_uebung\ablage\…`.
5. **Korrigieren im Browser** (kaiscribe-uebung-n2, 30.11.2026, Peter: „nicht nachher in der Ordi Word öffnen“): nach der
   Abgabe öffnet „Korrigieren“ den Befund im CAS-Layout (Kopf, QR-Platzhalter, Titel fett unterstrichen, Befund:,
   Ergebnis:, Unterschrift), jeder Abschnitt direkt editierbar. „Korrektur speichern“ (mehrfach, die letzte gilt, alle
   Fassungen bleiben) → `POST /api/korrektur` → daneben `<RH>_<kürzel>.korrektur.json` (abgegeben, Fassungen mit Zeit,
   korrigiert, Versuch) + `.korrektur.html` (abgegeben → korrigiert). „Verwerfen“ = zurück auf die letzte Fassung.
   Ein schon abgegebener Fall (z. B. in der Ordi) lässt sich später am Handy/Heim-PC wieder öffnen und korrigieren.
6. **Lösung zeigen** (NACHTRAG Georg 09.12.2026): nur der damals vidierte Befund zum Nachlesen, auch am Handy – KEIN
   Vergleich (keine Unterschieds-Markierung, keine Gegenüberstellung Abgabe ↔ damals, keine Übereinstimmungs-%). Ältere
   Bauten (Versionswahl) bekommen vom Dienst Abgabe/Korrektur unmarkiert. Eigene Korrektur speichern bleibt.
7. **Handy** (iPhone 390 px): Fall-Auswahl oben, Knöpfe ≥ 44 px, unten fest „Diktat“ und „Abgabe“ (danach
   „Korrigieren“), Schlüssel über „Schlüssel-Datei wählen“ (Dateiauswahl → Google Drive). F10/F12 bleiben am PC.
8. **Word nur optional**: „Word“ lädt die docx aufs Gerät, die Ablage auf X: bleibt. Wird die docx in X: trotzdem in
   Word geändert, erkennt `korrekturen.py` das weiter (Befundteil der docx ≠ abgegeben).
9. **Regel-Vorschläge einsammeln** (nur lesen, anonym): `vm_uebung.py korrekturen [--seit JJJJMMTT] [--json]` – je Fall
   Tag, RH, Kürzel, Quelle (browser/word), Wort-Diff. Wortlaute gehen nur über das Regel-Register mit Test live, nie
   automatisch. Live-Proben (`?uebung&probe`) sind als Testeintrag gekennzeichnet und zählen nicht (`--mit-probe`).

   **Nachtlauf (kaiscribe-uebung-korrekturen-1912-n1, Georg 19.12.2026 „Fixiere deine Regeln, sodass wir immer besser
   werden!“):** `python3 tools/uebung/korrekturen_nacht.py [--seit JJJJMMTT] [--aus-dir DIR]` – nach dem Auffrischen
   (Cron dca0d148f07b 20:45) neue Korrekturen (seit 3 Tagen, schon gemeldete nie doppelt) → `~/.hermes/cache/scratch/
   kaiscribe_korrekturen_<JJJJMMTT>.md`: je Fall Soll-Fall-Kandidat (korrigierter Wortlaut), Vorschläge (gelöschter
   Normalsatz, Wort-Ersatz, umformuliert, entfernt, neu), „markiert“ (Hinweis per Sprachnachricht), schon vorhandene
   Soll-Fälle. stdout: `KORREKTUREN_NACHT neu=… markiert=… geaendert=… datei=…`; Exit 1 = VM-Abruf kaputt. Hermes macht
   daraus Aufträge (Regel-Register + Soll-Fall rg UND kp, Regel kp-mitverbessern-1912). Am Hetzner ohne Vaultwarden-Eintrag
   läuft `alskonto` als angemeldetes rakauto ohne Kennwort (`vm_als_konto_interaktiv.ps1`). Test:
   `tests/offline/test_uebung_korrekturen_nacht.py`.

10. **Versionen umschalten** (kaiscribe-uebung-versionen-n1, Georg 07.12.2026: „Peters Version für morgen gegen eine
    ältere“): ☰ → **Version** bzw. der rote Knopf unten rechts („KaiScribe 3.35.0 · heute live ☰“). Zur Wahl:
    **Heute live** (Standard, folgt jedem Update) · **Morgen** (neuere, schon zusammengeführte, aber noch nicht in der
    Ordi eingespielte Fassung; ausgegraut, wenn es keine gibt) · die **5 älteren** Release-Tags. Jede Version ist ein
    eigener Web-Bau unter `C:\RaK\kaiscribe_uebung\versionen\<tag>\` (URL `/v/<tag>/`, gleiche Sperre, roter Balken
    nennt die Version). Die Wahl speichert der Dienst je Kürzel (`versionen_wahl.json`, gilt an jedem Gerät); „/“
    öffnet die gewählte Version (Hinweis-Cookie `uebung_k` = nur das Kürzel, ohne Cookie: Heute live, nach der
    Anmeldung wechselt die Seite selbst). Wechsel = Seite lädt neu, neue Bauten melden sich mit einem Einmal-Code
    (120 s) ohne Kennwort an, ältere Bauten einmal mit Kennwort. Abgaben/Korrekturen speichern die Version
    (`abgaben.json`, `.korrektur.json`, Vergleich-HTML „KaiScribe x.y.z“), `korrekturen.py` zeigt sie (`v3.35.0`).
    Die Versionsleiste `/uebung-version.js` liefert der Dienst selbst und hängt sie in jede index.html ein – so geht
    das Umschalten auch in alten Bauten ohne eigenes Menü.
11. **Automatisch aktuell**: Hermes-Cron „KaiScribe-Übung auffrischen“ 05:30 + 19:30 (ordifrei; Server-Cron `dca0d148f07b`
    → Werkbank-Lauf am Mac `~/.hermes/scripts/kaiscribe_uebung_auffrischen.sh` im Hauptordner) →
    `vm_uebung.py auffrischen`: Heute live = GitHub-Release „Latest“ (= in der Ordi eingespielt), Morgen = VERSION auf
    `origin/main` bzw. neuerer Tag, dazu 5 ältere Tags; fehlende oder von anderem Commit stammende Bauten werden am Mac
    gebaut (Wegwerf-Arbeitskopie, Vite-Basis `/v/<tag>/`) und hochgeladen, nicht mehr angebotene gelöscht – **ohne
    Neustart** (der Dienst liest `versionen.json` je Anfrage). Danach auf der VM `auffrischen.py`: ist der jüngste Tag
    ≥ 7 Tage alt, wird der jüngste Werktag der letzten 10 Tage mit ≥ 30 fertigen kp/rg-Fällen gespiegelt (`--max 200`,
    CAS nur SELECT); Tage älter als 8 Wochen gehen weg (die neuesten 3 bleiben immer, alte Tage also ≥ 4 Wochen).
    Hat sich die Live-Version geändert, zeigt die offene App „Neue Version verfügbar – neu laden“ (Abfrage alle 5 min).
    **Seit ferien-viele-tage-n1 (Georg 18.12.2026, „viele Tage und Übungsfälle“ für die Weihnachtsferien):** Cron jetzt
    05:45 + 20:45. `auffrischen.py` spiegelt ALLE Werktage ab 01.10.2026 (`K.SPIEGEL_AB`, höchstens 90 Tage zurück) mit
    ≥ 10 fertigen kp/rg-Fällen (`--max 300`): am Abend den heutigen Ordi-Tag zuerst, dann einmal Nachspiegeln von am
    Ordi-Tag gespiegelten Tagen (spät vidiert), dann Lücken, jüngste zuerst – je Lauf höchstens 3 Tage (`--max-tage`),
    CAS nur in der ordifreien Zeit (`K.ordifrei`: Mo–Do ab 20:15, Fr ab 13:30, Wochenende, nachts bis 06:30; ein langer
    Lauf hält bei Ordi-Beginn an). Kleine Tage merkt sich `daten\_ausgelassen.json`, `daten\_spiegel.lock` verhindert
    zwei Spiegel gleichzeitig. Tage ohne Senf-Ablage kommen trotzdem: Vorschlag leer + Hinweis in der Fallkarte
    (`spiegel.OHNE_ABLAGE_HINWEIS`, Tag `ohne_senf_ablage`). **Gelöscht wird bis 01.02.2027 nichts** (`K.AUFRAEUMEN_AB`),
    danach Tage > 120 Tage. Gerüst mit Zeitbudget (`--budget-s`, jüngste zuerst). Paritäts-Gate: die jüngsten 10 Tage
    + 2 ältere reihum (`K.gate_tage`, `paritaet.py --alle-tage` = alle). Grundstock einmal von Hand:
    `auffrischen.py --max-tage 80 --budget-s 250000` (als rakauto, interaktive Aufgabe).
    **Tagesauswahl:** `/api/tage` liefert je Tag `info` (Fälle, kp/rg = wer damals diktierte, Röntgen/Sono/Mammo/DEXA,
    ohne Vorschlag); die Versionsleiste (`uebung_version.js`, in jeder Fassung) beschriftet die Tagesauswahl
    („Mo 23.11.2026 · 150 Fälle · kp 71 · rg 79 · Rö 90 · Sono 30“) und hängt daneben den Filter „Alle Arten / nur
    Röntgen / nur Sono / nur Mammo / nur DEXA“ an (`/api/faelle?art=…`, Wahl im Browser gemerkt). Art je Leistung:
    `K.leistung_art` (Mamma-Sono zählt zu Mammo, Kombis in jeder ihrer Arten).

12. **Gerüst wie in der Ordi** (kaiscribe-uebung-ordi-setting-n1, Georg 08.12.2026: „Die Fälle sollen genauso
    aufbereitet sein wie wir sie in der Ordination bekommen … Das Setting muss gleich sein wie in der Arbeit.“):
    `geruest.py` (VM, eigener Prozess je Fassung) rechnet je Fall und Kürzel mit DEMSELBEN Code wie die Live-EXE
    (`prog\ks` = source_code der eingespielten Fassung, je Version `versionen\<tag>\_ks` – der Dienst liefert `_ks` nie aus):
    Ansicht nach `config.ini` auf X: (KOMPAKT, SENF_ANZEIGE); **kp/Kompakt** = `kompakt.vorschlag` (Senf-Basis,
    Normalgerüst/Titel je CAS-Leistung, IB-Lab-Kette nach Regel-Register, Rho, Vorbefund-Vergleich, Mammo-Vorbefund),
    **rg/Voll** = `ibl_bausteine.geruest` + `anmerkung_absetzen` (IB-Lab-Gerüst vor dem ersten Wort), Senf-Feld nur für
    Kürzel in SENF_ANZEIGE. IB Lab: `X:\IBL-Vorbefunde\<AccNo>_<modul>.json` (vorher suchte der Spiegel `.txt` → nie
    etwas), Vorbefund **mit den aktuellen Abholer-Regeln neu gerechnet** (`C:\RaK\ibl\prog\ibl\vorbefund.py`, nur im
    Speicher, Ablage unberührt); geht das nicht, gilt die Datei (Altfall → wie live nichts im Befund). Vara fällt immer
    weg; alles maskiert wie Vorbefund/Senf. Ergebnis `daten\<tag>\geruest\<version>.json` (prog.json = eingespielt);
    `/api/fall` nimmt die Fassung der Seite (Kopf `X-Uebung-Version`), sonst prog. Nachrechnen: `vm_uebung.py geruest
    [JJJJMMTT]`; `auffrischen` rechnet fehlende/veraltete selbst (Fingerabdruck Code + roh.json). Tage vor 1.3.0 haben
    kein `roh.json` → kein Gerüst, neu spiegeln. Tagauswahl beim Auffrischen: unter den vollen Tagen der mit den meisten
    IB-Lab-Fällen (HIPPO/LAMA/FROG/SQUIRREL) und Senf. Am Handy/PC: Gerüst = erster Vorschlag (Reset), Diktat = Ergänzung.
    Unterschied zur EXE (rg): dort baut ein Diktat auf dem unberührten Gerüst einen neuen Befund + setzt IB Lab wieder
    ein; die Web-App ergänzt das Gerüst (die IB-Lab-Sätze bleiben stehen).

13. **Befund wie in der Ordi** (kaiscribe-uebung-cas-leistungen-n1, Georg 11.12.2026 „das muss so funktionieren wie in
    echt“, ab 3.35.8): Ein neuer Befund (Diktat, „Befund aus Text“) entsteht in der Übung NICHT mit der Web-Kette
    (pipeline.ts kennt keine CAS-Leistungen), sondern mit `pipeline.befund_aus_diktat` der gewählten Fassung im Dienst
    (`befund_kette.py`, `POST /api/befund`): Leistungen im Brücken-Format aus `roh.json`, IB-Lab-Bausteine aus
    `kette.json` (geruest.py), Fehlhör-Liste und Prompt der Fassung. Das Modell ruft der Browser (Runden: Dienst nennt
    die Prompts, Browser schickt die Antworten), der Dienst öffnet weiter keine Verbindung und startet keinen Prozess.
    Bauten vor 3.35.8 rechnen noch mit der Web-Kette. Test: `tests/offline/test_uebung_befund_kette.py`.

14. **Gleich wie in der Ordi – Paritäts-Gate** (kaiscribe-knie-ganzbein-n1, Georg 11.12.2026, Übung 09.12. RH57:
    Knie diktiert → nur „Ganzbeinaufnahme“ oben, nicht fett):
    - **Gerüst-Modus wie die EXE:** Vollansicht, unberührtes IB-Lab-Gerüst im Befundfeld, links noch kein Diktat
      (`uebung.ts nurGeruest` = `RaKScribe._nur_geruest`) → das Diktat baut einen NEUEN Befund mit der Ordi-Kette
      (vorher: Ergänzung ans Gerüst → Knie-Sätze unter dem Ganzbein-Titel, kein Knie-Abschnitt). Nicht diktierte
      Gerüst-Teile bleiben wörtlich (`befundfeld.geruest_erhalten` der Fassung, im Dienst); neue Teile in CAS-Reihenfolge.
      Kompakt (kp) bleibt wie in der EXE Ergänzung des Vorschlags.
    - **Titel fett:** fertiger Befund/Ergänzung/geladener Fall → Ansicht „Formatiert“ (vorher blieb „Bearbeiten“ = „## …“).
    - **Übungsdaten nur mit Brücken-Code:** `spiegel.leistungen_bruecke` hat keinen stillen Rückfall mehr (ohne Brücke,
      Katalog oder Zuordnung → `SPIEGEL FEHLER`, nichts geschrieben); `roh.json` trägt zusätzlich `db_leistungen`
      (nur Kürzel/Tarif-Text/Modalität/Ziffer/Accession) für das Gate. Alte Tage: `vm_uebung.py neu-spiegeln`.
    - **Gate** `paritaet.py` (VM): je Fall aller Tage Text-Diktat aus dem damals vidierten Befund, Modell-Attrappe;
      **Ordi** = Leistungen frisch mit der Brücke aus `db_leistungen` → `cas_leistungen_/cas_kontext_`-Datei →
      `cas_auftrag.Kanal` der Fassung, IB Lab frisch aus der Ablage, Kontext wie `RaKScribe._pipeline_kontext`;
      **Übung** = `Dienst.befund` (roh/kette/haus). Rot bei Abweichung, Lücke (Leistung ohne Abschnitt und ohne
      Prüfzeile), Tag ohne CAS-Rohdaten, Fehler. Ausgabe nur Zähler/RH/Kürzel. **Pflicht:** `vm_uebung.py einspielen`
      prüft das neue Paket VOR dem Einspielen (rot → nichts eingespielt; `--nach-spiegeln` nur bei veralteten Daten:
      einspielen, alle Tage neu, Gate, rot → automatisch `zurueck`); `auffrischen` prüft danach die eingespielte Fassung;
      vor einem EXE-Release `vm_uebung.py paritaet --version <neu>`. Test: `tests/offline/test_uebung_paritaet.py`.
    - **Ausgabe (#834, 17.12.2026):** die Cron-Ausgabe behält nur das Ende → je Block Abweichung/fehlt/Fehler zuerst und
      ungekürzt, Lücken danach (≤ 40); am Ende `PARITAET GRUND n …` mit ALLEM, was ROT macht, direkt vor `PARITAET GESAMT`
      (`vm_uebung.paritaet_zeilen` baut den Block auch für ältere eingespielte Gates und stellt die Lücken-Hinweise nach vorn).
      `--zeige`-Wortunterschiede stehen als `oeffnen-zeige:` und zählen nicht mit. Test: `tests/offline/test_uebung_paritaet_ausgabe.py`.

15. **Reiter „Wortlautliste“** (kaiscribe-wortlaut-training-n1, Georg 20.12.2026: „ein kleines Übungsprogramm, wo man unsere
    Wortlautliste mittels Diktat übt, damit du dir diese merken kannst“ – „Nur Klicks und Diktieren.“): grüner Knopf
    „Wortlautliste“ oben rechts in der Übung → `/wortlaut/` (gleiche Adresse/Anmeldung kp/rg, Einmal-Code statt Kennwort).
    Die bestehende Wortlautliste (Sheet, gleiche Blätter/Reihenfolge, ohne Mammo/DEXA, ohne Original-Varianten) als Tabelle:
    Zeile antippen → Aufnahme läuft sofort → Pause (1,2 s) oder erneutes Tippen stoppt → chirp_3 + Fehlhör-Liste → Befund-
    Kette der live-Fassung (`nur_befund`, Untersuchung je Blatt/Struktur) → Beschreibung, Ergebnis, „fällt weg“ in der Zeile
    (KI-Beschreibungsschritt wie in der Übung, danach nachgezogen). Nächste Zeile antippen = vorige bestätigt (grün).
    Ablage je Kürzel `<B>\wortlaut\<kürzel>.json` (letzter Stand + bis 10 Versuche mit STT-Rohtext; nur Wortlaut).
    **Eigenständiges Modul:** `wortlaut_modul.py` + `wortlaut_liste.json` + eigener Web-Bau (`web_app/wortlaut/`,
    `web_app/src/wortlaut/`); der Dienst kennt es nur über 3 Haken (`WM = None`, wenn die Datei fehlt).
    **Ein/Aus sofort:** Datei `C:\RaK\kaiscribe_uebung\wortlaut_aus.txt` anlegen = aus, löschen = an (je Anfrage gelesen).
    **Entfernen:** die Modul-Dateien löschen + `vm_uebung.py einspielen` (prog wird gespiegelt) – gelernte Regeln bleiben.
    **Lernen:** `python3 tools/wortlaut/training.py nacht` (Hermes-Cron 21:30, lokal): holen → Sheet (neue Spalten
    „Georg bestätigt“ / „Georg-Wortlaut“) → STT-Kandidaten → bei neuen Bestätigungen Auftrag
    `kaiscribe-wortlaut-training-einspielen-<tag>`: `training.py regeln` → `georg_wortlaute.json` (bestätigte Antwort je
    Abschnitt: `beschreibung.georg_antwort` gibt sie für dieselbe Untersuchung + dasselbe Diktat OHNE KI zurück, sonst als
    Ordi-Wortlaut im Prompt) + Soll-Fall `WL-…` + Regel-Register `wortlaut-training-georg` → Gates → Release/Tausch.
    **Ändern per Antippen** (kaiscribe-wortlaut-antippen-n1, Georg 25.12.2026): jede Zeile zeigt „Sag z. B.: <fertiger Satz>“
    (`tools/wortlaut/beispiele.py`); fehlt Grad/Seite im Diktat → „nochmal antippen“ (keine Regel, nichts gelöscht). Normalsatz
    antippen = bleibt ↔ fällt weg, Beschreibungs-/Ergebnissatz antippen = nur diesen neu sprechen (`POST /api/wortlaut/aendern`,
    `kette`/`wahl`/`saetze` in der Ablage). Bestätigt → `regel` in `georg_wortlaute.json`, angewendet von
    `source_code/wortlaut_regeln.py` (gleiche Untersuchung + Diagnose, jeder Grad/jede Seite; Schalter
    `nur_befund_regeln.json` → `wortlaut_antippen`, nur rg). Test: `tests/offline/test_wortlaut_antippen.py`.
    Neue Liste aus dem Sheet: `python3 tools/wortlaut/training.py liste`. Tests: `tests/offline/test_wortlaut_modul.py`,
    `web_app/wortlaut_test.mjs`, Browser-Probe `/usr/bin/python3 tools/uebung/e2e_wortlaut_web.py [--handy]` (kp) und `e2e_alle_befunde_web.py [--handy]` (rg).

## Merkmal-Auswahl bei der Brust-Auffälligkeit (kaiscribe-birads-auswahl-n1, Georg 28.12.2026)

Mammographie/Mammasonographie, nur rg: Auswahlzeile unter dem diktierten Satz, Knopf „BI-RADS ein/aus“ (`birads_auswahl_an.json`,
je Kürzel, Startwert ein). Rechnet `source_code/birads_auswahl.py`, Schalter `nur_befund_regeln.json` → `birads_auswahl`.
**Die Merkmale stehen aus Rechtsgründen nie im Repo**, nur in `C:\RaK\kaiscribe_uebung\daten\birads_auswahl.json` (Erzeuger und Sicherung
am Hetzner `~/.hermes/work/birads_auswahl/`: `bauen.py`, `probe.py`, `fuzz.py`). Aufbau der Datei: Kopf von `birads_auswahl.py`. Fehlt
sie, ist die Funktion aus. Der Dienst liest sie bei Änderung neu, ohne Neustart. Tests: `tests/offline/test_birads_auswahl.py`,
`web_app/birads_auswahl_test.mjs`, Browser-Probe `/usr/bin/python3 tools/uebung/e2e_birads.py [--bilder DIR]` (PC + Handy, erfundene Merkmale).
Seit kaiscribe-birads-auswahl-n2 (Georg 31.12.2026): Auslöser auch Herdläsion, Formation, knotige Struktur, Verschattung, Tumor, Papillom,
Lipom, Distorsion u. a. (`_WORT`), Karzinom nur mit Maß/Uhrzeit und nie aus der Vorgeschichte; Hörfehler „Herdlesion“ nur bei Brust;
Merkmal „Verlauf“ (`"vorn": true`) steht in der Merkmal-Datei, ohne neue Datei fehlt es nur in der Auswahl.

**Befund aus der Vidierliste ändern** (kaiscribe-nachdiktat-vidierliste-n1, Georg 29.12.2026, nur rg): `source_code/nachdiktat.py`, `/api/bestand`
liefert den geschriebenen Text (Beispielfall: roh.json „bestand“, sonst die eigene Abgabe samt Korrektur). Beispieltag:
`nachdiktat_beispiele.py --ziel <Ordner> --tag JJJJMMTT` (fünf erfundene Fälle, vorhandene Tage bleiben unberührt). Rückweg:
`nur_befund_regeln.json` → `nachdiktat.uebung` leeren. Test `tests/offline/test_nachdiktat.py`, Soll-Fälle mit Regel `nachdiktat-vidierliste`.
Grad im Ergebnis per Diktat geändert → Beschreibung im Befund folgt (kaiscribe-nachdiktat-grad-n1, Georg 02.01.2027): `source_code/nd_grad.py`,
Schalter `nachdiktat_grad` (Übung und Ordi rg), Test `tests/offline/test_nachdiktat_grad.py`, Soll-Fälle `ND-GRAD-…`. Von Hand getippt: nur Hinweis.

**Brustfälle beim Öffnen** (kaiscribe-uebung-mamma-geruest-oeffnen-n1, Georg 29.12.2026): In „Nur Befund“ gelten bei Brustfällen die Schalter
des angemeldeten Arztes, nicht die des damaligen (`Fassung.mammo_sicht`, wie `geruest.py`). `/api/live` (klassische Ansicht) meldet bei
Brustfällen weiter „kein Gerüst“ (409), das ist gewollt: „Nur Befund“ nimmt `/api/nurbefund`. Test `tests/offline/test_uebung_mamma_oeffnen.py`;
Zählung über alle Tage, nur lesend, nur Zahlen: `mamma_zaehlung.py --basis <B> --version <V>`.

## Harte Sperre (Code, keine Einstellung)

- Web: `sperreEinrichten()` vor dem ersten Render – Zwischenablage, sendBeacon, WebSocket, window.open und jedes
  fetch/XHR-Ziel außer STT/Befund-KI/Drive-Schlüssel/Übungsdienst werden abgefangen und gezählt (`uebung_test.mjs`).
- Dienst: seit birads-auswahl-n1 `POST /api/birads` (Knopf je Kürzel), seit n2 `POST /api/korrektur` und seit versionen-n1 `GET/POST /api/version` (Wahl je Kürzel) (schreibt nur neben die eigene Abgabe; Test kennt die
  vollständige Endpunkt-Liste). Keine ausgehende Verbindung, kein Unterprozess, kein CAS/Brücke/Roboter/Plaza/ELGA/SpeechMagic-Import
  (`tests/offline/test_uebung.py`, 0 Aufrufe abgefangen). Der Spiegel lässt nur `SET TRANSACTION READ ONLY` + SELECT +
  ROLLBACK zu.
- STT-Deckel der Übung: 60 min/Tag je Kürzel (Aufnahme ×2 gebucht: Live-Anzeige + chirp_3), an Ordi-Tagen vor 17:00
  zusammen höchstens 20 min. Das Live-Kontingent der Ordi bleibt unberührt.

## Bedienung (Mac)

```
python3 tools/uebung/vm_uebung.py lage|beleg|start|aus
python3 tools/uebung/vm_uebung.py einspielen [--konten]      # Web bauen, Paket hoch, Aufgabe + serve
python3 tools/uebung/vm_uebung.py spiegeln 20261123          # Tag spiegeln (CAS nur lesen)
/usr/bin/python3 tools/uebung/e2e_uebung_web.py --probe      # Browser-Probe lokal, ohne Geld
```
`python3 tools/uebung/vm_uebung.py korrekturen --seit 20261127`   # Korrekturen (nur lesen, anonym)
`python3 tools/uebung/vm_uebung.py auffrischen [--trocken] [--ohne-spiegel]`   # Versionen bauen/hochladen + junger Tag
`python3 tools/uebung/vm_uebung.py einspielen` baut seit versionen-n1 fehlende Versionen gleich mit (`--ohne-versionen`: nicht)
`python3 tools/uebung/vm_uebung.py zurueck`   # voriges Paket (vor dem letzten einspielen) zurück + Neustart
`python3 tools/uebung/vm_uebung.py geruest [JJJJMMTT]`   # Gerüst wie in der Ordi neu rechnen (alle Tage × Versionen)
`python3 tools/uebung/vm_uebung.py paritaet [--version X.Y.Z] [--tag JJJJMMTT]`   # Paritäts-Gate Ordi ↔ Übung (nur lesen)
`python3 tools/uebung/vm_uebung.py neu-spiegeln`   # alle vorhandenen Tage mit dem Brücken-Code neu erzeugen (CAS nur SELECT)
`/usr/bin/python3 tools/uebung/e2e_uebung_web.py --probe --handy`   # iPhone-Größe (390×844, Touch), lokal ohne Geld

Rückweg: `vm_uebung.py zurueck` (voriges Paket) bzw. `vm_uebung.py aus` (Aufgabe aus, `tailscale serve --https=8555 off`). Live-Betrieb (EXE, Brücke, Roboter) ist
nicht berührt.
