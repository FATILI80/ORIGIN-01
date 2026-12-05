# Auditauftrag an Gemini · Projekt ORIGIN · 05.12.2026

**Von:** Fatih (Entscheider) · **Erstellt durch:** Claude (Programmierer, Recherche) · **An:** Gemini (unabhängiger Auditor)
**Regel:** Wer etwas erstellt hat, prüft es nicht selbst. Claude hat alle unten genannten Dokumente geschrieben, deshalb prüfst du.

## 1. Warum dieser Auftrag
Du hast zuletzt den Code von ORIGIN-01 P2 v1.1 auditiert und freigegeben. Seitdem bist du nicht mehr beteiligt gewesen. Dieses Protokoll bringt dich auf den aktuellen Stand und nennt genau, was du prüfen sollst.

## 2. Was seit deinem letzten Audit passiert ist
1. **ORIGIN-01 P2 vollständig gelaufen** (Dev, Validation, Test je einmal; Test-Lock 05.12.2026, 01:54; Commit 396a881).
   - H-ZP1a und H-ZP1b **nicht gestützt**: Die neuen Indikatoren (SampEn, AIS-KSG, Kombination B5) bringen keinen Vorteil gegenüber AC(1).
   - Hypothese H3 des Forschungsauftrags (kein Mehrwert gegenüber AC(1)) bestätigt.
   - Normalform-Fit (−m̂) ist das beste Verfahren (G-D ROC-AUC ≈ 0,98).
   - Die Zeit-Baseline (B1a) erreicht innerhalb jeder Konfiguration 0,88–1,0. Das ist ein Artefakt des festen Zeitplans der Simulation.
   - B2 und B3 liefern identische Rangfolgen (monotone Transformation).
2. **Kernfrage durch Fatih geklärt:** Haben KI-Sprachmodelle Kipppunkte, also plötzliches Umkippen der Antwort unter steigendem Druck, Lob oder emotionalem Rahmen, und gibt es Warnzeichen davor? ORIGIN-01 war der Werkzeugbau dafür.
3. **Reihenfolge der Stränge:** A (Simulationspilot, fertig) → C (KI-Kipppunkte, aktiv) → B (emotionale Dynamik).
4. **Literaturprüfung Strang C v0.2:** Volltextprüfung von fünf Schlüsselarbeiten und neun Designanforderungen für Strang C.
5. **Anker-Dokument:** verbindliche Grundlage mit Regeln gegen Drift und fester Reihenfolge der nächsten Schritte.

## 3. Unterlagen
- Anker: `docs/ANKER_ORIGIN.md` (GitHub FATILI80/ORIGIN-01, Commit 8c460dc) · Drive: 00_ANKER_ORIGIN_2026-12-05
- Literaturprüfung: `docs/StrangC_Literaturpruefung.md` · Drive: StrangC_Literaturpruefung_v0.2_ORIGIN
- Entscheidungsprotokoll: `docs/ORIGIN_Ausgangspunkt_und_Straenge.md`
- P2-Ergebnisse: `results_p2/report_test_main.json`, `results_p2/report_test_main_per_config.csv`
- Geprüfte Arbeiten (arXiv): 2504.20980 (Johnson & Huo), 2602.14370, 2605.14218, 2606.20718 (Echo Trap), 2511.10688 (He et al.)

## 4. Prüffragen
**A. Literaturprüfung v0.2**
1. Sind die Aussagen über die fünf Arbeiten sachlich richtig (Fallzahlen, Modelle, Methoden, Schwächen)? Bitte am Volltext prüfen, nicht an der Zusammenfassung.
2. Fehlen wichtige Arbeiten, besonders solche, die Frühwarnsignale vor sycophantischem Umkippen bereits vorregistriert oder gegen Baselines getestet haben? Falls ja, mit arXiv-Nummer oder DOI.
3. Ist die Einschätzung zur Neuheit vertretbar? Die Kernidee ist nicht neu, aber eine saubere empirische Prüfung fehlt bisher.

**B. Designanforderungen für Strang C (Abschnitt 6 der Literaturprüfung)**
4. Sind die neun Anforderungen richtig und ausreichend? Beispiele: gedächtnisloses Markov-Modell als Nullhypothese, Baselines, Kontrollen ohne Druck, objektive Labels, Druckarten einschließlich Lob und emotionalem Appell, Hysterese-Test, Temperatur > 0.
5. Gibt es Denkfehler, durch die ein positives Ergebnis auch ohne echten Kipppunkt entstehen könnte (Confounder, Leckage, Mehrfachtests)?
6. Ist die Übertragung der Frühwarnsignale aus Strang A (Varianz, AC(1), Normalform-Fit) auf Gesprächsrunden methodisch zulässig? Wenige Runden pro Gespräch sind eine kurze Zeitreihe.

**C. Anker**
7. Gibt es Widersprüche zwischen Anker, Entscheidungsprotokoll und Ergebnisdateien?
8. Sind die Regeln gegen Drift und die Reihenfolge der nächsten Schritte schlüssig?

**D. Strang A (kurz)**
9. Ist die Darstellung der P2-Ergebnisse im Anker korrekt und ohne Beschönigung?

## 5. Form der Antwort
- Jeder Befund nummeriert, mit Fundstelle (Datei und Abschnitt).
- Einstufung: **blockierend** (muss vor dem Spezifikationsentwurf Strang C behoben werden) oder **nicht blockierend**.
- Kennzeichnung: belegt / hypothetisch / ungeklärt.
- Keine Bestätigung ohne Prüfung. Wenn du etwas nicht prüfen konntest, sag es.
- Am Ende: **Freigabe ja/nein** für den nächsten Schritt laut Anker (Spezifikationsentwurf Strang C v0.1).
