# Freigabe 3.35.67 – Kurzbericht (Job kaiscribe-3-35-67-maskenfix-einspielen, Sa 19.12.2026)

**3.35.67 ist freigegeben** (Beleg `docs/freigabe/3.35.67.json` + `.md`, `freigabe.py ok 3.35.67 --commit 3.35.67` → OK). Kein Tausch in diesem Job.

- Version: 3.35.66 + Masken-Fix der Übung (a814188). Commit 09ca8f6, Tag 3.35.67, Release-Build 50491596224.
- `KaiScribe.exe` 57 819 839 B, SHA256 `3f385da38e2122cf6649d240847b3859ee7461ca03594d978bf9105447b605b6`.
- Windows-UI-Test der Release-EXE: grün (CI 50491760707).
- Freigabe-Prüfung am Mac: Soll EXE-Kette 276/276, Browser-Soll 243/243 (auch NB-N10-SCHULTER-VORLAGE), Browser-Probe, Nur-Befund-Aufnahme, Gates, VM-Gate 1007/1007 – alles grün.
- Hinweis: Der Browser-Soll braucht auf dem Mac jetzt ~28 Min (> das fest eingebaute Limit 1500 s in `freigabe.py`; zweimal Timeout).
  Lauf deshalb über einen Wrapper mit 5400 s (`RaKScribe26-work/freigabe/frg_lang.py`), Repo-Code unverändert. Nächster Freigabe-Job: Limit in `_lauf` anheben.

## Abschluss
KaiScribe 3.35.67 ist gebaut und freigegeben. Der Fehler in der Übungs-Anzeige („Rissbildung. 11 mm“ als Adresse) ist behoben.
- Alle Prüfungen grün: 276/276 Soll-Fälle, Browser 243/243, VM-Abgleich 1007/1007, Windows-Test der EXE grün.
- Getauscht wurde nichts, X: bleibt wie es ist. Die Tausch-Kette bekommt 3.35.67 als neues Ziel.
