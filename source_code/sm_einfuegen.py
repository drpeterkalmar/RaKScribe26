"""Senf + auffällige IB-Lab-Sätze automatisch ins SpeechMagic-Diktatfenster (senf-ibl-speechmagic-paste-n1, Peter
21.11.2026) — Logik ohne Tk/Windows importierbar und testbar; Win32 nur in den Klassen Win32/Ablage (ctypes; seit sm-waechter-eingefroren-n1 ohne win32clipboard).

Peter 21.11.2026: „um unnötige klicks zu ersparen kopier gleich den senf ins speechmagic Fenster. Du kannst auch
pathologische ibl Befunde (zB pes planus usw) ins speechmagic pasten“. Das ändert bewusst seine Regel vom 19./20.11.
(„Senf nie automatisch in Diktat/Befund“) — aber NUR für das SpeechMagic-Fenster und nur für die Kürzel aus SM_SENF /
SM_IBL (Standard kp). Das Senf-Feld im KaiScribe-Fenster (senf_anzeige.py) bleibt, wie es ist; der KaiScribe-Diktatweg
(Brücke, EOL-Datei) bekommt den Senf weiterhin nie.

Ablauf (eigener Hintergrund-Thread, Takt 0,5 s, blockiert die Oberfläche nie):
  1. Erkennen: sichtbares Fenster „CASOnline Diktat … User: <kz>“ eines Prozesses CASSpeechMagic.exe (belegt in der
     Teststrecke hermi-n8b). Die Diktatnummer steht nur in der Befehlszeile, mit der CAS den Prozess startet:
     „CASSpeechMagic.exe -p <PatId> -d <JJJJMMTT> -n <nnn> -u <kz> -h … -a i“ → Nr = -d + -n dreistellig (wie die Brücke).
     Läuft schon ein CASSpeechMagic, übernimmt er das Diktat und der neue Prozess endet sofort — darum gilt eine
     Befehlszeile nur, wenn ihr Prozess höchstens START_FENSTER_S vor dem Fenster entstanden ist und das Kürzel zum
     Fenstertitel passt. Unklar → für dieses Fenster nichts (lieber nichts als ins falsche Diktat).
  2. Inhalt: Senf aus der Ablage der VM (senf_anzeige.lesen, Ordner + Zwilling, jüngstes Ergebnis gewinnt; nachladen
     alle 15 s, höchstens 10 min) — nur Status „fertig“, die Zeile(n) der Ablage ohne Mess-/JSON-Zeilen, BEFUNDTAUGLICH
     (Nachtrag Peter 21.11. 21:13: ohne „RH xx · Untersuchung ·“), davor nur die kurze Marke „[SENF] “; unauffällig nur
     „[SENF] unauffällig“. Übernehmen = Marken weg: Taste SM_UEBERNEHMEN_TASTE (Standard Strg+Alt+S) entfernt NUR die
     Marken im offenen Diktat (EM_SETSEL + WM_CLEAR, gegengelesen), danach ergänzt Peter frei. IB Lab aus der Ablage des Abholers (X:\\IBL-Vorbefunde\\<Nr><Ziffer>_<modul>.json, dieselbe
     Datei wie Brücke/Formatierer) → ibl_bausteine.auffaellige_zeilen: genau die pathologischen Sätze/Ergebnispunkte, die
     KaiScribe im eigenen Befund einsetzt und markiert — wörtlich, nie umformuliert; Normalbefunde/„kein Text“ ergeben nichts.
  3. Einfügen nur, wenn gerade NICHT aufgenommen wird (Windows-Mikrofonanzeige: keine App nutzt das Mikrofon; unbekannt
     → warten). Text ans ENDE des Diktats (WM_PASTE an das Textfeld, ohne Fokuswechsel), Cursor/Markierung des Arztes
     danach genau wie vorher, Zwischenablage danach zurück. Jeder Text höchstens EINMAL je Diktatnummer (Merker lokal +
     auf X:, vor dem Einfügen geschrieben; steht der Text schon im Fenster, wird nur gemerkt). Jeder Fehler → nichts.
     kaiscribe-sm-einfuegen-wiederholen-n1 (24.11.2026): SpeechMagic lädt das Diktat erst nach dem Fenster und
     überschreibt ein zu frühes Einfügen → jedes Einfügen erst bei RUHIGEM Feld (Fenster ≥ 2 s alt, zwei Lesungen ≥ 1 s
     gleich), 3 s danach Kontrolle; nachweislich nicht (mehr) im Text → Merker zurück, bis zu 3 Versuche im Abstand von
     2 s, sonst beim nächsten Öffnen. Wiederöffnen nach „[SENF]-Marke steht noch drin“ und der Senf fehlt → erneut.
     kaiscribe-sm-senf-diktatpause-n1 (24.11.2026, Georg RH 126): CASSpeechMagic belegt das Mikrofon schon beim Öffnen
     des Fensters und bis zum Schließen – die Windows-Mikrofonanzeige meldet damit IMMER „aktiv“, 3.26.1 fügte nie ein.
     Pause jetzt über den SPRACHPEGEL: Core-Audio-Peak der Aufnahme-Sitzung(en) von CASSpeechMagic (alle aktiven
     Aufnahmegeräte). Einfügen nur, wenn ≥ PAUSE_S kein Pegel ≥ PEGEL_STILL UND das Textfeld ≥ RUHE_GLEICH_S unverändert
     (Erkennung fertig). Pegel nicht messbar → nie. Die Mikrofonanzeige zählt nur noch für FREMDE Apps (dann warten).
     sm-pause-pegel-rg-n1 (15.12.2026): Schwelle einstellbar (config.ini PEGEL_STILL, je Kürzel PEGEL_STILL_<kürzel>, alle
     30 s neu gelesen) und adaptiv: still = Peak < max(Schwelle, Rauschboden × 1,6), höchstens 0,06; Rauschboden =
     20.-Perzentil der Peaks der letzten 10 s dieses Diktats. Log nennt Schwelle und Rauschboden.
  4. Sicherheitsnetz (nur wegen der Marke, nie wegen des Inhalts): Schließt das Diktatfenster, während noch eine
     „[SENF“-Marke drinsteht → deutliche Warnung im
     KaiScribe-Fenster + Merker „senf_offen“ (für eine spätere Prüfung der Vidierliste). KaiScribe ändert den Brief nie.
Schalter: SM_SENF / SM_IBL in config.ini (Kürzel, Standard kp, „aus“ = niemand) und zentral die Freigabe
SM_FREIGABE_DATEI im Brücken-Ordner auf X: (fehlt = AUS, Release-Regel Georg: erst nach dem Lauf an 451898) sowie der
Notschalter SM_AUS_DATEI (liegt = AUS). Netz: alles bleibt in der Ordination, an keine KI geht etwas.
senf-je-untersuchung-n1 (Peter 30.11.2026, KaiScribe 3.33.7): Senf je Untersuchung ein eigener Block (Titel, „Befund: …“,
„Ergebnis: …“, unauffällig als eine Zeile „Becken: unauffällig“) und – Nachtrag 2 – statt „[SENF] “ vor jeder Zeile EIN
Rahmen „————Senf————“ … „————Senf Ende————“ (SM_SENF_RAHMEN = minus → „----- Senf -----“). Der Rahmen übernimmt alle
Aufgaben der Marke: Übernehmen löscht genau die zwei Rahmenzeilen, Warnung beim Schließen, Wiedererkennen; später
nachkommende Senf-Zeilen kommen VOR die Endzeile (Win32.einfuegen_vor), nie ein zweiter Rahmen. „[SENF]“ (Altformat)
wird weiter erkannt und übernommen.
senf-rahmen-ohne-wort-n1 (Peter 17.12.2026, „die Bindestriche reichen“): Rahmen ohne Wort – Anfang „————————————“,
Ende „——— ——— ———“ (minus: „------------“ / „--- --- ---“), nur als exakte ganze Zeile erkannt; kein „Senf“ mehr im
eingefügten Text (senf_anzeige.ohne_senf_wort, auch für Texte der VM). Alte Rahmen mit Wort weiter erkannt/übernommen.
sm-waechter-nicht-eingefuegt-n1 (01.12.2026): „NICHT eingefügt (nicht im Text)“ bei ruhigem Feld war zufällig je
Versuch (Inhalt egal, derselbe Text klappte 2–10 s später) → Win32.einfuegen wartet auf eine freie Zwischenablage,
prüft die Wirkung am Fenstertext und schickt WM_PASTE bis zu 4× (Grund im Log: belegt von <exe> / schreibgeschützt /
ohne Wirkung); schreibgeschütztes Feld zählt nicht als Versuch. Bis zu VERSUCHE Versuche mit wachsendem Abstand;
Nachkontrolle auch nach 10 s und 30 s – ist der Senf dann ganz weg und der Text wieder genau wie vor dem Einfügen
(SpeechMagic hat neu geladen), kommt er erneut; sonst (Arzt hat bearbeitet/gelöscht) nie.
sm-waechter-haenger-n1 (03.12.2026, RH030 09:19:09): Der Wächter in Peters Sitzung blieb nach „füge ein“ für den Rest
des Tages stehen – der Merker auf X: war um 09:19:09 schon geschrieben, also hing er IM Einfügen. Dort blockieren nur die
Zwischenablage-Aufrufe ohne Frist: GetClipboardData (verzögerte Bereitstellung → WM_RENDERFORMAT an das Programm, dem die
Zwischenablage gehört) und EmptyClipboard (WM_DESTROYCLIPBOARD an dasselbe Programm). Antwortet es nicht, wartet Windows
ewig – und der hängende Thread hält die Zwischenablage offen. Jetzt: (1) vor dem Anfassen der Zwischenablage wird ihr
Besitzer/Betrachter mit WM_NULL (SendMessageTimeout 1 s) angepingt, antwortet er nicht → Fehlschlag mit Grund, später
erneut; (2) jedes Einfügen läuft in einem eigenen Arbeits-Thread mit harter Frist EINFUEGEN_FRIST_S – hängt er, gilt der
Versuch als abgebrochen (nichts im Text → Merker zurück), der Wächter-Prozess startet neu (Nachfolger, Mutex frei,
offene Diktate per Übergabe-Datei), damit die Zwischenablage frei wird; (3) Herzschlag: steht der Takt länger als
HERZ_FRIST_S, Log „Wächter hing seit …, Neustart“ und Neustart. Nie doppelt: der Merker bleibt, der Nachfolger prüft
den Text vor jedem Einfügen.
ordifrei-0508-kaiscribe-699 (Kanban #699, Live 04.12.: 23× rg „Diktatnummer unklar – nichts eingefügt“, alle 0–1 s nach
„Diktat geschlossen“, Fenster danach 11–63 s offen = echte Diktate ohne Senf): der Arzt wechselt direkt aus einem offenen
Diktat ins nächste. Die Startwache lief im Takt-Thread und stand, solange der Takt beim offenen Diktat arbeitete
(Fenstertitel/Text per SendMessageTimeout an das gerade umschaltende SpeechMagic, Pegel, Ablage auf X:) → der kurze
Startprozess war schon wieder weg. Jetzt: (1) Startwache als eigener Thread alle STARTWACHE_EIGEN_S, unabhängig vom Takt;
(2) Befehlszeile eines ganz jungen Prozesses, die noch nicht lesbar war, wird nachgelesen; (3) Fenster ohne Nummer werden
NACHTRAG_S lang weiter gegen die erfassten Startprozesse geprüft (nur solche, die VOR dem Fenster entstanden, Kürzel passt,
noch keinem Fenster gegeben) → Log „Nummer nachträglich bestimmt“, dann normal einfügen. Erst danach „Diktatnummer unklar –
nichts eingefügt (<Diagnose>)“ (wie bisher: lieber nichts als ins falsche Diktat); die Diagnose nennt den letzten erfassten
Startprozess des Kürzels (wie lange vor dem Fenster, schon vergeben?), Startprozesse ohne lesbare Befehlszeile und den
längsten Takt kurz vor dem Fenster – damit ein verbleibender Fall am Log erklärbar ist (am Büro-PC war er am 05.12. auch
mit 3.33.17 nicht nachstellbar: Startprozess 103–216 ms, Fenster 0,4–0,7 s danach, jedes Mal erkannt). Die Befehlszeile des residenten CASSpeechMagic bleibt
ausgeschlossen – sie trägt die Nummer seines ERSTEN Diktats (belegt 21.11., L1: „-n 35“ beim Diktat 036).
sm-waechter-eingefroren-n1 (09.12.2026, RH030 08:47:38): Der Wächter an Peters PC war nach „füge ein“ still WEG (Taskmanager
leer, keine Log-Zeile, kein Traceback, Lebenszeichen stand) – ein nativer Absturz im Einfüge-Schritt, gegen den keine Frist im
selben Prozess hilft. Verdacht am Code (pywin32 312, win32clipboardmodule.cpp): _clip_sichern las JEDES Format der
Zwischenablage über win32clipboard.GetClipboardData – Text liest es bis zur ersten Null (PyUnicode_FromWideChar(.., -1),
fehlt sie, liest es über das Ende des Speicherblocks hinaus), CF_HDROP über DragQueryFile, private/GDI-Formate (0x200–0x3FF)
per GlobalLock auf Griffe, die gar kein Speicher sind. Jetzt: Zwischenablage im Wächter nur noch über ctypes (Ablage) mit
vollständigen argtypes/restype (64-bit-Griffe), Daten genau GlobalSize Bytes kopiert (nie über das Ende), nur
Speicher-Formate gesichert (GDI/privat/Owner-Display ausgelassen), Größe begrenzt; nach erfolgreichem SetClipboardData
gehört der Speicher Windows (nie freigeben), bei Fehlschlag wird er freigegeben. Dazu: Absturz-Protokoll (absturz.py,
faulthandler), Wachhund von außen (wachhund.py) und ein Merker mit „unbestätigt“ (Einfügen ohne Abschluss → beim
nächsten Öffnen erneut, außer der Senf-Rahmen steht schon im Text).
sm-diktatnummer-unklar-n2 (#699, Live 09.12. kp 16×, 10.12. kp 17× „unklar“, 0× nachträglich; 12× „kein Startprozess“,
sonst „schon vergeben“ = der Startprozess des VORIGEN Diktats): Das Fenster ohne Nummer kommt 0–1 s nach unserem „Diktat
geschlossen“, im selben CASSpeechMagic-Prozess, ohne Startprozess – und die .srd des vorigen Diktats entsteht in M:\\Diktate
erst, wenn das LETZTE Fenster dieser Kette zugeht (13 Ketten an beiden Tagen geprüft, 1–4 Fenster je Kette). SpeechMagic
zeigt also dasselbe Diktat weiter, nur in einem neuen Fenster bzw. mit neuem Titel. Jetzt „Fortsetzung“: neues Fenster
ohne Startprozess höchstens FOLGE_S vor/nach dem Ende einer Sitzung, gleicher Prozess, gleiches Kürzel, kein
CASSpeechMagic-Startprozess seit kurz vor dem Ende, und der ganze Text der vorigen Sitzung (≥ FOLGE_MIN_ZEICHEN) steht auf
zwei Lesungen ≥ FOLGE_BELEG_S auseinander im neuen Fenster; bei anderem Titel muss zusätzlich eine von KaiScribe eingefügte
Zeile (Senf-Rahmen/Senf/IB Lab) darin stehen → dieselbe Sitzung (Nummer, Merker, Zustand) wird im neuen Fenster weiter
bedient (nie doppelt: Merker + Textprüfung wie bisher). Kurze Fenster, die vor dem Beleg zugehen, aber denselben Text
zeigten, sind „Fortsetzung … nichts zu tun“ statt „unklar“. Die rote Warnung „Senf-Rahmen steht noch drin“ kommt erst,
wenn keine Fortsetzung folgt (sonst kam sie bei jedem Fensterwechsel). Ohne Beleg wie bisher „Diktatnummer unklar“, die
Diagnose nennt dann „gleicher Prozess wie <Nr> (Grund)“.
sm-diktatnummer-unklar-n3 (#699, Live 14.12.: kp 2×, rg 16× „unklar“, 0× Fortsetzung; 14× „Text anders“, 4× zweites Fenster
derselben Kette ohne Kandidat; alle 18 dasselbe Diktat, die .srd der Vorgänger-Nummer entstand erst danach): Beleg gelockert –
ganzer Text wörtlich ODER der Text ohne KaiScribe-Zeilen (Senf-Rahmen samt Inhalt, eingefügte Senf-/IB-Lab-Zeilen, Marken)
wörtlich ODER davon ≥ FOLGE_ANTEIL der Wörter in gleicher Reihenfolge; Prozess, Kürzel, Startprozess-Sperre und FOLGE_S
bleiben. Bei „Text anders“ nennt das Log nur Zahlen (Längen, gemeinsamer Anfang, Wort-Anteile, Rahmen alt/neu, Anfangsstück),
nie Text; das Textfeld wird nach jedem Fehlbeleg neu gesucht. Ein „unklar“-Fenster im selben Prozess ohne Startprozess hält
die Vorgänger-Sitzung als Kandidat fürs nächste Fenster (Beleg gegen IHREN Text); die Warnung kommt dabei wie bisher.
sm-diktatnummer-unklar-n4 (#699, Live 15.12.: kp 4× „unklar“, 2× Text der vorigen Sitzung GANZ aus KaiScribe-Zeilen, weil kp den
Senf als Befund übernimmt): vierter Beleg-Weg, nur wenn der Text ohne KaiScribe-Zeilen < FOLGE_MIN_ZEICHEN hat – eigene
Senf-/IB-Lab-Zeilen der Sitzung (keine Titel/Floskeln/Abgleich-Bausteine) zu ≥ FOLGE_EIGEN_ANTEIL wörtlich im neuen Fenster
(zusammen ≥ FOLGE_MIN_ZEICHEN), oder ≥ 1 davon + ganzer Text ≥ FOLGE_GANZ_ANTEIL in Reihenfolge. Diagnose zusätzlich „eigene
Zeilen alt N / davon in neu M“.
sm-diktatnummer-unklar-n5 (#699, Live 17.12.: kp 8× „unklar“, alle das LETZTE Fenster desselben Diktats – die .srd der
Vorgänger-Nummer entstand in der Sekunde, in der das Fenster zuging): (A) der eigene-Zeilen-Weg gilt auch, wenn der Arzt dazu
diktiert hat; (B) „Rahmen weg, Text sonst gleich“ (Text ohne Rahmenzeilen ≥ 200 Zeichen und ≥ 95 % in Reihenfolge, der
Rahmen-Inhalt = Senf dieses Patienten ebenso); (C) .srd beim Schließen: ein „unklar“-Fenster mit Kandidat (gleicher Prozess, kein
Startprozess) schreibt seine Zeile erst beim Zugehen; entsteht bzw. ändert sich dann binnen SRD_FRIST_S die .srd der
Kandidat-Nummer in M:\\Diktate (verglichen mit der Lesung, als das Fenster offen war), heißt es „Fenster ohne Nummer war das
letzte Fenster von <Nr> (.srd beim Schließen)“ statt „unklar“ (frühere Fenster derselben Kette: „war ein früheres Fenster“).
Nie einfügen auf Grund der .srd; offener Senf bleibt im Merker und kommt beim nächsten Öffnen. M: nicht lesbar → wie bisher.
birads-vorbelegen-sm-n1 (Peter 17.12.2026: „ACR und BI-RADS aus dem Mammabefund ins CAS-BI-RADS-Fenster – spart gute
28.000 Mausklicks im Jahr“): Nach SpeechMagic öffnet CAS das BI-RADS-Fenster („Mammo First“) direkt nach dem Diktat; die .srd
entsteht erst, wenn die Kette zugeht (Median 9 min NACH dem Ok). Den Text kennt in dem Moment nur das SpeechMagic-Fenster –
und damit dieser Wächter. Beim Schließen einer Sitzung mit Nummer (_ende) legt er den letzten gelesenen Text samt eigener
Zeilen ab (%LOCALAPPDATA%\\RaKScribe\\speechmagic\\sm_text\\<Nr>.json, lokal, 2 Tage) und startet – nur bei Mammo-Bezug im
Text – losgelöst „pythonw C:\\KaiScribe\\Py\\diktat\\ris-mods\\bruecke\\birads_vorbelegen.py --sm <json>“ (BIRADS_SKRIPT:
die LOKALE Quellbetrieb-Kopie der Brücke – nur dort liegt bruecke.ini; die X:-Paketkopie hat keine). Alles Weitere
(Schalter birads_vorbelegen.txt je Kürzel, Auswertung, Knöpfe) macht die Brücke; fehlt Python oder das Skript → nichts.
Nie blockierend (eigener Thread), jeder Fehler nur ins Log. Kein Text ins Log.
Tests: tests/offline/test_sm_einfuegen.py (Teil 5: sm-waechter-nicht-eingefuegt-n1), test_senf_je_untersuchung.py,
test_sm_waechter_haenger.py (Teil 6: Frist, Herzschlag, Übergabe), test_sm_nummer_nachtrag.py (#699),
test_sm_fortsetzung.py (sm-diktatnummer-unklar-n2), test_sm_fortsetzung_n3.py, test_sm_fortsetzung_n4.py,
test_sm_fortsetzung_n5.py
"""
import bisect
import hashlib
import json
import os
import re
import sys
import threading
import time
import traceback

import ibl_bausteine as _ibl
import rho_auto as _ra
import senf_anzeige as _senf
import senf_aufbau as _aufbau
import umzug as _umzug

SM_STANDARD = ("kp",)
# birads-vorbelegen-sm-n1: Text-Ablage beim Schließen + Start der BI-RADS-Vorbelegung der Brücke (ris-mods)
SM_TEXT_ORDNER = "sm_text"
SM_TEXT_TAGE = 2
BIRADS_PYTHON = ("C:\\" + _umzug.NAME + "\\Py\\python\\pythonw.exe",       # Quellbetrieb der Brücke (quellstart)
                 "C:\\" + _umzug.ALT + "-Py\\python\\pythonw.exe")      # bis 2.5.26
BIRADS_SKRIPT = ("C:\\" + _umzug.NAME + "\\Py\\diktat\\ris-mods\\bruecke\\birads_vorbelegen.py",   # lokal, mit bruecke.ini
                 "C:\\" + _umzug.ALT + "-Py\\diktat\\ris-mods\\bruecke\\birads_vorbelegen.py")
BIRADS_MAMMO = re.compile(r"mamm|bi[\s-]?rads|\bacr\b", re.I)
EXE_NAME = "casspeechmagic.exe"
MARKE = "[SENF"            # Sicherheitsnetz: jede noch stehende Marke (auch angefangene) zählt
MARKE_KURZ = "[SENF]"      # Nachtrag Peter 21.11. 21:13: nur diese kurze Marke vor dem befundtauglichen Text
SENF_FOLGE = "[SENF] "
UEBERNEHMEN_TASTE_STANDARD = "ctrl+alt+s"   # „Übernehmen“: entfernt nur die Marken im offenen Diktat
UEBERNEHMEN_DATEI = "sm_uebernehmen.txt"     # Auslöser für Tests/Fernwartung (lokaler Ordner, wird sofort gelöscht)
SENF_UNAUFFAELLIG = "[SENF] unauffällig"           # Altformat (bis 3.33.6) – weiter erkannt
SENF_NICHT_BEURTEILBAR = "[SENF] nicht beurteilbar"
# senf-je-untersuchung-n1 Nachtrag 2 (Peter 30.11.2026: „Zu oft ‚Senf‘ 😄 stattdessen bitte ‚————Senf————‘ darunter den
# Senf und dann so etwas wie ‚——-Senf ende——‘“): EIN Rahmen je Diktat statt „[SENF] “ vor jeder Zeile. Die Rahmenzeilen
# übernehmen alle Aufgaben der Marke (Übernehmen entfernt genau sie, Warnung beim Schließen/Vidieren, Wiedererkennen).
# Rückfall „minus“ (config SM_SENF_RAHMEN), falls der Gedankenstrich in SpeechMagic/CAS verstümmelt ankommt.
# senf-rahmen-ohne-wort-n1 (Peter 17.12.2026: „Bitte zukünftig im Befund das Wort Senf nicht mehr verwenden, die
# Bindestriche reichen.“): Anfang und Ende nur noch Strichzeilen ohne Wort – Anfang durchgezogen (12 Striche), Ende
# gestrichelt (3 × 3 Striche). Keine der Zeilen steckt in der anderen (Suche im Fenster/in der Datenbank eindeutig).
# Erkannt wird nur die EXAKTE Zeile (ist_rahmen, hat_senf, marken_entfernen/einfuegen_vor mit Zeilengrenze) – ein
# gewöhnlicher Gedanken- oder Bindestrich im Befund zählt nie. Der Nachtrag-Block beginnt mit derselben Anfangszeile.
RAHMEN_ARTEN = {"strich": ("—" * 12, "——— ——— ———"),
                "minus": ("-" * 12, "--- --- ---")}
RAHMEN_STANDARD = "strich"
# kaiscribe-sm-becken-n1 Nachtrag 3 (Peter 15.12.2026, RH 164): passt ein später Nachtrag (v2) nicht mehr in den ersten
# Rahmen (Text weicht ab / Rahmen weg), kommt er als eigener Block ans Ende – nie still verworfen
RAHMEN_NACHTRAG = {art: paar[0] for art, paar in RAHMEN_ARTEN.items()}
# Altformat (KaiScribe 3.33.7 – 3.35.39) mit dem Wort: in offenen/alten Diktaten weiter erkennen, übernehmen, warnen
RAHMEN_ALT = {"strich": ("————Senf————", "————Senf Ende————"),
              "minus": ("----- Senf -----", "----- Senf Ende -----")}
RAHMEN_NACHTRAG_ALT = {"strich": "————Senf (Nachtrag)————", "minus": "----- Senf (Nachtrag) -----"}
RAHMEN_ZEILEN = tuple(dict.fromkeys(tuple(z for paar in RAHMEN_ARTEN.values() for z in paar)
                                    + tuple(RAHMEN_NACHTRAG.values())
                                    + tuple(z for paar in RAHMEN_ALT.values() for z in paar)
                                    + tuple(RAHMEN_NACHTRAG_ALT.values())))
RAHMEN_ENDEN = tuple(paar[1] for paar in RAHMEN_ARTEN.values()) + tuple(paar[1] for paar in RAHMEN_ALT.values())
RAHMEN_NUR_STRICH = tuple(z for z in RAHMEN_ZEILEN if not re.search(r"\w", z))   # neue Zeilen: nur ganze Zeile zählt
TAKT_S = 0.5
STARTWACHE_S = 0.05        # live 21.11.: der Startprozess beim residenten CASSpeechMagic lebt < 0,5 s → nur die
                           # Prozessliste (Toolhelp) alle 50 ms, Befehlszeile nur für NEUE CASSpeechMagic-PIDs
START_FENSTER_S = 60        # Befehlszeile gilt nur, wenn ihr Prozess so kurz vor dem Fenster entstand
# ordifrei-0508-kaiscribe-699 (Live 04.12.: 23× rg „Diktatnummer unklar“, jedes Mal 0–1 s nach „Diktat geschlossen“ =
# Wechsel direkt aus einem offenen Diktat ins nächste): die Startwache lief bisher IM Takt-Thread – während ein Diktat
# offen ist, steht der Takt bei Pegel/Fenstertext/Ablage (SendMessageTimeout an das gerade beschäftigte SpeechMagic bis
# 0,5–2 s) und verpasst den kurzlebigen Startprozess. Jetzt eigener Thread; dazu Nachlesen und Nachfrist:
STARTWACHE_EIGEN_S = 0.025  # eigener Startwache-Thread: so oft die Prozessliste (nur neue PIDs werden geöffnet)
START_NACHLESEN_S = 3.0     # Befehlszeile eines so jungen Prozesses noch nicht lesbar/ohne -d/-n → erneut lesen
NACHTRAG_S = 8.0            # Fenster ohne Nummer: so lange nach dem Erscheinen erneut nach seinem Startprozess suchen
TAKT_LANG_S = 0.3           # Takte ab dieser Dauer werden gemerkt (Diagnose „Diktatnummer unklar … Takt bis n s“)
NACHTRAG_NACH_S = 0.1       # … der Startprozess muss VOR dem Fenster entstanden sein (Uhr-Spielraum)
# sm-diktatnummer-unklar-n2 (#699, Live 09./10.12.: kp 16×/17× „unklar“, 0× nachträglich): das Fenster ohne Nummer ist
# DASSELBE Diktat – SpeechMagic zeigt es im laufenden Diktat in einem neuen Fenster bzw. mit neuem Titel (0–1 s nach
# unserem „Diktat geschlossen“, gleicher Prozess, kein Startprozess); die .srd des vorigen Diktats entsteht erst, wenn das
# letzte Fenster der Kette zugeht (M:\Diktate, 13 Ketten geprüft). Fortsetzung nur mit Beleg:
FOLGE_S = 2.0               # neues Fenster höchstens so lange vor/nach dem Ende der vorigen Sitzung (gleicher Prozess/Kürzel)
FOLGE_START_VOR_S = 2.0     # irgendein CASSpeechMagic-Startprozess ab so lange vor dem Ende → nie Fortsetzung (CAS öffnet)
FOLGE_MIN_ZEICHEN = 40      # Text der vorigen Sitzung muss so viele Zeichen (ohne Leerraum) haben, sonst kein Beleg
FOLGE_BELEG_S = 1.0         # Text-Beleg auf zwei Lesungen, die so weit auseinander liegen (Laden/Umschalten abwarten)
FOLGE_ZEILE_MIN = 15        # Titel anders: mindestens eine von KaiScribe eingefügte Zeile dieser Länge muss im Text stehen
# sm-diktatnummer-unklar-n3 (#699, Live 14.12.: 18× „unklar“, davon 14× „gleicher Prozess wie <Nr> (Text anders)“, 0×
# Fortsetzung, alle 18 dieselbe Kette – die .srd der Vorgänger-Nummer entstand erst danach): der Beleg verlangte den GANZEN
# Text wörtlich. Jetzt zusätzlich (gleicher Prozess, kein Startprozess, Zeitfenster bleiben): Text ohne KaiScribe-Zeilen
# (Senf-Rahmen samt Inhalt, eingefügte Senf-/IB-Lab-Zeilen, Marken) wörtlich im neuen Fenster, oder davon mindestens
# FOLGE_ANTEIL der Wörter in gleicher Reihenfolge (Erkennung ändert das Ende, Arzt korrigiert/diktiert weiter).
FOLGE_ANTEIL = 0.9          # Anteil der Wörter (ohne KaiScribe-Zeilen) von alt, die in gleicher Reihenfolge in neu stehen
# sm-diktatnummer-unklar-n4 (#699, Live 15.12.: kp 4× „unklar“, davon 2× Text der vorigen Sitzung GANZ aus KaiScribe-Zeilen
# – kp übernimmt den Senf als Befund → ohne KaiScribe-Zeilen 0 Zeichen, Weg 2/3 unmöglich): vierter Weg, nur wenn der Text
# ohne KaiScribe-Zeilen < FOLGE_MIN_ZEICHEN hat. Die eigenen Zeilen dieser Sitzung (eingefügt/gesehen, je ≥ FOLGE_ZEILE_MIN,
# ohne Rahmen, Titel „LWS:“, „…: unauffällig“, „Senf: …“, „Vergleich: …“) sind patientenbezogen: stehen davon mindestens
# FOLGE_EIGEN_ANTEIL wörtlich im neuen Fenster und zusammen ≥ FOLGE_MIN_ZEICHEN → Beleg; oder mindestens eine davon steht
# drin UND der ganze Text ist zu ≥ FOLGE_GANZ_ANTEIL (Wörter in Reihenfolge) wieder da (Arzt hat Senf-Zeilen umgestellt/
# bearbeitet und weiter diktiert). Prozess, Kürzel, Startprozess-Sperre, FOLGE_S und zwei Lesungen bleiben.
FOLGE_EIGEN_ANTEIL = 0.5    # Anteil der eigenen (Nicht-Floskel-)Zeilen von alt, die wörtlich im neuen Fenster stehen
FOLGE_GANZ_ANTEIL = 0.85    # … oder: ganzer Text in Reihenfolge (mit mindestens einer eigenen Zeile wörtlich)
# sm-diktatnummer-unklar-n5 (#699, Live 17.12.: kp 8× „unklar“, alle das LETZTE Fenster desselben Diktats – die .srd der
# Vorgänger-Nummer entstand jeweils in der Sekunde, in der das Fenster zuging):
#  Typ A: der eigene-Zeilen-Weg (n4) gilt jetzt auch, wenn der Arzt dazu diktiert hat (Text ohne KaiScribe-Zeilen ≥ 40).
#  Typ B: „Rahmen weg, Text sonst gleich“ – alt mit Rahmen, neu ohne, ganzer Text ≥ FOLGE_RAHMEN_WEG_ANTEIL in Reihenfolge
#         bei ≥ FOLGE_RAHMEN_WEG_ZEICHEN, UND der Rahmen-Inhalt von alt (ohne Floskeln, ≥ FOLGE_MIN_ZEICHEN) ebenso zu
#         ≥ FOLGE_RAHMEN_WEG_ANTEIL in Reihenfolge – der Rahmen-Inhalt ist der Senf DIESES Patienten; ein fremder Patient mit
#         derselben Vorlage hat anderen Senf und erreicht das nie (Vorlage allein reicht also nicht).
#  Typ C: Nachweis über die .srd beim Schließen (siehe SRD_*): nie einfügen, nur richtig einordnen.
FOLGE_RAHMEN_WEG_ANTEIL = 0.95
FOLGE_RAHMEN_WEG_ZEICHEN = 200
FOLGE_KETTE_S = 600         # „unklar“-Fenster derselben Kette: so lange bleibt die Vorgänger-Sitzung Kandidat fürs nächste
# sm-diktatnummer-unklar-n5 Typ C: SpeechMagic schreibt <Nr>.srd in M:\Diktate, wenn das LETZTE Fenster einer Kette zugeht.
# Geht ein „unklar“-Fenster (Kandidat = Vorgänger-Sitzung, gleicher Prozess, kein Startprozess) zu und entsteht bzw. ändert
# sich die .srd der Kandidat-Nummer binnen SRD_FRIST_S (verglichen mit der letzten Lesung, als das Fenster noch offen war –
# unabhängig von der Uhr des Servers), war es das letzte Fenster dieses Diktats → Log statt „Diktatnummer unklar“. Nie einfügen.
SRD_ORDNER = "M:\\Diktate"
SRD_FRIST_S = 2.0           # .srd so lange nach dem Schließen abwarten
SRD_LESEN_FRIST_S = 0.5     # ein os.stat auf das Netzlaufwerk darf den Takt höchstens so lange aufhalten
SRD_FEHLER = "?"            # Lesung nicht möglich (Laufwerk fehlt/hängt) – zählt nie als Nachweis
# birads-letzter-text-beim-schliessen-n1 (Peter 23.12.2026, RH 117/105: „BI-RADS ohne lesbaren Wert“, obwohl die Zahl im
# fertigen Text steht): der Takt liest den Fenstertext nur 1× je Sekunde – eine Zahl aus der letzten Sekunde vor dem
# Schließen fehlte. Ein eigener Thread (Mitleser) liest jetzt offene Mammo-Diktate laufend mit – nur WM_GETTEXT mit Frist,
# kein Fokus, keine Zwischenablage; höchstens 1/MITLESE_LAST der Zeit (langsames SpeechMagic → seltener).
SM_BIRADS_STANDARD = ("alle",)   # config SM_BIRADS: für welche ÜBRIGEN Kürzel (nicht SM_SENF/SM_IBL) nur mitgelesen wird
MITLESE_S = 0.06             # Abstand der Lesungen bei Mammo-Text
MITLESE_SONST_S = 0.5        # … ohne Mammo-Bezug
MITLESE_LAST = 15            # Pause mindestens so oft die Dauer der letzten Lesung …
MITLESE_PAUSE_MAX_S = 0.5    # … aber höchstens so lange
MITLESE_LUECKE_MAX_S = 0.7   # letzte gute Lesung → erster gescheiterter Versuch bzw. Ende: länger = Stand unsicher
MITLESE_VERLAUF_S = 2.0      # so lange zurück: wurde kurz vor dem Ende geleert/das meiste ersetzt?
MITLESE_LEER_S = 1.0         # Feld beim Schließen geleert: der Text davor gilt, wenn er höchstens so alt ist
TEXT_LESEN_S = 1.0          # Fenstertext nachlesen (für „steht schon da“ und das Sicherheitsnetz)
# kaiscribe-sm-einfuegen-wiederholen-n1 (Peter 24.11.2026, CASWS08/CASWS10): SpeechMagic lädt Text/Audio des (wieder)
# geöffneten Diktats erst NACH dem Erscheinen des Fensters und überschreibt das Textfeld bzw. speichert ein zu frühes
# Einfügen nicht → Einfügen erst, wenn das Feld „ruhig“ ist, danach nachkontrollieren, bei Fehlschlag wiederholen.
RUHE_ALTER_S = 2.0          # Fenster mindestens so alt …
RUHE_GLEICH_S = 2.0         # … und das Textfeld ≥ 2 s unverändert (Erkennung fertig, kein Laden) – für JEDES Einfügen
# kaiscribe-sm-senf-diktatpause-n1 (Nachtrag 24.11. 14:30): echte Diktatpause = Sprachpegel, nicht die Mikrofonanzeige
PAUSE_S = 2.0               # so lange ununterbrochen still (gemessen), bevor eingefügt wird
PEGEL_STILL = 0.02          # Peak (0…1) darunter = still (≈ −34 dBFS; Sprache am SpeechMike typ. 0,1–0,8)
# sm-pause-pegel-rg-n1 (15.12.2026, Georg RH 39: Grundrauschen ~0,02 → 3× geöffnet, nie „Pause erkannt“): Schwelle aus
# config.ini (PEGEL_STILL, je Kürzel PEGEL_STILL_<kürzel>, alle PEGEL_CFG_S neu gelesen) und adaptiv je Diktat: Rauschboden =
# RAUSCH_PERZENTIL der Peaks der letzten RAUSCH_FENSTER_S; still = Peak < max(Schwelle, Boden × RAUSCH_FAKTOR), höchstens
# PEGEL_DECKEL. Die zweite Bedingung (Feld ≥ RUHE_GLEICH_S unverändert) bleibt unverändert Pflicht.
PEGEL_DECKEL = 0.06         # Schwelle nie höher (Sprache bleibt sicher darüber)
RAUSCH_FENSTER_S = 10.0     # Peaks so weit zurück für den Rauschboden
RAUSCH_PERZENTIL = 0.2      # … davon das 20.-Perzentil
RAUSCH_FAKTOR = 1.6         # still = unter Boden × 1,6
RAUSCH_MIN_PROBEN = 6       # weniger Peaks im Fenster (< 3 s gemessen) → nur die eingestellte Schwelle
PEGEL_CFG_S = 30            # config.ini-Schwellen so oft neu lesen
PEGEL_LUECKE_S = 1.5        # länger keine Messung (z. B. während der Kontrolle) → Pause beginnt neu
PEGEL_PROBEN = 8            # je Takt so viele Peak-Lesungen …
PEGEL_ABSTAND_S = 0.02      # … im Abstand von 20 ms (Sprache zwischen zwei Silben nicht „überhören“)
KONTROLLE_S = 3.0           # nach dem Einfügen so viel später erneut lesen; fehlt es dann → wie Fehlschlag
# sm-waechter-nicht-eingefuegt-n1 (01.12.2026: 58 Diktate „steht drin“, 5–11 „Versuch 3/3, aufgegeben“; jeder 2. erste
# Versuch „NICHT eingefügt (nicht im Text)“ bei ruhigem Feld, derselbe Text klappt Sekunden später): mehr Versuche mit
# wachsendem Abstand, solange das Diktat offen ist (≈ 5 min), und Nachkontrollen nach 10 s und 30 s.
VERSUCHE = 10               # je Öffnen höchstens so viele Versuche …
VERSUCH_ABSTAENDE_S = (2, 4, 8, 15, 30, 60)   # … Abstand nach Versuch n (danach immer der letzte); dann nächstes Öffnen
VERSUCH_ABSTAND_S = VERSUCH_ABSTAENDE_S[0]
NACHKONTROLLEN_S = (10.0, 30.0)   # nach bestandener 3-s-Kontrolle noch einmal lesen (SpeechMagic lädt neu)
UEBERSCHRIEBEN_MAX = 2      # kaiscribe-sm-becken-n1: so oft je Öffnen neu einfügen, wenn SpeechMagic beim Erkennen überschrieb
UEBERSCHRIEBEN_ANTEIL = 0.9 # … der Text des Arztes von vorher steht zu mindestens 90 % (Wortfolge) im neuen Text
# Win32-Einfügen: WM_PASTE verpufft still, wenn ein anderes Programm (Zwischenablage-Verlauf, RIS, Fernwartung …) die
# Zwischenablage gerade offen hält – genau nach unserem Setzen lesen die Zuhörer sie. Darum: warten, bis sie frei ist,
# Wirkung am Fenstertext prüfen, kurz wiederholen.
PASTE_WIEDERHOLEN_S = (0.15, 0.3, 0.6)   # Wartezeiten vor dem 2./3./4. WM_PASTE im selben Versuch
ABLAGE_FREI_S = 0.3         # so lange höchstens warten, bis die Zwischenablage frei ist
GRUND_GESPERRT = "Feld schreibgeschützt"
# sm-waechter-haenger-n1 (03.12.2026): harte Fristen – ein Hänger legt den Wächter nie mehr für den Tag lahm
EINFUEGEN_FRIST_S = 10.0    # ein Einfüge-Aufruf (Zwischenablage + WM_PASTE) darf höchstens so lange dauern
HERZ_FRIST_S = 60.0         # steht der Takt länger, startet der Wächter-Prozess neu
HERZ_TAKT_S = 5.0           # so oft prüft der Herzschlag
BESITZER_FRIST_MS = 1000    # Besitzer/Betrachter der Zwischenablage muss auf WM_NULL so schnell antworten
UEBERGABE_DATEI = "uebergabe.json"   # offene Diktate an den Nachfolger (lokal, keine Texte)
UEBERGABE_MAX_S = 180       # ältere Übergaben gelten nicht mehr
HAENGER_MAX = 2             # nach so vielen Hängern im selben Diktat-Öffnen: erst beim nächsten Öffnen erneut
GRUND_HAENGT = "hängt"
# sm-waechter-eingefroren-n1: nur Speicher-Formate sichern (GDI-Griffe, Owner-Display, private Formate sind kein HGLOBAL)
ABLAGE_NICHT_SICHERN = frozenset((2, 3, 9, 14, 0x0080, 0x0081, 0x0082, 0x0083, 0x008E))
ABLAGE_MAX_BYTES = 64 * 1024 * 1024     # größere Formate (z. B. riesige Bilder) nicht sichern
# Abnahme (451898): liegt %LOCALAPPDATA%\\RaKScribe\\sm_testfall.txt (höchstens TESTFALL_MAX_S alt) mit „einfrieren“ bzw.
# „absturz“, friert der Wächter beim nächsten Einfügen ganz ein (hält den GIL wie ein blockierender Aufruf) bzw. stürzt nativ
# ab – genau wie live am 09.12. Die Datei wird vorher gelöscht (einmalig). Ohne Datei: nichts.
TESTFALL_DATEI = "sm_testfall.txt"
TESTFALL_MAX_S = 900
# sm-runtimeerror-rg-n1 (17.12.2026, RAKCLIENT04 ab 13:08 jedes rg-Einfügen „Fehler RuntimeError – nichts eingefügt“, danach
# nie wieder ein Versuch): Fehlerzeile mit Meldung (gekürzt), Traceback je PC in eine eigene Datei, bis zu FEHLER_WIEDERHOLEN
# neue Versuche in der nächsten Pause; scheitert der Start des Arbeits-Threads (RuntimeError „can't start new thread“),
# wird direkt im Takt-Thread eingefügt (der Herzschlag wacht weiter über Hänger).
FEHLER_WIEDERHOLEN = 3      # nach einem Fehler so viele neue Versuche (je in der nächsten Pause), dann aufgegeben
FEHLER_TEXT_MAX = 160       # Fehlermeldung im Log höchstens so lang
FEHLER_ORDNER = "fehler"    # neben rakscribe.log: fehler\<PC>.log (Traceback, rotierend)
FEHLER_DATEI_MAX = 512 * 1024
FEHLER_DATEI_ALT = 3        # <PC>.log.1 … .3
FEHLER_MELDEN_AB = 3        # ab so vielen Fehlern in Folge steht „Fehler in Folge N“ im Kopf (Melder am Hetzner)


