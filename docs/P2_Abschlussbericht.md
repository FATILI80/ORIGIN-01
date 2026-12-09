# ORIGIN-01 · Strang A · P2 Frühwarnsignale – Abschlussbericht (kurz) · 09.12.2026

**Status:** Abschlussbericht, bewusst kurz. Keine neuen Rechnungen, nur Zusammenfassung vorhandener, einmalig ausgewerteter Ergebnisse. Der Sensitivitätslauf `kappa05` entfällt (Entscheidung Fatih, 06.12.2026, 10:01).
**Erstellt von:** Claude (Programmierer) · **Kennzeichnung:** [BELEGT] = direkt aus den Ergebnisdateien · [HYPOTHESE] = Deutung, nicht geprüft
**Grundlage:** Spezifikation `docs/P2_Spezifikation_v1.1.md`; `config_p2.json` v1.1, eingefroren von Fatih (Commit bf1498a); Testauswertung Hauptlauf einmalig am 05.12.2026, 01:54 (Commit 396a881, Lock `results_p2/EVALUATED_test_main.lock`); Sensitivität `nodetrend` einmalig am 06.12.2026, 00:32 (`EVALUATED_test_nodetrend.lock`); Ergebnisse `results_p2/report_test_*.json/csv`.

## 1. Frage und Modell
Simuliertes 1D-System mit Sattel-Knoten-Bifurkation (dx = (M(t) − x²)dt + σ dW, M sinkt mit Rate r), 48 Konfigurationen (M0 × r × σ), Kipp-Label aus P1 (X_escape = −1,5, ΔT_hold = 0,1). Geprüft wurde, ob klassische und nichtlineare Frühwarnindikatoren das Kippen innerhalb von H_warn = 20 bzw. 200 Zeiteinheiten ankündigen, getrennt nach Regime-Gruppen (G-D drift-, G-M gemischt, G-R rauschdominiert; G-S stationär nur als Fehlalarm-Referenz).
- **H-ZP1a:** Der kombinierte Vektor B5 (AC(1), SampEn, AIS-KSG) schlägt die beste einfache Baseline (Zeit B1a, Varianz B1b, AC(1) B2) um ΔAUC ≥ 0,05 mit unterer 95-%-Grenze > 0 (6 Tests, Holm).
- **H-ZP1b:** Nichtlineare Maße (SampEn B4a, AIS-KSG B4b) schlagen AC(1) um ΔAUC ≥ 0,05, und dieser Vorteil schrumpft auf IAAFT-Surrogaten (12 Tests je Teil, Holm).

## 2. Ergebnis der Hypothesen [BELEGT]
**H-ZP1a: nicht gestützt.** B5 ist in allen 6 Tests **schlechter** als die beste einfache Baseline (ΔAUC −0,0002 bis −0,0033; Holm-p = 1,0). Nur bei G-R, H = 20 schließt das Intervall null ein [−0,0006; 0,0001].
**H-ZP1b: nicht gestützt.** Teil (a): SampEn und AIS-KSG sind in allen 12 Tests schlechter als AC(1) (ΔAUC −0,003 bis −0,019, alle Intervalle unter null). Damit ist die Bedingung (a) nirgends erfüllt; Teil (b), die Surrogatkontrolle, kann die Hypothese nicht mehr retten (alle 12 Tests nicht bestanden).
**Hypothese H3 des Forschungsauftrags (kein Mehrwert gegenüber AC(1)) wird bestätigt.**

## 3. Gruppenweise ROC-AUC, Hauptlauf, Testdaten [BELEGT]
| Gruppe, H_warn | Zeit B1a | Varianz B1b | AC(1) B2 | SampEn B4a | AIS-KSG B4b | B5 | Normalform-Fit |
|---|---|---|---|---|---|---|---|
| G-D, 20 | 0,648 | 0,904 | 0,923 | 0,910 | 0,919 | 0,922 | **0,980** |
| G-D, 200 | 0,536 | 0,755 | 0,781 | 0,769 | 0,778 | 0,778 | **0,840** |
| G-M, 20 | 0,672 | 0,809 | 0,842 | 0,823 | 0,837 | 0,841 | **0,923** |
| G-M, 200 | 0,583 | 0,709 | 0,745 | 0,728 | 0,740 | 0,742 | **0,838** |
| G-R, 20 | 0,693 | 0,865 | 0,883 | 0,878 | 0,879 | 0,883 | **0,908** |
| G-R, 200 | 0,691 | 0,847 | 0,867 | 0,860 | 0,863 | 0,866 | **0,900** |
Der Gauß-Proxy für AIS (B3) hat dieselbe Rangfolge wie AC(1) und dieselben Werte (Spezifikation 12). Bei q = 0,05 gewichteter Fehlalarmquote erreicht der Normalform-Fit Trefferquoten von 0,53 (G-R, 20) bis 1,00 (G-D, 200).

