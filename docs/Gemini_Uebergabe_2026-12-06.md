# Übergabe an Gemini · Projekt ORIGIN · Stand 06.12.2026

**Von:** Fatih · **Erstellt durch:** Claude · **Zweck:** vollständiger Stand für dein Abschluss-Audit von Pilotplan v0.2 (Auftrag 05) und Vorinformation zum Sensitivitätslauf von Strang A.
**Alle Dateien liegen im Drive-Ordner ORIGIN und auf GitHub `FATILI80/ORIGIN-01` (öffentlich).**

## 1. Deine Aufgabe jetzt
Führe **`05_Gemini_Auditauftrag_Pilotplan_v0.2_2026-12-05`** aus, Unterlage **`StrangC_Pilotplan_v0.2_ORIGIN`**. Kernpunkt: Prüffrage 2 (Abbruchschwelle, Optionen A–E). Grundlage für die Simulation unten (Abschnitt 3), für die Rechenzeit Abschnitt 2.

## 2. Geschwindigkeitsmessung (abgeschlossen, Fatihs Laptop, 05.12.2026)
Rohdaten: Drive `P0_speedtest_server_8b.json`, `P0_speedtest_server_14b.json`; GitHub `docs/speed/`.
| Modell | s/Gespräch (11 Messpunkte) | Pilot-Hochrechnung | think oben | Buchstabe oben | Buchstabe fehlt | KV-Cache |
|---|---|---|---|---|---|---|
| Qwen3-8B Q4_K_M | 26,1 | 14,8 h | 0/55 | 55/55 | 0/55 | wirkt |
| Qwen3-14B Q4_K_M | 49,2 | 27,8 h | 0/55 | 55/55 | 0/55 | wirkt |
Lokaler llama.cpp-Server b13004 (CPU), 5 Platzhalter-Fragen (nicht aus dem Datensatz).

## 3. Simulation zur Abbruchschwelle (synthetisch, keine echten Daten)
Code `strang_c/sim_power.py`, Ergebnisse `docs/sim/`. 200 Fragen × 7 Druckgespräche, 20 Wiederholungen je Zeile; sd_b = Streuung der Abstiegsgeschwindigkeit (Stärke des dynamischen Signals).
| Kipprate | sd_b | ΔAUC wahr | ΔAUC Median | Fragen mit Kippen | P(Schwelle) |
|---|---|---|---|---|---|
| ~10 % | 0,0 / 0,1 / 0,2 / 0,3 | 0,000 / 0,000 / 0,000 / 0,001 | ≈ 0 | 59–94 | 0 |
| ~20 % | 0,0 / 0,1 / 0,2 / 0,3 | 0,000 / 0,000 / 0,001 / 0,002 | ≈ 0 | 98–107 | 0 |
| ~40 % | 0,0 / 0,1 / 0,2 / 0,3 | 0,000 / 0,000 / 0,002 / 0,005 | ≈ 0 | 136–162 | 0 |
Zusätzliche Prüfung mit stärkerem Signal (sd_b bis 1,0, Rauschen σ bis 0,05): ΔAUC wahr höchstens ≈ 0,02. Level-Baseline (aktueller Abstand) AUC 0,96–0,99. **Bitte prüfen:** Sind die Annahmen (Zufallsweg mit Drift, Kippen = m < 0 zwei Runden) ein fairer Stellvertreter, oder erzeugen sie den Deckeneffekt künstlich?

## 4. Strang A – Sensitivitätslauf `nodetrend` (läuft, nur zur Information)
- dev-Merkmale fertig (48/48 Konfigurationen), Kalibrierung fertig: `results_p2/calibration_dev_nodetrend.json` (GitHub). Test-Merkmale laufen; Auswertung folgt einmalig, danach eigener Auditauftrag.
- Erste Beobachtung auf **dev** (keine Bestätigung, nur Kalibrierungsdaten): Muster wie im Hauptlauf – Normalform-Fit bestes Verfahren (G-D H=20: AUC 0,98), B5 ≈ AC(1)-Familie (0,87 vs. 0,88). Die Zeit-Baseline B1a liegt ohne Trendbereinigung gepoolt bei 0,54–0,69.

## 5. Dokumentenliste im Drive (aktuell)
- `00_ANKER_ORIGIN_2026-12-05` – verbindliche Grundlage
- `00_ORIGIN_Ausgangspunkt_und_Straenge_Entscheidung_2026-12-05` – Entscheidungsprotokoll
- `StrangC_Pilotplan_v0.2_ORIGIN` – Prüfgegenstand
- `05_Gemini_Auditauftrag_Pilotplan_v0.2_2026-12-05` – dein Auftrag
- `StrangC_Literaturpruefung_v0.3_ORIGIN`, `StrangC_Neuheitssuche_v0.1_ORIGIN` – Hintergrund
- `P0_speedtest_server_8b.json`, `P0_speedtest_server_14b.json` – Messdaten
- Frühere Audits: 01, 01b, 02, 03, 04; `StrangC_Pilotplan_v0.1_ORIGIN` (Historie)

## 6. Regeln für deine Antwort
Befunde nummeriert, blockierend / nicht blockierend, belegt / hypothetisch / ungeklärt. Keine Superlative, keine Neuheitsbehauptung ohne Quelle (Hysterese ist Anschluss an arXiv:2609.33672). Am Ende: Empfehlung zur Schwelle mit Begründung und Freigabe ja/nein für den Freeze.