def testfall_lesen(pfad, jetzt=time.time, stat=os.stat, oeffnen=open, entfernen=os.remove):
    """Abnahme-Auslöser lesen und sofort löschen → "einfrieren" | "absturz" | None."""
    try:
        if jetzt() - stat(pfad).st_mtime > TESTFALL_MAX_S:
            return None
        with oeffnen(pfad, encoding="utf-8") as f:
            art = f.read().strip().lower()
        entfernen(pfad)
    except OSError:
        return None
    return art if art in ("einfrieren", "absturz") else None


def ablage_format_sichern(f):
    """Darf Format f der Zwischenablage gesichert/wiederhergestellt werden? (nur HGLOBAL-Formate)"""
    return bool(f) and f not in ABLAGE_NICHT_SICHERN and not 0x0200 <= f <= 0x03FF
ALT_WAECHTER_S = 600        # Wächter einer älteren EXE, der sich so lange nach dem Tausch nicht umgestellt hat → beenden
IBL_NACHLADEN_S = 20
IBL_MAX_S = 30 * 60         # IB-Lab-Ergebnisse höchstens so lange nach dem Öffnen nachreichen
# senf-becken-ibl-mischen-n1: HIPPO/KOALA mischt die VM in den Senf-Text (Ablage-Feld ibl_gemischt). Läuft der Senf noch,
# wartet SM_IBL für diese Module bis zum Senf (höchstens IBL_SENF_WARTEN_S ab Öffnen) – sonst stünde der IB-Lab-Block schon
# da, bevor der gemischte Senf kommt (doppelt). Gemischt → kein eigener Block; nicht gemischt → Block wie bisher.
IBL_MISCH_MODULE = ("hippo", "koala")
IBL_SENF_WARTEN_S = 4 * 60
SCHALTER_S = 30             # Freigabe-/Notschalter-Datei so oft prüfen
MERKER_TAGE = 14
SM_FREIGABE_DATEI = "speechmagic_einfuegen_an.txt"
SM_AUS_DATEI = "speechmagic_einfuegen_aus.txt"
SCHALTER_ORDNER_STANDARD = "X:\\" + _umzug.NAME + "\\Bruecke"
MERKER_X_STANDARD = "X:\\" + _umzug.NAME + "\\Daten\\speechmagic"
WARNUNG = ("Im SpeechMagic-Diktat {nr} stand beim Schließen noch der Vorschlags-Rahmen (Strichzeilen).\n"
           "Bitte vor dem Vidieren übernehmen (Strg+Alt+S, Rahmen löschen) oder den Vorschlag streichen –\n"
           "der Brief wird von KaiScribe nicht geändert.")

WARNUNG_NACHTRAG = ("Im SpeechMagic-Diktat {nr} kam ein auffälliger Nachtrag zum Vorschlag, der nicht eingefügt werden "
                    "konnte:\n{warn}\n\nBitte im Vorschlag-Feld von KaiScribe bzw. im PACS prüfen.")
_NR = re.compile(r"^\d{11}$")
_MESS = re.compile(r"^\s*(?:MESSUNG|ZIEL|JSON)\b|^\s*[{\[]", re.I)
_TITEL = re.compile(r"^\s*casonline\s+diktat\b", re.I)
_TITEL_USER = re.compile(r"user:\s*([A-Za-z0-9_]{1,8})\s*$", re.I)


# ───────────────────────────── reine Logik ─────────────────────────────
def kommandozeile(cmd):
    """Befehlszeile von CASSpeechMagic → {"nr", "benutzer", "patid"} oder None (keine gültige Nummer/Kürzel)."""
    t = str(cmd or "")
    werte = {}
    for m in re.finditer(r"(?:^|\s)-([pdnu])\s+(\"?)([^\s\"]+)\2", t, re.I):
        werte.setdefault(m.group(1).lower(), m.group(3))
    d, n, u = werte.get("d", ""), werte.get("n", ""), werte.get("u", "")
    if not re.fullmatch(r"\d{8}", d) or not re.fullmatch(r"\d{1,4}", n) or not re.fullmatch(r"[A-Za-z0-9_]{1,8}", u):
        return None
    nr = f"{d}{int(n):03d}"
    if not _NR.match(nr):
        return None
    return {"nr": nr, "benutzer": u.lower(), "patid": werte.get("p", "")}


def diktat_titel(titel):
    """„CASOnline Diktat - … User: kp“ → "kp"; anderes Fenster → None."""
    t = str(titel or "").strip()
    if not _TITEL.match(t):
        return None
    m = _TITEL_USER.search(t)
    return m.group(1).lower() if m else None


_RH = re.compile(r"^\s*RH\s*\d*\s*·\s*")


def senf_inhalt(zeile):
    """Nachtrag Peter 21.11.2026 21:13: befundtauglich – „RH 31 · Knie re · Gelenkerguss“ → „Gelenkerguss“ (ohne RH-Nummer
    und Untersuchung). Zeilen ohne dieses Muster bleiben, wie sie sind."""
    z = " ".join(str(zeile or "").split())
    if _RH.match(z):
        teile = [t.strip() for t in z.split("·")]
        rest = teile[2:] if len(teile) >= 3 else teile[1:]
        z = " · ".join(t for t in rest if t)
    return z


SENF_ZEILE_MAX = 1200      # sm-senf-laenge-n1 (Peter 23.11.2026): bis 3.22.5 hart bei 300 Zeichen gekappt → „… stationär. (V“


def senf_kuerzen(z, grenze=SENF_ZEILE_MAX):
    """Zeile ≤ grenze bleibt ganz. Länger: am letzten Satzende („. “ oder „; “) vor der Grenze abschneiden + „…“;
    ohne Satzende am letzten Leerzeichen – nie mitten im Wort."""
    z = str(z or "")
    if len(z) <= grenze:
        return z
    kopf = z[:grenze]
    pos = max(kopf.rfind(". "), kopf.rfind("; "))
    if pos > 0:
        return kopf[:pos + 1].rstrip() + " …"
    pos = kopf.rfind(" ")
    return (kopf[:pos] if pos > 0 else kopf).rstrip() + " …"


IBL_PRAEFIX = re.compile(r"^\s*IB\s*Lab\s*:", re.I)
# senf-struktur-vorrang-n1 (Peter 02.12.2026, RH 44: „SM-Rahmen ohne Sammelblock IB Lab / Rho“): bei SM_IBL fällt eine
# „IB Lab: …“-Zeile im Senf-Rahmen nur noch weg, wenn SM_IBL für GENAU dieses Modul selbst einen Satz einfügt (keine
# Dopplung im Brief). Liefert SM_IBL zum Modul nichts (oder ist das Modul unbekannt), bleibt sie im Sammelblock.
_IBL_MODUL = (("rbfracture", re.compile(r"\bRBfracture\b", re.I)),) + tuple(
    (m, rx) for m, rx in _senf._MODUL_ZEILE if m not in ("rho", "vara"))


def ibl_modul(z):
    """„IB Lab: FROG Digitus …“ → "frog"; „IB Lab: KL 3 re.“ → "koala"; unbekannt → None."""
    return next((m for m, rx in _IBL_MODUL if rx.search(str(z or ""))), None)


def ibl_module_von(liste):
    """ibl_zeilen-Ergebnis → Module, zu denen SM_IBL selbst Sätze einfügt ({"frog", …})."""
    return {str(k).rsplit("_", 1)[-1].strip().lower() for k, _ in liste or [] if "_" in str(k)}


def _ibl_doppelt(z, ibl_module):
    """Fällt die „IB Lab: …“-Zeile bei aktivem SM_IBL weg? ibl_module None = unbekannt → ja (wie bis 3.33.13)."""
    if ibl_module is None:
        return True
    m = ibl_modul(z)
    return m is None or m in ibl_module
NACH_NACHLADEN_S = 15      # opus-senf-abgleich-ibl-vara-n1-einspielen: nach dem Einfügen weiterlesen, alle 15 s …
NACH_MAX_S = 900           # … bis 15 min nach dem Öffnen
_V_SCHLUESSEL = re.compile(r"^senf:v(\d+)$")


def rahmen(art=None):
    """(Startzeile, Endzeile) des Senf-Rahmens: „strich“ (Standard, Gedankenstriche) oder „minus“ (Rückfall)."""
    return RAHMEN_ARTEN.get(str(art or "").strip().lower(), RAHMEN_ARTEN[RAHMEN_STANDARD])


def ist_rahmen(z):
    """Ist die Zeile eine Rahmenzeile (Start oder Ende, jede Art)?"""
    return " ".join(str(z or "").split()) in RAHMEN_ZEILEN


# senf-ibl-bestaetigung-n1 (#889, Peter 22.12.2026, RH 125): „IB Lab unauffällig: KOALA KL 1, …“ steht als letzte Zeile vor
# dem Strich, in eckigen Klammern: Anfang und Ende sind eindeutig, „Übernehmen“ löscht genau die Klammer samt ihrer Zeile –
# nie Text, den der Arzt dahinter diktiert hat. Nie Titel, Vergleich oder Einfügestelle; nur endgültige Ergebnisse
# („noch kein Ergebnis“ steht nur im Senf-Feld, hier stünde es sonst veraltet im Diktat).
HINWEIS_VORN = "[nur Hinweis: "
_HINWEIS = re.compile(re.escape(HINWEIS_VORN) + r"[^\[\]\r\n]*\]")


def hinweis_zeile(d):
    """Ablage → „[nur Hinweis: IB Lab unauffällig: KOALA KL 1]“ oder "" (keiner da/noch nicht endgültig)."""
    t = _senf.ibl_hinweis(d, nur_endgueltig=True)
    return HINWEIS_VORN + _senf.ohne_senf_wort(t.replace("[", "(").replace("]", ")")) + "]" if t else ""


def ist_hinweis(z):
    return bool(_HINWEIS.fullmatch(" ".join(str(z or "").split())))


def hinweis_marken(text):
    """Was „Übernehmen“ für die Hinweise löscht: steht er allein in seiner Zeile, samt einem Umbruch, sonst nur die Klammer."""
    t, out = str(text or ""), []
    for m in _HINWEIS.finditer(t):
        h = m.group(0)
        vorn = m.start() == 0 or t[m.start() - 1] in "\r\n"
        hinten = m.end() == len(t) or t[m.end()] in "\r\n"
        if vorn and hinten:
            out += ["\r\n" + h, "\r" + h, "\n" + h] if m.start() else [h + "\r\n", h + "\r", h + "\n"]
    ganz = tuple(dict.fromkeys(out))
    allein = tuple(dict.fromkeys(m.group(0) for m in _HINWEIS.finditer(t)))
    return tuple(x for x in ganz if not _an_text(t, x)) + allein


def _an_text(t, marke):
    """Steht marke (Hinweis mit Umbruch) irgendwo direkt an anderem Text? Dann nicht so löschen (Zeilen klebten zusammen)."""
    vor = marke[:1] in "\r\n"
    i = t.find(marke)
    while i >= 0:
        e = i + len(marke)
        if (e < len(t) and t[e] not in "\r\n") if vor else (i > 0 and t[i - 1] not in "\r\n"):
            return True
        i = t.find(marke, e)
    return False


def rahmen_ende_im_text(text):
    """Endzeile eines Senf-Rahmens, der im Text steht (als eigene Zeile) → diese Zeile, sonst None (letzte gewinnt)."""
    zs = [" ".join(z.split()) for z in str(text or "").replace("\r", "\n").split("\n")]
    return next((z for z in reversed(zs) if z in RAHMEN_ENDEN), None)


