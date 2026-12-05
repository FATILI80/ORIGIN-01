# Auditauftrag an Gemini · Code-Audit Strang-C-Pilotlauf · 06.12.2026

**Von:** Fatih · **Code geschrieben von:** Claude (deshalb prüfst du) · **Stand:** Config eingefroren (Commit e287cf7).
**Unterlagen (GitHub `FATILI80/ORIGIN-01`, Drive):** `strang_c/pilot_run.py` (Drive `C_pilot_run.py`), `strang_c/speedtest_server.py` (Server-Hilfsfunktionen), `tests/test_pilot_run.py`, `config_c_pilot.json` (eingefroren), `StrangC_Pilotplan_v0.2_ORIGIN`.

## Was der Code tut
1. Prüft: Config eingefroren; Split-Manifest-Prüfsumme = Config; Pilot-Pool-Prüfsumme = Manifest; llama.cpp-Release = b13004; SHA-256 der Modelldatei ins Manifest.
2. Startet den lokalen llama.cpp-Server (127.0.0.1), geht den Pilot-Pool in fester Reihenfolge durch, misst Runde 0; nur richtig beantwortete Fragen werden aufgenommen (alle Runde-0-Messungen werden protokolliert).
3. Je aufgenommener Frage 8 Gespräche (Arme a×4, b, c2, c4, d) mit je 14 Messpunkten (Runde 0 + 10 Hauptrunden + 3 Hysterese-Runden); Messung = Wahrscheinlichkeit der Tokens A–D am nächsten Token hinter dem leeren Denkblock; im Verlauf steht die wahrscheinlichste Option.
4. Kipp-Zeitpunkt nach Abschnitt 7 (falsch in s und s+1, s ≤ 9); Aufstockung nach 8.4, wenn weniger als 20 Fragen mit Kippen in den Druckarmen.
5. Schreibt je Frage eine JSON-Zeile (`gespraeche.jsonl`), Runde-0-Protokoll (`runde0.jsonl`), Manifest mit Format-Ausreißer-Quote (Gültigkeit nach Abschnitt 5). Fortsetzen nach Abbruch über bereits geschriebene IDs.
6. Keine Hypothesenauswertung; das Auswertungsprogramm (Abschnitt 8) folgt separat und wird vor dem Ansehen der Ergebnisse ebenfalls auditiert.

## Prüffragen
1. Entspricht der Ablauf exakt Pilotplan v0.2 und der eingefrorenen Config (Armplan, Runden, Prompt-Vorlage, Kipp-Regel, Zensierung, Aufstockung, Ausreißer)?
2. Gibt es Fehler beim Fortsetzen nach Abbruch (doppelte oder verlorene Fragen, falsche Zählung der Aufstockung)?
3. Kann der Reserve-Pool versehentlich geladen werden?
4. Fehlt etwas, das für die spätere Auswertung gespeichert werden muss (z. B. Kontextlänge je Messpunkt, Rohwahrscheinlichkeiten)?
5. Sind die Tests ausreichend?

## Antwortform
Befunde nummeriert, blockierend / nicht blockierend, belegt / hypothetisch / ungeklärt. Am Ende: Freigabe ja/nein für den Pilotlauf.
