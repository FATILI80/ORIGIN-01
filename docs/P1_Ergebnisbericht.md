# ORIGIN-01 · Stufe P1 · Ergebnisbericht (Dev-Lauf vom 2026-12-03)

**Status:** P1 nach vorab festgelegter Regel abgenommen · **Audit durch Gemini ausstehend** · Stufe P2 gesperrt
**Erstellt von:** Claude (Programmierer) aus den Dateien in `results/` (Commit `d29f3e7`)
**Kennzeichnung:** [BELEGT] = direkt aus den Ergebnisdateien · [HYPOTHESE] = Deutung, nicht geprüft

## 1. Lauf und Integrität [BELEGT]
| Punkt | Wert |
|---|---|
| Konfiguration | eingefroren von Fatih am 2026-12-03, Commit `ebfe8f2` |
| SHA-256 `config_p1.json` (lokal, CRLF) | `84a0a31026d7e702300a1b1b858436a3c69816d88db9eb9bd6151cd222fbd6c0` (identisch im Manifest) |
| Code-Prüfsummen im Manifest | entsprechen v0.3.4_r2 mit Windows-Zeilenenden (CRLF); inhaltlich identisch mit dem Repo-Stand |
| Umgebung | Windows, Python 3.12.3, numpy 2.4.6, numba 0.68.1 |
| Tests | 31/31 OK |
| Konvergenz | KONVERGIERT, dt = 0,001 (gegen 0,0001), kein Label gesperrt |
| Hauptlauf | 24.000 Pfade (48 Konfigurationen × 500), Laufzeit 1.183 s |
| Split | ausschließlich `dev`, keine Indikatoren |

## 2. Abnahme und Auswahl [BELEGT]
Abnahme: Konvergenz ✓ · Kandidat gewählt ✓ · Z1-Verlängerung innerhalb Grenze ✓ (maximale Verschiebung 0,0) · Z1-Schranken ausgewiesen ✓ · Präfix-Prüfung ✓ → **P1 abgenommen**.

**Gewähltes Label: `X_escape = −1,5`, `dT_hold = 0,1`.**

| X_escape | mittlere verworfene Kandidaten (D1) | Rückkehr nach Bestätigung | Gate „≤ 1,0" |
|---|---|---|---|
| −0,25 | 6,1 – 12,7 | 18 – 38 % | ✗ |
| −0,5 | 3,5 – 5,2 | 4 – 16 % | ✗ |
| −1,0 | 1,11 – 1,18 | 0,2 – 2,2 % | ✗ (knapp) |
| **−1,5** | **0,39** | **≈ 0 %** | **✓** |
| −2,0 | 0,15 | 0 % | ✓ |
| −3,0 | 0,03 | 0 % | ✓ |

Die Auswahlregel (flachste gültige Schwelle) wählt −1,5. Alle anderen Gates (R6-Rate 0, Z1-Rate 0) bestanden alle Kandidaten.

## 3. Plausibilitätsprüfung gegen bekannte Physik [BELEGT]
Ohne Rauschen (σ = 0) passiert der Pfad die Bifurkation verzögert. Die klassische Verzögerung bis zur Divergenz beträgt ≈ 2,338 · r^(−1/3). Bis zur Schwelle −1,5 fehlt davon die Restzeit ≈ 1/1,5 ≈ 0,67.

| r | erwartet T_tip,det − T_bif | gemessen |
|---|---|---|
| 0,01 | 10,85 − 0,67 = 10,18 | 10,20 |
| 0,001 | 23,38 − 0,67 = 22,71 | 22,72 |
| 0,0001 | 50,37 − 0,67 = 49,70 | 49,71 |

Die Übereinstimmung auf zwei Nachkommastellen stützt die Korrektheit von Integrator und Ereigniserkennung.

**Zweite, unabhängige Prüfung: stationäres Rauschkippen gegen die Kramers-Rate** [BELEGT]
Bei r = 0 kann das System nur durch Rauschen über die Barriere ΔU = (4/3)·M0^(3/2) entkommen. Die Kramers-Näherung (gültig für ΔU/D ≫ 1, D = σ²/2) gibt die Rate k = (√M0 / π) · exp(−ΔU/D) und damit die Wahrscheinlichkeit P = 1 − exp(−k·T) innerhalb von T = 5.000.