def _roh_zeilen(text):
    return str(text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")


def rahmen_bereich(text, eigene=()):
    """befund-gliederung-mehrere-regionen-n1 (Peter 22.12.2026: „im Senf diesen oberen Strich nicht mehr machen“): wo steht
    der (letzte) Vorschlag im Text? → (Index erste Zeile, Index der Endzeile) oder None (keine Endzeile).
    Alter Text mit oberem Strich: ab der Zeile darunter. Sonst von der Endzeile nach oben nur so weit, wie die Zeilen
    nachweislich von KaiScribe sind (eigene = eingefügte Zeilen) – die erste andere Zeile ist Diktat des Arztes und
    beendet den Bereich. Ohne Angabe/im Zweifel ist er leer (Anfang = Endzeile): dann wird nur vor der Endzeile ergänzt."""
    zs = [" ".join(z.split()) for z in _roh_zeilen(text)]
    i_ende = next((i for i in range(len(zs) - 1, -1, -1) if zs[i] in RAHMEN_ENDEN), None)
    if i_ende is None:
        return None
    oben = next((i for i in range(i_ende - 1, -1, -1) if zs[i] in RAHMEN_ZEILEN), None)
    if oben is not None and zs[oben] not in RAHMEN_ENDEN:
        return oben + 1, i_ende
    kennt = {" ".join(str(z).split()) for z in eigene}
    kennt = {z for z in kennt if z and not ist_rahmen(z)}
    anfang = i_ende
    for i in range(i_ende - 1, -1 if oben is None else oben, -1):
        z = zs[i]
        if not z or _aufbau.ist_nackt(z) or ist_hinweis(z):
            continue                                # Leerzeile/„Ergebnis:“ allein beweist nichts
        if z not in kennt:
            break
        anfang = i
    return anfang, i_ende


def zeilen_hash(z):
    """Kurzer Prüfwert einer eingefügten Zeile für den Merker (nie Klartext auf Platte/X:)."""
    return hashlib.sha1(" ".join(str(z or "").split()).encode("utf-8")).hexdigest()[:12]


def nachtrag_anker(text, ende, eigene=()):
    """Einfügestelle für Nachzügler im Rahmen → (Zeile, vor der eingefügt wird, steht davor eine Leerzeile?): die letzte
    „Vergleich: …“-Zeile zwischen Start und Ende des (letzten) Rahmens, sonst die Endzeile."""
    zs = [" ".join(z.split()) for z in str(text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    roh = str(text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    try:
        i_ende = max(i for i, z in enumerate(zs) if z == ende)
    except ValueError:
        return ende, False
    i_start = (rahmen_bereich(text, eigene) or (i_ende, i_ende))[0] - 1
    i = i_ende
    for j in range(i_ende - 1, i_start, -1):
        if _senf.ist_vergleich(zs[j]):
            i = j
            break
        if ist_hinweis(zs[j]) and i == j + 1:       # Hinweis bleibt die letzte Zeile
            i = j
    anker = roh[i].strip() if i != i_ende else ende
    return anker, i > 0 and not zs[i - 1]


def senf_zeilen(d, ibl_an=False, leistungen=None, rahmen_art=None, ibl_module=None, ibl_texte=None,
                ibl_teile=None, drin=None, rho=None):
    """Ablage-Inhalt (dict) → ("fertig", [Zeilen fürs Diktat]) | ("warten", []) | ("nichts", []).
    kaiscribe-senf-titel-n1 (Peter 30.11.2026): vor den Zeilen jeder Untersuchung genau eine Titelzeile
    „[SENF] LWS und Hüfte:“, unauffällig „[SENF] LWS: unauffällig“ (Untersuchung unbekannt: „[SENF] unauffällig“).
    Nur „fertig“ ergibt Text; solange weitere Serien laufen, wird gewartet. Abgleich mit IB Lab/Vara (Eintrag a_…):
    bei „unauffällig“ kommen dessen Zeilen nach „[SENF] unauffällig“. Zeilen „IB Lab: …“ NIE, wenn SM_IBL für den
    Benutzer aktiv ist (der IB-Lab-Satz kommt schon über SM_IBL → keine Dopplung) – senf-struktur-vorrang-n1: mit
    ibl_module (Module, zu denen SM_IBL Sätze hat) nur für diese Module; die übrigen bleiben im Sammelblock."""
    if not isinstance(d, dict):
        return "warten", []
    st = str(d.get("status") or "").strip().lower()
    if st == _senf.LAEUFT:
        return "warten", []
    if st != _senf.FERTIG:
        return "nichts", []
    if d.get("weitere_laufen"):
        return "warten", []
    # kaiscribe-rho-immer-automatisch-n1 (Georg 31.12.2026): ganzer Rho-Schlussbefund ganz am Ende statt der Kurzangabe
    rho_art, rho_block = _ra.sm_art(d, **(rho or {}))
    if rho_art:
        d = _ra.sm_ohne_rho(d)
    bef = str(d.get("befund") or "").strip().lower()
    zeilen = [z for z in (" ".join(str(x).split()) for x in (d.get("zeilen") or [])) if z and not _MESS.match(z)]
    az, zus = _senf.abgleich_extras(d)
    if bef == "unauffaellig":
        zeilen = []                         # bisher: nur der feste Text – jetzt zusätzlich der Abgleich (a_…), sonst nichts
    zeilen += [z for z in az + zus if z not in zeilen and not _MESS.match(z)]
    # kaiscribe-sm-becken-n1 (Peter 15.12.2026, RH 65/115): Vergleichs-Meta nur in der Vergleichszeile; „(Senf zu HIPPO:
    # unauffällig)“ → „⚠ Prüfen: Senf unauffällig – HIPPO …“; Fehlstellung nur bei IB Lab → „⚠ Prüfen: FROG meldet …“
    try:
        zeilen = _senf.abgleich_klar(_senf.vergleich_meta(zeilen), d, ibl_texte)
    except Exception:
        pass
    if ibl_an:
        zeilen = [z for z in zeilen if not (IBL_PRAEFIX.match(z) and _ibl_doppelt(z, ibl_module))]
    # kaiscribe-senf-titel-n1: Inhalt wie bisher (ohne „RH xx · Untersuchung ·“, gekürzt, höchstens 6 Zeilen); der Kopf
    # der Rohzeile bestimmt nur noch die Titelzeile „[SENF] <Untersuchung>:“ davor (senf_anzeige.gliederung)
    # senf-je-untersuchung-n1 Nachtrag 1: Zeilengrenze je Block (Befund ≤ 3 + 1 Ergebnis) statt gesamt; Blöcke ohne
    # Ergebnis (Altformat) teilen sich wie bisher höchstens 6 Zeilen (senf_begrenzen)
    paare = [(x, i) for x, i in ((x, senf_kuerzen(senf_inhalt(x))) for x in zeilen) if i][:40]
    inhalt = dict(paare)
    if not paare and bef not in _senf.STATUS_WORT and not rho_block:
        return "nichts", []
    # senf-struktur-aufraeumen-n1: Leerzeile zwischen den Blöcken, Sammelblock „IB Lab / Rho:“, Vergleich einmal am Ende
    # kaiscribe-sm-becken-n1: im SpeechMagic-Rahmen keine Leerzeilen (Peter 15.12.: „Leerzeile im Block weg“)
    # senf-sm-ibl-block-doppelt-n1: ⚠ ganz oben; Untersuchung, unter die SM_IBL seinen Block setzt, immer mit Titel
    teile = _senf.gliederung(d, [r for r, _ in paare], leistungen, bef if bef in _senf.STATUS_WORT else None,
                             ibl_module=sorted(ibl_module or ()) if ibl_an else None)
    out = None
    if _aufbau.gilt(teile, d):
        # befund-gliederung-mehrere-regionen-n1 (Peter 22.12.2026, RH 64): mehrere Untersuchungen → klar gegliedert
        # (senf_aufbau); ibl_teile = IB-Lab-Sätze {modul: (Befund, Ergebnis)}, drin (set) = Module, die jetzt im Text stehen
        try:
            out, neu_drin = _aufbau.aufbauen(teile, senf_inhalt, ibl_teile if ibl_an else None,
                                             _senf.ibl_orte(d, leistungen), bool(_senf.ibl_gemischt(d)))
            if drin is not None:
                drin |= neu_drin
        except Exception:                           # noqa: BLE001 – lieber der bisherige Aufbau als kein Vorschlag
            out = None
    if out is None:
        out = _senf.mit_leerzeilen(senf_begrenzen(teile), lambda r: inhalt[r],
                                   lambda n, w: f"{n}: {w}" if n else w, leer=False)
    # Nachtrag 2: EIN Rahmen statt „[SENF] “ vor jeder Zeile; seit 22.12.2026 ohne oberen Strich, nur noch die Endzeile
    _, ende = rahmen(rahmen_art)
    # senf-rahmen-ohne-wort-n1: kein „Senf“ im Befund – auch nicht in Texten der VM („(Senf zu …)“, „im Senf nicht genannt“)
    out = _ra.sm_anhaengen(out, rho_block)
    return "fertig", [_senf.ohne_senf_wort(z) if z else "" for z in out] + [
        h for h in (hinweis_zeile(d),) if h] + [ende]


def mehrfach(zeilen):
    """Ist das der gegliederte Aufbau für mehrere Untersuchungen (Leerzeile zwischen den Blöcken)?"""
    return any(not str(z).strip() for z in zeilen or [])


SENF_ALT_MAX = 6          # Altformat (Blöcke ohne Ergebniszeile): höchstens so viele Senf-Zeilen gesamt, wie bisher
SENF_BLOCK_BEFUND_MAX = 3 # Block mit Ergebniszeile: höchstens 3 Befund-Zeilen + 1 Ergebnis (Nachtrag 1, Peter 30.11.)


def senf_begrenzen(teile):
    """gliederung → dieselbe Liste, Zeilen je Block begrenzt: Block mit Ergebniszeile → ≤ 3 übrige Zeilen + die erste
    Ergebniszeile (bleibt letzte); Blöcke ohne Ergebnis teilen sich ≤ 6 Zeilen (wie bis 3.33.6). Titel ohne Zeile fällt weg."""
    vergleich = [(art, x) for art, x in teile if art == "vergleich"]     # senf-struktur-aufraeumen-n1: nie begrenzt
    warnung = [(art, x) for art, x in teile if art == "warnung"]         # senf-sm-ibl-block-doppelt-n1: oben, nie begrenzt
    teile = [(art, x) for art, x in teile if art not in ("vergleich", "warnung")]
    bloecke, cur = [], None
    for art, x in teile:
        if art in ("status", "titel", "titel_leer", "sammel") or cur is None:
            cur = [(art, x)] if art != "zeile" else [None]
            bloecke.append(cur)
            if art != "zeile":
                continue
        cur.append((art, x))
    out, rest = [], SENF_ALT_MAX
    for b in bloecke:
        kopf, zs = b[0], [x for _, x in b[1:]]
        erg = [z for z in zs if _senf.ist_ergebnis(z)]
        if erg:
            zs = [z for z in zs if not _senf.ist_ergebnis(z)][:SENF_BLOCK_BEFUND_MAX] + erg[:1]
        else:
            zs, rest = zs[:rest], rest - min(rest, len(zs))
        if kopf is not None and (kopf[0] in ("status", "titel_leer") or zs):
            out.append(kopf)
        out += [("zeile", z) for z in zs]
    return warnung + out + vergleich


def mehrere_kuerzel(d):
    """Hat die Ablage (auch eine noch laufende) mehrere CAS-Kürzel?"""
    try:
        return len({k.lower() for e in _senf._faelle(d) for k in _senf._kuerzel(e.get("untersuchung"))}) >= 2
    except Exception:
        return False


def ist_titel(z):
    """Titel-/Statuszeile der Gliederung („LWS:“, „LWS: unauffällig“, „unauffällig“; Altformat mit „[SENF] “ davor)?
    Rahmenzeilen und „Befund: …“/„Ergebnis: …“ (Nachtrag 1) nie."""
    z = " ".join(str(z or "").split())
    if ist_rahmen(z) or z.startswith(HINWEIS_VORN):
        return False
    if z.startswith(SENF_FOLGE):
        z = z[len(SENF_FOLGE):]
    if re.match(r"(Befund|Ergebnis)\s*:", z, re.I) or _aufbau.NUMMER.match(z):
        return False
    w = tuple(_senf.STATUS_WORT.values())
    return z in w or z.endswith(":") or any(z.endswith(": " + x) for x in w)


def _texte(x):
    return [s.strip() for s in x if isinstance(s, str) and s.strip()] if isinstance(x, list) else []


def _seiten(d, befundteil):
    """Seiten wie die Brücke (ris-mods bruecke/ibl_bausteine._seiten): Quellen des Abholers, sonst die Befundzeilen."""
    out = set()
    for q in d.get("quellen") or []:
        for s in (q.get("seiten") or []) if isinstance(q, dict) else []:
            s = str(s or "").strip().lower()
            if s in ("rechts", "re", "r", "right"):
                out.add("rechts")
            elif s in ("links", "li", "l", "left"):
                out.add("links")
            elif s in ("beidseits", "bds", "b", "bilateral", "both"):
                out |= {"rechts", "links"}
    for z in befundteil:
        out |= set(re.findall(r"(?<!\w)(rechts|links)(?!\w)", z))
    return [s for s in ("rechts", "links") if s in out]


_IBL_NAME = re.compile(r"^(\d{12})_([a-z0-9]+)\.json$", re.I)


def ibl_bausteine_lesen(ablage, nr, listdir=os.listdir, oeffnen=open):
    """Bausteine des Abholers zur Diktatnummer, im Format der Brücke (cas_ibl, ris-mods bruecke/ibl_bausteine.
    baustein_lesen) → Liste von dicts. Ablage fehlt/aus → []. Wirft nie."""
    if not ablage or str(ablage).strip().lower() in ("aus", "-", "0", "nein") or not _NR.match(str(nr or "")):
        return []
    try:
        namen = sorted(listdir(ablage))
    except OSError:
        return []
    out = []
    for n in namen:
        m = _IBL_NAME.match(n)
        if not m or not m.group(1).startswith(nr):
            continue
        accno, modul = m.group(1), m.group(2).lower()
        try:
            with oeffnen(os.path.join(ablage, n), "r", encoding="utf-8-sig") as f:
                d = json.load(f)
        except (OSError, ValueError):
            continue
        if not isinstance(d, dict) or d.get("format") != _ibl.ABLAGE_FORMAT or not isinstance(d.get("vorbefund"), dict):
            continue
        if str(d.get("accession_number") or accno).strip() != accno or str(d.get("modul") or modul).lower() != modul:
            continue
        v = d["vorbefund"]
        befundteil = _texte(v.get("befundteil"))
        b = {"accno": accno, "ziffer": int(accno[-1]), "modul": modul, "name": "", "modul_name":
             str(d.get("modul_name") or ""), "version": d.get("version") or 0, "aktualisiert": str(d.get("aktualisiert") or ""),
             "seiten": _seiten(d, befundteil), "befundteil": befundteil, "ergebnis": _texte(v.get("ergebnis_punkte")),
             "hinweise": _texte(v.get("hinweise_fuer_befunder")), "nicht_zugeordnet": _texte(v.get("nicht_zugeordnet")),
             # ibl-altfall-format-n1: Abholer-Fassung → ein Altfall vor Regeländerung kommt nie in den Senf
             "programm": str(d.get("programm") or "")}
        b["name"] = {"frog": "FROG", "squirrel": "SQUIRREL", "hippo": "HIPPO", "koala": "KOALA", "lama": "LAMA",
                     "panda": "PANDA", "rho": "Rho", "rbfracture": "RBfracture"}.get(modul, modul.upper())
        bt = v.get("befundtext")
        bt = bt.get(modul) if isinstance(bt, dict) else None
        if isinstance(bt, dict) and bt.get("format") == 1:
            b["befundtext"] = bt
        if modul == "rho":                       # wie Brücke 2.5.21 fuer_rakscribe: Rho nie als Text
            b["befundteil"], b["ergebnis"] = [], []
        out.append(b)
    return out


IBL_TITEL = "IB Lab ({}):"
_IBL_TITEL = re.compile(r"^\s*IB\s*Lab\s*\(([^()]+)\)\s*:\s*$", re.I)


def ist_ibl_titel(z):
    """kaiscribe-sm-becken-n1: Überschrift „IB Lab (FROG):“ eines SM_IBL-Blocks?"""
    return bool(_IBL_TITEL.match(str(z or "")))


def _mit_punkt(z):
    """Ergebnis-/Befundsatz endet mit Satzzeichen (Peter 15.12. RH 115: „Ergebnis-Zeilen ohne Punkt“)."""
    z = str(z or "").rstrip()
    return z if not z or z[-1] in ".:!?…" else z + "."


def _diagnosesaetze(b):
    """FROG-Sätze „Diagnose mit Winkel“ des Abholers (≥ 1.3.32) – sonst [] (dann der bisherige Text)."""
    bt = getattr(b, "befundtext", None)
    return list(bt.get("diagnosesaetze") or []) if b.modul == "frog" and isinstance(bt, dict) else []


def ibl_zeilen(liste, text=None, bisher=False):
    """Bausteine (Brücken-Format) → [(schlüssel "ibl:<AccNo>_<modul>", [Überschrift, pathologische Zeilen])], nur mit Text.
    Dieselbe Auswahl wie die Markierung „auffällig“ im KaiScribe-Befund (ibl_bausteine.auffaellige_zeilen).
    kaiscribe-sm-becken-n1 (Peter 15.12.2026, RH 65 Becken/RH 115 Fuß: „steht wieder überschriftslos vor dem Senf-Block,
    Ergebnis-Zeilen ohne Punkt“): erste Zeile „IB Lab (HIPPO):“, jeder Satz mit Punkt – für alle Module gleich.
    senf-frog-diagnose-winkel-ein-satz-n1 (Peter 23.12.2026, RH 59): FROG je Diagnose EIN Satz mit ihrem Winkel
    („Mittelgradiger Hallux valgus links mit einem Hallux-valgus-Winkel von 31°.“). bisher=True (Abgleich mit dem Senf,
    ⚠-Zeilen) bzw. im Fenstertext `text` steht schon ein Winkel-Satz der bisherigen Fassung → bisherige Sätze (nie beides)."""
    out = []
    da = _zeilen_im_text(text) if text else set()
    try:
        bausteine = _ibl.aus_liste(liste)
    except Exception:
        return []
    for b in bausteine:
        try:
            zeilen = [" ".join(z.split()) for z in _ibl.auffaellige_zeilen([b])]
            neu = [] if bisher else [" ".join(z.split()) for z in _diagnosesaetze(b)]
            if neu and not any("°" in z and _mit_punkt(z) in da for z in zeilen if z not in neu):
                zeilen = neu
        except Exception:
            continue
        # senf-sm-ibl-block-doppelt-n1 (RH 41): HIPPO-Beckenschiefstand/-Beinlängendifferenz < 10 mm = Bagatelle, nicht
        # in den Senf-Block (bestehende Ergebnis-Schwelle, senf_anzeige.HIPPO_BECKEN_AB_MM)
        zeilen = [_mit_punkt(z) for z in zeilen if z and not _ibl.ist_schluss(z) and not _senf.ibl_bagatelle(b.modul, z)]
        if zeilen:
            out.append((f"ibl:{b.accno}_{b.modul}", [IBL_TITEL.format(b.name or b.modul.upper())] + zeilen))
    return out


def ibl_teile(liste):
    """Bausteine → {modul: ([Befundsätze], [Ergebnispunkte])} für den gegliederten Aufbau – dieselbe Auswahl und dieselben
    Filter wie ibl_zeilen, ohne Überschrift."""
    out = {}
    try:
        bausteine = _ibl.aus_liste(liste)
    except Exception:
        return {}
    for b in bausteine:
        try:
            paar = _ibl.auffaellige_teile(b)
        except Exception:
            continue
        paar = [[_mit_punkt(" ".join(z.split())) for z in x if z.strip() and not _ibl.ist_schluss(z)
                 and not _senf.ibl_bagatelle(b.modul, z)] for x in paar]
        if paar[0] or paar[1]:
            alt = out.setdefault(b.modul, ([], []))
            for a, n in zip(alt, paar):
                a.extend(z for z in n if z not in a)
    return out


AUSWEICH_GRUENDE = ("Text weicht ab", "Rahmen-Ende nicht gefunden")
VARA_AUFFAELLIG = 76        # Vara-Score ab hier „auffällig“ (Peter 15.12.2026, Nachtrag 3)
_VARA = re.compile(r"\bVara\s*:\s*([^(,:]+?)\s*\(\s*Score\s*(\d{1,3})\s*/\s*100\s*\)"
                   r"(?:[^()]*?\bHerd\s+(re\.|li\.|bds\.|rechts|links|beidseits))?", re.I)


def nachtrag_warnung(nach, befund_vorher, d):
    """kaiscribe-sm-becken-n1 Nachtrag 3 (RH 164): sichtbare ⚠-Zeile für einen auffälligen späten Nachtrag →
    „⚠ Vara suspekt 84/100 re. – Senf-Nachtrag“ (Vara ≥ 76) bzw. „⚠ Senf-Nachtrag: jetzt auffällig – …“ (Senf war beim
    ersten Einfügen unauffällig, die neue Fassung nicht); sonst None. Gilt für jeden v2-Nachtrag (IB Lab, Vara, Rho)."""
    for z in nach:
        m = _VARA.search(str(z or ""))
        if m and int(m.group(2)) >= VARA_AUFFAELLIG:
            return f"⚠ Vara {m.group(1).strip()} {int(m.group(2))}/100" + (f" {m.group(3)}" if m.group(3) else "") \
                + " – Nachtrag"
    bef = str((d or {}).get("befund") or "").strip().lower() if isinstance(d, dict) else ""
    if bef == "auffaellig" and befund_vorher in ("unauffaellig", "nicht_beurteilbar"):
        erste = next((" ".join(str(z).split()) for z in nach if str(z).strip() and not str(z).startswith("⚠")
                      and not (ist_titel(z) and str(z).rstrip().endswith(":"))), "")
        return "⚠ Nachtrag: jetzt auffällig" + (f" – {_senf.ohne_senf_wort(senf_kuerzen(erste, 140))}" if erste else "")
    return None


def ibl_stelle(senf):
    """Wohin der IB-Lab-Block im Senf-Rahmen kommt: vor Sammelblock („IB Lab:“, „Vara:“ …) bzw. Vergleichszeile, sonst ans
    Ende des Inhalts (Index in senf)."""
    for i, z in enumerate(senf):
        z = " ".join(str(z).split())
        if _senf.SAMMEL_TITEL.match(z) or _senf.ist_vergleich(z) or ist_hinweis(z) or z == _ra.SM_TITEL:
            return i
    return len(senf)


def _ibl_gruppen(ibl):
    """SM_IBL-Zeilen → [(modul | None, [„IB Lab (HIPPO):“, Sätze …])] je Überschrift."""
    gruppen = []
    for z in ibl:
        m = _IBL_TITEL.match(str(z or ""))
        if m or not gruppen:
            gruppen.append((m.group(1).strip().lower() if m else None, [z]))
        else:
            gruppen[-1][1].append(z)
    return gruppen


def _block_grenze(z):
    """Beginnt mit dieser Zeile etwas Neues nach einem Untersuchungs-Block (Titel/Status, Sammelblock, Vergleich, Rahmen)?"""
    z = " ".join(str(z or "").split())
    return (ist_rahmen(z) or ist_hinweis(z) or _senf.ist_vergleich(z) or bool(_senf.SAMMEL_TITEL.match(z))
            or (ist_titel(z) and not ist_ibl_titel(z)))


def _block_ende(zeilen, name, von=0, bis=None):
    """Index hinter dem Block der Untersuchung name („Röntgen des Beckens:“ / „Röntgen des Beckens: unauffällig“) in
    zeilen[von:bis], sonst None."""
    if not name:
        return None
    bis = len(zeilen) if bis is None else bis
    kopf = " ".join(str(name).split())
    for j in range(von, bis):
        z = " ".join(str(zeilen[j] or "").split())
        if z == kopf + ":" or (z.startswith(kopf + ": ") and ist_titel(z)):
            k = j + 1
            while k < bis and str(zeilen[k]).strip() and not _block_grenze(zeilen[k]):
                k += 1
            return k
    return None


def ibl_einordnen(senf, ibl, orte=None):
    """senf-sm-ibl-block-doppelt-n1 (Peter 16.12.2026, RH 87: „je Untersuchung Titel + Senf/IB-Lab-Sätze“): jeder
    SM_IBL-Block („IB Lab (HIPPO):“ + Sätze) kommt ans Ende des Blocks seiner Untersuchung (orte = {modul: Titel},
    senf_anzeige.ibl_orte); ohne passenden Titel wie bisher vor Sammelblock/Vergleich bzw. ans Ende."""
    out, rest = list(senf), []
    for mod, zs in _ibl_gruppen(ibl):
        i = _block_ende(out, (orte or {}).get(mod))
        if i is None:
            rest += zs
        else:
            out[i:i] = zs
    i = ibl_stelle(out)
    return out[:i] + rest + out[i:]


def ibl_anker(text, ende, ibl, orte=None, eigene=()):
    """Späte SM_IBL-Sätze in einen stehenden Rahmen: Zeile, vor der eingefügt wird (Ende des Blocks der Untersuchung),
    wenn alle Gruppen dieselbe eindeutige Stelle haben; sonst None (dann nachtrag_anker wie bisher)."""
    roh = str(text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    zs = [" ".join(z.split()) for z in roh]
    try:
        i_ende = max(i for i, z in enumerate(zs) if z == ende)
    except ValueError:
        return None
    i_start = (rahmen_bereich(text, eigene) or (i_ende, i_ende))[0] - 1
    stellen = set()
    for mod, _ in _ibl_gruppen(ibl):
        k = _block_ende(zs, (orte or {}).get(mod), i_start + 1, i_ende + 1)
        if k is None or k > i_ende:
            return None
        stellen.add(k)
    if len(stellen) != 1:
        return None
    k = stellen.pop()
    while k > i_start + 1 and not zs[k - 1]:
        k -= 1                                  # Leerzeile davor gehört zum nächsten Block
    anker = zs[k]
    if not anker or zs.count(anker) != 1:
        return None                             # einfuegen_vor sucht die Zeile im Text – nur eindeutig
    return roh[k].strip()


def rahmen_oben(text, ende, eigene=()):
    """senf-sm-ibl-block-doppelt-n1: erste Inhaltszeile des (letzten) Rahmens – davor kommen späte ⚠-Zeilen („⚠ oben“).
    Nur wenn sie eindeutig im Text steht (einfuegen_vor sucht sie), sonst None."""
    roh = str(text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    zs = [" ".join(z.split()) for z in roh]
    try:
        i_ende = max(i for i, z in enumerate(zs) if z == ende)
    except ValueError:
        return None
    von = (rahmen_bereich(text, eigene) or (i_ende, i_ende))[0]
    if von > 0 and zs[von - 1] and zs[von - 1] not in RAHMEN_ZEILEN:
        return None                             # direkt darüber steht fremder Text → Anfang nicht sicher
    k = next((i for i in range(von, i_ende + 1) if zs[i]), None)
    if k is None or zs.count(zs[k]) != 1:
        return None
    return roh[k].strip()


def ibl_texte_von(liste):
    """ibl_zeilen-Ergebnis → {modul: [Sätze ohne Überschrift]} (für die ⚠-Prüfzeilen im Senf-Rahmen)."""
    out = {}
    for k, zeilen in liste or []:
        if "_" in str(k):
            out.setdefault(str(k).rsplit("_", 1)[-1].lower(), []).extend(z for z in zeilen if not ist_ibl_titel(z))
    return out


def _zeilen_im_text(text):
    return {" ".join(z.split()) for z in str(text or "").replace("\r", "\n").split("\n") if z.strip()}


def neue_zeilen(zeilen, text):
    """Inhaltszeilen, die noch nicht (als ganze Zeile) im Fenstertext stehen. Rahmenzeilen zählen nie (der Rahmen kommt
    beim Einfügen dazu bzw. steht schon). Altformat: eine Zeile gilt auch ohne ihre Marke als da (nach „Übernehmen“
    steht „Gelenkerguss“ statt „[SENF] Gelenkerguss“ – nie noch einmal)."""
    da = _zeilen_im_text(text)
    da |= {" ".join(ohne_marken(z).split()) for z in da}
    da |= {_aufbau.NUMMER.sub("", z) for z in da}      # „1. Pes planus links.“ = „Pes planus links.“
    da |= {_senf.ohne_senf_wort(z) for z in da}       # senf-rahmen-ohne-wort-n1: Zeile aus der Fassung mit „Senf“ = da

    def neu(z):
        if ist_hinweis(z):
            return " ".join(z.split()) not in da
        return not ist_rahmen(z) and " ".join(_aufbau.NUMMER.sub("", z).split()) not in da and " ".join(z.split()) not in da and " ".join(ohne_marken(z).split()) not in da
    # senf-struktur-aufraeumen-n1: Leerzeilen (zwischen den Blöcken) zählen nie selbst – sie gehen nur mit, wenn die
    # nächste Inhaltszeile neu ist (sonst wären sie immer „neu“ → Kontrolle schlägt fehl, Wiederholung)
    out = []
    for i, z in enumerate(zeilen):
        if not str(z).strip() or _aufbau.ist_nackt(z):
            nxt = next((y for y in zeilen[i + 1:] if str(y).strip() and not ist_rahmen(y) and not _aufbau.ist_nackt(y)),
                       None)
            if nxt is not None and neu(nxt) and out[-1:] != [z]:
                out.append(z)
        elif neu(z):
            out.append(z)
    return out


def block(zeilen, text_vorher, leerzeile=False):
    """Einfüge-Text fürs Ende des Diktats: eigene Zeilen, mit Zeilenumbruch davor, wenn schon Text dasteht. leerzeile =
    genau eine Leerzeile zwischen Diktat und Vorschlag (seit der obere Strich weg ist, Peter 22.12.2026)."""
    t = "\r\n".join(zeilen)
    vorher = str(text_vorher or "")
    if leerzeile and vorher.strip():
        kern = _roh_zeilen(vorher)
        leer = 0
        while kern and not kern[-1].strip():
            kern.pop()
            leer += 1
        return "\r\n" * max(0, 2 - leer) + t
    if vorher.strip() and not vorher.endswith(("\r", "\n")):
        t = "\r\n" + t
    return t


def hat_senf(text):
    """Steht noch ein Rahmen (Start oder Ende, jede Art) oder eine alte „[SENF“-Marke im Text? Strich-Rahmen
    (senf-rahmen-ohne-wort-n1) nur als ganze Zeile – ein gewöhnlicher Strich bzw. eine längere/kürzere Strichzeile nie."""
    t = str(text or "")
    if MARKE in t or _HINWEIS.search(t) or any(r in t for r in RAHMEN_ZEILEN if r not in RAHMEN_NUR_STRICH):
        return True
    return any(z in RAHMEN_NUR_STRICH for z in _zeilen_im_text(t))


_RAHMEN_ODER = "|".join(re.escape(r) for r in sorted(RAHMEN_ZEILEN, key=len, reverse=True))
_RAHMEN_MIT_UMBRUCH = re.compile(r"(?m)^[ \t]*(?:" + _RAHMEN_ODER + r")[ \t]*(?:\r\n|\r|\n)")
_RAHMEN_AM_ENDE = re.compile(r"(?:\r\n|\r|\n|\A)[ \t]*(?:" + _RAHMEN_ODER + r")[ \t]*$")


def an_zeilengrenze(rt, i, mk):
    """Treffer der Marke mk an Stelle i in rt – zählt er? Strich-Rahmenzeilen nur als ganze Zeile (davor Zeilenanfang,
    danach Zeilenende/Textende, Leerzeichen/Tab erlaubt), damit „——————————“ nie aus einer längeren Strichzeile oder
    einem Text mit Strichen herausgeschnitten wird. Alte Marken (mit Wort) wie bisher überall."""
    kern = str(mk).strip("\r\n")
    if kern not in RAHMEN_NUR_STRICH:
        return True
    j = i + str(mk).index(kern)
    a = j
    while a > 0 and rt[a - 1] in " \t":
        a -= 1
    e = j + len(kern)
    while e < len(rt) and rt[e] in " \t":
        e += 1
    return (a == 0 or rt[a - 1] in "\r\n") and (e == len(rt) or rt[e] in "\r\n")


def zeile_suchen(rt, zeile):
    """Letzte Stelle von zeile in rt (wie rfind), Strich-Rahmenzeilen nur als ganze Zeile; -1 = nicht da."""
    i = rt.rfind(zeile)
    while i >= 0 and not an_zeilengrenze(rt, i, zeile):
        i = rt.rfind(zeile, 0, i + len(zeile) - 1) if i > 0 else -1
    return i


def zeilen_anfang(rt, index, zeile):
    """Anfang der index-ten Zeile von rt, wenn dort genau zeile steht (Leerraum außen egal), sonst -1."""
    for n, m in enumerate(re.finditer(r"([^\r\n]*)(\r\n|\r|\n|\Z)", rt)):
        if n == index:
            return m.start() if m.group(1).strip() == str(zeile).strip() else -1
        if not m.group(2):
            break
    return -1


def ohne_marken(text):
    """Text nach „Übernehmen“: Rahmenzeilen samt Zeilenumbruch weg, alte „[SENF] “/„[SENF]“ weg, sonst nichts."""
    t = str(text or "")
    for mk in hinweis_marken(t):                    # senf-ibl-bestaetigung-n1: „[nur Hinweis: …]“ samt Zeile
        t = t.replace(mk, "")
    t = _RAHMEN_MIT_UMBRUCH.sub("", t)
    t = _RAHMEN_AM_ENDE.sub("", t)
    return t.replace(SENF_FOLGE, "").replace(MARKE_KURZ, "")


def uebernehmen_marken():
    """Was „Übernehmen“ im Fenster löscht (api.marken_entfernen, erste passende gewinnt): Startzeile mit dem Umbruch
    danach, Endzeile mit dem Umbruch davor, sonst die Zeile allein; dazu die alten Marken."""
    out = []
    for arten, nachtraege in ((RAHMEN_ARTEN, RAHMEN_NACHTRAG), (RAHMEN_ALT, RAHMEN_NACHTRAG_ALT)):
        for art, (start, ende) in arten.items():
            out += [start + "\r\n", start + "\r", start + "\n", "\r\n" + ende, "\r" + ende, "\n" + ende]
            n = nachtraege[art]
            out += [n + "\r\n", n + "\r", n + "\n"]
    return tuple(dict.fromkeys(out)) + RAHMEN_ZEILEN + (SENF_FOLGE, MARKE_KURZ)


def kuerzel_liste(roh, standard=SM_STANDARD):
    return _senf.kuerzel_liste(roh, standard)


# ───────────────────────────── Merker (einmal je Diktatnummer) ─────────────────────────────
class Merker:
    """Was je Diktatnummer schon eingefügt wurde: lokal (%LOCALAPPDATA%\\RaKScribe\\speechmagic) und auf X: (gilt auch
    nach Wiederöffnen an einem anderen PC). Gelesen wird aus beiden; ein Eintrag gilt, sobald EINE Stelle ihn hat."""

    def __init__(self, ordner_lokal, ordner_x=None, jetzt=time.time):
        self.lokal, self.x, self.jetzt = ordner_lokal, ordner_x, jetzt

    def _ordner(self):
        out = [self.lokal] if self.lokal else []
        if self.x and str(self.x).strip().lower() not in ("aus", "-", ""):
            out.append(_umzug.x_pfad(self.x))
        return out

    def lesen(self, nr):
        d = {"nr": nr, "eingefuegt": {}, "senf_offen": False, "unbestaetigt": {}, "zeilen": []}
        for o in self._ordner():
            try:
                with open(os.path.join(o, f"{nr}.json"), encoding="utf-8") as f:
                    x = json.load(f)
            except (OSError, ValueError):
                continue
            if isinstance(x, dict):
                d["eingefuegt"].update(x.get("eingefuegt") or {})
                d["unbestaetigt"].update(x.get("unbestaetigt") or {})
                d["senf_offen"] = d["senf_offen"] or bool(x.get("senf_offen"))
                zz = x.get("zeilen")
                d["zeilen"] += [h for h in (zz if isinstance(zz, list) else []) if h not in d["zeilen"]]
        # bestätigt ist, was in KEINER Stelle mehr als unbestätigt steht (bestaetigen schreibt alle Stellen)
        d["unbestaetigt"] = {k: v for k, v in d["unbestaetigt"].items() if k in d["eingefuegt"]}
        return d

    def schreiben(self, nr, schluessel=(), senf_offen=None, unbestaetigt=False, zeilen=()):
        """Einträge ergänzen → True, wenn mindestens eine Stelle geschrieben wurde. sm-waechter-eingefroren-n1:
        unbestaetigt=True = unmittelbar VOR dem Einfügen (bestaetigen() nach dem Einfügen-Aufruf; bleibt es stehen, ist
        der Wächter mitten im Einfügen abgestürzt → beim nächsten Öffnen prüft er den Text und fügt ggf. erneut ein)."""
        d = self.lesen(nr)
        z = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(self.jetzt()))
        for k in schluessel:
            d["eingefuegt"].setdefault(k, z)
            if unbestaetigt:
                d["unbestaetigt"][k] = z
        if not d["unbestaetigt"]:
            d.pop("unbestaetigt", None)
        # befund-gliederung-mehrere-regionen-n1: Prüfwerte der eingefügten Zeilen (zeilen_hash, kein Text) – daran erkennt
        # der Wächter beim Wiederöffnen den Vorschlag ohne oberen Strich (rahmen_bereich)
        d["zeilen"] = (d["zeilen"] + [h for h in dict.fromkeys(map(zeilen_hash, zeilen)) if h not in d["zeilen"]])[-400:]
        if not d["zeilen"]:
            d.pop("zeilen")
        if senf_offen is not None:
            d["senf_offen"] = bool(senf_offen)
        d["zeit"] = z
        ok = False
        for o in self._ordner():
            try:
                os.makedirs(o, exist_ok=True)
                p = os.path.join(o, f"{nr}.json")
                tmp = f"{p}.{os.getpid()}.tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(d, f, ensure_ascii=False)
                os.replace(tmp, p)
                ok = True
            except OSError:
                continue
        return ok

    def zuruecknehmen(self, nr, schluessel):
        """Einträge wieder austragen (Einfügen nachweislich gescheitert) – an JEDER Stelle, sonst gälte er über die andere
        weiter. → True, wenn mindestens eine Stelle geschrieben wurde."""
        weg = set(schluessel)
        z = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(self.jetzt()))
        ok = False
        for o in self._ordner():
            p = os.path.join(o, f"{nr}.json")
            try:
                with open(p, encoding="utf-8") as f:
                    x = json.load(f)
            except (OSError, ValueError):
                continue
            if not isinstance(x, dict):
                continue
            x["eingefuegt"] = {k: v for k, v in (x.get("eingefuegt") or {}).items() if k not in weg}
            if "unbestaetigt" in x:
                x["unbestaetigt"] = {k: v for k, v in (x.get("unbestaetigt") or {}).items() if k not in weg}
                if not x["unbestaetigt"]:
                    x.pop("unbestaetigt")
            x["zeit"] = z
            try:
                tmp = f"{p}.{os.getpid()}.tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(x, f, ensure_ascii=False)
                os.replace(tmp, p)
                ok = True
            except OSError:
                continue
        return ok

    def bestaetigen(self, nr, schluessel):
        """sm-waechter-eingefroren-n1: Einfügen-Aufruf ist zurück (egal wie) → „unbestätigt“ an jeder Stelle austragen."""
        weg = set(schluessel)
        ok = False
        for o in self._ordner():
            p = os.path.join(o, f"{nr}.json")
            try:
                with open(p, encoding="utf-8") as f:
                    x = json.load(f)
            except (OSError, ValueError):
                continue
            if not isinstance(x, dict) or not set(x.get("unbestaetigt") or {}) & weg:
                continue
            x["unbestaetigt"] = {k: v for k, v in (x.get("unbestaetigt") or {}).items() if k not in weg}
            if not x["unbestaetigt"]:
                x.pop("unbestaetigt")
            try:
                tmp = f"{p}.{os.getpid()}.tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(x, f, ensure_ascii=False)
                os.replace(tmp, p)
                ok = True
            except OSError:
                continue
        return ok

    def aufraeumen(self, tage=MERKER_TAGE):
        """Lokale Merker älter als tage löschen (nur <11 Ziffern>.json)."""
        n = 0
        try:
            for name in os.listdir(self.lokal):
                p = os.path.join(self.lokal, name)
                if re.fullmatch(r"\d{11}\.json", name) and self.jetzt() - os.path.getmtime(p) > tage * 86400:
                    os.remove(p)
                    n += 1
        except OSError:
            pass
        return n


# ───────────────────────────── Ablauf je Fenster ─────────────────────────────
class Sitzung:
    def __init__(self, hwnd, titel, benutzer, nr, t0, senf_an, ibl_an):
        self.hwnd, self.titel, self.benutzer, self.nr, self.t0 = hwnd, titel, benutzer, nr, t0
        self.senf_an, self.ibl_an = senf_an, ibl_an
        self.senf_fertig = not senf_an          # nichts mehr zu tun (eingefügt, gemerkt oder aufgegeben)
        self.senf_offen = []                    # fertige Senf-Zeilen, die noch eingefügt werden müssen
        self.senf_naechst = 0.0
        self.ibl_offen = {}                     # schlüssel → Zeilen
        self.ibl_orte = {}                      # senf-sm-ibl-block-doppelt-n1: {modul: Titel der Untersuchung}
        self.ibl_gemischt = set()               # senf-becken-ibl-mischen-n1: Module, die im Senf-Text stehen (VM)
        self.ibl_misch = set()                  # befund-gliederung-…-n1: ibl:-Schlüssel, deren Sätze im Vorschlag stehen
        self.misch_neu = set()                  # … dieselben für die zuletzt gebauten Zeilen (noch nicht eingefügt)
        self.aufbau_klar = False                # … Ablage in dieser Sitzung schon gelesen (mehrfach/ibl_orte gelten)
        self.mehrere_laufen = False             # … Ablage läuft noch und hat mehrere Untersuchungen
        self.mehrfach = False                   # … mehrere Untersuchungen (gegliederter Aufbau)
        self.eigen_hash = set()                 # … Prüfwerte früher eingefügter Zeilen (Merker) → eigene beim Lesen
        self.senf_laeuft = False                # … Senf-Ablage da, aber noch nicht fertig (SM_IBL wartet für HIPPO/KOALA)
        self.rho_weg = None                     # Rho: Merkdatei da / gestrichen (None = noch nicht gelesen)
        self.rho_da = False                     # Rho-Text steht im Fenster
        self.ibl_erledigt = set()
        self.ibl_naechst = 0.0
        self.text = ""
        self.text_zeit = 0.0
        self.senf_eingefuegt = False
        self.senf_v = None                      # Datei-Feld „v“, bis zu dem der Senf schon im Diktat steht (None = unbekannt)
        self.senf_bekannt = set()               # Senf-Zeilen, die schon einmal eingefügt/gesehen wurden (nie wieder anbieten)
        self.senf_nach = 0.0                    # nächste Nachlese nach dem Einfügen
        self.senf_offen_v = None                # „v“ der gerade offenen (noch nicht eingefügten) Zeilen
        self.mikro_gemeldet = None
        self.still_seit = None                  # Beginn der aktuell gemessenen Stille (None = spricht/unbekannt)
        self.still_max = 0.0                    # höchster Peak in der aktuellen Stille (Log, Schwelle einstellen)
        self.pegel_zeit = None                  # Zeit der letzten Pegel-Messung
        self.peaks = []                         # sm-pause-pegel-rg-n1: [(Zeit, Peak)] der letzten RAUSCH_FENSTER_S
        self.schwelle = PEGEL_STILL             # … zuletzt verwendete Stille-Schwelle und Rauschboden (Log)
        self.boden = None
        self.gemeldet = set()                   # Warte-Gründe, die schon geloggt sind (je Einfüge-Runde einmal)
        self.edit = None
        self.text_seit = None                   # Zeit der ERSTEN Lesung des aktuellen Textstands (Ruhe-Prüfung)
        self.ruhe_gemeldet = False
        self.gemeldet_dauer = set()             # nur einmal je Diktat geloggte Hinweise (z. B. Feld gesperrt)
        self.versuch = 0                        # Einfüge-Versuche seit dem letzten bestätigten Einfügen (≤ VERSUCHE)
        self.versuch_naechst = 0.0
        self.aufgegeben = False                 # VERSUCHE erreicht → in dieser Sitzung nichts mehr (nächstes Öffnen erneut)
        self.kontrolle = None                   # (Zeit, Zeilen, Schlüssel, Rücknahme-Stand) des letzten Einfügens
        self.nachkontrollen = []                # [{zeiten, zeilen, schluessel, stand, vorher}] nach bestandener 3-s-Kontrolle
        self.kontrolle_vorher = None            # Fenstertext unmittelbar VOR dem letzten Einfügen (Neu-geladen-Erkennung)
        self.kontrolle_t0 = 0.0                 # Zeit des letzten Einfügens
        self.wieder_pruefen = False             # Wiederöffnen nach „Marke stand noch drin“: Senf fehlt → erneut einfügen
        self.senf_wartet = False                # sm-waechter-haenger-n1: „Senf noch nicht fertig – warte“ schon geloggt
        self.pid = None                         # sm-diktatnummer-unklar-n2: CASSpeechMagic-Prozess des Fensters
        self.eigene = set()                     # … von KaiScribe eingefügte/erkannte Zeilen (Beleg bei Titelwechsel)
        # kaiscribe-sm-becken-n1 Nachtrag 3 (RH 164): auffälliger Nachtrag (Vara ≥ 76, Senf jetzt auffällig) – Schlüssel →
        # Warntext; bleibt er uneingefügt (aufgegeben/Diktat zu), kommt die Warnung über warnen() + Log, nie still
        self.warn_offen = {}
        self.senf_befund = None                 # „befund“ der zuerst eingefügten Senf-Fassung (auffällig erst später?)
        self.ueberschrieben_n = 0               # Senf von SpeechMagic beim Erkennen überschrieben → so oft neu eingefügt
        self.fehler_n = 0                       # sm-runtimeerror-rg-n1: Fehler (Ausnahmen) in diesem Öffnen

    def text_neu(self, t, jetzt):
        """Neue Lesung des Textfelds merken; ändert sich der Text, beginnt die Ruhe-Zeit von vorn."""
        if self.text_seit is None or t != self.text:
            self.text_seit = jetzt
            if self.eigen_hash:
                self.eigene |= {z for z in _zeilen_im_text(t) if zeilen_hash(z) in self.eigen_hash}
        self.text, self.text_zeit = t, jetzt

    def ruhig(self, jetzt):
        """Fenster ≥ RUHE_ALTER_S alt UND Textfeld seit ≥ RUHE_GLEICH_S unverändert (Lesungen gleich)."""
        return (self.text_seit is not None and jetzt - self.t0 >= RUHE_ALTER_S
                and self.text_zeit - self.text_seit >= RUHE_GLEICH_S)


class Mitlesung:
    """birads-letzter-text-beim-schliessen-n1: EIN offenes Diktatfenster, nur gelesen. Bewusst keine Sitzung: ohne Merker,
    Senf, IB Lab, Warnung – was hier liegt, kann der Wächter nie einfügen. fremd = Kürzel weder in SM_SENF noch SM_IBL."""

    def __init__(self, hwnd, titel, benutzer, nr, t0, fremd=False, pid=None, kurz=None):
        self.hwnd, self.titel, self.benutzer, self.nr, self.t0 = hwnd, titel, benutzer, nr, t0
        self.fremd, self.pid = fremd, pid
        self.kurz = kurz                    # Fenstertitel ohne Nachricht (GetWindowText) beim Anlegen
        self.edit = None
        self.staende = []                   # [[erste Lesung, letzte Lesung, Text]] der letzten MITLESE_VERLAUF_S
        self.fehl_seit = None               # Beginn des ersten gescheiterten Versuchs seit der letzten guten Lesung
        self.naechst = 0.0
        self.dauer_max = 0.0                # längste Lesung (s)
        self.n = 0
        self.folge = None                   # fremd ohne Nummer: Vorgänger-Lesung (Fortsetzung im neuen Fenster)
        self.beleg = None
        self.zu_t, self.zu_text = 0.0, ""   # beim Schließen (Vergleich für eine Fortsetzung)

    def text(self):
        return self.staende[-1][2] if self.staende else None

    def gelesen(self, t, von, bis):
        """von = Beginn der Lesung (ab da kann sich der Text schon wieder geändert haben)."""
        self.n += 1
        self.dauer_max = max(self.dauer_max, bis - von)
        self.fehl_seit = None
        if self.staende and self.staende[-1][2] == t:
            self.staende[-1][1] = von
        else:
            self.staende.append([von, von, t])
        while len(self.staende) > 1 and self.staende[1][0] < von - MITLESE_VERLAUF_S:
            self.staende.pop(0)

    def verfehlt(self, von):
        if self.fehl_seit is None:
            self.fehl_seit = von

    def schluss(self, jetzt):
        """Letzter Stand beim Schließen → {text, alter_ms, luecke_ms, unsicher, geleert} (text None = nie gelesen).
        luecke = Zeit, in der sich der Text unbemerkt geändert haben kann: letzte gute Lesung bis zum ersten Versuch, den
        SpeechMagic nicht mehr beantwortet hat (Nachrichten kommen vor neuen Eingaben dran) bzw. bis zum Ende. Im Zweifel
        „unsicher“ (die Brücke drückt dann nichts); nie etwas ergänzt oder geraten."""
        if not self.staende:
            return {"text": None, "alter_ms": None, "luecke_ms": None, "unsicher": "nie gelesen", "geleert": False}
        _erst, zuletzt, t = self.staende[-1]
        geleert = False
        if not t.strip() and len(self.staende) > 1:
            vor = self.staende[-2]
            if jetzt - vor[1] <= MITLESE_LEER_S and vor[2].strip():
                t, geleert = vor[2], True       # SpeechMagic räumt das Feld beim Schließen
                zuletzt = vor[1]
        luecke = max(0.0, min(jetzt, self.fehl_seit if self.fehl_seit is not None else jetzt) - self.staende[-1][1])
        unsicher = ""
        if luecke > MITLESE_LUECKE_MAX_S:
            unsicher = "letzte Lesung zu alt"
        elif not geleert:
            fn = _flach(t).split()
            for _a, _b, alt in self.staende[:-1]:
                fa = _flach(alt).split()
                if len("".join(fa)) >= FOLGE_MIN_ZEICHEN and _in_folge(fa, fn) < 0.5 * len(fa):
                    unsicher = "Text kurz vor dem Schließen großteils ersetzt"
        return {"text": t, "alter_ms": int(round(1000 * max(0.0, jetzt - zuletzt))),
                "luecke_ms": int(round(1000 * luecke)), "unsicher": unsicher, "geleert": geleert}


class Mitleser:
    """Liest offene Diktatfenster laufend mit (eigener Thread, siehe Thread._mitlesen). Nur lesende Aufrufe der api:
    titel_kurz (falls vorhanden), textfeld, text. Sperre nur um die Liste, nie um einen Fensteraufruf."""

    def __init__(self, api, jetzt=time.time, dauer=time.perf_counter):
        self.api, self.jetzt, self.dauer = api, jetzt, dauer
        self.offen = {}
        self.sperre = threading.Lock()

    def _kurz(self, hwnd):
        f = getattr(self.api, "titel_kurz", None)
        try:
            return f(hwnd) if f is not None else None
        except Exception:                    # noqa: BLE001
            return None

    def neu(self, hwnd, titel, benutzer, nr, t0, fremd=False, pid=None):
        m = Mitlesung(hwnd, titel, benutzer, nr, t0, fremd, pid, self._kurz(hwnd))
        with self.sperre:
            self.offen[hwnd] = m
        return m

    def nehmen(self, hwnd):
        with self.sperre:
            return self.offen.pop(hwnd, None)

    def leeren(self):
        with self.sperre:
            self.offen.clear()

    def liste(self):
        with self.sperre:
            return list(self.offen.values())

    def runde(self):
        """Alle fälligen Fenster einmal lesen → Sekunden bis zur nächsten Runde."""
        warte = MITLESE_SONST_S
        for m in self.liste():
            jetzt = self.jetzt()
            if jetzt < m.naechst <= jetzt + 2 * MITLESE_SONST_S:      # (Uhr zurückgestellt → sofort)
                warte = min(warte, m.naechst - jetzt)
                continue
            pause = self._lesen(m)
            m.naechst = self.jetzt() + pause
            warte = min(warte, pause)
        return max(0.01, warte)

    def _lesen(self, m):
        von, d0, t = self.jetzt(), self.dauer(), None
        try:
            if m.edit is None:
                m.edit = self.api.textfeld(m.hwnd)
            if m.edit is not None:
                t = self.api.text(m.edit)
            if t is not None and self._kurz(m.hwnd) != m.kurz:
                t = None                     # Titel gewechselt = anderes Diktat → dieser Text gehört nicht mehr hierher
        except Exception:                    # noqa: BLE001 – nur mitlesen, nie stören
            t = None
        d = max(0.0, self.dauer() - d0)
        with self.sperre:
            if self.offen.get(m.hwnd) is not m:
                return MITLESE_S             # inzwischen geschlossen
            if t is None:
                if m.staende:
                    m.verfehlt(von)
                if not m.staende or von - m.fehl_seit > MITLESE_VERLAUF_S:
                    m.edit = None            # Fenster baut sich noch (oder neu) auf → Feld neu suchen
                return MITLESE_S
            m.gelesen(t, von, von + d)
            mammo = bool(BIRADS_MAMMO.search(t))
            if not mammo:
                m.edit = None                # beim Aufbau vielleicht das falsche Feld gewählt
        return min(MITLESE_PAUSE_MAX_S, max(MITLESE_S if mammo else MITLESE_SONST_S, MITLESE_LAST * d))


def schwellen_text(cfg):
    """Startzeile des Wächters: „Stille-Schwelle 0.020, rg 0.035 + Rauschboden“ (cfg ohne Felder → Standard)."""
    je = dict(getattr(cfg, "sm_pegel_still_kuerzel", None) or {})
    return (f"Stille-Schwelle {float(getattr(cfg, 'sm_pegel_still', PEGEL_STILL) or PEGEL_STILL):.3f}"
            + "".join(f", {k} {v:.3f}" for k, v in sorted(je.items())) + " + Rauschboden")


def rauschboden(peaks, jetzt=None):
    """20.-Perzentil der Peaks [(t, p)] der letzten RAUSCH_FENSTER_S (None bei < RAUSCH_MIN_PROBEN Peaks)."""
    w = sorted(p for t, p in peaks if jetzt is None or jetzt - t <= RAUSCH_FENSTER_S + 1e-6)
    if len(w) < RAUSCH_MIN_PROBEN:
        return None
    return w[int(RAUSCH_PERZENTIL * (len(w) - 1))]


def still_schwelle(basis, boden):
    """Verwendete Schwelle: max(eingestellte Schwelle, Rauschboden × RAUSCH_FAKTOR), gedeckelt bei PEGEL_DECKEL."""
    x = basis if boden is None else max(basis, boden * RAUSCH_FAKTOR)
    return min(x, PEGEL_DECKEL)


def versuch_abstand(n):
    """Wartezeit nach dem n-ten gescheiterten Versuch (wachsend, danach gleichbleibend)."""
    return float(VERSUCH_ABSTAENDE_S[max(0, min(n, len(VERSUCH_ABSTAENDE_S)) - 1)])


def _norm_text(t):
    return str(t or "").replace("\r\n", "\n").replace("\r", "\n")


def _flach(t):
    return " ".join(_norm_text(t).split())


def folge_eigen(text, eigene=()):
    """sm-diktatnummer-unklar-n3: Text ohne alles, was KaiScribe eingefügt hat – Senf-Rahmen samt Inhalt, eingefügte
    Senf-/IB-Lab-Zeilen (`eigene`), „[SENF]“-Marken – Leerraum normalisiert (= was der Arzt diktiert hat)."""
    weg = {" ".join(str(z).replace(SENF_FOLGE, "").replace(MARKE_KURZ, "").split()) for z in eigene}
    weg.discard("")
    aus, im_rahmen = [], False
    for z in _norm_text(text).split("\n"):
        k = z.strip()
        if k in RAHMEN_ZEILEN:
            im_rahmen = k not in RAHMEN_ENDEN
            continue
        if im_rahmen:
            continue
        k = " ".join(k.replace(SENF_FOLGE, "").replace(MARKE_KURZ, "").split())
        if k and k not in weg:
            aus.append(k)
    return " ".join(aus)


def _in_folge(a, b):
    """Wie viele Wörter von a stehen in gleicher Reihenfolge in b? (längste gemeinsame Teilfolge, Wortebene)"""
    if not a or not b:
        return 0
    pos = {}
    for i, w in enumerate(b):
        pos.setdefault(w, []).append(i)
    # Hunt-Szymanski: LCS über die Positionen in b (schnell auch bei langen Texten)
    spitzen = []
    for w in a:
        for j in reversed(pos.get(w, ())):
            k = bisect.bisect_left(spitzen, j)
            if k == len(spitzen):
                spitzen.append(j)
            else:
                spitzen[k] = j
    return len(spitzen)


_FLOSKEL = re.compile(r"^(?:[^:]{0,60}:|(?:[^:]{0,60}:\s*)?(?:unauffällig|nicht beurteilbar|ohne besonderheiten|auffällig|"
                      r"kein ergebnis)\.?|senf\b.*|vorschlag\b.*|vergleich\s*:.*|\(weitere serie läuft…?\))$", re.I)


def folge_floskel(z):
    """sm-diktatnummer-unklar-n4: Zeile, die bei vielen Patienten gleich ist (Titel „LWS und Hüfte:“, Sammel-Titel „IB Lab /
    Rho:“, „LWS: unauffällig“, „Senf: …“, „Vergleich: …“, Rahmen) oder Abgleich-Zeile („IB Lab: …“, „⚠ …“, „Rho: …“ –
    Bausteinsätze, oft gleich) → zählt nie als Beleg."""
    k = " ".join(str(z or "").replace(SENF_FOLGE, "").replace(MARKE_KURZ, "").split())
    return not k or k in RAHMEN_ZEILEN or bool(_FLOSKEL.match(k)) or _senf.ist_zusatz(k) or bool(IBL_PRAEFIX.match(k))


def folge_eigene_zeilen(alt, neu, eigene=()):
    """sm-diktatnummer-unklar-n4: eigene Zeilen dieser Sitzung (≥ FOLGE_ZEILE_MIN, keine Floskel), die als Zeile im Text
    der vorigen Sitzung stehen → (N, M, Zeichen der M ohne Leerraum): M = davon wörtlich im neuen Fenster."""
    zeilen_alt = {" ".join(z.replace(SENF_FOLGE, "").replace(MARKE_KURZ, "").split()) for z in _norm_text(alt).split("\n")}
    fn = " " + " ".join(_flach(neu).replace(SENF_FOLGE, "").replace(MARKE_KURZ, "").split()) + " "
    kand = {" ".join(str(z).replace(SENF_FOLGE, "").replace(MARKE_KURZ, "").split()) for z in eigene}
    kand = [z for z in kand if len(z) >= FOLGE_ZEILE_MIN and not folge_floskel(z) and z in zeilen_alt]
    drin = [z for z in kand if f" {z} " in fn]
    return len(kand), len(drin), sum(len(z.replace(" ", "")) for z in drin)


def _rahmen_inhalt_bearbeitet(text, eigene):
    """befund-gliederung-mehrere-regionen-n1: der Arzt hat jede Vorschlagszeile angerührt, keine steht mehr wörtlich da.
    Nur fürs Messen (Fortsetzungs-Beleg), nie zum Ersetzen: Zeilen über der Endzeile, in denen ≥ 80 % der Wörter einer
    eigenen Zeile (≥ 5 Wörter, keine Floskel) in Reihenfolge stehen. Sonst leer = kein Beleg."""
    zs = _norm_text(text).split("\n")
    ende = max((i for i, z in enumerate(zs) if z.strip() in RAHMEN_ENDEN), default=None)
    if ende is None:
        return ""
    kand = [w for w in (str(z).split() for z in eigene if not folge_floskel(z)) if len(w) >= 5]
    aus = []
    for z in zs[:ende]:
        w = z.replace(SENF_FOLGE, "").replace(MARKE_KURZ, "").split()
        if not folge_floskel(z) and any(_in_folge(k, w) >= 0.8 * len(k) for k in kand):
            aus.append(" ".join(w))
    return " ".join(aus)


def rahmen_inhalt(text, eigene=()):
    """sm-diktatnummer-unklar-n5: Zeilen INNERHALB eines Senf-Rahmens ohne Floskeln (der patientenbezogene Senf) als ein
    flacher Text. Ohne oberen Strich: nur die nachweislich eigenen Zeilen über der Endzeile (rahmen_bereich)."""
    alt_start = any(z in RAHMEN_ZEILEN and z not in RAHMEN_ENDEN for z in _zeilen_im_text(text))
    if not alt_start:
        b = rahmen_bereich(text, eigene)
        if b is None:
            return ""
        zs = [" ".join(z.replace(SENF_FOLGE, "").replace(MARKE_KURZ, "").split()) for z in _roh_zeilen(text)[b[0]:b[1]]]
        return " ".join(z for z in zs if not folge_floskel(z)) or _rahmen_inhalt_bearbeitet(text, eigene)
    aus, im_rahmen = [], False
    for z in _norm_text(text).split("\n"):
        k = z.strip()
        if k in RAHMEN_ZEILEN:
            im_rahmen = k not in RAHMEN_ENDEN
            continue
        if im_rahmen and not folge_floskel(k):
            aus.append(" ".join(k.replace(SENF_FOLGE, "").replace(MARKE_KURZ, "").split()))
    return " ".join(aus)


def folge_mass(alt, neu, eigene=()):
    """sm-diktatnummer-unklar-n3: Vergleich alt/neu NUR als Zahlen (nie Text im Log): Zeichen ohne Leerraum, gemeinsamer
    Anfang (% von alt), Wörter von alt in neu (% ohne Reihenfolge), Abdeckung in Reihenfolge (% ganzer Text und ohne
    KaiScribe-Zeilen), Senf-Rahmen alt/neu, neu = Anfangsstück von alt, alt = Anfangsstück von neu."""
    fa, fn = _flach(alt), _flach(neu)
    ea, en = folge_eigen(alt, eigene), folge_eigen(neu, eigene)
    n = 0
    for x, y in zip(fa, fn):
        if x != y:
            break
        n += 1
    wa, wn, wea, wen = fa.split(), fn.split(), ea.split(), en.split()
    rest = {}
    for w in wn:
        rest[w] = rest.get(w, 0) + 1
    drin = 0
    for w in wa:
        if rest.get(w):
            rest[w] -= 1
            drin += 1

    def pz(x, y):
        return round(100.0 * x / y) if y else 0
    ri = rahmen_inhalt(alt, eigene).split()
    f_ganz, f_rahmen = _in_folge(wa, wn), _in_folge(ri, wn)
    # Typ B: alt ohne die Rahmenzeilen selbst (die fehlen bei „Rahmen weg“ per Definition)
    wor = " ".join(z.strip() for z in _norm_text(alt).split("\n") if z.strip() not in RAHMEN_ZEILEN).split()
    return {"alt": len(fa.replace(" ", "")), "neu": len(fn.replace(" ", "")),
            "alt_eigen": len(ea.replace(" ", "")), "neu_eigen": len(en.replace(" ", "")),
            "anfang": pz(n, len(fa)), "worte": pz(drin, len(wa)),
            "folge": pz(f_ganz, len(wa)), "folge_eigen": pz(_in_folge(wea, wen), len(wea)),
            "eigen_drin": bool(ea) and ea in en, "rahmen_alt": hat_senf(alt), "rahmen_neu": hat_senf(neu),
            "neu_anfang_von_alt": bool(fn) and len(fn) < len(fa) and fa.startswith(fn),
            "alt_anfang_von_neu": bool(fa) and len(fa) < len(fn) and fn.startswith(fa),
            # sm-diktatnummer-unklar-n5 (Typ B): Rahmen-Inhalt (ohne Floskeln) von alt und seine Abdeckung in neu
            "rahmen_inhalt": len("".join(ri)), "folge_rahmen": pz(f_rahmen, len(ri)),
            "folge_genau": (100.0 * f_ganz / len(wa)) if wa else 0.0,
            "folge_rahmen_genau": (100.0 * f_rahmen / len(ri)) if ri else 0.0,
            "alt_ohne_rahmen": len("".join(wor)),
            "folge_ohne_rahmen_genau": (100.0 * _in_folge(wor, wn) / len(wor)) if wor else 0.0,
            **dict(zip(("eigene_alt", "eigene_neu", "eigene_zeichen"), folge_eigene_zeilen(alt, neu, eigene)))}


def folge_rahmen_weg(m):
    """sm-diktatnummer-unklar-n5 (Typ B): „Rahmen weg, Text sonst gleich“ – alt mit Rahmen, neu ohne; der Text von alt
    ohne die beiden Rahmenzeilen (≥ FOLGE_RAHMEN_WEG_ZEICHEN) steht zu ≥ FOLGE_RAHMEN_WEG_ANTEIL in Reihenfolge in neu, und
    der Rahmen-Inhalt von alt (Senf dieses Patienten, ohne Floskeln, ≥ FOLGE_MIN_ZEICHEN) ebenso. Vorlage allein reicht nie
    (fremder Patient → anderer Senf → Rahmen-Inhalt fehlt)."""
    return bool(m["rahmen_alt"] and not m["rahmen_neu"] and m["alt_ohne_rahmen"] >= FOLGE_RAHMEN_WEG_ZEICHEN
                and m["folge_ohne_rahmen_genau"] >= 100 * FOLGE_RAHMEN_WEG_ANTEIL - 1e-9
                and m["rahmen_inhalt"] >= FOLGE_MIN_ZEICHEN
                and m["folge_rahmen_genau"] >= 100 * FOLGE_RAHMEN_WEG_ANTEIL - 1e-9)


def folge_mass_text(m):
    """Kurzform für das Log (nur Zahlen/ja-nein)."""
    if not m:
        return ""
    jn = lambda b: "ja" if b else "nein"  # noqa: E731
    return (f"alt {m['alt']}/neu {m['neu']} Zeichen, ohne KaiScribe-Zeilen {m['alt_eigen']}/{m['neu_eigen']}, "
            f"Anfang gleich {m['anfang']} %, Wörter {m['worte']} %, in Reihenfolge {m['folge']} % "
            f"(ohne KaiScribe-Zeilen {m['folge_eigen']} %), Rahmen alt {jn(m['rahmen_alt'])}/neu {jn(m['rahmen_neu'])}, "
            f"neu = Anfang von alt {jn(m['neu_anfang_von_alt'])}, alt = Anfang von neu {jn(m['alt_anfang_von_neu'])}, "
            f"eigene Zeilen alt {m.get('eigene_alt', 0)} / davon in neu {m.get('eigene_neu', 0)}"
            + (f", Rahmen-Inhalt {m['rahmen_inhalt']} Zeichen zu {m.get('folge_rahmen', 0)} % in neu"
               if m.get("rahmen_inhalt") else ""))


_ZITAT = re.compile(r"(['\"“„«])([^'\"“”„«»]{25,})(['\"”“»])")


def fehler_kurz(e, grenze=FEHLER_TEXT_MAX):
    """sm-runtimeerror-rg-n1: „<Typ>: <Meldung>“ für Log und Fehler-Datei – eine Zeile, gekürzt; längere Zitate in der Meldung
    (könnten Diktat-/Senf-Text sein, z. B. KeyError/ValueError mit dem Wert) werden durch „…“ ersetzt."""
    m = " ".join(str(e).split())
    m = _ZITAT.sub(lambda x: f"{x.group(1)}…{x.group(3)}", m)
    t = type(e).__name__ + (f": {m}" if m else "")
    return t if len(t) <= grenze else t[: grenze - 1] + "…"


def prozess_lage(threads=None, haupt=None):
    """sm-runtimeerror-rg-n1: Lage des Prozesses für die Fehler-Datei (ohne Patientendaten): Anzahl Threads (je Name),
    lebt der Hauptthread, unter Windows Speicher des Prozesses und freie Zusage (Commit) des PCs."""
    teile = []
    try:
        ts = list(threads if threads is not None else threading.enumerate())
        namen = {}
        for t in ts:
            n = re.sub(r"\d+", "#", str(getattr(t, "name", "?")))
            namen[n] = namen.get(n, 0) + 1
        teile.append(f"Threads {len(ts)} (" + ", ".join(f"{k} ×{v}" if v > 1 else k for k, v in sorted(namen.items()))
                     + ")")
        h = haupt if haupt is not None else threading.main_thread()
        teile.append("Hauptthread " + ("lebt" if h.is_alive() else "BEENDET"))
    except Exception as e:      # noqa: BLE001
        teile.append(f"Threads ? ({type(e).__name__})")
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes as w

            class _Mem(ctypes.Structure):
                _fields_ = [("dwLength", w.DWORD), ("dwMemoryLoad", w.DWORD)] + [
                    (n, ctypes.c_uint64) for n in ("tot", "avail", "totPage", "availPage", "totVirt", "availVirt", "ext")]

            class _Pmc(ctypes.Structure):
                _fields_ = [("cb", w.DWORD), ("PageFaultCount", w.DWORD)] + [
                    (n, ctypes.c_size_t) for n in ("PeakWS", "WS", "QPPP", "QPP", "QPNPP", "QNPP", "Pagefile", "PeakPagefile")]
            m = _Mem()
            m.dwLength = ctypes.sizeof(m)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
                teile.append(f"PC: Speicher {m.dwMemoryLoad} % belegt, Zusage frei {m.availPage // 2 ** 20} MB "
                             f"von {m.totPage // 2 ** 20} MB")
            p = _Pmc()
            p.cb = ctypes.sizeof(p)
            k = ctypes.windll.kernel32
            k.GetCurrentProcess.restype = ctypes.c_void_p
            if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(k.GetCurrentProcess()), ctypes.byref(p), p.cb):
                teile.append(f"Wächter: {p.Pagefile // 2 ** 20} MB privat, {p.WS // 2 ** 20} MB Arbeitssatz")
            hz = w.DWORD(0)
            if k.GetProcessHandleCount(ctypes.c_void_p(k.GetCurrentProcess()), ctypes.byref(hz)):
                teile.append(f"{hz.value} Handles")
        except Exception as e:  # noqa: BLE001
            teile.append(f"Speicher ? ({type(e).__name__})")
    return "; ".join(teile)


class FehlerProtokoll:
    """sm-runtimeerror-rg-n1: Traceback je Fehler in <ordner>\\<PC>.log (rotierend, FEHLER_DATEI_MAX × FEHLER_DATEI_ALT).
    Kopfzeile maschinenlesbar für den Melder am Hetzner (tools/sm_fehler_melder.py):
      === 2026-12-17 13:08:18 · RAKCLIENT04/plaza · 3.35.40 · pid 2520 · Fehler in Folge 3 · RuntimeError ===
    Danach „Meldung:“ (fehler_kurz), „Lage:“ (prozess_lage) und der Traceback (nur Code-Zeilen, die letzte Zeile = Meldung
    gekürzt). Keine Diktatnummer, kein Text. Schreibfehler werden verschluckt (nie den Wächter stören)."""

    def __init__(self, ordner, host, wer, version, jetzt=time.time, lage=prozess_lage):
        self.ordner, self.host, self.wer, self.version = ordner, host, wer, version
        self.jetzt, self.lage = jetzt, lage
        self.pfad = os.path.join(ordner, f"{host}.log")

    def _drehen(self):
        try:
            if os.path.getsize(self.pfad) < FEHLER_DATEI_MAX:
                return
        except OSError:
            return
        for i in range(FEHLER_DATEI_ALT - 1, 0, -1):
            if os.path.exists(f"{self.pfad}.{i}"):
                try:
                    os.replace(f"{self.pfad}.{i}", f"{self.pfad}.{i + 1}")
                except OSError:
                    pass
        try:
            os.replace(self.pfad, f"{self.pfad}.1")
        except OSError:
            pass

    def text(self, e, folge, wo=""):
        zeit = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.jetzt()))
        kopf = (f"=== {zeit} · {self.wer} · {self.version} · pid {os.getpid()} · Fehler in Folge {folge} · "
                f"{type(e).__name__} ===")
        try:
            tb = "".join(traceback.format_tb(e.__traceback__)) if e.__traceback__ is not None else ""
        except Exception:       # noqa: BLE001
            tb = ""
        try:
            lage = self.lage()
        except Exception as x:  # noqa: BLE001
            lage = f"? ({type(x).__name__})"
        zeilen = [kopf, f"Meldung: {fehler_kurz(e)}", f"Wo: {wo or '–'}", f"Lage: {lage}"]
        if tb:
            zeilen += ["Traceback (most recent call last):", tb.rstrip("\n"), fehler_kurz(e)]
        return "\n".join(zeilen) + "\n\n"

    def __call__(self, e, folge, wo=""):
        try:
            os.makedirs(self.ordner, exist_ok=True)
            self._drehen()
            with open(self.pfad, "a", encoding="utf-8") as f:
                f.write(self.text(e, folge, wo))
            return True
        except Exception:       # noqa: BLE001
            return False


class Haenger(Exception):
    """sm-waechter-haenger-n1: ein Einfüge-Aufruf ist nach EINFUEGEN_FRIST_S nicht zurück (Arbeits-Thread hängt weiter)."""

    def __init__(self, was, schritt=""):
        super().__init__(f"{was} hängt" + (f" ({schritt})" if schritt else ""))
        self.was, self.schritt = was, schritt


class Waechter:
    """Takt-Logik (ohne Windows): api liefert Fenster/Prozesse/Text/Mikrofon und fügt ein (Win32 bzw. Attrappe).
    warnen(nr, text) zeigt die Sicherheitsnetz-Warnung (im KaiScribe-Hauptthread)."""

    def __init__(self, api, cfg, merker, log=print, warnen=None, jetzt=time.time, lese_senf=_senf.lesen,
                 lese_ibl=ibl_bausteine_lesen, existiert=os.path.exists, ausloeser=None, entfernen=os.remove,
                 frist_s=EINFUEGEN_FRIST_S, neustart=None, uebergabe=None, pegel_lesen=None, fehler_protokoll=None,
                 sm_text=None, srd=None):
        self.api, self.cfg, self.merker, self.log = api, cfg, merker, log
        # sm-diktatnummer-unklar-n5 (Typ C): srd(nr) → None (keine .srd) | Kennung (Größe, Zeit) | SRD_FEHLER; None = aus
        self.srd = srd
        self.srd_warten = []           # zugegangene „unklar“-Fenster, die SRD_FRIST_S lang auf die .srd warten
        self.srd_n = 0                 # so oft als letztes Fenster eines Diktats eingeordnet (Selbsttest/Log)
        # birads-vorbelegen-sm-n1: sm_text(nr, kürzel, text, eigene) beim Schließen einer Sitzung mit Nummer (None = aus)
        self.sm_text = sm_text
        # birads-letzter-text-beim-schliessen-n1: laufend mitgelesene Fenster (kp/rg zusätzlich zur Sitzung; übrige Kürzel
        # NUR hier) – Thread._mitlesen liest, _ende holt den letzten Stand
        self.mitleser = Mitleser(api, jetzt=jetzt)
        self.mit_zu = []               # eben geschlossene Mitlesungen übriger Kürzel (Fortsetzung im neuen Fenster)
        self.warnen = warnen or (lambda nr, text: None)
        self.jetzt, self.lese_senf, self.lese_ibl, self.existiert = jetzt, lese_senf, lese_ibl, existiert
        self.sitzungen = {}            # hwnd → Sitzung | None (ignoriert)
        self.starts = {}               # pid → (erstellt, {nr, benutzer} | None)
        self.vergeben = set()          # pids, deren Befehlszeile schon einem Fenster gehört
        self.erster = True
        self._schalter = (None, -1e9)
        self.eingefuegt_n = 0
        self._uebernehmen = threading.Event()
        self.ausloeser, self.entfernen = ausloeser, entfernen     # live L2 21.11.: injizierte Tasten erreichen den Hook nicht
        # sm-waechter-haenger-n1: Frist je Einfüge-Aufruf (0/None = ohne Arbeits-Thread), neustart(grund) = Wächter-Prozess
        # neu starten (None: im KaiScribe-Fenster/Selbsttest – dann wartet er, bis der hängende Aufruf zurück ist)
        self.frist_s, self.neustart = frist_s, neustart
        self.uebergabe_von = list(uebergabe or [])    # offene Diktate des Vorgängers (nur beim ersten Takt)
        self.haenger_n = {}            # nr → Hänger in diesem Öffnen (geht mit der Übergabe an den Nachfolger)
        self.haengt = None             # (Arbeits-Thread, Zeit) eines abgebrochenen, noch nicht zurückgekehrten Aufrufs
        self.wo = ""                   # wo der Takt gerade steht (Herzschlag-Log)
        # hwnd → {t, benutzer, titel, senf_an, ibl_an, gemeldet} der Fenster ohne Nummer (#699: Nachfrist NACHTRAG_S, dann
        # „Diktatnummer unklar“; die Dauer kommt beim Schließen ins Log)
        self.unklar = {}
        self.fenster_titel = {}        # #699: hwnd → Titel jedes bekannten Diktatfensters (Titelwechsel erkennen)
        self.takt_lang = []            # #699: (Zeit, Dauer) langer Takte (Diagnose bei „Diktatnummer unklar“)
        self.nachtrag_n = 0            # #699: Nummern, die erst nachträglich bestimmt wurden (Selbsttest/Log)
        # sm-diktatnummer-unklar-n2: eben beendete Sitzungen (Kandidaten für eine Fortsetzung im neuen Fenster) –
        # {s, t, hwnd, pid, titel, text, warnung, senf_offen}; die Warnung „Rahmen steht noch drin“ wartet hier
        self.zu = []
        self.fortsetzung_n = 0
        self.start_zuletzt = -1e18     # sm-diktatnummer-unklar-n3: Entstehung des jüngsten seit dem Start erfassten Prozesses
        self._starts_sperre = threading.Lock()   # #699: Startwache läuft in einem eigenen Thread
        # sm-pause-pegel-rg-n1: pegel_lesen() → (Standard, {kürzel: Schwelle}) | None – config.ini alle PEGEL_CFG_S neu
        self.pegel_lesen = pegel_lesen
        self._pegel_cfg = (None, -1e9)
        # sm-runtimeerror-rg-n1: fehler_protokoll(e, folge, wo) schreibt den Traceback (FehlerProtokoll); fehler_folge =
        # Fehler in Folge an diesem PC (zurück auf 0 bei jedem gelungenen Einfügen)
        self.fehler_protokoll = fehler_protokoll
        self.fehler_folge = 0
        self.fehler_n = 0
        self.ohne_thread = None        # Grund, falls der Arbeits-Thread nicht startbar war (dann direkt im Takt)
        self.wo_fehler = ""            # Schritt des zuletzt gescheiterten Einfüge-Aufrufs

    # sm-waechter-haenger-n1: jeder Einfüge-Aufruf mit harter Frist
    def _mit_frist(self, was, fn, *args):
        if not self.frist_s:
            return fn(*args)
        erg = {}

        def lauf():
            try:
                erg["r"] = fn(*args)
            except BaseException as e:      # noqa: BLE001 – im Takt-Thread weiterwerfen
                erg["e"] = e
        t = threading.Thread(target=lauf, name=f"sm-{was}", daemon=True)
        try:
            t.start()
        except RuntimeError as e:
            # sm-runtimeerror-rg-n1: kein neuer Thread möglich (live 17.12. RAKCLIENT04) → direkt im Takt-Thread einfügen,
            # statt jedes Diktat zu verlieren; einmal je Prozess ins Log, der Herzschlag wacht weiter über Hänger
            if self.ohne_thread is None:
                self.ohne_thread = fehler_kurz(e)
                self.log(f"[SM] Arbeits-Thread nicht startbar ({self.ohne_thread}) – füge ohne Frist direkt ein "
                         f"({prozess_lage()})")
                if self.fehler_protokoll is not None:
                    try:                     # Lage + Traceback in die Fehler-Datei (Folge 0: zählt nicht für den Melder)
                        self.fehler_protokoll(e, 0, f"Arbeits-Thread starten ({was})")
                    except Exception:        # noqa: BLE001
                        pass
            return fn(*args)
        t.join(self.frist_s)
        if t.is_alive():
            self.haengt = (t, self.jetzt())
            try:
                self.api.abbruch = True      # der hängende Aufruf schickt danach kein WM_PASTE mehr
            except Exception:
                pass
            raise Haenger(was, str(getattr(self.api, "schritt", "") or ""))
        if "e" in erg:
            raise erg["e"]
        return erg["r"]

    def _api(self, was, *args):
        self.wo = f"Einfügen ({was})"
        try:
            return self._mit_frist(was, getattr(self.api, was), *args)
        except Exception:
            self.wo_fehler = self.wo_jetzt()        # sm-runtimeerror-rg-n1: Schritt für die Fehler-Datei
            raise
        finally:
            self.wo = ""

    def wo_jetzt(self):
        """Für den Herzschlag: wo steht der Takt (beim Einfügen mit dem Schritt der Zwischenablage)?"""
        wo = self.wo
        schritt = str(getattr(self.api, "schritt", "") or "") if wo.startswith("Einfügen") else ""
        return wo + (f" – {schritt}" if schritt else "")

    def haengt_noch(self):
        """Abgebrochener Aufruf noch nicht zurück? (nur ohne Neustart, z. B. im KaiScribe-Fenster) → True = nicht einfügen."""
        if self.haengt is None:
            return False
        if self.haengt[0].is_alive():
            return True
        self.haengt = None
        try:
            self.api.abbruch = False
        except Exception:
            pass
        self.log("[SM] abgebrochenes Einfügen ist zurück – Einfügen wieder frei")
        return False

    def uebergabe(self):
        """Offene Diktate für den Nachfolger (keine Texte): hwnd, Titel, Kürzel, Nummer, Öffnungszeit, Hänger."""
        return [{"hwnd": s.hwnd, "titel": s.titel, "benutzer": s.benutzer, "nr": s.nr, "t0": s.t0,
                 "haenger": self.haenger_n.get(s.nr, 0)} for s in self.sitzungen.values() if s is not None] + [
                {"hwnd": m.hwnd, "titel": m.titel, "benutzer": m.benutzer, "nr": m.nr, "t0": m.t0, "haenger": 0}
                for m in self.mitleser.liste() if m.fremd and m.nr]

    def _rahmen_art(self):
        return getattr(self.cfg, "sm_senf_rahmen", RAHMEN_STANDARD)

    def _ibl_roh(self, s):
        """Bausteine der Sitzung (Ablage gelesen) bzw. None (SM_IBL aus/unklar)."""
        if not s.ibl_an:
            return None
        try:
            return self.lese_ibl(getattr(self.cfg, "ibl_ablage", "X:\\IBL-Vorbefunde"), s.nr)
        except Exception:
            return None

    def _ibl_liste(self, s):
        """ibl_zeilen der Sitzung (Ablage gelesen) bzw. None (SM_IBL aus/unklar)."""
        roh = self._ibl_roh(s)
        try:
            return None if roh is None else ibl_zeilen(roh)
        except Exception:
            return None

    def _ibl_module(self, s):
        """senf-struktur-vorrang-n1: Module, zu denen SM_IBL in dieser Sitzung Sätze einfügt (None = SM_IBL aus/unklar)."""
        liste = self._ibl_liste(s)
        return None if liste is None else ibl_module_von(liste)

    def _rho_ordner(self):
        return getattr(self.cfg, "rho_merk_ordner", None) or _umzug.x_pfad(_ra.MERK_ORDNER_STANDARD)

    def _rho_stand(self, s):
        """kaiscribe-rho-immer-automatisch-n1: Schalter und Merkdatei einmal je Diktat lesen."""
        if s.rho_weg is None:
            _ra.schalter_lesen(getattr(self.cfg, "rho_auto_datei", None) or _umzug.x_pfad(_ra.DATEI_STANDARD))
            s.rho_weg = _ra.merk_da(s.nr, self._rho_ordner())
        return {"text": s.text, "bekannt": s.senf_bekannt, "weg": s.rho_weg}

    def _rho_beobachten(self, s):
        """Steht der Rho-Text im Fenster und streicht ihn der Arzt (übriger Vorschlag bleibt), kommt er nirgends wieder –
        Merkdatei für den Formatierer am Schreibplatz."""
        if _ra.SM_TITEL in (s.text or ""):
            s.rho_da = True
        elif s.rho_da and _ra.an() and _ra.sm_gestrichen(s.text, s.senf_bekannt | s.eigene):
            s.rho_da, s.rho_weg = False, True
            _ra.merken_hintergrund(s.nr, self._rho_ordner(), self.log)
            self.log(f"[SM] {s.nr}: Rho-Text gestrichen – kommt nicht wieder")

    def _senf_zeilen(self, s, d):
        """senf_zeilen der Sitzung. Setzt s.mehrfach und s.misch_neu (ibl:-Schlüssel, deren Sätze in diesen Zeilen stehen –
        der Aufrufer übernimmt sie nach s.ibl_misch, wenn er die Zeilen wirklich einfügt)."""
        s.misch_neu = set()
        roh = self._ibl_roh(s)
        try:
            liste = None if roh is None else ibl_zeilen(roh, bisher=True)
        except Exception:
            liste = None
        s.ibl_orte = _senf.ibl_orte(d)          # senf-sm-ibl-block-doppelt-n1: Untersuchung je IB-Lab-Modul
        s.ibl_gemischt |= _senf.ibl_gemischt(d)     # senf-becken-ibl-mischen-n1: diese Module nie als eigener Block
        if liste and s.ibl_gemischt:
            liste = [(k, z) for k, z in liste if str(k).rsplit("_", 1)[-1].lower() not in s.ibl_gemischt]
        # befund-gliederung-mehrere-regionen-n1: IB-Lab-Sätze aller Module in Befund/Ergebnis der Untersuchung (nur bei
        # mehreren Untersuchungen) – außer sie stehen schon als eigener Block im Text bzw. wurden früher eingefügt
        module = {str(k).rsplit("_", 1)[-1].lower(): k for k, _ in liste or []}
        im_text = {m.group(1).strip().lower() for m in map(_IBL_TITEL.match, _zeilen_im_text(s.text)) if m}
        frei = {m for m, k in module.items() if m not in im_text
                and (k not in s.ibl_erledigt or k in s.ibl_misch or s.wieder_pruefen)}
        teile = {m: t for m, t in ibl_teile(roh).items() if m in frei} if liste else None
        drin = set()
        zust, zeilen = senf_zeilen(d, s.ibl_an, rahmen_art=self._rahmen_art(),
                                   ibl_module=None if liste is None else ibl_module_von(liste),
                                   ibl_texte=ibl_texte_von(liste) if liste else None, ibl_teile=teile, drin=drin,
                                   rho=self._rho_stand(s))
        if zust == "fertig":
            s.mehrfach, s.aufbau_klar = mehrfach(zeilen) or _aufbau.gemeinsam(d), True
            s.misch_neu = {k for k, _ in liste or [] if str(k).rsplit("_", 1)[-1].lower() in drin}
        return zust, zeilen

    def uebernehmen_anfordern(self):
        """Taste „Übernehmen“ (beliebiger Thread): beim nächsten Takt die Marken im offenen Diktat entfernen."""
        self._uebernehmen.set()

    def _uebernehmen_jetzt(self):
        offen = [s for s in self.sitzungen.values() if s is not None and s.edit is not None]
        if not offen:
            self.log("[SM] Übernehmen: kein offenes SpeechMagic-Diktat von KaiScribe")
            return
        s = max(offen, key=lambda x: x.t0)
        t = self.api.text(s.edit)
        if t is None or not hat_senf(t):
            self.log(f"[SM] {s.nr}: Übernehmen – kein Senf-Rahmen (keine [SENF]-Marke) im Diktat")
            return
        if self.haengt_noch():
            self.log(f"[SM] {s.nr}: Übernehmen – voriges Einfügen hängt noch, nichts geändert")
            return
        try:
            ok, n, grund = self._api("marken_entfernen", s.edit, hinweis_marken(t) + uebernehmen_marken())
        except Haenger as h:
            self.log(f"[SM] {s.nr}: Übernehmen hängt seit {self.frist_s:g} s ({h.schritt or 'unbekannt'}) – abgebrochen")
            self._neu_starten(f"Übernehmen hing ({h.schritt or 'unbekannt'})")
            return
        nach = self.api.text(s.edit)
        if nach is not None:
            s.text_neu(nach, self.jetzt())
        self.log(f"[SM] {s.nr}: Übernehmen – {n} Marke(n) entfernt" + ("" if ok else f", abgebrochen ({grund})"))

    # Schalter
    def frei(self):
        """Freigabe-Datei da und Notschalter nicht da (alle SCHALTER_S geprüft; X: fehlt → AUS)."""
        wert, zeit = self._schalter
        jetzt = self.jetzt()
        if wert is None or jetzt - zeit >= SCHALTER_S:
            o = getattr(self.cfg, "sm_schalter_ordner", SCHALTER_ORDNER_STANDARD)
            try:
                o = _umzug.x_pfad(o)
                neu = bool(self.existiert(os.path.join(o, SM_FREIGABE_DATEI))) and not self.existiert(
                    os.path.join(o, SM_AUS_DATEI))
            except Exception:
                neu = False
            if neu != wert:
                self.log(f"[SM] Einfügen ins SpeechMagic-Fenster {'FREIGEGEBEN' if neu else 'aus'} "
                         f"({SM_FREIGABE_DATEI}{'' if neu else ' fehlt oder ' + SM_AUS_DATEI + ' liegt'})")
            self._schalter = (neu, jetzt)
            wert = neu
        return wert

    def schnell(self):
        """Startwache nötig? (zuletzt freigegeben und mindestens eine Kürzel-Liste)."""
        senf_l, ibl_l = self._listen()
        return bool(self._schalter[0]) and bool(senf_l or ibl_l or self._birads_liste())

    def starts_erfassen(self):
        """Neue CASSpeechMagic-PIDs → (Entstehung, Befehlszeile) merken. → Menge der lebenden PIDs.
        #699: läuft auch im eigenen Startwache-Thread (Sperre); ein ganz junger Prozess, dessen Befehlszeile noch nicht
        lesbar war (kein -d/-n), wird bis START_NACHLESEN_S nach seiner Entstehung erneut gelesen."""
        with self._starts_sperre:
            lebend = set(self.api.sm_pids())
            jetzt = None
            for pid in lebend:
                alt = self.starts.get(pid)
                if alt is not None:
                    if alt[1] is not None:
                        continue
                    jetzt = self.jetzt() if jetzt is None else jetzt
                    if jetzt - alt[0] > START_NACHLESEN_S:
                        continue
                info = self.api.prozess_info(pid)
                if info and info[0] is not None:
                    if alt is None:
                        self.start_zuletzt = max(self.start_zuletzt, info[0])
                    self.starts[pid] = (info[0], kommandozeile(info[1]))
            return lebend

    def _listen(self):
        return (list(getattr(self.cfg, "sm_senf", SM_STANDARD) or []), list(getattr(self.cfg, "sm_ibl", SM_STANDARD) or []))

    def _birads_liste(self):
        """Übrige Kürzel, deren Mammo-Diktate nur mitgelesen werden (SM_BIRADS; ohne sm_text-Haken nie)."""
        return list(getattr(self.cfg, "sm_birads", None) or []) if self.sm_text is not None else []

    # ── birads-letzter-text-beim-schliessen-n1: Mammo-Diktate der übrigen Ärzte nur mitlesen ──
    def _mit_neu(self, hwnd, titel, pid, senf_l, ibl_l, jetzt):
        """Neues Fenster eines Kürzels außerhalb von SM_SENF/SM_IBL → Mitlesung (nie Sitzung)."""
        benutzer = diktat_titel(titel)
        if _senf.aktiv(benutzer, senf_l) or _senf.aktiv(benutzer, ibl_l) or not birads_mitlesen(benutzer, self._birads_liste()):
            return
        nr = None
        if self.erster:
            e = next((x for x in self.uebergabe_von if x.get("hwnd") == hwnd and x.get("titel") == titel
                      and x.get("benutzer") == benutzer and _NR.match(str(x.get("nr") or ""))), None)
            if e is None:
                return                       # beim Start schon offen: Nummer unbekannt → nichts
            nr = str(e["nr"])
        self.mitleser.neu(hwnd, titel, benutzer, nr, jetzt, fremd=True, pid=pid)

    def _mit_takt(self, jetzt):
        """Nummern der Mitlesungen bestimmen (wie bei Sitzungen, nie raten); offene Sitzungen dem Mitleser geben."""
        self.mit_zu = [m for m in self.mit_zu if jetzt - m.zu_t <= NACHTRAG_S + FOLGE_S]
        for m in self.mitleser.liste():
            if not m.fremd or m.nr or jetzt - m.t0 > NACHTRAG_S:
                continue
            k = self._kandidat(m.benutzer, m.t0, nach=5 if jetzt == m.t0 else NACHTRAG_NACH_S)
            if k is not None:
                self.vergeben.add(k[1])
                m.nr = k[2]["nr"]
                continue
            self._mit_folge(m, jetzt)
        if self.sm_text is None:
            return
        da = {m.hwnd: m for m in self.mitleser.liste()}
        for hwnd, s in self.sitzungen.items():
            if s is not None and (hwnd not in da or da[hwnd].nr != s.nr):
                self.mitleser.neu(hwnd, s.titel, s.benutzer, s.nr, jetzt, pid=s.pid)
        for hwnd, u in self.unklar.items():
            # RH095 23.12.: letztes Fenster eines Diktats ohne Nummer, erst beim Schließen über die .srd zugeordnet – sein
            # Text (die fertige Fassung) ging verloren → auch hier mitlesen (Nummer nur mit dem .srd-Beleg)
            if hwnd not in da:
                self.mitleser.neu(hwnd, u["titel"], u["benutzer"], None, u["t"], pid=u.get("pid"))

    def _mit_folge(self, m, jetzt):
        """Übriges Kürzel, Fenster ohne Startprozess: dasselbe Diktat im neuen Fenster? Gleicher Prozess, Titel und Kürzel,
        kein Startprozess dazwischen, Text wieder da (zwei Lesungen im Abstand FOLGE_BELEG_S) → Nummer übernehmen."""
        kand = [z for z in self.mit_zu if z.nr and z.pid is not None and z.pid == m.pid and z.titel == m.titel
                and z.benutzer == m.benutzer and abs(z.zu_t - m.t0) <= FOLGE_S + 1e-6
                and not self._start_seit(min(z.zu_t, m.t0) - FOLGE_START_VOR_S)]
        z = max(kand, key=lambda x: x.zu_t) if kand else None
        t = m.text()
        if z is None or not t:
            m.beleg = None
            return
        g = folge_mass(z.zu_text or "", t)
        if g["alt_eigen"] < FOLGE_MIN_ZEICHEN or not (g["eigen_drin"] or g["folge_eigen"] >= 100 * FOLGE_ANTEIL):
            m.beleg = None
            return
        if m.beleg is None:
            m.beleg = jetzt
        elif jetzt - m.beleg >= FOLGE_BELEG_S - 1e-6:
            m.nr = z.nr

    def _mit_ende(self, m):
        """Fenster eines übrigen Kürzels zu: Mammo-Text mit Nummer → sm_text (BI-RADS-Vorbelegung), sonst nichts."""
        jetzt = self.jetzt()
        e = m.schluss(jetzt)
        if e["text"] is None or not BIRADS_MAMMO.search(e["text"]):
            return
        m.zu_t, m.zu_text = jetzt, e["text"]
        self.mit_zu.append(m)
        if not m.nr:
            self.log(f"[SM] BI-RADS: Mammo-Diktat ({m.benutzer}) ohne Diktatnummer zu nach {jetzt - m.t0:.0f} s – keine "
                     f"Vorbelegung ({self._diagnose(m.benutzer, m.t0)})")
            return
        self.log(f"[SM] {m.nr}: Mammo-Diktat ({m.benutzer}) geschlossen, nur mitgelesen ({mitlese_text(e, m)})")
        self._sm_text_geben(m.nr, m.benutzer, e, ())

    def _sm_text_geben(self, nr, benutzer, e, eigene):
        if self.sm_text is None:
            return
        try:
            self.sm_text(nr, benutzer, e["text"], sorted(eigene),
                         {k: e.get(k) for k in ("alter_ms", "luecke_ms", "unsicher", "geleert")})
        except Exception as ex:
            self.log(f"[SM] {nr}: Text-Ablage für BI-RADS: Fehler {type(ex).__name__}")

    def _schluss_stand(self, s, m):
        """Letzter Text einer Sitzung (kp/rg): Mitleser, sonst die letzte Lesung des Takts (wie bis 3.35.81)."""
        jetzt = self.jetzt()
        e = m.schluss(jetzt) if m is not None and not m.fremd and m.nr == s.nr else None
        if e is not None and e["text"] is not None:
            return e
        alt = max(0.0, jetzt - s.text_zeit) if s.text_zeit else None
        ms = None if alt is None else int(round(1000 * alt))
        return {"text": s.text, "alter_ms": ms, "luecke_ms": ms, "geleert": False,
                "unsicher": "" if alt is not None and alt <= MITLESE_LUECKE_MAX_S else "letzte Lesung zu alt"}

    def takt(self):
        """#699: Takt mit Zeitmessung – lange Takte (≥ TAKT_LANG_S) merken, damit „Diktatnummer unklar“ im Log sagt, ob der
        Takt beim Erscheinen des Fensters stand."""
        t0 = time.monotonic()
        try:
            self._takt()
        finally:
            d = time.monotonic() - t0
            if d >= TAKT_LANG_S:
                self.takt_lang.append((self.jetzt(), d))
                del self.takt_lang[:-20]

    def _diagnose(self, benutzer, t_fenster):
        """#699: Grund für „Diktatnummer unklar“ (ohne Patientendaten): letzter erfasster Startprozess dieses Kürzels,
        Startprozesse ohne lesbare Befehlszeile, längster Takt kurz vor dem Fenster."""
        with self._starts_sperre:
            eig = [(erst, pid) for pid, (erst, p) in self.starts.items() if p and p["benutzer"] == benutzer
                   and t_fenster - erst <= 2 * START_FENSTER_S]
            ohne = sum(1 for erst, p in self.starts.values() if p is None and -NACHTRAG_S <= t_fenster - erst <= 10)
        teile = []
        if eig:
            erst, pid = max(eig)
            teile.append(f"letzter Startprozess ({benutzer}) {t_fenster - erst:.1f} s vor dem Fenster"
                         + (", schon vergeben" if pid in self.vergeben else ""))
        else:
            teile.append(f"kein Startprozess ({benutzer}) in den {2 * START_FENSTER_S // 60} min davor erfasst")
        if ohne:
            teile.append(f"{ohne} ohne lesbare Befehlszeile")
        lang = [d for t, d in self.takt_lang if -10 <= t_fenster - t <= 2]
        if lang:
            teile.append(f"Takt bis {max(lang):.1f} s")
        return "; ".join(teile)

    def _takt(self):
        senf_l, ibl_l = self._listen()
        if not senf_l and not ibl_l and not self._birads_liste():
            return
        if not self.frei():
            self.mitleser.leeren()
            self.mit_zu = []
            self.sitzungen.clear()
            self.unklar.clear()
            self._srd_alle_ausgeben()
            self.fenster_titel.clear()
            self._zu_aufraeumen(None, alle=True)
            self.erster = True
            return
        jetzt = self.jetzt()
        if self.ausloeser and self.existiert(self.ausloeser):
            try:
                self.entfernen(self.ausloeser)
            except OSError:
                pass
            self.log("[SM] Übernehmen per Auslöser-Datei")
            self._uebernehmen.set()
        if self._uebernehmen.is_set():
            self._uebernehmen.clear()
            try:
                self._uebernehmen_jetzt()
            except Exception as e:
                self.log(f"[SM] Übernehmen: Fehler {fehler_kurz(e)} – nichts geändert")
        # 1. Prozesse: Befehlszeilen neuer CASSpeechMagic-Prozesse merken (der Startprozess lebt oft nur kurz – dazwischen
        # erfasst die Startwache alle 50 ms, siehe Thread)
        self.wo = "Prozesse"
        lebend = self.starts_erfassen()
        with self._starts_sperre:
            for pid in list(self.starts):
                if pid not in lebend and jetzt - self.starts[pid][0] > 2 * START_FENSTER_S:
                    del self.starts[pid]
                    self.vergeben.discard(pid)
        # 2. Fenster
        self.wo = "Fenster"
        offen = {}
        for hwnd, pid, titel in self.api.fenster():
            if diktat_titel(titel):
                offen[hwnd] = (pid, titel)
        for hwnd in list(self.sitzungen):
            # #699: Titelwechsel = anderes Diktat – auch bei Fenstern ohne Sitzung (ohne Nummer/beim Start schon offen)
            if hwnd not in offen or offen[hwnd][1] != self.fenster_titel.get(hwnd):
                self._ende(hwnd)
        for hwnd, (pid, titel) in offen.items():
            if hwnd not in self.sitzungen:
                self.fenster_titel[hwnd] = titel
                if self.erster:
                    # #699: die Befehlszeile eines beim Start schon offenen Fensters gehört zu DESSEN Diktat → nie einem
                    # späteren Fenster geben (Wechsel ins nächste Diktat innerhalb von START_FENSTER_S)
                    self.vergeben.add(pid)
                s_neu = (self._aus_uebergabe(hwnd, titel, senf_l, ibl_l, jetzt) if self.erster
                         else self._neu(hwnd, titel, senf_l, ibl_l, jetzt, pid=pid))
                if s_neu is not None:
                    s_neu.pid = pid
                self.sitzungen[hwnd] = s_neu
                if s_neu is None:
                    self._mit_neu(hwnd, titel, pid, senf_l, ibl_l, jetzt)
        self.erster = False
        self.uebergabe_von = []
        # 2b. #699: Fenster ohne Nummer – Startprozess inzwischen erfasst? (Nachfrist NACHTRAG_S, danach „unklar“)
        # sm-diktatnummer-unklar-n2: sonst Fortsetzung desselben Diktats im neuen Fenster (nur mit Beleg)
        self.wo = "Nummer nachtragen"
        self._nachtragen(offen, jetzt)
        self._srd_pruefen(jetzt)
        self._zu_aufraeumen(jetzt)
        self._mit_takt(jetzt)
        # 3. je Diktat
        for s in [s for s in self.sitzungen.values() if s is not None]:
            self.wo = f"Diktat {s.nr}"
            try:
                self._sitzung(s, jetzt)
            except Exception as e:      # nie weiterwerfen – Diktat geht vor
                self._fehler(s, e, jetzt)
        self.wo = ""

    def _fehler(self, s, e, jetzt):
        """sm-runtimeerror-rg-n1: Ausnahme in einem Diktat. Log mit Meldung (gekürzt), Traceback in die Fehler-Datei des PCs,
        bis zu FEHLER_WIEDERHOLEN neue Versuche in der nächsten Pause; erst danach für dieses Öffnen aufgegeben."""
        wo = re.sub(r"\d{6,}", "<Nr>", self.wo_fehler or self.wo or "")
        self.wo_fehler = ""
        self.fehler_folge += 1
        self.fehler_n += 1
        s.fehler_n += 1
        if self.fehler_protokoll is not None:
            try:
                self.fehler_protokoll(e, self.fehler_folge, wo)
            except Exception:           # noqa: BLE001
                pass
        folge = f"; {self.fehler_folge} Fehler in Folge" if self.fehler_folge >= FEHLER_MELDEN_AB else ""
        if s.fehler_n <= FEHLER_WIEDERHOLEN:
            s.still_seit = None         # neue Pause abwarten
            s.versuch_naechst = max(s.versuch_naechst, jetzt + VERSUCH_ABSTAND_S)
            self.log(f"[SM] {s.nr}: Fehler {fehler_kurz(e)} – nichts eingefügt; neuer Versuch in der nächsten Pause "
                     f"({s.fehler_n}/{FEHLER_WIEDERHOLEN}{folge})")
            return
        self.log(f"[SM] {s.nr}: Fehler {fehler_kurz(e)} – nichts eingefügt; {FEHLER_WIEDERHOLEN} neue Versuche gescheitert, "
                 f"aufgegeben (beim nächsten Öffnen erneut{folge})")
        s.senf_fertig, s.ibl_an, s.aufgegeben = True, False, True
        self._nachtrag_warnen(s, "Fehler")

    def _neu(self, hwnd, titel, senf_l, ibl_l, jetzt, pid=None):
        benutzer = diktat_titel(titel)
        senf_an = _senf.aktiv(benutzer, senf_l)
        ibl_an = _senf.aktiv(benutzer, ibl_l)
        if not senf_an and not ibl_an:
            return None
        k = self._kandidat(benutzer, jetzt, nach=5)
        if k is None:
            # #699: noch nicht „unklar“ – der Startprozess kann gerade erst erfasst/gelesen werden (_nachtragen)
            # sm-diktatnummer-unklar-n2: … oder es ist dasselbe Diktat im neuen Fenster (Fortsetzung, Beleg im Text)
            self.unklar[hwnd] = {"t": jetzt, "benutzer": benutzer, "titel": titel, "senf_an": senf_an, "ibl_an": ibl_an,
                                 "gemeldet": False, "pid": pid, "edit": None, "folge": None, "belege": [],
                                 "folge_grund": ""}
            return None
        erst, pid, p = k
        self.vergeben.add(pid)
        return self._anlegen(hwnd, titel, benutzer, p["nr"], senf_an, ibl_an, jetzt)

    def _kandidat(self, benutzer, t_fenster, nach):
        """Jüngster erfasste Startprozess mit gültiger Befehlszeile für dieses Kürzel, noch keinem Fenster gegeben, entstanden
        höchstens START_FENSTER_S vor und höchstens `nach` s nach dem Erscheinen des Fensters → (erst, pid, p) | None."""
        with self._starts_sperre:
            kand = [(erst, pid, p) for pid, (erst, p) in self.starts.items()
                    if p and p["benutzer"] == benutzer and pid not in self.vergeben
                    and -nach <= t_fenster - erst <= START_FENSTER_S]
        return max(kand) if kand else None

    def _nachtragen(self, offen, jetzt):
        """#699: Fenster ohne Nummer erneut prüfen. Startprozess inzwischen erfasst (eigener Startwache-Thread, nachgelesene
        Befehlszeile) und VOR dem Fenster entstanden → Sitzung anlegen („Nummer nachträglich bestimmt“), sonst nach
        NACHTRAG_S einmal „Diktatnummer unklar – nichts eingefügt“ (wie bisher nie raten)."""
        for hwnd, u in list(self.unklar.items()):
            if hwnd in offen and self.sitzungen.get(hwnd, 0) is None:
                self._srd_beobachten(u)
            if u.get("gemeldet") or hwnd not in offen or self.sitzungen.get(hwnd, 0) is not None:
                continue
            k = self._kandidat(u["benutzer"], u["t"], nach=NACHTRAG_NACH_S)
            if k is not None:
                erst, pid, p = k
                self.vergeben.add(pid)
                self.unklar.pop(hwnd, None)
                self.nachtrag_n += 1
                s = self._anlegen(
                    hwnd, u["titel"], u["benutzer"], p["nr"], u["senf_an"], u["ibl_an"], jetzt, t0=min(u["t"], jetzt),
                    zusatz=f", Nummer nachträglich bestimmt (Startprozess {max(0.0, jetzt - u['t']):.1f} s nach dem "
                           f"Fenster erfasst)")
                s.pid = u.get("pid")
                self.sitzungen[hwnd] = s
                continue
            # sm-diktatnummer-unklar-n2: dasselbe Diktat im neuen Fenster? (nur mit Beleg, sonst wie bisher „unklar“)
            if self._folge_pruefen(hwnd, u, jetzt):
                continue
            if jetzt - u["t"] >= NACHTRAG_S - 1e-6:
                u["gemeldet"] = True
                zeile = (f"[SM] SpeechMagic-Diktat ({u['benutzer']}) erkannt, Diktatnummer unklar – nichts eingefügt "
                         f"({self._diagnose(u['benutzer'], u['t'])}{self._folge_diagnose(u)})")
                if self._srd_kandidat(u) is not None and "srd_vor" in u:
                    # sm-diktatnummer-unklar-n5: Zeile erst beim Schließen – entsteht dann die .srd des Kandidaten, war es
                    # das letzte Fenster dieses Diktats (kein „unklar“)
                    u["unklar_zeile"] = zeile
                else:
                    self.log(zeile)

    # ── sm-diktatnummer-unklar-n2: Fortsetzung desselben Diktats im neuen Fenster ──
    def _start_seit(self, ab):
        """Irgendein CASSpeechMagic-Prozess (auch ohne lesbare Befehlszeile) seit `ab` entstanden? → CAS öffnet etwas.
        sm-diktatnummer-unklar-n3: auch nach dem Aufräumen von self.starts (Kette länger als 2 min) über start_zuletzt."""
        with self._starts_sperre:
            return self.start_zuletzt >= ab or any(erst >= ab for erst, _p in self.starts.values())

    def _folge_kandidat(self, u):
        """Eben beendete Sitzung, deren Fortsetzung dieses Fenster sein kann (gleiches Kürzel, gleicher Prozess, Ende
        höchstens FOLGE_S vor/nach dem Erscheinen) → Eintrag aus self.zu oder None."""
        if u.get("pid") is None:
            return None
        kand = [e for e in self.zu if not e.get("weiter") and e["s"].benutzer == u["benutzer"]
                and e["pid"] == u["pid"] and abs(e["t"] - u["t"]) <= FOLGE_S + 1e-6]
        return max(kand, key=lambda e: e["t"]) if kand else None

    def _folge_beleg(self, e, titel, text, mass=None):
        """Steht der Text der vorigen Sitzung im neuen Fenster? → (True | False | None, Grund). None = kein Beleg
        möglich (vorher zu wenig Text / Text nicht lesbar). Bei anderem Titel zusätzlich eine KaiScribe-Zeile.
        sm-diktatnummer-unklar-n3: Beleg = ganzer Text wörtlich, ODER der Text ohne KaiScribe-Zeilen wörtlich, ODER davon
        ≥ FOLGE_ANTEIL der Wörter in gleicher Reihenfolge (mindestens FOLGE_MIN_ZEICHEN ohne KaiScribe-Zeilen). Der Weg
        („wie“) und bei „Text anders“ die Zahlen (folge_mass) kommen in `mass` (dict) zurück – nie Text."""
        mass = {} if mass is None else mass
        fp = _flach(e["text"])
        if len(fp.replace(" ", "")) < FOLGE_MIN_ZEICHEN:
            return None, "Text vorher zu kurz"
        if text is None:
            return None, "Text nicht lesbar"
        if fp in _flach(text):
            mass["wie"] = "ganzer Text wieder da"
        else:
            eigene = e["s"].eigene | e["s"].senf_bekannt
            m = folge_mass(e["text"], text, eigene)
            if m["alt_eigen"] >= FOLGE_MIN_ZEICHEN and m["eigen_drin"]:
                mass["wie"] = "Text ohne KaiScribe-Zeilen wieder da"
            elif m["alt_eigen"] >= FOLGE_MIN_ZEICHEN and m["folge_eigen"] >= 100 * FOLGE_ANTEIL:
                mass["wie"] = f"Text zu {m['folge_eigen']} % wieder da"
            elif (m["eigene_zeichen"] >= FOLGE_MIN_ZEICHEN
                  and m["eigene_neu"] >= FOLGE_EIGEN_ANTEIL * m["eigene_alt"] - 1e-9):
                # sm-diktatnummer-unklar-n4: Text fast nur KaiScribe-Zeilen → eigene (patientenbezogene) Zeilen als Beleg
                # sm-diktatnummer-unklar-n5 (Typ A, RH048/RH069 17.12.): auch wenn der Arzt dazu diktiert hat (Text ohne
                # KaiScribe-Zeilen ≥ FOLGE_MIN_ZEICHEN) – die Senf-Inhaltszeilen sind patientenbezogen, Floskeln zählen nie
                mass["wie"] = f"eigene Zeilen {m['eigene_neu']} von {m['eigene_alt']} wieder da"
            elif m["eigene_neu"] >= 1 and m["folge_genau"] >= 100 * FOLGE_GANZ_ANTEIL - 1e-9:
                mass["wie"] = (f"Text zu {m['folge']} % wieder da ("
                               + ("fast nur KaiScribe-Zeilen, " if m["alt_eigen"] < FOLGE_MIN_ZEICHEN else "")
                               + f"eigene Zeilen {m['eigene_neu']} von {m['eigene_alt']})")
            elif folge_rahmen_weg(m):
                # sm-diktatnummer-unklar-n5 (Typ B, RH039 17.12.): Senf übernommen (Rahmen weg), Inhalt bearbeitet → keine
                # eigene Zeile mehr wörtlich; Text sonst gleich, auch der Senf dieses Patienten (Rahmen-Inhalt)
                mass["wie"] = f"Rahmen weg, Text sonst gleich ({m['folge_ohne_rahmen_genau']:.0f} % in Reihenfolge)"
            else:
                mass["m"] = m
                return False, "Text anders"
        if titel != e["titel"]:
            eigene = [" ".join(str(z).replace(SENF_FOLGE, "").split()) for z in (e["s"].eigene | e["s"].senf_bekannt)
                      if not ist_rahmen(z)]
            if not hat_senf(e["text"]) and not any(len(z) >= FOLGE_ZEILE_MIN and z in fp for z in eigene):
                return None, "Titel anders, keine KaiScribe-Zeile im Text"
        return True, ""

    def _folge_pruefen(self, hwnd, u, jetzt):
        """Fenster ohne Nummer: Fortsetzung belegt? → True (Sitzung übernommen). Kein Startprozess seit kurz vor dem Ende,
        Text-Beleg auf zwei Lesungen ≥ FOLGE_BELEG_S auseinander (die letzte ≥ FOLGE_BELEG_S nach dem Erscheinen)."""
        e = self._folge_kandidat(u)
        if e is None:
            u["folge"] = None
            return False
        if u.get("folge") is not e:
            u["folge"], u["belege"] = e, []
        if self._start_seit(min(e["t"], e.get("kette_t", e["t"]), u["t"]) - FOLGE_START_VOR_S):
            u["folge_grund"], u["belege"] = "Startprozess dazwischen", []
            return False
        if u.get("edit") is None:
            u["edit"] = self.api.textfeld(hwnd)
        t = self.api.text(u["edit"]) if u["edit"] is not None else None
        mass = {}
        ok, grund = self._folge_beleg(e, u["titel"], t, mass)
        if not ok:
            u["folge_grund"], u["belege"], u["folge_mass"] = grund, [], mass.get("m")
            # sm-diktatnummer-unklar-n3: Textfeld beim nächsten Takt neu suchen (beim ersten Takt war vielleicht ein
            # anderes RichEdit-Kind das größte – das Fenster baut sich noch auf)
            u["edit"] = None
            return False
        u["folge_grund"], u["folge_mass"], u["folge_wie"] = "", None, mass.get("wie", "")
        u["belege"].append(jetzt)
        if jetzt - u["belege"][0] < FOLGE_BELEG_S - 1e-6 or jetzt - u["t"] < FOLGE_BELEG_S - 1e-6:
            return False
        self._fortsetzen(hwnd, u, e, t, jetzt)
        return True

    def _fortsetzen(self, hwnd, u, e, t, jetzt):
        """Dieselbe Sitzung (Nummer, Merker, eingefügte Zeilen, Versuche) im neuen Fenster weiter bedienen."""
        s = e["s"]
        e["weiter"] = True
        if e in self.zu:
            self.zu.remove(e)
        self.unklar.pop(hwnd, None)
        wie = ("selbes Fenster" if hwnd == e["hwnd"] else "neues Fenster") + (
            ", Titel gleich" if u["titel"] == e["titel"] else ", Titel anders")
        abstand = u["t"] - e["t"]
        s.hwnd, s.titel, s.pid, s.edit = hwnd, u["titel"], u["pid"], u["edit"]
        s.text_seit = None
        s.text_neu(t, jetzt)
        s.t0 = u["t"]                       # Ruhe-Prüfung zählt ab dem neuen Fenster
        s.kontrolle = None
        s.gemeldet.clear()
        s.ruhe_gemeldet = False
        s.still_seit = s.pegel_zeit = None
        if e.get("senf_offen"):
            try:
                self.merker.schreiben(s.nr, senf_offen=False)
            except Exception:
                pass
        self.sitzungen[hwnd] = s
        self.fortsetzung_n += 1
        self._srd_kette_ausgeben(e)          # sm-diktatnummer-unklar-n5: frühere „unklar“-Fenster der Kette jetzt melden
        self.log(f"[SM] {s.nr}: SpeechMagic-Diktat ({s.benutzer}) erkannt – Fortsetzung desselben Diktats ({wie}, "
                 f"gleicher Prozess, {u.get('folge_wie') or 'ganzer Text wieder da'}, {abstand:+.1f} s zum Schließen, "
                 f"kein Startprozess)"
                 + (", Warnung „Rahmen steht noch drin“ entfällt" if e.get("warnung") else ""))

    # ── sm-diktatnummer-unklar-n5 (Typ C): .srd beim Schließen = letztes Fenster des Diktats ──
    def _srd_lesen(self, nr):
        if self.srd is None:
            return SRD_FEHLER
        try:
            return self.srd(nr)
        except Exception:               # noqa: BLE001 – Netzlaufwerk: nie den Takt stören
            return SRD_FEHLER

    def _srd_kandidat(self, u):
        """Vorgänger-Sitzung, deren .srd beim Schließen dieses Fensters zählt (wie die Kette in _ende: gleicher Prozess,
        kein Startprozess seit kurz vor ihrem Ende) → Eintrag aus self.zu | None."""
        e = u.get("folge")
        if (self.srd is None or e is None or e not in self.zu or e.get("weiter") or u.get("pid") != e["pid"]
                or u.get("folge_grund") == "Startprozess dazwischen"
                or self._start_seit(min(e["t"], e.get("kette_t", e["t"])) - FOLGE_START_VOR_S)):
            return None
        return e

    def _srd_beobachten(self, u):
        """Fenster ohne Nummer offen: .srd der Kandidat-Nummer lesen (Stand VOR dem Schließen)."""
        e = self._srd_kandidat(u)
        if e is None:
            return
        nr = e["s"].nr
        if u.get("srd_nr") != nr:
            u["srd_nr"] = nr
            u.pop("srd_vor", None)
        k = self._srd_lesen(nr)
        if k != SRD_FEHLER:
            u["srd_vor"] = k

    def _srd_senf_hinweis(self, s):
        if s.senf_an and not s.senf_eingefuegt and (not s.senf_fertig or s.senf_offen):
            # RH044 17.12.: Senf war beim Schließen noch offen – der Merker bleibt, wie er ist → beim nächsten Öffnen
            return ", Senf noch nicht eingefügt – kommt beim nächsten Öffnen"
        return ""

    def _srd_pruefen(self, jetzt):
        for w in list(self.srd_warten):
            k = self._srd_lesen(w["nr"])
            if k not in (SRD_FEHLER, None) and k != w["vor"]:
                self.srd_warten.remove(w)
                self.srd_n += 1
                e = w["e"]
                self.log(f"[SM] {w['nr']}: Fenster ohne Nummer ({w['benutzer']}) war das letzte Fenster von {w['nr']} "
                         f"(.srd beim Schließen, {max(0.0, jetzt - w['t_zu']):.1f} s danach gesehen; Fenster "
                         f"{w['dauer']:.0f} s offen) – nichts eingefügt{self._srd_senf_hinweis(e['s'])}")
                st = w.get("stand")
                if st and self.sm_text is not None and BIRADS_MAMMO.search(st["text"] or ""):
                    self.log(f"[SM] {w['nr']}: letzter Text beim Schließen ({mitlese_text(st, w['m'])})")
                    self._sm_text_geben(w["nr"], w["benutzer"], st, e["s"].eigene)
                for f in e.pop("srd_offen", []):
                    self.srd_n += 1
                    self.log(f"[SM] {w['nr']}: Fenster ohne Nummer ({f['benutzer']}, {f['dauer']:.0f} s offen) war ein "
                             f"früheres Fenster von {w['nr']} (.srd beim Schließen des letzten) – nichts eingefügt")
                continue
            if jetzt - w["t_zu"] < SRD_FRIST_S - 1e-6:
                continue
            self.srd_warten.remove(w)
            e = w["e"]
            if e in self.zu and any(u.get("folge") is e for u in self.unklar.values()):
                # Kette läuft weiter (nächstes Fenster offen) → entscheidet dessen Schließen (RH084: 2 Fenster)
                e.setdefault("srd_offen", []).append(w)
                continue
            self._srd_ausgeben(w)
            self._srd_kette_ausgeben(e)

    def _srd_ausgeben(self, w):
        for z in w["zeilen"]:
            self.log(z)

    def _srd_kette_ausgeben(self, e):
        for w in e.pop("srd_offen", []):
            self._srd_ausgeben(w)

    def _srd_alle_ausgeben(self):
        for w in self.srd_warten:
            self._srd_ausgeben(w)
            self._srd_kette_ausgeben(w["e"])
        self.srd_warten = []
        for e in self.zu:
            self._srd_kette_ausgeben(e)

    def _folge_diagnose(self, u):
        e = u.get("folge")
        if e is None:
            return ""
        grund = u.get("folge_grund") or "Beleg unvollständig"
        if grund == "Text anders" and u.get("folge_mass"):
            grund += ": " + folge_mass_text(u["folge_mass"])      # sm-diktatnummer-unklar-n3: nur Zahlen
        return f"; gleicher Prozess wie {e['s'].nr} ({grund})"

    def _zu_aufraeumen(self, jetzt, alle=False):
        """Beendete Sitzungen ohne Fortsetzung verwerfen; eine wartende Warnung „Rahmen steht noch drin“ jetzt zeigen."""
        for e in list(self.zu):
            if not alle:
                if jetzt - e["t"] <= FOLGE_S + 1e-6:
                    continue
                haengt = [u for u in self.unklar.values() if u.get("folge") is e]
                if any(not u.get("gemeldet") for u in haengt):
                    continue
                if haengt and jetzt - e.get("kette_t", e["t"]) <= FOLGE_KETTE_S:
                    # sm-diktatnummer-unklar-n3: „unklar“-Fenster derselben Kette noch offen → die Sitzung bleibt
                    # Kandidat für das NÄCHSTE Fenster (Beleg weiter gegen ihren Text); die Warnung kommt aber jetzt
                    if e.get("warnung") and not e.get("weiter"):
                        w, e["warnung"] = e["warnung"], None
                        try:
                            self.warnen(*w)
                        except Exception:
                            pass
                    continue
            self.zu.remove(e)
            self._srd_kette_ausgeben(e)
            if e.get("warnung") and not e.get("weiter"):
                try:
                    self.warnen(*e["warnung"])
                except Exception:
                    pass

    def _aus_uebergabe(self, hwnd, titel, senf_l, ibl_l, jetzt):
        """sm-waechter-haenger-n1: erster Takt nach einem Neustart – dasselbe Fenster (hwnd + Titel) wie beim Vorgänger →
        dieselbe Diktatnummer weiter bedienen (sonst wie bisher: beim Start offene Fenster nie anfassen)."""
        e = next((x for x in self.uebergabe_von if x.get("hwnd") == hwnd and x.get("titel") == titel), None)
        if e is None:
            return None
        benutzer, nr = diktat_titel(titel), str(e.get("nr") or "")
        if not _NR.match(nr) or benutzer != e.get("benutzer"):
            return None
        senf_an, ibl_an = _senf.aktiv(benutzer, senf_l), _senf.aktiv(benutzer, ibl_l)
        if not senf_an and not ibl_an:
            return None
        n = int(e.get("haenger") or 0)
        if n >= HAENGER_MAX:
            self.log(f"[SM] {nr}: nach {n} Hängern in diesem Öffnen nicht mehr – beim nächsten Öffnen erneut")
            return None
        self.haenger_n[nr] = n
        try:
            t0 = float(e.get("t0"))
        except (TypeError, ValueError):
            t0 = jetzt
        return self._anlegen(hwnd, titel, benutzer, nr, senf_an, ibl_an, jetzt, t0=min(t0, jetzt),
                             zusatz=", vom Vorgänger übernommen")

    def _anlegen(self, hwnd, titel, benutzer, nr, senf_an, ibl_an, jetzt, t0=None, zusatz=""):
        p = {"nr": nr}
        d = self.merker.lesen(p["nr"])
        s = Sitzung(hwnd, titel, benutzer, p["nr"], jetzt if t0 is None else t0, senf_an, ibl_an)
        wieder = zusatz
        senf_k = [k for k in d["eingefuegt"] if k == "senf" or _V_SCHLUESSEL.match(k)]
        if senf_an and d.get("senf_offen") and senf_k:
            # Nachtrag Peter 24.11. 10:49 (RH 58): zuletzt mit „[SENF]-Marke steht noch drin“ geschlossen – der Arzt hat
            # den Senf also NICHT gelöscht. Fehlt er jetzt im Text (SpeechMagic hat das Einfügen nicht gespeichert), kommt
            # er erneut; steht er (oder irgendeine [SENF]-Marke) noch da, wird nur gemerkt. Merker dafür zurücknehmen.
            try:
                self.merker.zuruecknehmen(p["nr"], senf_k)
            except Exception:
                pass
            for k in senf_k:
                d["eingefuegt"].pop(k, None)
            s.wieder_pruefen = True
            wieder = zusatz + ", zuletzt mit [SENF]-Marke geschlossen – fehlt der Senf im Text, kommt er erneut"
        offen_k = [k for k in (d.get("unbestaetigt") or {}) if k in d["eingefuegt"]]
        if offen_k:
            # sm-waechter-eingefroren-n1 (RH030 09.12.): der vorige Wächter ist mitten im Einfügen abgestürzt (kein Abschluss)
            # → Merker zurücknehmen; der Text entscheidet: steht ein Senf-Rahmen bzw. stehen die Zeilen schon drin, wird nur
            # gemerkt (nie doppelt), sonst kommt es in der nächsten Pause erneut
            try:
                self.merker.zuruecknehmen(p["nr"], offen_k)
            except Exception:
                pass
            for k in offen_k:
                d["eingefuegt"].pop(k, None)
            if any(k == "senf" or _V_SCHLUESSEL.match(k) for k in offen_k):
                s.wieder_pruefen = True
            wieder += (f", Einfügen beim letzten Mal ohne Abschluss ({', '.join(offen_k)}; Absturz?) – fehlt es im Text, "
                       f"kommt es erneut")
        if "senf" in d["eingefuegt"]:
            s.senf_fertig = True
            s.senf_eingefuegt = True
        vs = [int(m.group(1)) for m in (_V_SCHLUESSEL.match(k) for k in d["eingefuegt"]) if m]
        if vs:
            s.senf_v = max(vs)
        s.ibl_erledigt = {k for k in d["eingefuegt"] if k.startswith("ibl:")}
        s.eigen_hash = set(d.get("zeilen") or ())
        self.log(f"[SM] {p['nr']}: SpeechMagic-Diktat ({benutzer}) erkannt – Senf {'an' if senf_an else 'aus'}, "
                 f"IB Lab {'an' if ibl_an else 'aus'}" + (", schon einmal eingefügt" if d["eingefuegt"] else "") + wieder)
        return s

    def _ende(self, hwnd):
        s = self.sitzungen.pop(hwnd, None)
        u = self.unklar.pop(hwnd, None)
        self.fenster_titel.pop(hwnd, None)
        m = self.mitleser.nehmen(hwnd)
        if s is None and m is not None and m.fremd:
            self._mit_ende(m)
            return
        if s is None:
            if u is not None:
                e = u.get("folge")
                if (not u.get("gemeldet") and e is not None and e in self.zu and u.get("belege")
                        and not e.get("weiter") and not u.get("folge_grund")):
                    # sm-diktatnummer-unklar-n2: kurzes Fenster derselben Kette (zeigte den ganzen Text der Sitzung, zu
                    # vor dem zweiten Beleg) → keine „unklar“-Zeile; die Kette läuft ab jetzt weiter (nächstes Fenster)
                    e["t"], e["hwnd"] = self.jetzt(), hwnd
                    self.log(f"[SM] SpeechMagic-Fenster ({u['benutzer']}) nach {self.jetzt() - u['t']:.0f} s wieder zu – "
                             f"Fortsetzung von {e['s'].nr} (gleicher Prozess, ganzer Text da), nichts zu tun")
                    return
                kette = (e is not None and e in self.zu and not e.get("weiter") and u.get("pid") == e["pid"]
                         and u.get("folge_grund") != "Startprozess dazwischen"
                         and not self._start_seit(min(e["t"], e.get("kette_t", e["t"])) - FOLGE_START_VOR_S))
                if kette:
                    # sm-diktatnummer-unklar-n3 (14.12.: 4× zweites Fenster ~60 s nach dem ersten „unklar“, ohne
                    # Kandidat): das „unklar“-Fenster war im selben Prozess ohne Startprozess → die Vorgänger-Sitzung
                    # bleibt Kandidat fürs nächste Fenster (Beleg gegen IHREN Text, nie gegen den des „unklar“-Fensters)
                    e["t"], e["hwnd"] = self.jetzt(), hwnd
                zeilen = []
                if u.get("unklar_zeile"):
                    zeilen.append(u.pop("unklar_zeile"))
                elif not u.get("gemeldet"):
                    # #699: vor Ablauf der Nachfrist zu (z. B. Zwischenfenster beim Schließen) → wie bisher eine Zeile
                    zeilen.append(f"[SM] SpeechMagic-Diktat ({u['benutzer']}) erkannt, Diktatnummer unklar – nichts "
                                  f"eingefügt ({self._diagnose(u['benutzer'], u['t'])}{self._folge_diagnose(u)})")
                # sm-waechter-haenger-n1: kurz (≈ 1 s) = Zwischenfenster beim Schließen; lang = echtes Diktat ohne Nummer
                dauer = self.jetzt() - u["t"]
                zeilen.append(f"[SM] SpeechMagic-Fenster ({u['benutzer']}) ohne Diktatnummer wieder zu nach {dauer:.0f} s"
                              + (f" – {e['s'].nr} bleibt Kandidat fürs nächste Fenster (gleicher Prozess)" if kette else ""))
                if kette and self.srd is not None and u.get("srd_nr") == e["s"].nr and "srd_vor" in u:
                    # sm-diktatnummer-unklar-n5 (Typ C): SRD_FRIST_S auf die .srd des Kandidaten warten (nie einfügen)
                    self.srd_warten.append({"e": e, "nr": e["s"].nr, "vor": u["srd_vor"], "t_zu": self.jetzt(),
                                            "dauer": dauer, "benutzer": u["benutzer"], "zeilen": zeilen,
                                            "stand": m.schluss(self.jetzt()) if m is not None and m.nr is None
                                            and u["titel"] == e["titel"] else None, "m": m})
                    return
                for z in zeilen:
                    self.log(z)
            return
        if s.kontrolle is not None and neue_zeilen(s.kontrolle[1], s.text):
            # vor der Nachkontrolle zu und die Zeilen fehlen in der letzten Lesung → nicht als eingefügt merken
            self._zuruecknehmen(s, s.kontrolle[2], s.kontrolle[3])
            self.log(f"[SM] {s.nr}: Diktat zu vor der Kontrolle, eingefügte Zeilen fehlten – beim nächsten Öffnen erneut")
        s.kontrolle = None
        if self.sm_text is not None:
            # birads-vorbelegen-sm-n1: letzter gelesener Text → Ablage + BI-RADS-Vorbelegung der Brücke (nie blockierend)
            # birads-letzter-text-beim-schliessen-n1: Stand des Mitlesers (≤ 0,1 s alt statt bis zu 1 s)
            stand = self._schluss_stand(s, m)
            if BIRADS_MAMMO.search(stand["text"] or ""):
                self.log(f"[SM] {s.nr}: letzter Text beim Schließen ({mitlese_text(stand, m)})")
            self._sm_text_geben(s.nr, s.benutzer, stand, s.eigene)
        # sm-diktatnummer-unklar-n2: Kandidat für eine Fortsetzung im neuen Fenster (gleicher Prozess, Text-Beleg)
        e = {"s": s, "t": self.jetzt(), "hwnd": hwnd, "pid": s.pid, "titel": s.titel, "text": s.text,
             "warnung": None, "senf_offen": False, "kette_t": self.jetzt()}
        self.zu.append(e)
        if hat_senf(s.text):
            self.log(f"[SM] {s.nr}: Diktat geschlossen, [SENF]-Marke steht noch drin – Warnung")
            try:
                e["senf_offen"] = bool(self.merker.schreiben(s.nr, senf_offen=True))
            except Exception:
                pass
            # sm-diktatnummer-unklar-n2: Warnung erst, wenn keine Fortsetzung folgt (_zu_aufraeumen) – sonst kam sie bei
            # jedem Fensterwechsel im laufenden Diktat
            e["warnung"] = (s.nr, WARNUNG.format(nr=s.nr))
            self._nachtrag_warnen(s, "Diktat zu", e)
        else:
            # sm-waechter-haenger-n1: zu, bevor der Senf fertig war bzw. bevor er eingefügt werden konnte → Tagesbilanz
            zusatz = (" (Senf übernommen bzw. gelöscht)" if s.senf_eingefuegt
                      else ", Senf war noch nicht fertig – beim nächsten Öffnen" if s.senf_an and not s.senf_fertig
                      and not s.senf_offen and s.senf_wartet
                      else ", Senf fertig, aber noch nicht eingefügt – beim nächsten Öffnen" if s.senf_offen else "")
            self.log(f"[SM] {s.nr}: Diktat geschlossen{zusatz}")
            self._nachtrag_warnen(s, "Diktat zu", e)
            if s.senf_eingefuegt:
                try:
                    self.merker.schreiben(s.nr, senf_offen=False)
                except Exception:
                    pass

    def _sitzung(self, s, jetzt):
        if s.edit is None:
            s.edit = self.api.textfeld(s.hwnd)
            if s.edit is None:
                return
        offen = bool(s.senf_offen or s.ibl_offen)
        if jetzt - s.text_zeit >= (TAKT_S if offen else TEXT_LESEN_S) - 1e-6:
            t = self.api.text(s.edit)
            if t is not None:
                s.text_neu(t, jetzt)
                self._rho_beobachten(s)
        if s.kontrolle is not None and jetzt >= s.kontrolle[0]:
            self._kontrollieren(s, jetzt)
        if s.nachkontrollen:
            self._nachkontrollieren(s, jetzt)
        # Senf
        if not s.senf_fertig and not s.senf_offen and jetzt >= s.senf_naechst:
            s.senf_naechst = jetzt + _senf.NACHLADEN_S
            art, d = self.lese_senf(getattr(self.cfg, "senf_ordner", _senf.SENF_ORDNER_STANDARD), s.nr)
            zust, zeilen = self._senf_zeilen(s, d) if art == "da" else (("nichts", []) if art == "aus" else ("warten", []))
            s.senf_laeuft = art == "da" and zust == "warten"
            s.mehrere_laufen = s.senf_laeuft and mehrere_kuerzel(d)
            if zust == "fertig":
                s.senf_offen = zeilen
                s.senf_offen_v = _senf.datei_v(d)
                s.senf_bekannt |= set(zeilen)
                s.ibl_misch |= s.misch_neu
                for k in s.ibl_misch:
                    s.ibl_offen.pop(k, None)        # steht jetzt in Befund/Ergebnis der Untersuchung
                s.senf_befund = str(d.get("befund") or "").strip().lower()
            elif zust == "nichts" or jetzt - s.t0 > _senf.NACHLADEN_MAX_S:
                s.senf_fertig = True
                self.log(f"[SM] {s.nr}: kein Senf zum Einfügen ({art if zust != 'nichts' else 'kein Ergebnis'})")
            elif not s.senf_wartet:
                # sm-waechter-haenger-n1: Diktat offen, Senf noch nicht da/fertig → einmal ins Log (Tagesbilanz)
                s.senf_wartet = True
                self.log(f"[SM] {s.nr}: Senf noch nicht fertig ({'noch keine Ablage' if art != 'da' else 'läuft noch'})"
                         f" – warte")
        # Abgleich später (IB Lab/Vara kam nach dem Senf): „v“ steigt → nur neue Zeilen nachfügen, Merker senf:v<v>
        if s.senf_an and s.senf_fertig and not s.senf_offen and jetzt >= s.senf_nach and jetzt - s.t0 <= NACH_MAX_S:
            s.senf_nach = jetzt + NACH_NACHLADEN_S
            art, d = self.lese_senf(getattr(self.cfg, "senf_ordner", _senf.SENF_ORDNER_STANDARD), s.nr)
            if art == "da":
                v = _senf.datei_v(d)
                if not s.aufbau_klar:
                    self._senf_zeilen(s, d)         # Wiederöffnen: mehrere Untersuchungen? wohin gehört welches Modul?
                if s.senf_v is None:
                    s.senf_v = s.senf_offen_v if s.senf_offen_v is not None else v     # Grundlage: nichts „nachholen“
                    if s.senf_offen_v is None:
                        s.senf_bekannt |= set(self._senf_zeilen(s, d)[1])
                    if s.senf_befund is None:
                        s.senf_befund = str(d.get("befund") or "").strip().lower()
                elif v > s.senf_v:
                    zust, zeilen = self._senf_zeilen(s, d)
                    if zust == "fertig":
                        if s.mehrfach:
                            # befund-gliederung-mehrere-regionen-n1: satzweise, je Satz mit Untersuchung (senf_aufbau.Ziel)
                            nach = _aufbau.noch_offen(
                                _aufbau.ziele([z for z in zeilen if not ist_rahmen(z) and not ist_hinweis(z)],
                                              s.senf_bekannt),
                                _zeilen_im_text(s.text), lambda t: zeilen_hash(t) in s.eigen_hash)
                            s.ibl_misch |= s.misch_neu
                            for x in s.misch_neu:
                                s.ibl_offen.pop(x, None)
                        else:
                            nach = self._nach_zeilen(s, [z for z in zeilen if not ist_hinweis(z)])
                        hin = [z for z in zeilen if ist_hinweis(z)]
                        if hin and (_HINWEIS.search(s.text or "") or rahmen_ende_im_text(s.text) is None):
                            hin = []        # senf-ibl-bestaetigung-n1: nie doppelt, nie nach „Übernehmen“ in den Befund
                        s.senf_bekannt |= set(zeilen)
                        k = f"senf:v{v}"
                        s.senf_v = v
                        if k not in s.ibl_erledigt and (nach or hin):
                            # kaiscribe-sm-becken-n1 Nachtrag 3 (RH 164): auffälliger Nachtrag → sichtbare ⚠-Zeile vorn
                            warn = nachtrag_warnung(nach, s.senf_befund, d) if nach else None
                            if warn and warn not in nach:
                                nach = [_aufbau.Ziel.neu(warn, "", "warnung") if s.mehrfach else warn] + nach
                                s.warn_offen[k] = warn
                            nach = nach + hin
                            s.ibl_offen[k] = nach     # läuft über denselben Weg wie IB-Lab-Sätze (Merker, Mikro, Cursor)
                            self.log(f"[SM] {s.nr}: Senf Abgleich später (v{v}) – {len(nach)} Zeile(n) nachfügen"
                                     + (f" – {warn}" if warn else ""))
        # IB Lab
        if s.ibl_an and jetzt >= s.ibl_naechst and jetzt - s.t0 <= IBL_MAX_S:
            s.ibl_naechst = jetzt + IBL_NACHLADEN_S
            # senf-struktur-vorrang-n1: steht die „IB Lab: <MODUL> …“-Zeile schon im Senf-Rahmen (SM_IBL hatte damals
            # nichts zu dem Modul), kommt derselbe Befund nicht ein zweites Mal als SM_IBL-Satz
            im_rahmen = {ibl_modul(z) for z in list(s.senf_bekannt) + list(s.senf_offen or []) + list(_zeilen_im_text(s.text))
                         if IBL_PRAEFIX.match(str(z or "").replace(SENF_FOLGE, ""))} - {None}
            roh = self.lese_ibl(getattr(self.cfg, "ibl_ablage", "X:\\IBL-Vorbefunde"), s.nr)
            for k, zeilen in ibl_zeilen(roh, s.text):
                if k not in s.ibl_erledigt and k not in s.ibl_offen:
                    mod = str(k).rsplit("_", 1)[-1].lower()
                    if mod in s.ibl_gemischt:           # senf-becken-ibl-mischen-n1: steht schon gemischt im Senf-Text
                        s.ibl_erledigt.add(k)
                        self.log(f"[SM] {s.nr}: IB-Lab-Satz {mod} steht gemischt im Senf – kein eigener Block")
                        continue
                    if k in s.ibl_misch or s.mehrfach and s.senf_offen and s.ibl_orte.get(mod):
                        continue                        # steht im Vorschlag bzw. kommt gleich nach ihm in seinen Block
                    if (mod in IBL_MISCH_MODULE or s.mehrere_laufen) and s.senf_an and not s.senf_fertig and s.senf_laeuft \
                            and jetzt - s.t0 < IBL_SENF_WARTEN_S:
                        continue                        # Senf läuft noch → erst sehen, ob die VM HIPPO/KOALA mischt
                    if ibl_module_von([(k, zeilen)]) & im_rahmen:
                        s.ibl_erledigt.add(k)
                        self.log(f"[SM] {s.nr}: IB-Lab-Satz {k.rsplit('_', 1)[-1]} steht schon im Senf-Rahmen – nicht doppelt")
                        continue
                    if s.mehrfach and s.senf_eingefuegt and s.ibl_orte.get(mod):
                        bef, erg = ibl_teile(roh).get(mod) or ([], [])
                        zeilen = _aufbau.ibl_ziele(bef, erg, s.ibl_orte[mod]) or zeilen
                    s.ibl_offen[k] = zeilen
        if not s.senf_offen and not s.ibl_offen:
            return
        if s.aufgegeben or s.kontrolle is not None or jetzt < s.versuch_naechst:
            return
        if self.haengt_noch():
            if "haengt" not in s.gemeldet:
                s.gemeldet.add("haengt")
                self.log(f"[SM] {s.nr}: voriges Einfügen hängt noch – warte mit dem Einfügen")
            return
        self.wo = f"Diktat {s.nr} (Pegel)"
        pause = self._pause(s, jetzt)
        if pause is None:
            return
        if not s.ruhig(jetzt):
            if not s.ruhe_gemeldet and jetzt - s.t0 >= RUHE_ALTER_S:
                self.log(f"[SM] {s.nr}: Pause {pause:.1f} s, aber Feld nicht ruhig (Erkennung/Laden ändert den Text) – "
                         f"warte mit dem Einfügen")
                s.ruhe_gemeldet = True
            return
        self.log(f"[SM] {s.nr}: Pause erkannt ({pause:.1f} s still, Peak ≤ {s.still_max:.3f}, {self._schwelle_text(s)}), Feld "
                 f"{s.text_zeit - s.text_seit:.1f} s unverändert – füge ein")
        s.gemeldet.clear()
        s.ruhe_gemeldet = False
        self._einfuegen(s, jetzt)

    @staticmethod
    def _nach_zeilen(s, zeilen):
        """Eine Untersuchung: Zeilen der neuen Fassung, die noch nicht im Diktat stehen (wie bis 3.35.79)."""
        da = _zeilen_im_text(s.text)
        nach = [z for z in zeilen if z not in s.senf_bekannt and not ist_rahmen(z)
                and not (ist_titel(z) and not z.endswith(":"))     # Status nie ein zweites Mal
                and " ".join(z.replace(SENF_FOLGE, "").split()) not in da]
        # kaiscribe-senf-titel-n1: Titel nur mit mindestens einer neuen Zeile dahinter, nie allein
        nach = [z for i, z in enumerate(nach)
                if not ist_titel(z) or i + 1 < len(nach) and not ist_titel(nach[i + 1])]
        # senf-struktur-aufraeumen-n1: Sammelblock steht schon (Titel evtl. mit anderer Quelle) → kein
        # zweiter Titel; ein neuer Block bekommt seine Leerzeile davor
        if any(_senf.SAMMEL_TITEL.match(x) for x in da):
            nach = [z for z in nach if not _senf.SAMMEL_TITEL.match(z)]
        return nach

    def _rahmen_einfuegen(self, s, neu, senf_set, text, voll=None, plan=None, nachtrag=None):
        """Nachtrag 2: Senf-Zeilen im Rahmen. Steht schon ein Rahmen im Text, kommen neue Zeilen VOR seine Vergleichs- bzw.
        Endzeile (nie ein zweiter Rahmen); sonst ans Ende, eingerahmt.
        kaiscribe-sm-becken-n1 (Peter 15.12.2026): IB-Lab-Sätze (SM_IBL) nie mehr überschriftslos VOR dem Rahmen – mit
        Überschrift „IB Lab (HIPPO):“ in den Rahmen (nach den Untersuchungs-Blöcken, vor Sammelblock/Vergleich); ohne
        Senf als eigener Block mit Überschrift ans Ende. Nachtrag 3 (RH 164): passt ein Nachtrag nicht in den stehenden
        Rahmen (Text weicht ab, Rahmen weg), kommt er als eigener Block ans Ende – nie still.
        befund-gliederung-mehrere-regionen-n1 (Peter 22.12.2026): kein oberer Strich mehr, nur eine Leerzeile vor dem
        Block. voll = gegliederter Text mehrerer Untersuchungen (immer ganz, mit Leerzeilen); plan = Nachzügler-Stellen
        [(Zeilenindex, Zeilen)] von unten nach oben; nachtrag = dieselben Nachzügler als eigener Block (kein Rahmen da)."""
        if plan or nachtrag:
            ok, grund = self._nachzuegler_einfuegen(s, text, plan, nachtrag)
            if not ok or not neu:
                return ok, grund
            t2 = self.api.text(s.edit)
            if t2 is None:
                return False, "Text nicht lesbar"
            text = t2
        eigene = s.eigene | s.senf_bekannt
        senf = list(voll) if voll else [z for z in neu if z in senf_set and z != ""]
        ibl = [z for z in neu if z not in senf_set and z != ""]
        orte = getattr(s, "ibl_orte", None) or {}
        if voll and ibl:
            ibl = [""] + ibl                        # eigener Block ohne passende Untersuchung
        inhalt = ibl_einordnen(senf, ibl, orte)     # senf-sm-ibl-block-doppelt-n1: IB Lab unter seine Untersuchung
        _, e = rahmen(self._rahmen_art())
        ende = rahmen_ende_im_text(text)
        if not senf and (ende is None or not s.senf_an):
            return self._api("einfuegen", s.edit, block(ibl, text))         # IB Lab allein: eigener Block mit Titel
        if ende is None:
            # erster Rahmen steht nicht mehr da (Übernehmen/gelöscht) und es ist ein Nachtrag → eigener Nachtrag-Block
            return self._api("einfuegen", s.edit, block(inhalt + [e], text, leerzeile=True))
        if voll:                                    # Rahmen ohne diesen Vorschlag im Text → eigener Block davor im Rahmen
            return self._api("einfuegen_vor", s.edit, "\r\n".join([""] + inhalt), ende)
        # senf-struktur-aufraeumen-n1: Nachzügler vor die Vergleich-Zeile im Rahmen, damit der Vergleich die letzte Zeile bleibt
        # senf-sm-ibl-block-doppelt-n1: ein später „⚠ …“ (Abgleich/Nachtrag) gehört ganz oben in den stehenden Rahmen
        warn = [z for z in inhalt if _senf.ist_warnung(z)]
        oben = rahmen_oben(text, ende, eigene) if warn else None
        if oben is not None:
            ok, grund = self._api("einfuegen_vor", s.edit, "\r\n".join(warn), oben)
            if ok:
                inhalt = [z for z in inhalt if z not in warn]
                t2 = self.api.text(s.edit)
                text = t2 if t2 is not None else text
                if not inhalt:
                    return ok, grund
            elif not str(grund).startswith(AUSWEICH_GRUENDE):
                return ok, grund
        anker, _ = nachtrag_anker(text, ende, eigene)
        if inhalt and all(ist_hinweis(z) for z in inhalt):
            anker = ende                            # senf-ibl-bestaetigung-n1: letzte Zeile vor dem Strich
        if ibl and not senf:
            anker = ibl_anker(text, ende, ibl, orte, eigene) or anker
        ok, grund = self._api("einfuegen_vor", s.edit, "\r\n".join(inhalt), anker)
        if ok or not str(grund).startswith(AUSWEICH_GRUENDE):
            return ok, grund
        t2 = self.api.text(s.edit)
        if t2 is None:
            return ok, grund
        rest = [z for z in neue_zeilen(inhalt, t2) if not ist_hinweis(z)]     # Hinweis nie als eigener Block
        if not rest:
            return True, ""
        self.log(f"[SM] {s.nr}: Nachtrag passt nicht in den Senf-Rahmen ({grund}) – kommt als eigener Block ans Ende")
        if any(z in senf_set for z in rest):
            return self._api("einfuegen", s.edit, block(rest + [e], t2, leerzeile=True))
        return self._api("einfuegen", s.edit, block(rest, t2))

    def _nachzuegler_einfuegen(self, s, text, plan, nachtrag):
        """Neue Sätze in ihre Blöcke (plan, von unten nach oben – die Zeilennummern darüber bleiben gültig). Passt schon die
        erste Stelle nicht, kommt alles als eigener Block ans Ende."""
        _, e = rahmen(self._rahmen_art())
        zs = _roh_zeilen(text)
        for n, (i, zeilen) in enumerate(plan or []):
            ok, grund = self._api("einfuegen_vor", s.edit, "\r\n".join(zeilen), zs[i].strip(), i)
            if ok:
                continue
            if n or not str(grund).startswith(AUSWEICH_GRUENDE):
                return ok, grund
            t2 = self.api.text(s.edit)
            if t2 is None:
                return ok, grund
            self.log(f"[SM] {s.nr}: Nachtrag passt nicht in den Senf-Rahmen ({grund}) – kommt als eigener Block ans Ende")
            text, plan = t2, None
            break
        if plan:
            return True, ""
        return self._api("einfuegen", s.edit, block(list(nachtrag) + [e], text, leerzeile=True))

    @staticmethod
    def _schwelle_text(s):
        """Log: verwendete Schwelle + Rauschboden (sm-pause-pegel-rg-n1)."""
        b = "–" if s.boden is None else f"{s.boden:.3f}"
        return f"Schwelle {s.schwelle:.3f}, Rauschboden {b}"

    def _warte(self, s, grund, text):
        if grund not in s.gemeldet:
            s.gemeldet.add(grund)
            self.log(f"[SM] {s.nr}: {text} – warte mit dem Einfügen")

    def pegel_basis(self, benutzer):
        """Eingestellte Stille-Schwelle für dieses Kürzel (config.ini PEGEL_STILL_<kürzel>, sonst PEGEL_STILL)."""
        wert, zeit = self._pegel_cfg
        jetzt = self.jetzt()
        if self.pegel_lesen is not None and (wert is None or jetzt - zeit >= PEGEL_CFG_S):
            try:
                neu = self.pegel_lesen()
            except Exception:
                neu = None
            neu = neu or wert                       # nicht lesbar → letzter Stand
            if neu is not None and wert is not None and neu != wert:
                self.log(f"[SM] Stille-Schwelle aus config.ini neu: Standard {neu[0]:.3f}"
                         + "".join(f", {k} {v:.3f}" for k, v in sorted(neu[1].items())))
            self._pegel_cfg = (neu, jetzt)
            wert = neu
        if wert is None:
            wert = (getattr(self.cfg, "sm_pegel_still", PEGEL_STILL) or PEGEL_STILL,
                    dict(getattr(self.cfg, "sm_pegel_still_kuerzel", None) or {}))
        standard, je = wert
        return min(float(je.get(str(benutzer or "").lower(), standard)), PEGEL_DECKEL)

    def _pause(self, s, jetzt):
        """Echte Diktatpause? → Dauer der gemessenen Stille (≥ PAUSE_S) oder None (warten, Grund einmal geloggt).
        Sprachpegel der CASSpeechMagic-Aufnahme (api.pegel → (Peak, Sitzungen) bzw. (None, 0)); die Mikrofonanzeige
        (api.mikrofon) zählt nur für fremde Apps – CASSpeechMagic belegt das Mikrofon vom Öffnen bis zum Schließen."""
        m = self.api.mikrofon()
        sm_mik = m.startswith("aktiv") and EXE_NAME[:-4] in m.lower()
        if m.startswith("aktiv") and not sm_mik:
            s.still_seit = None
            self._warte(s, "fremd", f"Mikrofon {m} (andere App nimmt auf)")
            return None
        lesen = getattr(self.api, "pegel", None)
        try:
            p, n = lesen() if lesen else (None, 0)
        except Exception:
            p, n = None, 0
        if p is not None and n == 0:
            # keine Aufnahme-Sitzung von CASSpeechMagic: still nur, wenn die Anzeige auch „frei“ sagt
            p = 0.0 if m == "frei" else None
        luecke = s.pegel_zeit is None or jetzt - s.pegel_zeit > PEGEL_LUECKE_S
        s.pegel_zeit = jetzt
        if p is None:
            s.still_seit = None
            self._warte(s, "unbekannt", f"Mikrofon {m}, Sprachpegel nicht messbar")
            return None
        if n > 0:                                   # nur echte Messungen (nicht „keine Sitzung = 0“) zählen zum Boden
            s.peaks.append((jetzt, p))
        s.peaks = [x for x in s.peaks if jetzt - x[0] <= RAUSCH_FENSTER_S + 1e-6]
        s.boden = rauschboden(s.peaks, jetzt)
        s.schwelle = still_schwelle(self.pegel_basis(s.benutzer), s.boden)
        if p >= s.schwelle:
            s.still_seit = None
            self._warte(s, "spricht", f"Mikrofon aktiv, es wird gesprochen (Peak {p:.3f}, {self._schwelle_text(s)})")
            return None
        if s.still_seit is None or luecke:
            s.still_seit, s.still_max = jetzt, p
        s.still_max = max(s.still_max, p)
        still = jetzt - s.still_seit
        if still < PAUSE_S - 1e-6:
            return None
        return still

    def _zuruecknehmen(self, s, schluessel, stand):
        """Einfügen gescheitert: Merker-Schlüssel austragen, offene Zeilen wiederherstellen (nächster Versuch/Öffnen)."""
        try:
            self.merker.zuruecknehmen(s.nr, schluessel)
        except Exception:
            pass
        ibl, senf, senf_v, senf_eingefuegt = stand
        for k, z in ibl.items():
            s.ibl_erledigt.discard(k)
            s.ibl_offen.setdefault(k, z)
        if senf:
            s.senf_offen, s.senf_offen_v, s.senf_fertig = list(senf), senf_v, False
        s.senf_eingefuegt = senf_eingefuegt

    def _nachtrag_warnen(self, s, wie, e=None):
        """kaiscribe-sm-becken-n1 Nachtrag 3: auffälliger Nachtrag nicht eingefügt → Log + Warnung (warnen, bestehender Weg
        der Rahmen-Warnung). e = Eintrag in self.zu (Diktat zu): Warnung erst, wenn keine Fortsetzung folgt."""
        offen = [w for k, w in s.warn_offen.items() if k in s.ibl_offen or k not in s.ibl_erledigt]
        if not offen:
            return
        text = WARNUNG_NACHTRAG.format(nr=s.nr, warn="\n".join(offen))
        self.log(f"[SM] {s.nr}: auffälliger Senf-Nachtrag NICHT eingefügt ({wie}): {'; '.join(offen)} – Warnung")
        s.warn_offen.clear()
        if e is not None:
            alt = e.get("warnung")
            e["warnung"] = (s.nr, (alt[1] + "\n\n" + text) if alt else text)
            return
        try:
            self.warnen(s.nr, text)
        except Exception:
            pass

    def _fehlschlag(self, s, jetzt, schluessel, stand, wie):
        self._zuruecknehmen(s, schluessel, stand)
        if s.versuch >= VERSUCHE:
            s.aufgegeben = True
            self.log(f"[SM] {s.nr}: {wie} – Versuch {s.versuch}/{VERSUCHE}, aufgegeben; beim nächsten Öffnen erneut")
            self._nachtrag_warnen(s, "aufgegeben")
        else:
            ab = versuch_abstand(s.versuch)
            s.versuch_naechst = jetzt + ab
            self.log(f"[SM] {s.nr}: {wie} – Versuch {s.versuch}/{VERSUCHE}, nächster in {ab:g} s")

    def _haenger(self, s, jetzt, h, neu, schluessel, stand, hatte_senf, quelle, text):
        """sm-waechter-haenger-n1: Einfügen nach EINFUEGEN_FRIST_S nicht zurück. Text lesen (SendMessageTimeout, hängt nie):
        stehen die Zeilen drin → wie eingefügt (Kontrolle läuft); nichts drin → Merker zurück, zählt nicht als Versuch
        (der Nachfolger bzw. die nächste Pause fügt ein); Text nicht lesbar → gemerkt lassen (lieber nichts als doppelt).
        Danach Neustart des Wächter-Prozesses (der hängende Thread hält sonst die Zwischenablage offen)."""
        self.haenger_n[s.nr] = self.haenger_n.get(s.nr, 0) + 1
        nach = self.api.text(s.edit)
        if nach is not None:
            s.text_neu(nach, jetzt)
        fehlt = neue_zeilen(neu, nach) if nach is not None else None
        if fehlt == []:
            self.eingefuegt_n += 1
            s.eigene |= set(neu)
            s.senf_eingefuegt = s.senf_eingefuegt or hatte_senf
            s.kontrolle = (jetzt + KONTROLLE_S, neu, schluessel, stand)
            s.kontrolle_vorher, s.kontrolle_t0 = text, jetzt
            wie = f"{len(neu)} Zeile(n) ({quelle}) stehen trotzdem drin"
        elif fehlt is None:
            wie = "Text nicht lesbar – bleibt gemerkt (nie doppelt)"
        else:
            s.versuch -= 1
            self._zuruecknehmen(s, schluessel, stand)
            s.versuch_naechst = jetzt + VERSUCH_ABSTAND_S
            wie = "nichts im Text, Merker zurückgenommen"
        self.log(f"[SM] {s.nr}: Einfügen hängt seit {self.frist_s:g} s ({h.schritt or 'unbekannt'}) – abgebrochen, {wie}; "
                 + ("Wächter startet neu" if self.neustart else "nächster Versuch, wenn der Aufruf zurück ist"))
        self._neu_starten(f"Einfügen hing ({h.schritt or 'unbekannt'})")

    def _nach_ausnahme(self, s, jetzt, neu, schluessel, stand, hatte_senf, text):
        """sm-runtimeerror-rg-n1: Ausnahme mitten im Einfügen (Merker schon geschrieben). Text lesen: nichts davon drin →
        Merker zurück, offene Zeilen wieder offen (zählt nicht als Versuch x/VERSUCHE – der Fehler zählt in _fehler);
        alles drin → wie eingefügt (Kontrolle läuft); teilweise drin oder nicht lesbar → gemerkt lassen (nie doppelt)."""
        try:
            nach = self.api.text(s.edit)
        except Exception:               # noqa: BLE001
            nach = None
        fehlt = neue_zeilen(neu, nach) if nach is not None else None
        if fehlt is not None and len(fehlt) == len(neu):
            s.versuch = max(0, s.versuch - 1)
            self._zuruecknehmen(s, schluessel, stand)
        elif fehlt == []:
            s.text_neu(nach, jetzt)
            self.eingefuegt_n += 1
            s.eigene |= set(neu)
            s.senf_eingefuegt = s.senf_eingefuegt or hatte_senf
            s.kontrolle = (jetzt + KONTROLLE_S, neu, schluessel, stand)
            s.kontrolle_vorher, s.kontrolle_t0 = text, jetzt
            self.log(f"[SM] {s.nr}: Fehler beim Einfügen, aber {len(neu)} Zeile(n) stehen drin – gilt als eingefügt")

    def _bestaetigen(self, nr, schluessel):
        try:
            self.merker.bestaetigen(nr, schluessel)
        except Exception:
            pass

    def _neu_starten(self, grund):
        if self.neustart:
            try:
                self.neustart(grund)
            except Exception as e:
                self.log(f"[SM] Neustart gescheitert ({type(e).__name__}: {e})")

    def _kontrollieren(self, s, jetzt):
        """≥ KONTROLLE_S nach dem Einfügen: stehen die Zeilen noch drin? Sonst wie Fehlschlag (Wiederholung)."""
        _, zeilen, schluessel, stand = s.kontrolle
        t = self.api.text(s.edit)
        if t is None:
            return                                  # nicht lesbar → nächster Takt
        s.text_neu(t, jetzt)
        s.kontrolle = None
        fehlt = neue_zeilen(zeilen, t)
        if not fehlt:
            self.log(f"[SM] {s.nr}: Kontrolle nach {KONTROLLE_S:g} s – steht drin (Versuch {s.versuch}/{VERSUCHE})")
            s.versuch = 0
            for k in schluessel:
                s.warn_offen.pop(k, None)
            vorher = s.kontrolle_vorher
            if vorher is not None:
                s.nachkontrollen.append({"zeiten": [s.kontrolle_t0 + x for x in NACHKONTROLLEN_S], "zeilen": zeilen,
                                         "schluessel": schluessel, "stand": stand, "vorher": vorher})
            return
        if len(fehlt) < len(zeilen):
            # nur ein Teil weg → der Arzt hat bearbeitet, SpeechMagic überschreibt immer alles: nicht nachlegen
            self.log(f"[SM] {s.nr}: Kontrolle nach {KONTROLLE_S:g} s – {len(zeilen) - len(fehlt)} von {len(zeilen)} "
                     f"Zeile(n) noch da (bearbeitet) – nichts nachgelegt")
            s.versuch = 0
            return
        self.eingefuegt_n = max(0, self.eingefuegt_n - 1)
        self._fehlschlag(s, jetzt, schluessel, stand,
                         f"Kontrolle nach {KONTROLLE_S:g} s – {len(zeilen)} Zeile(n) nicht mehr im Text")

    def _nachkontrollieren(self, s, jetzt):
        """10 s / 30 s nach dem Einfügen: steht es noch drin? Ganz weg UND Text wieder genau wie vor dem Einfügen →
        SpeechMagic hat das Diktat neu geladen → erneut einfügen. Teilweise weg oder Text sonst verändert → der Arzt hat
        bearbeitet bzw. gelöscht → nie nachlegen."""
        faellig = [k for k in s.nachkontrollen if k["zeiten"] and jetzt >= k["zeiten"][0] - 1e-6]
        if not faellig:
            return
        t = self.api.text(s.edit)
        if t is None:
            return                                  # nicht lesbar → nächster Takt
        s.text_neu(t, jetzt)
        for k in faellig:
            nach_s = NACHKONTROLLEN_S[len(NACHKONTROLLEN_S) - len(k["zeiten"])]
            k["zeiten"].pop(0)
            fehlt = neue_zeilen(k["zeilen"], t)
            if not fehlt:
                self.log(f"[SM] {s.nr}: Kontrolle nach {nach_s:g} s – steht drin")
                if not k["zeiten"]:
                    s.nachkontrollen.remove(k)
                continue
            s.nachkontrollen.remove(k)
            if len(fehlt) < len(k["zeilen"]) or hat_senf(t):
                self.log(f"[SM] {s.nr}: Kontrolle nach {nach_s:g} s – Senf bearbeitet (teilweise weg) – nichts nachgelegt")
                continue
            if _norm_text(t) != _norm_text(k["vorher"]):
                # kaiscribe-sm-becken-n1 Nachtrag 2 (RH 107, 15.12.): SpeechMagic schreibt beim Erkennen das ganze Feld neu
                # – Senf/IB-Lab-Zeile samt Rahmen ganz weg, der Text des Arztes steht aber vollständig (nur länger) da. Das
                # ist kein Löschen durch den Arzt → in der nächsten Pause erneut (höchstens UEBERSCHRIEBEN_MAX je Öffnen)
                a = folge_eigen(k["vorher"], s.eigene).split()
                b = folge_eigen(t, s.eigene).split()
                a_kern = a[:-1]                     # das letzte Wort darf die Erkennung noch verbessert haben
                if s.ueberschrieben_n < UEBERSCHRIEBEN_MAX and len(" ".join(b)) > len(" ".join(a)) and \
                        _in_folge(a_kern, b) >= UEBERSCHRIEBEN_ANTEIL * len(a_kern):
                    s.ueberschrieben_n += 1
                    self.eingefuegt_n = max(0, self.eingefuegt_n - 1)
                    self._zuruecknehmen(s, k["schluessel"], k["stand"])
                    s.aufgegeben, s.versuch, s.versuch_naechst = False, 0, jetzt
                    self.log(f"[SM] {s.nr}: Kontrolle nach {nach_s:g} s – Senf weg, Diktat weitergeschrieben (SpeechMagic "
                             f"hat beim Erkennen überschrieben) – füge in der nächsten Pause erneut ein "
                             f"({s.ueberschrieben_n}/{UEBERSCHRIEBEN_MAX})")
                    continue
                self.log(f"[SM] {s.nr}: Kontrolle nach {nach_s:g} s – Senf weg, Diktat sonst verändert (vom Arzt "
                         f"gelöscht?) – nichts nachgelegt")
                continue
            self.eingefuegt_n = max(0, self.eingefuegt_n - 1)
            self._zuruecknehmen(s, k["schluessel"], k["stand"])
            s.aufgegeben, s.versuch, s.versuch_naechst = False, 0, jetzt
            self.log(f"[SM] {s.nr}: Kontrolle nach {nach_s:g} s – Senf weg, Text wie vor dem Einfügen (SpeechMagic hat "
                     f"neu geladen) – füge in der nächsten Pause erneut ein")

    def _einfuegen(self, s, jetzt=None):
        jetzt = self.jetzt() if jetzt is None else jetzt
        # kaiscribe-sm-waechter-bleibt-n1: Merker unmittelbar vor dem Einfügen neu lesen – hat eine andere KaiScribe
        # (anderer Prozess, z. B. Gast-Selbsttest oder der vorige stille Wächter) dasselbe schon eingefügt, nicht noch einmal
        self.wo = f"Diktat {s.nr} (Merker)"
        try:
            schon = set(self.merker.lesen(s.nr).get("eingefuegt") or {})
        except Exception:
            schon = set()
        weg = [k for k in s.ibl_offen if k in schon] + (["senf"] if s.senf_offen and "senf" in schon else [])
        if weg:
            for k in weg:
                if k == "senf":
                    s.senf_offen, s.senf_fertig, s.senf_eingefuegt = [], True, True
                else:
                    s.ibl_offen.pop(k, None)
                    s.ibl_erledigt.add(k)
            self.log(f"[SM] {s.nr}: {', '.join(weg)} schon eingefügt (Merker) – nicht noch einmal")
            if not s.senf_offen and not s.ibl_offen:
                return
        schluessel = list(s.ibl_offen) + (["senf"] + ([f"senf:v{s.senf_offen_v}"] if s.senf_offen_v else [])
                                          if s.senf_offen else [])
        zeilen = [z for k in s.ibl_offen for z in s.ibl_offen[k]] + list(s.senf_offen)
        text = self.api.text(s.edit)
        if text is None:
            return                                  # Fenster antwortet gerade nicht → nächster Takt
        if text != s.text:
            s.text_neu(text, jetzt)                 # hat sich seit der letzten Lesung geändert → noch nicht ruhig
            return
        # befund-gliederung-mehrere-regionen-n1: Nachzügler mit Ziel (senf_aufbau.Ziel) in ihren Block, Rest wie bisher
        zz = _aufbau.noch_offen([z for z in zeilen if isinstance(z, _aufbau.Ziel)], _zeilen_im_text(text))
        zeilen = [z for z in zeilen if not isinstance(z, _aufbau.Ziel)]
        plan, nachtrag, zz_neu = None, None, []
        if zz:
            nachtrag = _aufbau.als_block(zz)
            b = rahmen_bereich(text, s.eigene | s.senf_bekannt)
            if b is not None:
                plan = _aufbau.plan(zz, _roh_zeilen(text), *b)
                nachtrag = nachtrag if plan else None
            zz_neu = neue_zeilen([z for _, x in reversed(plan) for z in x] if plan else nachtrag or [], text)
        # senf-ibl-bestaetigung-n1: Hinweis nur in einen Vorschlag – kein zweiter, keiner nach „Übernehmen“, keiner allein
        rahmen_da = rahmen_ende_im_text(text) is not None
        if _HINWEIS.search(text) or not s.senf_offen and not rahmen_da:
            zeilen = [z for z in zeilen if not ist_hinweis(z)]
            s.senf_offen = [z for z in s.senf_offen if not ist_hinweis(z)]
        neu = neue_zeilen(zeilen, text)
        voll = None
        if s.senf_offen and (s.mehrfach or mehrfach(s.senf_offen)):
            # gegliederter Text: ganz oder gar nicht – nie zeilenweise um Titel gekürzt, die der Arzt schon diktiert hat.
            # Steht mindestens die Hälfte seiner Sätze schon da, gilt er als eingefügt (nie doppelt)
            senf = set(s.senf_offen)
            saetze = [z for z in s.senf_offen if str(z).strip() and not ist_rahmen(z) and not ist_hinweis(z)
                      and not str(z).endswith(":")]
            fehlt = neue_zeilen(saetze, text)
            if saetze and 2 * len(fehlt) <= len(saetze):
                if fehlt:
                    self.log(f"[SM] {s.nr}: {len(saetze) - len(fehlt)} von {len(saetze)} Senf-Zeilen stehen schon im "
                             f"Diktat – gilt als eingefügt")
                neu = [z for z in neu if z not in senf]
            else:
                voll = [z for z in s.senf_offen if not ist_rahmen(z)]
        if neu and voll is None and all(not str(z).strip() or ist_ibl_titel(z) or ist_titel(z) and str(z).rstrip().endswith(":")
                       for z in neu):
            neu = []                # kaiscribe-sm-becken-n1: nur Überschriften neu (Inhalt steht schon da) → nie allein
        if s.wieder_pruefen and s.senf_offen and hat_senf(text):
            # Wiederöffnen nach „Marke stand noch drin“: irgendeine [SENF]-Marke steht noch → der Senf ist da (evtl.
            # vom Arzt bearbeitet) – nie ein zweites Mal
            senf = set(s.senf_offen)
            neu = [z for z in neu if z not in senf]
            voll = None
        if voll is None and not zz_neu and not rahmen_da and all(not str(z).strip() or ist_hinweis(z) for z in neu):
            neu = []                # nur der Hinweis wäre neu und es steht kein Vorschlag da
        senf_set = set(s.senf_offen) | {z for k, v in s.ibl_offen.items() if k.startswith("senf:") for z in v}
        stand = ({k: list(v) for k, v in s.ibl_offen.items()}, list(s.senf_offen), s.senf_offen_v, s.senf_eingefuegt)
        schluessel += sorted(k for k in s.ibl_misch if k not in schon and k not in schluessel)
        eingefuegt = [z for z in list(voll or neu) + zz_neu if str(z).strip()]
        if not self.merker.schreiben(s.nr, schluessel, unbestaetigt=True,
                                     zeilen=[x for z in eingefuegt for x in (z, *_aufbau.saetze(z))]):
            self.log(f"[SM] {s.nr}: Merker nicht schreibbar – nichts eingefügt (nie doppelt)")
            s.senf_offen, s.ibl_offen, s.senf_fertig, s.ibl_an = [], {}, True, False
            return
        s.ibl_erledigt |= set(s.ibl_offen) | s.ibl_misch
        nur_ziel = bool(zz_neu) and not neu
        rest, neu = neu, zz_neu + neu
        hatte_senf = bool(s.senf_offen)
        s.ibl_offen, s.senf_offen = {}, []
        if hatte_senf:
            s.senf_fertig = True
            s.wieder_pruefen = False
        if not neu:
            s.eigene |= set(zeilen)
            self._bestaetigen(s.nr, schluessel)
            self.log(f"[SM] {s.nr}: {', '.join(schluessel)} steht schon im Diktat – nur gemerkt")
            s.senf_eingefuegt = s.senf_eingefuegt or hatte_senf
            return
        s.versuch += 1
        quelle = ', '.join(k.split('_')[-1] if k != 'senf' else 'Senf' for k in schluessel)
        try:
            ok, grund = self._rahmen_einfuegen(s, [] if nur_ziel else rest, senf_set, text, voll=voll,
                                               plan=plan if zz_neu else None, nachtrag=nachtrag if zz_neu else None)
        except Haenger as h:
            self._bestaetigen(s.nr, schluessel)
            self._haenger(s, jetzt, h, neu, schluessel, stand, hatte_senf, quelle, text)
            return
        except Exception:
            self._bestaetigen(s.nr, schluessel)
            self._nach_ausnahme(s, jetzt, neu, schluessel, stand, hatte_senf, text)
            raise
        self._bestaetigen(s.nr, schluessel)
        nach = self.api.text(s.edit)
        if nach is not None:
            s.text_neu(nach, jetzt)
        fehlt = neue_zeilen(neu, nach) if nach is not None else None
        hinweis = getattr(self.api, "hinweis", "") or ""
        if fehlt == []:
            self.eingefuegt_n += 1
            self.fehler_folge = 0
            s.eigene |= set(neu) | set(eingefuegt)
            s.senf_eingefuegt = s.senf_eingefuegt or hatte_senf
            s.kontrolle = (jetzt + KONTROLLE_S, neu, schluessel, stand)
            s.kontrolle_vorher, s.kontrolle_t0 = text, jetzt
            self.log(f"[SM] {s.nr}: Versuch {s.versuch}/{VERSUCHE} – {len(neu)} Zeile(n) ({quelle}) eingefügt"
                     + (f" ({hinweis})" if hinweis else "")
                     + f", Cursor zurück, Zwischenablage zurück; Kontrolle in {KONTROLLE_S:g} s")
            return
        if not ok and str(grund).startswith(GRUND_GESPERRT):
            # Feld gerade schreibgeschützt (SpeechMagic sperrt es z. B. während der Aufnahme) → zählt nicht als Versuch,
            # in der nächsten Pause erneut (solange das Diktat offen ist)
            s.versuch -= 1
            self._zuruecknehmen(s, schluessel, stand)
            s.versuch_naechst = jetzt + VERSUCH_ABSTAND_S
            if "gesperrt" not in s.gemeldet_dauer:
                s.gemeldet_dauer.add("gesperrt")
                self.log(f"[SM] {s.nr}: {GRUND_GESPERRT} – zählt nicht als Versuch, nächste Pause erneut")
            return
        wie = f"{len(neu)} Zeile(n) ({quelle}) NICHT eingefügt ({grund or 'nicht im Text'})"
        if fehlt is None:
            # Text danach nicht lesbar → nicht nachweisbar, ob es drin ist: gemerkt lassen (lieber nichts als doppelt)
            self.log(f"[SM] {s.nr}: Versuch {s.versuch}/{VERSUCHE} – {wie}, Text danach nicht lesbar – keine Wiederholung")
            return
        self._fehlschlag(s, jetzt, schluessel, stand, wie)


# ───────────────────────────── Windows ─────────────────────────────
class Ablage:
    """sm-waechter-eingefroren-n1: Zwischenablage nur über ctypes, gleiche Aufrufe wie win32clipboard (OpenClipboard …
    SetClipboardData), aber ohne die Absturzstellen von pywin32: alle Signaturen mit 64-bit-Griffen, Daten genau
    GlobalSize Bytes (Text nie bis „zur ersten Null“ gelesen), nur Speicher-Formate. Fehler → OSError (wie pywin32
    win32clipboard.error: der Aufrufer fängt Exception). Text wird als str geliefert/gesetzt, alles andere als bytes."""
    CF_UNICODETEXT = 13

    def __init__(self, user32=None, kernel32=None):
        import ctypes
        from ctypes import wintypes as w
        self.c = ctypes
        u = user32 or ctypes.WinDLL("user32", use_last_error=True)
        k = kernel32 or ctypes.WinDLL("kernel32", use_last_error=True)
        h = ctypes.c_void_p                                  # HANDLE/HGLOBAL/HWND: zeigerbreit (64 bit)
        u.OpenClipboard.argtypes, u.OpenClipboard.restype = [h], w.BOOL
        u.CloseClipboard.argtypes, u.CloseClipboard.restype = [], w.BOOL
        u.EmptyClipboard.argtypes, u.EmptyClipboard.restype = [], w.BOOL
        u.EnumClipboardFormats.argtypes, u.EnumClipboardFormats.restype = [w.UINT], w.UINT
        u.IsClipboardFormatAvailable.argtypes, u.IsClipboardFormatAvailable.restype = [w.UINT], w.BOOL
        u.GetClipboardData.argtypes, u.GetClipboardData.restype = [w.UINT], h
        u.SetClipboardData.argtypes, u.SetClipboardData.restype = [w.UINT, h], h
        k.GlobalAlloc.argtypes, k.GlobalAlloc.restype = [w.UINT, ctypes.c_size_t], h
        k.GlobalFree.argtypes, k.GlobalFree.restype = [h], h
        k.GlobalLock.argtypes, k.GlobalLock.restype = [h], h
        k.GlobalUnlock.argtypes, k.GlobalUnlock.restype = [h], w.BOOL
        k.GlobalSize.argtypes, k.GlobalSize.restype = [h], ctypes.c_size_t
        self.u, self.k = u, k

    def _fehler(self, was):
        return OSError(f"{was} gescheitert (Fehler {getattr(self.c, 'get_last_error', lambda: 0)()})")

    def OpenClipboard(self, hwnd=None):
        if not self.u.OpenClipboard(hwnd):
            raise self._fehler("OpenClipboard")

    def CloseClipboard(self):
        if not self.u.CloseClipboard():
            raise self._fehler("CloseClipboard")

    def EmptyClipboard(self):
        if not self.u.EmptyClipboard():
            raise self._fehler("EmptyClipboard")

    def EnumClipboardFormats(self, f=0):
        return int(self.u.EnumClipboardFormats(f))

    def GetClipboardData(self, f=CF_UNICODETEXT):
        """Daten des Formats f als Kopie: CF_UNICODETEXT → str (bis zur ersten Null, aber nie über GlobalSize hinaus),
        sonst bytes (genau GlobalSize). Nur Speicher-Formate (ablage_format_sichern)."""
        if not ablage_format_sichern(f):
            raise OSError(f"Format {f} wird nicht gesichert")
        if not self.u.IsClipboardFormatAvailable(f):
            raise OSError(f"Format {f} nicht vorhanden")
        g = self.u.GetClipboardData(f)
        if not g:
            raise self._fehler("GetClipboardData")
        n = int(self.k.GlobalSize(g))
        if n <= 0 or n > ABLAGE_MAX_BYTES:
            raise OSError(f"Format {f}: Größe {n} nicht sicherbar")
        p = self.k.GlobalLock(g)
        if not p:
            raise self._fehler("GlobalLock")
        try:
            roh = self.c.string_at(p, n)                     # genau n Bytes – nie über das Ende des Blocks
        finally:
            self.k.GlobalUnlock(g)
        if f == self.CF_UNICODETEXT:
            t = roh[: n - (n % 2)].decode("utf-16-le", errors="replace")
            return t.split("\x00", 1)[0]
        return roh

    def SetClipboardData(self, f, daten):
        """Kopie in neuen beweglichen Speicher und an Windows übergeben. Danach gehört er Windows (nie freigeben);
        scheitert SetClipboardData, wird er wieder freigegeben. → Griff (int)."""
        if isinstance(daten, str):
            roh = daten.encode("utf-16-le") + b"\x00\x00"
        elif isinstance(daten, (bytes, bytearray, memoryview)):
            roh = bytes(daten)
        else:
            raise TypeError(f"Format {f}: Daten vom Typ {type(daten).__name__} nicht setzbar")
        if len(roh) > ABLAGE_MAX_BYTES:
            raise OSError(f"Format {f}: zu groß")
        g = self.k.GlobalAlloc(0x0002, max(1, len(roh)))     # GMEM_MOVEABLE
        if not g:
            raise self._fehler("GlobalAlloc")
        p = self.k.GlobalLock(g)
        if not p:
            self.k.GlobalFree(g)
            raise self._fehler("GlobalLock")
        try:
            self.c.memmove(p, roh, len(roh))
        finally:
            self.k.GlobalUnlock(g)
        r = self.u.SetClipboardData(f, g)
        if not r:
            e = self._fehler("SetClipboardData")
            self.k.GlobalFree(g)
            raise e
        return int(r)


class Win32:
    """Fenster/Prozesse über user32/kernel32/ntdll (ctypes), Zwischenablage über win32clipboard, Mikrofon über die
    Windows-Datenschutzanzeige (Registry CapabilityAccessManager, nur lesen), Sprachpegel über Core Audio (ole32,
    IAudioMeterInformation der Aufnahme-Sitzungen von CASSpeechMagic, nur lesen)."""

    def __init__(self, eigene_pid=None):
        import ctypes
        from ctypes import wintypes
        self.c, self.w = ctypes, wintypes
        self.u = ctypes.WinDLL("user32", use_last_error=True)
        self.k = ctypes.WinDLL("kernel32", use_last_error=True)
        self.nt = ctypes.WinDLL("ntdll")
        u, k = self.u, self.k
        self._enum_t = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        u.EnumWindows.argtypes = [self._enum_t, wintypes.LPARAM]
        u.EnumChildWindows.argtypes = [wintypes.HWND, self._enum_t, wintypes.LPARAM]
        u.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        u.GetWindowThreadProcessId.restype = wintypes.DWORD
        u.IsWindowVisible.argtypes = [wintypes.HWND]
        u.IsWindow.argtypes = [wintypes.HWND]
        u.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        u.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        u.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        u.SendMessageTimeoutW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
                                          wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_size_t)]
        u.SendMessageTimeoutW.restype = ctypes.c_size_t
        k.OpenProcess.restype = wintypes.HANDLE
        k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                                 ctypes.POINTER(wintypes.DWORD)]
        k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
        k.ProcessIdToSessionId.argtypes = [wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
        k.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
        k.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        k.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
        self.nt.NtQueryInformationProcess.argtypes = [wintypes.HANDLE, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong,
                                                      ctypes.POINTER(ctypes.c_ulong)]
        self.nt.NtQueryInformationProcess.restype = ctypes.c_long

        class PE32(ctypes.Structure):
            _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                        ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD),
                        ("cntThreads", wintypes.DWORD), ("th32ParentProcessID", wintypes.DWORD),
                        ("pcPriClassBase", ctypes.c_long), ("dwFlags", wintypes.DWORD),
                        ("szExeFile", ctypes.c_wchar * 260)]
        self.PE32 = PE32
        k.Process32FirstW.argtypes = [wintypes.HANDLE, ctypes.POINTER(PE32)]
        k.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(PE32)]
        self.eigene_pid = os.getpid() if eigene_pid is None else eigene_pid
        self._sm_pids = set()
        self._cb = Ablage()                 # sm-waechter-eingefroren-n1: Zwischenablage ohne pywin32

    # Prozesse
    def _pids(self):
        """PIDs aller CASSpeechMagic.exe (Toolhelp-Schnappschuss)."""
        c, k = self.c, self.k
        h = k.CreateToolhelp32Snapshot(0x2, 0)
        out = []
        if not h or h == self.w.HANDLE(-1).value:
            return out
        try:
            e = self.PE32()
            e.dwSize = c.sizeof(self.PE32)
            ok = k.Process32FirstW(h, c.byref(e))
            while ok:
                if e.szExeFile.lower() == EXE_NAME:
                    out.append(int(e.th32ProcessID))
                ok = k.Process32NextW(h, c.byref(e))
        finally:
            k.CloseHandle(h)
        return out

    def _cmd_und_zeit(self, pid):
        c, w, k = self.c, self.w, self.k
        h = k.OpenProcess(0x1000, False, pid)        # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return None, ""
        try:
            ft = [w.FILETIME() for _ in range(4)]
            erstellt = None
            if k.GetProcessTimes(h, *[c.byref(f) for f in ft]):
                t = (ft[0].dwHighDateTime << 32) | ft[0].dwLowDateTime
                erstellt = t / 1e7 - 11644473600.0
            n = c.c_ulong(0)
            self.nt.NtQueryInformationProcess(h, 60, None, 0, c.byref(n))   # ProcessCommandLineInformation
            cmd = ""
            if 0 < n.value < 65536:
                buf = c.create_string_buffer(n.value)
                if self.nt.NtQueryInformationProcess(h, 60, buf, n.value, c.byref(n)) == 0:
                    laenge = c.c_ushort.from_buffer(buf, 0).value
                    zeiger = c.c_void_p.from_buffer(buf, 8 if c.sizeof(c.c_void_p) == 8 else 4).value
                    if zeiger and laenge:
                        cmd = c.wstring_at(zeiger, laenge // 2)
            return erstellt, cmd
        finally:
            k.CloseHandle(h)

    def eigene_prozesse(self, exe_name):
        """sm-waechter-haenger-n1: [(pid, erstellt, befehlszeile)] aller Prozesse namens exe_name in DIESER Windows-Sitzung."""
        c, k = self.c, self.k
        sitzung = self.w.DWORD(0)
        if not k.ProcessIdToSessionId(os.getpid(), c.byref(sitzung)):
            return []
        h = k.CreateToolhelp32Snapshot(0x2, 0)
        pids = []
        if not h or h == self.w.HANDLE(-1).value:
            return []
        try:
            e = self.PE32()
            e.dwSize = c.sizeof(self.PE32)
            ok = k.Process32FirstW(h, c.byref(e))
            while ok:
                if e.szExeFile.lower() == exe_name.lower():
                    pids.append(int(e.th32ProcessID))
                ok = k.Process32NextW(h, c.byref(e))
        finally:
            k.CloseHandle(h)
        out = []
        for pid in pids:
            s = self.w.DWORD(0)
            if not k.ProcessIdToSessionId(pid, c.byref(s)) or s.value != sitzung.value:
                continue
            try:
                erstellt, cmd = self._cmd_und_zeit(pid)
            except Exception:
                continue
            out.append((pid, erstellt, cmd))
        return out

    def beenden(self, pid):
        """Prozess hart beenden (TerminateProcess) → True/False."""
        h = self.k.OpenProcess(0x0001, False, pid)        # PROCESS_TERMINATE
        if not h:
            return False
        try:
            return bool(self.k.TerminateProcess(h, 3))
        finally:
            self.k.CloseHandle(h)

    def sm_pids(self):
        pids = self._pids()
        self._sm_pids = set(pids)
        return pids

    def prozess_info(self, pid):
        try:
            erstellt, cmd = self._cmd_und_zeit(pid)
        except Exception:
            return None
        return (erstellt, cmd) if erstellt is not None else None

    def prozesse(self):
        out = []
        pids = self.sm_pids()
        for pid in pids:
            try:
                erstellt, cmd = self._cmd_und_zeit(pid)
            except Exception:
                continue
            if erstellt is not None:
                out.append((pid, erstellt, cmd))
        return out

    # Fenster
    def _titel(self, hwnd):
        r = self.c.c_size_t(0)
        if not self.u.SendMessageTimeoutW(hwnd, 0x000E, 0, 0, 2, 500, self.c.byref(r)):   # WM_GETTEXTLENGTH
            return None
        n = min(int(r.value), 200000)
        buf = self.c.create_unicode_buffer(n + 2)
        if not self.u.SendMessageTimeoutW(hwnd, 0x000D, n + 1, self.c.cast(buf, self.c.c_void_p).value, 2, 1000,
                                          self.c.byref(r)):                                  # WM_GETTEXT
            return None
        return buf.value

    def titel_kurz(self, hwnd):
        """Fenstertitel ohne Nachricht an das Programm (GetWindowText liest bei fremden Fenstern den Merker von Windows)."""
        buf = self.c.create_unicode_buffer(512)
        self.u.GetWindowTextW(hwnd, buf, 512)
        return buf.value

    def fenster(self):
        pids = self._sm_pids
        out = []
        if not pids:
            return out
        u = self.u

        def cb(h, _l):
            p = self.w.DWORD(0)
            u.GetWindowThreadProcessId(h, self.c.byref(p))
            if p.value in pids and u.IsWindowVisible(h):
                t = self._titel(h)
                if t:
                    out.append((int(h), int(p.value), t))
            return True
        u.EnumWindows(self._enum_t(cb), 0)
        return out

    def textfeld(self, hwnd):
        """Größtes sichtbares RichEdit-Kind (> 100 px hoch), wie die Teststrecke (diktieren.ps1) → hwnd oder None."""
        u, c = self.u, self.c
        kand = []

        def cb(h, _l):
            if u.IsWindowVisible(h):
                buf = c.create_unicode_buffer(256)
                u.GetClassNameW(h, buf, 256)
                if "richedit" in buf.value.lower():
                    r = self.w.RECT()
                    u.GetWindowRect(h, c.byref(r))
                    if r.bottom - r.top > 100:
                        kand.append(((r.bottom - r.top) * (r.right - r.left), int(h)))
            return True
        u.EnumChildWindows(hwnd, self._enum_t(cb), 0)
        return max(kand)[1] if kand else None

    def text(self, edit):
        try:
            if not self.u.IsWindow(edit):
                return None
            return self._titel(edit)
        except Exception:
            return None

    def _sende(self, h, msg, wp=0, lp=0, frist=2000):
        r = self.c.c_size_t(0)
        ok = self.u.SendMessageTimeoutW(h, msg, wp, lp, 2, frist, self.c.byref(r))
        return (int(r.value) if ok else None)

    # sm-waechter-nicht-eingefuegt-n1: Hilfen gegen das stille Verpuffen von WM_PASTE (alle fehlertolerant: in den
    # Test-Attrappen fehlen user32/kernel32 → „unbekannt“, Ablauf wie bisher)
    def _schlaf(self, sek):
        time.sleep(sek)

    def _schreibgeschuetzt(self, edit):
        """ES_READONLY am Textfeld gesetzt? → True/False, None = unbekannt."""
        try:
            u = self.u
            u.GetWindowLongW.restype = self.c.c_long
            u.GetWindowLongW.argtypes = [self.w.HWND, self.c.c_int]
            return bool(u.GetWindowLongW(edit, -16) & 0x0800)
        except Exception:
            return None

    def _exe_von_fenster(self, h):
        try:
            p = self.w.DWORD(0)
            self.u.GetWindowThreadProcessId(h, self.c.byref(p))
            hp = self.k.OpenProcess(0x1000, False, p.value)
            if not hp:
                return f"PID {p.value}"
            try:
                buf = self.c.create_unicode_buffer(520)
                n = self.w.DWORD(520)
                if self.k.QueryFullProcessImageNameW(hp, 0, buf, self.c.byref(n)):
                    return os.path.basename(buf.value) or f"PID {p.value}"
                return f"PID {p.value}"
            finally:
                self.k.CloseHandle(hp)
        except Exception:
            return None

    def _ablage_halter(self):
        """Programm, das die Zwischenablage gerade offen hält (GetOpenClipboardWindow) → Name bzw. None."""
        try:
            u = self.u
            u.GetOpenClipboardWindow.restype = self.w.HWND
            h = u.GetOpenClipboardWindow()
            return self._exe_von_fenster(h) if h else None
        except Exception:
            return None

    def _ablage_folge(self):
        try:
            self.u.GetClipboardSequenceNumber.restype = self.w.DWORD
            return int(self.u.GetClipboardSequenceNumber())
        except Exception:
            return None

    def _ablage_frei(self, cb, frist=ABLAGE_FREI_S):
        """Warten, bis die Zwischenablage frei ist (selbst kurz öffnen/schließen – ändert nichts, keine Meldung an
        Zuhörer). → (frei, halter): frei False = nach `frist` immer noch belegt (halter = Programmname, falls bekannt)."""
        n = max(1, int(frist / 0.05))
        if self._clip_offen(cb, versuche=n):
            try:
                cb.CloseClipboard()
            except Exception:
                pass
            return True, None
        return False, self._ablage_halter()

    def _testfall(self):
        """Abnahme-Auslöser (TESTFALL_DATEI, siehe oben) – nur mit Datei, nur einmal."""
        basis = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
        art = testfall_lesen(os.path.join(basis, "RaKScribe", TESTFALL_DATEI))
        if art is None:
            return
        import ctypes
        self._schritt(f"Testfall {art}")
        if art == "einfrieren":
            ctypes.PyDLL("kernel32").Sleep(0xFFFFFFFF)       # PyDLL hält den GIL → der ganze Prozess steht
        else:
            # Abnahme 09.12. (AA rot): ctypes.string_at(1, 1) fängt die Zugriffsverletzung selbst ab (→ OSError, der Prozess
            # lebt weiter). Darum ein nativer Thread mit ungültiger Startadresse: die Verletzung passiert außerhalb jedes
            # ctypes-Aufrufs (faulthandler schreibt das Absturz-Protokoll, Windows beendet den Prozess). Hilfsweise
            # TerminateProcess mit dem Ausnahmecode, falls der Prozess wider Erwarten noch lebt.
            k = ctypes.WinDLL("kernel32")
            k.CreateThread.restype = ctypes.c_void_p
            k.CreateThread.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_void_p,
                                       ctypes.c_uint32, ctypes.c_void_p]
            k.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
            h = k.CreateThread(None, 0, 1, None, 0, None)
            if h:
                k.WaitForSingleObject(h, 10000)
            k.GetCurrentProcess.restype = ctypes.c_void_p
            k.TerminateProcess.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
            k.TerminateProcess(k.GetCurrentProcess(), 0xC0000005)

    def _ablage(self):
        """sm-waechter-eingefroren-n1: Zwischenablage über ctypes (Ablage, unter Windows in __init__ gesetzt); ohne sie
        (Test-Attrappen) das Modul win32clipboard (in den Tests eine Attrappe)."""
        cb = getattr(self, "_cb", None)
        if cb is None:
            import win32clipboard as cb
        return cb

    # sm-waechter-haenger-n1: Schritt merken (Log beim Hänger), nach Fristablauf kein WM_PASTE mehr, hängenden
    # Besitzer/Betrachter der Zwischenablage vorab erkennen (dann gar nicht erst öffnen)
    def _schritt(self, was):
        self.schritt = was

    def _abgebrochen(self):
        return bool(getattr(self, "abbruch", False))

    def _ablage_haengt(self):
        """Besitzer bzw. erster Betrachter der Zwischenablage (fremder Prozess) antwortet nicht binnen BESITZER_FRIST_MS
        auf WM_NULL → sein Programmname (GetClipboardData/EmptyClipboard würden auf ihn ewig warten), sonst None."""
        try:
            c, w, u = self.c, self.w, self.u
            u.GetClipboardOwner.restype = w.HWND
            u.GetClipboardViewer.restype = w.HWND
            for h in (u.GetClipboardOwner(), u.GetClipboardViewer()):
                if not h:
                    continue
                p = w.DWORD(0)
                u.GetWindowThreadProcessId(h, c.byref(p))
                if p.value == os.getpid():
                    continue
                r = c.c_size_t(0)
                if not u.SendMessageTimeoutW(h, 0x0000, 0, 0, 0x0002, BESITZER_FRIST_MS, c.byref(r)):   # WM_NULL
                    return self._exe_von_fenster(h) or "unbekannt"
        except Exception:
            return None
        return None

    def einfuegen(self, edit, text):
        """Text ans Ende des Textfelds (WM_PASTE, kein Fokuswechsel); Markierung und Zwischenablage danach wie vorher.
        sm-waechter-nicht-eingefuegt-n1: vor jedem WM_PASTE warten, bis die Zwischenablage frei ist (sonst verpufft es
        still), Wirkung am Fenstertext prüfen (Text nicht lesbar → kein zweites WM_PASTE), bis zu 1 + len(PASTE_WIEDERHOLEN_S) Mal. self.hinweis = Wiederholungen.
        → (ok, grund)."""
        cb = self._ablage()
        EM_GETSEL, EM_SETSEL, WM_PASTE = 0x00B0, 0x00B1, 0x0302
        self.hinweis = ""
        self._testfall()
        self._schritt("Markierung lesen")
        sel = self._sende(edit, EM_GETSEL)
        if sel is None or sel >= 0xFFFFFFFF or sel < 0:
            return False, "Markierung nicht lesbar"
        a, e = sel & 0xFFFF, (sel >> 16) & 0xFFFF
        self._schritt("Besitzer der Zwischenablage prüfen")
        h = self._ablage_haengt()
        if h:
            return False, f"Zwischenablage: {h} antwortet nicht"
        alt = self._clip_sichern(cb)
        if alt is None:
            return False, "Zwischenablage belegt" + (f" von {self._ablage_halter()}" if self._ablage_halter() else "")
        try:
            if not self._clip_text(cb, text):
                return False, "Zwischenablage belegt"
            folge = self._ablage_folge()
            vorher = self.text(edit)
            halter, ersetzt = None, False
            for i, warte in enumerate((0.0,) + tuple(PASTE_WIEDERHOLEN_S)):
                if warte:
                    self._schlaf(warte)
                if self._sende(edit, EM_SETSEL, 0x7FFFFFFF, 0x7FFFFFFF) is None:
                    return False, "Ende nicht setzbar"
                f2 = self._ablage_folge()
                if folge is not None and f2 is not None and f2 != folge:
                    # ein anderes Programm hat die Zwischenablage inzwischen neu belegt → unseren Text erneut setzen
                    ersetzt = True
                    if not self._clip_text(cb, text):
                        return False, "Zwischenablage belegt"
                    folge = self._ablage_folge()
                frei, halter = self._ablage_frei(cb)
                if self._abgebrochen():
                    return False, "abgebrochen (Frist)"
                self._schritt("WM_PASTE")
                if self._sende(edit, WM_PASTE, 0, 0, frist=5000) is None:
                    return False, "Fenster antwortet nicht"
                # Wirkung am ganzen Text prüfen; nur bei nachweislich UNVERÄNDERTEM Text erneut (nie doppelt)
                self._schritt("Text lesen")
                nach = self.text(edit)
                if vorher is None or nach is None or nach != vorher:
                    if i:
                        self.hinweis = f"beim {i + 1}. Einfügen" + (", Zwischenablage war ersetzt" if ersetzt else "")
                    return True, ""
                if self._schreibgeschuetzt(edit):
                    return False, GRUND_GESPERRT     # erst NACH einem wirkungslosen Versuch (nie vorab verweigern)
            teile = [f"{1 + len(PASTE_WIEDERHOLEN_S)}× ohne Wirkung"]
            teile.append(f"Zwischenablage belegt von {halter}" if halter else "Zwischenablage frei")
            if ersetzt:
                teile.append("Zwischenablage zwischendurch ersetzt")
            ro = self._schreibgeschuetzt(edit)
            teile.append("Feld beschreibbar" if ro is False else "Schreibschutz unbekannt")
            return False, ", ".join(teile)
        finally:
            try:
                self._schritt("Markierung zurück")
                self._sende(edit, EM_SETSEL, a, e)         # Cursor/Markierung des Arztes (vor dem eingefügten Ende)
            except Exception:
                pass
            self._clip_zurueck(cb, alt)
            self._schritt("fertig")

    def einfuegen_vor(self, edit, text, zeile, index=None):
        """Nachtrag 2: text als eigene Zeile(n) VOR die (letzte) Zeile „zeile“ (Endzeile des Senf-Rahmens) einfügen
        (EM_SETSEL + WM_PASTE, kein Fokuswechsel); gegenlesen – weicht der Text ab: EM_UNDO und mit rohen Positionen
        noch einmal. Markierung und Zwischenablage danach wie vorher (Markierung hinter der Stelle verschoben).
        → (ok, grund)."""
        cb = self._ablage()
        EM_GETSEL, EM_SETSEL, WM_PASTE, EM_UNDO = 0x00B0, 0x00B1, 0x0302, 0x00C7
        sel = self._sende(edit, EM_GETSEL)
        if sel is None or sel >= 0xFFFFFFFF or sel < 0:
            return False, "Markierung nicht lesbar"
        a, e = sel & 0xFFFF, (sel >> 16) & 0xFFFF
        alt_text = self.text(edit)
        if alt_text is None:
            return False, "Text nicht lesbar"
        self._schritt("Besitzer der Zwischenablage prüfen")
        h = self._ablage_haengt()
        if h:
            return False, f"Zwischenablage: {h} antwortet nicht"
        alt = self._clip_sichern(cb)
        if alt is None:
            return False, "Zwischenablage belegt"
        neu_ln = 0
        self.hinweis = ""
        try:
            for cr in (True, False):
                norm = (lambda t: t.replace("\r\n", "\r")) if cr else (lambda t: t)
                rt = norm(alt_text)
                if index is None:
                    i = zeile_suchen(rt, zeile)
                    pos = max(rt.rfind("\r", 0, i), rt.rfind("\n", 0, i)) + 1
                else:
                    i = pos = zeilen_anfang(rt, index, zeile)
                if i < 0:
                    return False, "Rahmen-Ende nicht gefunden"
                ein = norm(text + "\r\n")
                # Das RichEdit von SpeechMagic verschluckt beim Einfügen den Umbruch am Ende: Umbruch deshalb VOR den Text
                # ans Ende der Vorzeile; ganz oben das erste Zeichen mit ersetzen. Ergebnis ist beide Male rt[:pos]+ein+rt[pos:].
                if pos:
                    von = bis = pos - (2 if rt[pos - 2:pos] == "\r\n" else 1)
                    stueck = "\r\n" + text
                else:
                    von, bis, stueck = 0, 1, text + "\r\n" + rt[:1]
                if not self._clip_text(cb, stueck):
                    return False, "Zwischenablage belegt"
                self._ablage_frei(cb)
                if self._abgebrochen():
                    return False, "abgebrochen (Frist)"
                self._schritt("WM_PASTE")
                if self._sende(edit, EM_SETSEL, von, bis) is None or self._sende(edit, WM_PASTE, 0, 0, frist=5000) is None:
                    return False, "Fenster antwortet nicht"
                nach = self.text(edit)
                if nach is not None and norm(nach) == rt[:pos] + ein + rt[pos:]:
                    neu_ln = len(ein)
                    a, e = (a + neu_ln if a >= pos else a), (e + neu_ln if e >= pos else e)
                    return True, ""
                self._sende(edit, EM_UNDO)
                if not cr:
                    return False, "Text weicht ab"
            return False, "Text weicht ab"
        finally:
            try:
                self._sende(edit, EM_SETSEL, a, e)
            except Exception:
                pass
            self._clip_zurueck(cb, alt)
            self._schritt("fertig")

    def marken_entfernen(self, edit, marken):
        """Nur die Marken löschen (EM_SETSEL + WM_CLEAR, kein Fokuswechsel, keine Zwischenablage), von hinten nach vorn;
        nach jedem Schritt gegenlesen – weicht der Text ab: EM_UNDO und Abbruch. Markierung danach wie vorher (um die
        gelöschten Zeichen davor verschoben). → (ok, anzahl, grund)."""
        EM_GETSEL, EM_SETSEL, WM_CLEAR, EM_UNDO = 0x00B0, 0x00B1, 0x0303, 0x00C7
        sel = self._sende(edit, EM_GETSEL)
        if sel is None or sel >= 0xFFFFFFFF or sel < 0:
            return False, 0, "Markierung nicht lesbar"
        a, e = sel & 0xFFFF, (sel >> 16) & 0xFFFF
        text = self.text(edit)
        if text is None:
            return False, 0, "Text nicht lesbar"
        # RichEdit ≥ 2.0 zählt einen Absatz als EIN Zeichen (\r), WM_GETTEXT liefert \r\n → zuerst so, sonst roh
        for cr in (True, False):
            norm = (lambda t: t.replace("\r\n", "\r")) if cr else (lambda t: t)
            rt = norm(text)
            stellen = []
            i = 0
            while i < len(rt):
                for mk in marken:
                    if rt.startswith(mk, i) and an_zeilengrenze(rt, i, mk):
                        stellen.append((i, len(mk)))
                        i += len(mk)
                        break
                else:
                    i += 1
            n, fehler = 0, ""
            for pos, ln in reversed(stellen):
                self._sende(edit, EM_SETSEL, pos, pos + ln)
                if self._sende(edit, WM_CLEAR) is None:
                    fehler = "Fenster antwortet nicht"
                    break
                neu = self.text(edit)
                soll = rt[:pos] + rt[pos + ln:]
                if neu is None or norm(neu) != soll:
                    self._sende(edit, EM_UNDO)
                    fehler = "Text weicht ab"
                    break
                rt, n = soll, n + 1
            if n or not fehler or not cr:
                vor_a = sum(ln for pos, ln in stellen[len(stellen) - n:] if pos < a) if n else 0
                vor_e = sum(ln for pos, ln in stellen[len(stellen) - n:] if pos < e) if n else 0
                self._sende(edit, EM_SETSEL, max(0, a - vor_a), max(0, e - vor_e))
                return not fehler, n, fehler
            text = self.text(edit) or text           # zweiter Versuch mit rohen Positionen
        return False, 0, "nicht gelöscht"

    def _clip_offen(self, cb, versuche=10):
        for _ in range(versuche):
            try:
                cb.OpenClipboard()
                return True
            except Exception:
                time.sleep(0.05)
        return False

    def _clip_sichern(self, cb):
        """Alle lesbaren Formate der Zwischenablage → [(format, daten)] bzw. None (belegt)."""
        self._schritt("Zwischenablage öffnen (sichern)")
        if not self._clip_offen(cb):
            return None
        out = []
        try:
            f = cb.EnumClipboardFormats(0)
            while f:
                if ablage_format_sichern(f):         # GDI-/Owner-/private Formate auslassen (kein HGLOBAL)
                    self._schritt(f"Zwischenablage sichern (Format {f})")   # verzögerte Bereitstellung → WM_RENDERFORMAT
                    try:
                        out.append((f, cb.GetClipboardData(f)))
                    except Exception:
                        pass
                f = cb.EnumClipboardFormats(f)
        except Exception:
            pass
        finally:
            try:
                cb.CloseClipboard()
            except Exception:
                pass
        return out

    def _clip_text(self, cb, text):
        self._schritt("Zwischenablage öffnen (setzen)")
        if not self._clip_offen(cb):
            return False
        try:
            self._schritt("Zwischenablage leeren (setzen)")             # WM_DESTROYCLIPBOARD an den Besitzer
            cb.EmptyClipboard()
            self._schritt("Zwischenablage setzen")
            cb.SetClipboardData(cb.CF_UNICODETEXT, text)
            return True
        except Exception:
            return False
        finally:
            try:
                cb.CloseClipboard()
            except Exception:
                pass

    def _clip_zurueck(self, cb, alt):
        self._schritt("Zwischenablage öffnen (zurück)")
        if not self._clip_offen(cb, versuche=20):
            return
        try:
            self._schritt("Zwischenablage zurück")
            cb.EmptyClipboard()
            for f, d in alt or []:
                try:
                    cb.SetClipboardData(f, d)
                except Exception:
                    pass
        except Exception:
            pass
        finally:
            try:
                cb.CloseClipboard()
            except Exception:
                pass

    def mikrofon(self):
        """„aktiv“, wenn irgendeine App gerade das Mikrofon nutzt (Windows-Datenschutzanzeige), „frei“, sonst „unbekannt“."""
        return mikrofon_zustand(_winreg_leser())

    def pegel(self, proben=PEGEL_PROBEN, abstand_s=PEGEL_ABSTAND_S):
        """→ (höchster Peak 0…1 über `proben` Lesungen, Anzahl Aufnahme-Sitzungen von CASSpeechMagic) bzw. (None, 0),
        wenn Core Audio nicht lesbar ist (→ nie einfügen)."""
        try:
            return core_audio_pegel(set(self._sm_pids) or set(self._pids()), proben, abstand_s)
        except Exception:
            return None, 0