## 4. Weitere Befunde [BELEGT]
- **Normalform-Fit** (Kleinste-Quadrate-Schätzung des Bifurkationsparameters aus der bekannten Modellgleichung) ist in allen sechs Gruppen das beste Verfahren. Er nutzt Wissen über die Modellform, das die anderen Indikatoren nicht haben; das ist kein fairer Vergleich mit modellfreien Indikatoren und nicht auf reale Systeme übertragbar, deren Gleichung unbekannt ist.
- **Zeit-Baseline innerhalb einer Konfiguration:** Gepoolt ist B1a schwach (0,54–0,69), aber innerhalb einer Konfiguration (M0, r, σ) ist sie nicht zu schlagen. In 61 von 64 Konfigurations-Horizont-Kombinationen von G-D/G-M/G-R ist ihre AUC mindestens so hoch wie die des besten Indikators, in den übrigen 3 liegt sie höchstens 0,0001 darunter (Median-AUC 0,997). [HYPOTHESE] Grund: Bei bekannter Drift ist der Kippzeitpunkt innerhalb einer Konfiguration fast deterministisch. Die Indikatoren messen dort im Wesentlichen die verstrichene Zeit.
- **G-S (stationäre Ausbrüche):** AUC von AC(1) und B5 zwischen 0,49 und 0,56, also praktisch keine Vorwarnung. Der Normalform-Fit erreicht 0,76 bzw. 0,81, Schiefe 0,69–0,74. Ausbrüche gibt es fast nur in einer Konfiguration (M0 = 0,5, σ = 0,3). Die gepoolte G-S-AUC vergleicht deshalb teilweise Konfigurationen statt Vorläufer und ist nur eingeschränkt aussagekräftig (Spezifikation 12).
- **Sensitivität `nodetrend`** (ohne Trendbereinigung im Fenster): gleiche Schlussfolgerung. B5 ist in keiner Gruppe besser als die beste Einzel-Baseline (G-D, H = 20: B5 0,871 gegen AC(1) 0,877). Normalform-Fit unverändert vorne (G-D, H = 20: 0,980). H-ZP1b ist in dieser Variante wie spezifiziert nicht auswertbar, weil Surrogate nur für den Hauptlauf vorgesehen sind.

## 5. Grenzen (verbindlich)
- **K2-Hinweis:** Szenarien mit subkritischer Drift sind ausgeschlossen. Die Fehlalarmrate wird ohne Systeme geschätzt, die sich der Bifurkation nähern, ohne sie zu überschreiten; dort kann sie höher liegen.
- **Schwelle je Regime-Gruppe kalibriert:** Ein realer Beobachter kennt die Gruppe nicht. Der Vorteil gilt für alle Verfahren gleich.
- **Offenlegung v1.0 → v1.1:** Die Schwellenregel (D4) wurde nach Sicht auf Dev-Ergebnisse geändert, aber vor jeder Erzeugung oder Auswertung von Validation- und Testdaten. Sie betrifft nur sekundäre Metriken (Spezifikation 12).
- Nur ein Simulationsmodell (1D, Sattel-Knoten), nur additive Gaußsche Störung. Keine Aussage über Hopf-Bifurkationen, hochdimensionale Systeme oder Realdaten.
- ΔAUC_min = 0,05 ist eine Festlegung ohne Literaturstandard (D5).

## 6. Einordnung
Der Befund entspricht dem Stand der Literatur, nach dem AC(1) und Varianz robuste, schwer zu schlagende Frühwarnindikatoren für Sattel-Knoten-Übergänge mit Critical Slowing Down sind. Nichtlineare Zusatzmaße bringen in diesem Modell keinen Mehrwert. Eine Neuheit wird nicht beansprucht. Strang A war laut Anker der Werkzeugbau für die eigentliche Projektfrage (Strang C); die Methodik daraus (Einfrieren vor dem Test, einmalige Auswertung, harte Baselines) wurde in Strang C übernommen.

## 7. Status
Strang A abgeschlossen. Keine weitere Arbeit am 1D-Modell (Entscheidung Fatih, 06.12.2026). Offen und nachrangig: Lizenzdatei für das Repo; Löschen der lokalen P2-Zwischendaten (ca. 20 GB, aus Code und Seeds reproduzierbar) nur mit Zustimmung Fatih.