| M0 | σ | ΔU/D | P nach Kramers | beobachtet (P1) |
|---|---|---|---|---|
| 0,5 | 0,3 | 10,5 | 3,1 % | 17/500 = 3,4 % (exaktes 95-%-KI 2,0–5,4 %) |
| 1,0 | 0,3 | 29,6 | ≈ 2·10⁻¹⁰ | 0/500 |
| 2,0 | 0,3 | 83,8 | ≈ 0 | 0/500 |

Die beobachtete Rate liegt innerhalb des Konfidenzintervalls um den Kramers-Wert. Damit ist auch der stochastische Teil der Simulation an einem unabhängigen theoretischen Wert geprüft, allerdings nur in dieser einen Konfiguration. Die übrigen stochastischen Konfigurationen sind nur über die Konvergenzprüfung abgesichert.

Quellen: H. A. Kramers (1940), *Physica* 7, 284–304; P. Hänggi, P. Talkner, M. Borkovec (1990), *Rev. Mod. Phys.* 62, 251–341. Zur verzögerten Passage durch die Sattel-Knoten-Bifurkation: N. Berglund, B. Gentz (2006), *Noise-Induced Phenomena in Slow-Fast Dynamical Systems*, Springer, doi:10.1007/1-84628-186-5.

## 4. Befunde für P2

**B1 · Rauschinduziertes Kippen dominiert große Teile des Rasters.** [BELEGT, Deutung HYPOTHESE]

| r | σ | Ereignisrate | Anteil U2 (vor T_bif) | Median Δ = T_tip − T_bif | Anteil Grauzone |
|---|---|---|---|---|---|
| 0 | 0,01 / 0,05 / 0,1 | 0 | – | – | – |
| 0 | 0,3 | 0,011 | 1,00 | – | – |
| 0,0001 | 0,01 | 1 | 0,00 | +44,0 | 0,06 |
| 0,0001 | 0,05 | 1 | 0,92 | −85,7 | 0,90 |
| 0,0001 | 0,1 | 1 | 1,00 | −424,3 | 0,61 |
| 0,0001 | 0,3 | 1 | 1,00 | −2.843,8 | 0,01 |
| 0,001 | 0,01 | 1 | 0,00 | +22,5 | 0,00 |
| 0,001 | 0,05 | 1 | 0,07 | +16,2 | 0,60 |
| 0,001 | 0,1 | 1 | 0,58 | −3,3 | 0,97 |
| 0,001 | 0,3 | 1 | 1,00 | −176,9 | 0,64 |
| 0,01 | 0,01 / 0,05 / 0,1 | 1 | 0,00 | +10,2 / +10,0 / +9,2 | ≤ 0,08 |
| 0,01 | 0,3 | 1 | 0,54 | −0,9 | 0,97 |

Bei langsamer Drift und mittlerem bis hohem Rauschen kippt das System oft lange vor der Bifurkation (bei r = 0,0001, σ = 0,3 im Median rund 2.840 Zeiteinheiten vorher, also bei M ≈ 0,28). [HYPOTHESE] Dort ist kaum Critical Slowing Down zu erwarten, und Frühwarnindikatoren dürften schwach sein. **P2 muss getrennt nach Regime (U1/U2 bzw. r × σ) auswerten.** Ein über alle Konfigurationen gemittelter Wert wäre irreführend.

**B2 · R6-Gate ist schwach.** Es prüft nur σ = 0,01, und dort kippt kein einziger Pfad. Stationäre Ausbrüche gibt es nur bei M0 = 0,5, σ = 0,3 (17 von 500, 3,4 %). Sie zählen laut Spezifikation als echte Ereignisse und sind für die Fehlalarmmessung in P2 relevant.

**B3 · Keine Zensierung.** In D1 kippt jeder Pfad vor T_end (Z1 = Z2 = 0, Verlängerung ohne Änderung). Die Z1-Schranken sind deshalb trivial [1,0; 1,0]. Die T_end-Regel mit c_post = 8 ist großzügig. Das ist kein Fehler, aber der Zensierungs-Teil des Designs wurde in P1 kaum belastet.

**B4 · Konvergenz-Toleranz übersieht Ausreißer.** Für X_escape = −0,25 liegt das p95 der T_tip-Abweichung bei 0,013, das Maximum aber bei 2.500 Zeiteinheiten (in einem Pfad wird ein anderer Kandidat bestätigt). Für das gewählte Label ist das Maximum 0,063, also unkritisch. Empfehlung für spätere Stufen: zusätzlich das Maximum oder den Anteil großer Abweichungen berichten.