_CLSID_MMDEVENUM = "BCDE0395-E52F-467C-8E3D-C4579291692E"
_IID_MMDEVENUM = "A95664D2-9614-4F35-A746-DE8DB63617E6"
_IID_SESSIONMGR2 = "77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F"
_IID_SESSIONCTL2 = "BFB7FF88-7239-4FC9-8FA2-07C950BE9C6D"
_IID_METER = "C02216F6-8C67-4B5B-9D00-D008E73E0064"


def core_audio_pegel(pids, proben=PEGEL_PROBEN, abstand_s=PEGEL_ABSTAND_S):
    """Core Audio per ctypes (ohne comtypes/pycaw): alle aktiven Aufnahmegeräte → Sitzungen → die von `pids` →
    IAudioMeterInformation.GetPeakValue. → (Peak, Sitzungen); Fehler werfen (Aufrufer: unbekannt)."""
    import ctypes
    import uuid
    from ctypes import wintypes
    c = ctypes

    def guid(t):
        return c.byref(c.create_string_buffer(uuid.UUID(t).bytes_le, 16))     # byref hält den Puffer am Leben

    def rufe(p, i, typen, *args, rest=c.c_long):
        fn = c.WINFUNCTYPE(rest, c.c_void_p, *typen)(c.cast(p, c.POINTER(c.POINTER(c.c_void_p)))[0][i])
        hr = fn(p, *args)
        if rest is c.c_long and hr < 0:
            raise OSError(f"HRESULT {hr & 0xFFFFFFFF:#010x} (vtable {i})")
        return hr

    frei = []

    def obj():
        p = c.c_void_p()
        frei.append(p)
        return p
    PP = c.POINTER(c.c_void_p)
    ole = c.WinDLL("ole32")
    ole.CoInitializeEx.argtypes = [c.c_void_p, wintypes.DWORD]
    ole.CoInitializeEx.restype = c.c_long
    ole.CoCreateInstance.argtypes = [c.c_void_p, c.c_void_p, wintypes.DWORD, c.c_void_p, PP]
    ole.CoCreateInstance.restype = c.c_long
    hr = ole.CoInitializeEx(None, 0)                 # COINIT_MULTITHREADED; anders schon initialisiert → trotzdem nutzbar
    init = hr in (0, 1)
    try:
        en = obj()
        hr = ole.CoCreateInstance(guid(_CLSID_MMDEVENUM), None, 23, guid(_IID_MMDEVENUM), c.byref(en))
        if hr < 0 or not en.value:
            raise OSError(f"MMDeviceEnumerator {hr & 0xFFFFFFFF:#010x}")
        coll = obj()
        rufe(en, 3, [c.c_int, wintypes.DWORD, PP], 1, 1, c.byref(coll))       # EnumAudioEndpoints(eCapture, ACTIVE)
        anz = wintypes.UINT(0)
        rufe(coll, 3, [c.POINTER(wintypes.UINT)], c.byref(anz))
        meter = []
        for i in range(anz.value):
            dev, mgr, sen = obj(), obj(), obj()
            try:
                rufe(coll, 4, [wintypes.UINT, PP], i, c.byref(dev))
                rufe(dev, 3, [c.c_void_p, wintypes.DWORD, c.c_void_p, PP], guid(_IID_SESSIONMGR2), 23, None, c.byref(mgr))
                rufe(mgr, 5, [PP], c.byref(sen))                                 # GetSessionEnumerator
                n = c.c_int(0)
                rufe(sen, 3, [c.POINTER(c.c_int)], c.byref(n))
            except OSError:
                continue
            for j in range(n.value):
                ctl, ctl2 = obj(), obj()
                try:
                    rufe(sen, 4, [c.c_int, PP], j, c.byref(ctl))
                    zust = c.c_int(0)
                    rufe(ctl, 3, [c.POINTER(c.c_int)], c.byref(zust))            # GetState: 2 = abgelaufen
                    if zust.value == 2:
                        continue
                    rufe(ctl, 0, [c.c_void_p, PP], guid(_IID_SESSIONCTL2), c.byref(ctl2))
                    pid = wintypes.DWORD(0)
                    rufe(ctl2, 14, [c.POINTER(wintypes.DWORD)], c.byref(pid))     # GetProcessId
                    if pid.value not in pids:
                        continue
                    m = obj()
                    rufe(ctl, 0, [c.c_void_p, PP], guid(_IID_METER), c.byref(m))
                    meter.append(m)
                except OSError:
                    continue
        peak = 0.0
        for k in range(max(1, proben) if meter else 0):
            for m in meter:
                f = c.c_float(0.0)
                rufe(m, 3, [c.POINTER(c.c_float)], c.byref(f))                   # GetPeakValue
                peak = max(peak, float(f.value))
            if k + 1 < proben:
                time.sleep(abstand_s)
        return peak, len(meter)
    finally:
        for p in reversed(frei):
            if p.value:
                try:
                    rufe(p, 2, [], rest=c.c_ulong)                                 # Release
                except Exception:
                    pass
        if init:
            ole.CoUninitialize()


def _winreg_leser():
    """→ Funktion, die [(App, LastUsedTimeStart, LastUsedTimeStop)] aller Apps liefert, oder None (Registry nicht lesbar)."""
    try:
        import winreg
    except ImportError:
        return None
    basis = r"Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\microphone"

    def werte():
        out = []

        def lese(schluessel, tiefe):
            i = 0
            while True:
                try:
                    name = winreg.EnumKey(schluessel, i)
                except OSError:
                    break
                i += 1
                try:
                    with winreg.OpenKey(schluessel, name) as s:
                        try:
                            a = winreg.QueryValueEx(s, "LastUsedTimeStart")[0]
                            b = winreg.QueryValueEx(s, "LastUsedTimeStop")[0]
                            out.append((name.split("#")[-1][:60], int(a), int(b)))
                        except OSError:
                            pass
                        if tiefe < 1:
                            lese(s, tiefe + 1)
                except OSError:
                    continue
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, basis) as k:
            lese(k, 0)
        return out
    return werte


def mikrofon_zustand(leser):
    """leser() → [(App, start, stop)] (FILETIME-Zahlen). In Benutzung = start > 0 und stop == 0 oder stop < start.
    → "frei" | "aktiv (<App>)" | "unbekannt" (Registry nicht lesbar → nie einfügen)."""
    if leser is None:
        return "unbekannt"
    try:
        werte = leser()
    except Exception:
        return "unbekannt"
    for app, a, b in werte:
        if a > 0 and (b == 0 or b < a):
            return f"aktiv ({app})"
    return "frei"