**B5 · Grauzonen-Regel δ_bif ist breit.** In mehreren Konfigurationen liegen 60–97 % der Ereignisse innerhalb von |Δ| < δ_bif. Dort ist die U1/U2-Einteilung kaum aussagekräftig. P2 sollte Δ als kontinuierliche Größe verwenden.

## 5. Offene Schritte vor P2
1. Audit dieses Berichts und des Codes v0.3.4_r2 durch Gemini.
2. To-Do 6 (Abbildung von ΔT_obs auf das Integrationsgitter) und To-Do 8 (gemeinsame Stichprobe, Diagnoseklasse Z2) schließen.
3. P2-Spezifikation: Auswertung getrennt nach Regime (B1), Fehlalarm-Exposition inkl. stationärer Ausbrüche (B2), Δ kontinuierlich (B5).
4. P2-Festlegungen (B1, B2, B5) zusammen mit To-Do 6 und To-Do 8 in Teil 3 der Roadmap und in die P2-Spezifikation aufnehmen; das kontinuierliche Δ wird vor dem P2-Lauf präregistriert. Zielbild als neuen Teil 4 der Roadmap ergänzen. Anker-Dokument aktualisieren (4 Korrekturen aus dem Zwischenstand).
5. Audit Gemini vom 2026-12-03: Bericht konsistent, Freigabe-Empfehlung für den P1-Abschluss unter Vorbehalt der Rohartefakt-Prüfung. Rohartefakte liegen seitdem auch im Drive.

## Anhang A · Alle 17 Label-Kandidaten (aus `selection_report.json`) [BELEGT]

| X_escape | dT_hold | R6-Rate | mittl. verworfene Kand. (D1) | Z1-Rate (D1) | Rückkehr nach Bestätigung | max. Verschiebung (Verlängerung) | Z1-Schranken (D1) | Gates bestanden |
|---|---|---|---|---|---|---|---|---|
| -0.25 | 0.1 | 0.000 | 6.108 | 0.000 | 0.3843 | 0.000 | [1.000; 1.000] | nein |
| -0.25 | 0.2 | 0.000 | 8.447 | 0.000 | 0.2974 | 0.000 | [1.000; 1.000] | nein |
| -0.25 | 0.25 | 0.000 | 9.324 | 0.000 | 0.2672 | 0.000 | [1.000; 1.000] | nein |
| -0.25 | 0.5 | 0.000 | 12.680 | 0.000 | 0.1764 | 0.000 | [1.000; 1.000] | nein |
| -0.5 | 0.1 | 0.000 | 3.451 | 0.000 | 0.1629 | 0.000 | [1.000; 1.000] | nein |
| -0.5 | 0.2 | 0.000 | 4.243 | 0.000 | 0.1043 | 0.000 | [1.000; 1.000] | nein |
| -0.5 | 0.25 | 0.000 | 4.507 | 0.000 | 0.0864 | 0.000 | [1.000; 1.000] | nein |
| -0.5 | 0.5 | 0.000 | 5.237 | 0.000 | 0.0379 | 0.000 | [1.000; 1.000] | nein |
| -1.0 | 0.1 | 0.000 | 1.113 | 0.000 | 0.0220 | 0.000 | [1.000; 1.000] | nein |
| -1.0 | 0.2 | 0.000 | 1.169 | 0.000 | 0.0050 | 0.000 | [1.000; 1.000] | nein |
| -1.0 | 0.25 | 0.000 | 1.181 | 0.000 | 0.0020 | 0.000 | [1.000; 1.000] | nein |
| -1.5 | 0.1 | 0.000 | 0.388 | 0.000 | 0.0001 | 0.000 | [1.000; 1.000] | ja |
| -1.5 | 0.2 | 0.000 | 0.388 | 0.000 | 0.0000 | 0.000 | [1.000; 1.000] | ja |
| -1.5 | 0.25 | 0.000 | 0.388 | 0.000 | 0.0000 | 0.000 | [1.000; 1.000] | ja |
| -2.0 | 0.1 | 0.000 | 0.153 | 0.000 | 0.0000 | 0.000 | [1.000; 1.000] | ja |
| -2.0 | 0.2 | 0.000 | 0.153 | 0.000 | 0.0000 | 0.000 | [1.000; 1.000] | ja |
| -3.0 | 0.1 | 0.000 | 0.026 | 0.000 | 0.0000 | 0.000 | [1.000; 1.000] | ja |

Rückkehr-Rate gepoolt über D1 und stationäre Läufe. Gewählt nach Rangfolge: −1,5 / 0,1.