def win32_oder_none():
    try:
        return Win32()
    except Exception:
        return None


class Thread:
    """Hintergrund-Thread mit Waechter.takt alle TAKT_S; jeder Fehler wird geloggt und der Takt läuft weiter."""

    def __init__(self, waechter, log=print, takt_s=TAKT_S):
        self.w, self.log, self.takt_s = waechter, log, takt_s
        self._stop = threading.Event()
        self.t = None
        self.puls, self.puls_wand = time.monotonic(), time.time()   # sm-waechter-haenger-n1: letzter Takt-Durchlauf

    def start(self):
        self.t = threading.Thread(target=self._lauf, name="sm-einfuegen", daemon=True)
        self.t.start()
        # #699: Startwache unabhängig vom Takt – steht der Takt bei einem offenen Diktat (SendMessageTimeout an das gerade
        # umschaltende SpeechMagic, Pegel, Ablage auf X:), wird der kurze Startprozess des nächsten Diktats trotzdem erfasst
        self.wache = threading.Thread(target=self._wache, name="sm-startwache", daemon=True)
        self.wache.start()
        self.mit = threading.Thread(target=self._mitlesen, name="sm-mitleser", daemon=True)
        self.mit.start()
        return self

    def _mitlesen(self):
        """birads-letzter-text-beim-schliessen-n1: offene Diktate laufend lesen, unabhängig vom Takt."""
        fehler, warte = 0, MITLESE_SONST_S
        while not self._stop.wait(warte):
            try:
                warte = self.w.mitleser.runde() if self.w.mitleser.offen else MITLESE_S * 2
                fehler = 0
            except Exception as e:
                fehler, warte = fehler + 1, MITLESE_SONST_S
                if fehler in (1, 100, 10000):
                    self.log(f"[SM] Mitleser-Fehler {type(e).__name__}")

    def _wache(self):
        fehler = 0
        while not self._stop.wait(STARTWACHE_EIGEN_S):
            try:
                if self.w.schnell():
                    self.w.starts_erfassen()
                fehler = 0
            except Exception as e:
                fehler += 1
                if fehler in (1, 100, 10000):
                    self.log(f"[SM] Startwache-Fehler {type(e).__name__}: {e}")

    def stop(self):
        self._stop.set()

    def laeuft(self):
        return self.t is not None and self.t.is_alive() and not self._stop.is_set()

    def _lauf(self):
        try:
            self.w.merker.aufraeumen()
        except Exception:
            pass
        fehler = 0
        warte = min(STARTWACHE_S, self.takt_s)
        naechst = time.monotonic()
        while not self._stop.wait(warte):
            self.puls, self.puls_wand = time.monotonic(), time.time()
            try:
                if time.monotonic() >= naechst:
                    naechst = time.monotonic() + self.takt_s
                    self.w.takt()
                # Startwache: eigener Thread (_wache, #699) – hier nur noch der Takt
                fehler = 0
            except Exception as e:
                fehler += 1
                if fehler in (1, 10, 100):
                    self.log(f"[SM] Takt-Fehler {type(e).__name__}: {e}")


def log_kurz(log, text, frist_s=2.0):
    """Log-Zeile schreiben, aber höchstens frist_s darauf warten (das Protokoll liegt auf X: – ein Neustart darf nie daran
    hängen bleiben)."""
    t = threading.Thread(target=lambda: log(text), name="sm-log", daemon=True)
    t.start()
    t.join(frist_s)


class Herzschlag:
    """sm-waechter-haenger-n1: eigener Thread prüft alle HERZ_TAKT_S, ob der Takt-Thread noch durchläuft. Steht er länger
    als HERZ_FRIST_S (Hänger irgendwo außerhalb der Einfüge-Frist), Log „Wächter hing seit …, Neustart“ und neustart(grund).
    Ohne neustart (Wächter im KaiScribe-Fenster) nur das Log, einmal je Hänger."""

    def __init__(self, thread, neustart=None, log=print, frist_s=HERZ_FRIST_S, takt_s=HERZ_TAKT_S, jetzt=time.monotonic):
        self.thread, self.neustart, self.log = thread, neustart, log
        self.frist_s, self.takt_s, self.jetzt = frist_s, takt_s, jetzt
        self.gemeldet = False
        self._stop = threading.Event()

    def pruefen(self):
        """→ True, wenn der Takt hängt (dann geloggt und ggf. Neustart angestoßen)."""
        alter = self.jetzt() - self.thread.puls
        if alter <= self.frist_s:
            if self.gemeldet:
                self.log("[SM] Wächter-Takt läuft wieder")
            self.gemeldet = False
            return False
        if self.gemeldet:
            return True
        self.gemeldet = True
        seit = time.strftime("%H:%M:%S", time.localtime(self.thread.puls_wand))
        w = getattr(self.thread, "w", None)
        wo = w.wo_jetzt() if w is not None and hasattr(w, "wo_jetzt") else ""
        log_kurz(self.log, f"[SM] Wächter hing seit {seit} ({alter:.0f} s" + (f", bei: {wo}" if wo else "") + "), "
                 + ("Neustart" if self.neustart else "kein Neustart (läuft im KaiScribe-Fenster)"))
        if self.neustart:
            try:
                self.neustart(f"Takt hing seit {seit}")
            except Exception as e:
                self.log(f"[SM] Neustart gescheitert ({type(e).__name__}: {e})")
        return True

    def start(self):
        threading.Thread(target=self._lauf, name="sm-herzschlag", daemon=True).start()
        return self

    def stop(self):
        self._stop.set()

    def _lauf(self):
        while not self._stop.wait(self.takt_s):
            try:
                self.pruefen()
            except Exception:
                pass


def uebergabe_schreiben(pfad, eintraege, jetzt=time.time):
    """Offene Diktate an den Nachfolger (lokal, nur hwnd/Titel/Kürzel/Nummer/Zeiten – kein Text). → True/False."""
    try:
        os.makedirs(os.path.dirname(pfad) or ".", exist_ok=True)
        tmp = f"{pfad}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"zeit": jetzt(), "pid": os.getpid(), "diktate": list(eintraege)}, f, ensure_ascii=False)
        os.replace(tmp, pfad)
        return True
    except (OSError, TypeError, ValueError):
        return False


def uebergabe_lesen(pfad, jetzt=time.time, max_s=UEBERGABE_MAX_S):
    """Übergabe des Vorgängers lesen und löschen (gilt nur einmal und nur, wenn jünger als max_s) → Liste."""
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return []
    try:
        os.remove(pfad)
    except OSError:
        pass
    try:
        if not isinstance(d, dict) or not 0 <= jetzt() - float(d.get("zeit")) <= max_s:
            return []
    except (TypeError, ValueError):
        return []
    return [x for x in d.get("diktate") or [] if isinstance(x, dict)]


# ───────────────────── kaiscribe-sm-waechter-bleibt-n1: eigener Wächter-Prozess ─────────────────────
# Peter 23.11.2026 09:25 (wie am 21.11. beschlossen): Der Senf muss im SpeechMagic-Diktat auftauchen, OHNE dass KaiScribe
# offen ist. Bis 3.22.4 lief der Wächter im KaiScribe-Fenster und endete mit „Fenster zu“ (live 23.11. 08:13:50: Senf 004
# nie eingefügt). Jetzt: eigener unsichtbarer Prozess `KaiScribe.exe --sm-waechter` (kein Fenster, keine Taskleiste),
# genau einer je Windows-Sitzung (benannter Mutex), gestartet vom Autostart bei der Windows-Anmeldung und von jeder
# KaiScribe (Start + jede Minute), falls keiner läuft. Fenster zu beendet ihn nie. Liegt eine neue EXE an derselben Stelle,
# startet er sie als Nachfolger und endet (nie mitten in einem offenen SpeechMagic-Diktat).
WAECHTER_ARG = "--sm-waechter"
NACHFOLGER_ARG = "--nachfolger"
WAECHTER_MUTEX = "Local\\KaiScribe-SM-Waechter"   # je Windows-Sitzung (Local\)
NACHFOLGER_WARTEN_S = 30    # Nachfolger wartet so lange, bis der Vorgänger den Mutex freigibt
PRUEF_S = 60                # Wächter-Prozess: neue EXE?  KaiScribe-Fenster: läuft der Wächter noch?
_SPERRE = []


def _k32():
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    k32.CreateMutexW.restype = wintypes.HANDLE
    k32.OpenMutexW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
    k32.OpenMutexW.restype = wintypes.HANDLE
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    return ctypes, k32


def waechter_sperre(name=WAECHTER_MUTEX):
    """True = dieser Prozess führt den Wächter (benannter Mutex, gehört ihm bis zum Prozessende – auch bei Absturz gibt
    Windows ihn frei). False = in dieser Sitzung wacht schon ein anderer. Außerhalb von Windows: True."""
    if _SPERRE:
        return True
    try:
        ctypes, k32 = _k32()
    except (ImportError, AttributeError, OSError):
        return True
    h = k32.CreateMutexW(None, False, name)
    schon_da = ctypes.get_last_error() == 183   # ERROR_ALREADY_EXISTS
    if not h:
        return True
    if schon_da:
        k32.CloseHandle(h)
        return False
    _SPERRE.append(h)
    return True


def waechter_sperre_freigeben():
    """sm-waechter-haenger-n1: Mutex vor dem Neustart freigeben (der Nachfolger wartet höchstens NACHFOLGER_WARTEN_S)."""
    while _SPERRE:
        h = _SPERRE.pop()
        try:
            _k32()[1].CloseHandle(h)
        except Exception:
            pass


def waechter_laeuft(name=WAECHTER_MUTEX):
    """Läuft in dieser Windows-Sitzung ein Wächter (Mutex vorhanden)? Außerhalb von Windows: None (unbekannt)."""
    if _SPERRE:
        return True
    try:
        ctypes, k32 = _k32()
    except (ImportError, AttributeError, OSError):
        return None
    h = k32.OpenMutexW(0x00100000, False, name)    # SYNCHRONIZE
    if h:
        k32.CloseHandle(h)
        return True
    return False


def waechter_noetig(cfg):
    """Ein Wächter-Prozess lohnt nur, wenn SM_SENF, SM_IBL oder SM_BIRADS jemanden nennen. Die zentrale Freigabe-Datei
    prüft er selbst laufend (X: fehlt beim Anmelden oft noch)."""
    return bool(list(getattr(cfg, "sm_senf", SM_STANDARD) or []) or list(getattr(cfg, "sm_ibl", SM_STANDARD) or [])
                or list(getattr(cfg, "sm_birads", None) or []))


def birads_mitlesen(benutzer, liste):
    """SM_BIRADS: Mammo-Diktate dieses Kürzels nur mitlesen? („alle“ = jedes Kürzel; leer/aus = niemand)"""
    return bool(benutzer) and ("alle" in [str(k).strip().lower() for k in liste or []] or _senf.aktiv(benutzer, liste))


def mitlese_text(e, m=None):
    """Kurz fürs Log, nur Zahlen."""
    def ms(v):
        return "?" if v is None else f"{v} ms"
    return (f"Lesung {ms(e.get('alter_ms'))} alt, Lücke {ms(e.get('luecke_ms'))}"
            + (f", {m.n} Lesungen, längste {1000 * m.dauer_max:.0f} ms" if m is not None else "")
            + (", Feld beim Schließen geleert" if e.get("geleert") else "")
            + (f", UNSICHER: {e['unsicher']}" if e.get("unsicher") else ""))


def kind_umgebung(umgebung):
    """Umgebung für den Start der EXE aus der EXE: PyInstaller-onefile gibt seinen Entpack-Ordner sonst an das Kind weiter –
    endet das Fenster, löscht es den Ordner unter dem laufenden Wächter weg. Also zurücksetzen (PyInstaller ≥ 6.9) und die
    alten Variablen entfernen."""
    env = {k: v for k, v in dict(umgebung).items() if not (k.startswith("_PYI") or k in ("_MEIPASS2", "_MEIPASS"))}
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return env


def waechter_befehl(exe, nachfolger=False):
    return [exe, WAECHTER_ARG] + ([NACHFOLGER_ARG] if nachfolger else [])


def sm_text_ablegen(ordner, nr, kuerzel, text, eigene=(), jetzt=time.time, stand=None):
    """birads-vorbelegen-sm-n1: {nr, kuerzel, zeit, text, eigene, stand} nach <ordner>\\<Nr>.json (atomar) → Pfad."""
    os.makedirs(ordner, exist_ok=True)
    pfad = os.path.join(ordner, f"{nr}.json")
    tmp = f"{pfad}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"nr": str(nr), "kuerzel": str(kuerzel or "").lower(), "zeit": jetzt(), "text": str(text or ""),
                   "eigene": list(eigene or ()), "stand": dict(stand or {})}, f, ensure_ascii=False)
    os.replace(tmp, pfad)
    return pfad


def sm_text_aufraeumen(ordner, tage=SM_TEXT_TAGE, jetzt=time.time):
    n = 0
    try:
        namen = os.listdir(ordner)
    except OSError:
        return 0
    for name in namen:
        p = os.path.join(ordner, name)
        try:
            if jetzt() - os.path.getmtime(p) > tage * 86400:
                os.remove(p)
                n += 1
        except OSError:
            pass
    return n


class SrdLeser:
    """sm-diktatnummer-unklar-n5 (Typ C): Kennung der <Nr>.srd in SRD_ORDNER → None (fehlt) | (Größe, Änderungszeit) |
    SRD_FEHLER. Jede Lesung in einem eigenen Thread mit Frist SRD_LESEN_FRIST_S (Netzlaufwerk darf den Takt nie
    aufhalten); hängt eine Lesung noch, gibt es bis zu ihrer Rückkehr nur SRD_FEHLER. Ordner nicht lesbar → einmal ins
    Log, danach SRD_FEHLER (= kein Nachweis, „unklar“ wie bisher); alle 60 s neu versucht."""

    def __init__(self, ordner=SRD_ORDNER, log=print, stat=os.stat, isdir=os.path.isdir, jetzt=time.monotonic,
                 frist_s=SRD_LESEN_FRIST_S):
        self.ordner, self.log, self.stat, self.isdir, self.jetzt, self.frist_s = ordner, log, stat, isdir, jetzt, frist_s
        self._laeuft = None
        self._ordner_ok = (None, -1e9)
        self._gemeldet = None

    def _mit_frist(self, fn, *args):
        if self._laeuft is not None and self._laeuft.is_alive():
            return SRD_FEHLER
        erg = {}

        def lauf():
            try:
                erg["r"] = fn(*args)
            except FileNotFoundError:
                erg["r"] = None
            except Exception:           # noqa: BLE001
                erg["r"] = SRD_FEHLER
        t = threading.Thread(target=lauf, name="sm-srd", daemon=True)
        t.start()
        t.join(self.frist_s)
        if t.is_alive():
            self._laeuft = t
            return SRD_FEHLER
        return erg.get("r", SRD_FEHLER)

    def _ordner_lesbar(self):
        ok, t = self._ordner_ok
        if ok is None or self.jetzt() - t >= 60:
            ok = self._mit_frist(self.isdir, self.ordner) is True
            self._ordner_ok = (ok, self.jetzt())
            if ok != self._gemeldet:
                self.log(f"[SM] {self.ordner} {'lesbar' if ok else 'nicht lesbar'} – .srd-Nachweis fürs letzte "
                         f"Fenster {'an' if ok else 'aus'}")
                self._gemeldet = ok
        return ok

    def pruefen(self):
        """Beim Start einmal: Ordner lesbar? → Log-Zeile (Beleg je PC/Sitzung beim Einspielen). → self"""
        self._ordner_lesbar()
        return self

    def __call__(self, nr):
        if not _NR.match(str(nr or "")) or not self._ordner_lesbar():
            return SRD_FEHLER

        def kennung(pfad):
            st = self.stat(pfad)
            return (st.st_size, st.st_mtime)
        return self._mit_frist(kennung, os.path.join(self.ordner, f"{nr}.srd"))


def birads_haken(lokal, log=print, python=BIRADS_PYTHON, skript=BIRADS_SKRIPT, existiert=os.path.exists, popen=None,
                 umgebung=None, synchron=False, jetzt=time.time):
    """birads-vorbelegen-sm-n1: → sm_text(nr, kürzel, text, eigene) für den Waechter. Nur Texte mit Mammo-Bezug; schreibt
    die Ablage lokal (<lokal>\\sm_text) und startet im eigenen Thread (X: kann hängen) losgelöst
    „pythonw birads_vorbelegen.py --sm <json>“. Fehlt Python oder das Skript (Brücke nicht da) → nur eine Log-Zeile."""
    ordner = os.path.join(lokal, SM_TEXT_ORDNER)

    def haken(nr, kuerzel, text, eigene=(), stand=None):
        if not nr or not BIRADS_MAMMO.search(str(text or "")):
            return None
        # Stand unsicher → Text nicht mitgeben: auch eine ältere Brücke (< 1.1.5) drückt dann nichts
        pfad = sm_text_ablegen(ordner, nr, kuerzel, "" if (stand or {}).get("unsicher") else text, eigene, jetzt=jetzt,
                               stand=stand)

        def start():
            try:
                py = next((p for p in python if existiert(p)), None)
                sk = next((p for p in ((skript,) if isinstance(skript, str) else skript) if existiert(p)), None)
                if not py or not sk:
                    log(f"[SM] {nr}: Text für BI-RADS abgelegt – Vorbelegung nicht gestartet "
                        f"({'kein pythonw' if not py else 'Brücken-Skript fehlt'})")
                    return
                import subprocess
                flags = 0
                for n in ("DETACHED_PROCESS", "CREATE_NEW_PROCESS_GROUP", "CREATE_NO_WINDOW"):
                    flags |= getattr(subprocess, n, 0)
                (popen or subprocess.Popen)([py, sk, "--sm", pfad], creationflags=flags, close_fds=True,
                                            cwd=os.path.dirname(sk) or None,
                                            env=kind_umgebung(os.environ if umgebung is None else umgebung),
                                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                            stderr=subprocess.DEVNULL)
                log(f"[SM] {nr}: Text für BI-RADS abgelegt, Vorbelegung gestartet")
                sm_text_aufraeumen(ordner, jetzt=jetzt)
            except Exception as ex:
                log(f"[SM] {nr}: BI-RADS-Vorbelegung nicht startbar ({type(ex).__name__})")
        if synchron:
            start()
        else:
            threading.Thread(target=start, daemon=True, name="birads-sm").start()
        return pfad
    return haken


def waechter_starten(exe, nachfolger=False, popen=None, umgebung=None):
    """Wächter-Prozess losgelöst starten (kein Konsolenfenster, überlebt den Starter). → True, wenn gestartet."""
    if not exe:
        return False
    import subprocess
    popen = popen or subprocess.Popen
    flags = 0
    for n in ("DETACHED_PROCESS", "CREATE_NEW_PROCESS_GROUP", "CREATE_NO_WINDOW"):
        flags |= getattr(subprocess, n, 0)
    try:
        popen(waechter_befehl(exe, nachfolger), creationflags=flags, close_fds=True, cwd=os.path.dirname(exe) or None,
              env=kind_umgebung(os.environ if umgebung is None else umgebung),
              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except (OSError, ValueError):
        return False


def waechter_gewuenscht(argv):
    a = [str(x).strip().lower() for x in (argv or ())]
    return WAECHTER_ARG in a, NACHFOLGER_ARG in a


def exe_stand(pfad, stat=os.stat):
    """(Größe, Änderungszeit) der EXE – None ohne Pfad (Start aus dem Quelltext) oder wenn nicht lesbar."""
    if not pfad:
        return None
    try:
        st = stat(pfad)
        return (st.st_size, int(st.st_mtime))
    except OSError:
        return None


class Pruefung:
    """Wächter-Prozess: wann endet er? Neue EXE an derselben Stelle (zweimal gleich gesehen = fertig kopiert) → Nachfolger
    starten und enden; SM_SENF/SM_IBL leer → enden. Nie, solange ein SpeechMagic-Diktat offen ist. → (aktion, grund),
    aktion: None | "nachfolger" | "ende"."""

    def __init__(self, stand_start):
        self.start = stand_start
        self.zuletzt = stand_start

    def pruefen(self, stand_jetzt, noetig, diktat_offen):
        neu = (self.start is not None and stand_jetzt is not None and stand_jetzt != self.start
               and stand_jetzt == self.zuletzt)
        if stand_jetzt is not None:
            self.zuletzt = stand_jetzt
        if diktat_offen:
            return None, ""
        if neu:
            return "nachfolger", "neue KaiScribe-EXE liegt bereit"
        if not noetig:
            return "ende", "SM_SENF, SM_IBL und SM_BIRADS aus"
        return None, ""


def exe_seit(pfad, stat=os.stat, windows=os.name == "nt"):
    """Seit wann liegt die EXE an ihrem Platz? max(Änderung, Anlage) – der X:-Tausch kopiert mit der Bauzeit als Änderungszeit;
    die Anlagezeit kann durch Windows-„Tunneling“ (Umbenennen binnen 15 s) die alte sein. Grenze: wurde die neue EXE vor dem
    Start des alten Wächters gebaut und gilt Tunneling, erkennt das Fenster ihn nicht (dann hilft Ab-/Anmelden)."""
    if not pfad:
        return None
    try:
        st = stat(pfad)
        anlage = getattr(st, "st_birthtime", None) if windows else None
        if anlage is None and windows:
            anlage = getattr(st, "st_ctime", None)          # Windows bis Python 3.11: ctime = Anlage
        return float(st.st_mtime) if anlage is None else max(float(st.st_mtime), float(anlage))
    except OSError:
        return None


def alte_waechter(prozesse, seit, jetzt, eigene_pid, frist_s=ALT_WAECHTER_S):
    """sm-waechter-haenger-n1: Wächter-Prozesse (Befehlszeile mit --sm-waechter) dieser Sitzung, die VOR der aktuellen EXE
    gestartet sind, obwohl die EXE schon ≥ frist_s liegt. Ein gesunder Wächter stellt sich binnen ~2 min selbst um
    (Pruefung); wer das nicht tut, hängt (live 03.12.: Takt stand seit 09:19, der Prüf-Takt sah „Diktat offen“ und wartete
    für immer). → PIDs zum Beenden."""
    if seit is None or jetzt - seit < frist_s:
        return []
    return [pid for pid, erst, cmd in prozesse
            if pid != eigene_pid and erst is not None and erst < seit - 5 and WAECHTER_ARG in str(cmd or "").lower()]


def alte_waechter_beenden(exe, api, log=print, jetzt=time.time, eigene_pid=None):
    """Im KaiScribe-Fenster (jede Minute): hängende Wächter einer älteren EXE beenden → Anzahl beendeter Prozesse."""
    if not exe or api is None:
        return 0
    try:
        alt = alte_waechter(api.eigene_prozesse(os.path.basename(exe)), exe_seit(exe), jetzt(),
                            os.getpid() if eigene_pid is None else eigene_pid)
    except Exception:
        return 0
    n = 0
    for pid in alt:
        try:
            n += bool(api.beenden(pid))
        except Exception:
            pass
    if alt:
        log(f"[SM] Wächter einer älteren KaiScribe-EXE hat sich nach dem Tausch nicht umgestellt (hängt) – "
            f"{n} von {len(alt)} Prozess(en) beendet (pid {', '.join(map(str, alt))})")
    return n


def diktat_offen(waechter):
    m = getattr(waechter, "mitleser", None)
    return (any(s is not None for s in list(getattr(waechter, "sitzungen", {}).values()))
            or m is not None and any(x.fremd for x in m.liste()))
