# ORIGIN-01 · Vergleichsmatrix zu bestehenden Arbeiten (Arbeitsgrundlage für das Literatur-Review)

**Herkunft:** eingefügter KI-Text vom 2026-12-03, von Claude geprüft und gekürzt, übernommen von Fatih.
**Status:** Arbeitsgrundlage, kein Neuheitsnachweis. Zellen ohne Vermerk [GEPRÜFT] sind **ungeprüft** und vor jeder Verwendung an der Originalquelle zu verifizieren.

## 1. Matrix

| Dimension | ORIGIN-01 (P1, v0.3.4_r2) | Bury et al. 2021 (PNAS), `deep-early-warnings-pnas` | Deb et al. 2022, EWSNet | Heßler et al. 2022, antiCPy | Zhuge et al. 2024/25, `dl_occurrence_tipping` |
|---|---|---|---|---|---|
| Ziel | Prüfung der Ereignis-Definition (E1) vor jeder Modellbewertung [GEPRÜFT, eigener Code] | Deep-Learning-Frühwarnung und Bifurkationstyp aus Zeitreihen [GEPRÜFT] | Deep-Learning-Erkennung kritischer Übergänge, trainiert auf einfachen theoretischen Modellen [GEPRÜFT] | Bayes'sche Schätzung des Stabilitätsverlusts (Drift-Steigung) | Deep-Learning-Vorhersage, *wo* Kipppunkte auftreten, mithilfe von Normalform-Information [GEPRÜFT] |
| Systeme | 1D-Sattel-Knoten-Normalform, 48 Konfigurationen inkl. stationärer Kontrolle | Synthetisches Modelluniversum mit Fold, Hopf, transkritisch und „keine Bifurkation" [GEPRÜFT, laut Folgearbeit] (**nicht** Pitchfork) | mehrere theoretische Modelle (Anzahl ungeprüft) | Langevin-Systeme, empirische Reihen (ungeprüft) | dynamische Modelle, empirische Validierung (ungeprüft) |
| Daten | nur Labels und Metadaten, keine Zeitreihen in P1 | offener Datensatz, u. a. 500.000 Zeitreihen für einen Klassifikator (Zenodo) [GEPRÜFT] | Trainingsdaten, Modellgewichte (ungeprüft) | Python-Paket (ungeprüft) | Simulationscode, Trainingsdaten (ungeprüft) |
| Definition Kipp-Zeitpunkt | 17 gepaarte Definitionen (X_escape × ΔT_hold) auf identischen Pfaden, Auswahl nach vorab festgelegter Regel | feste Klassen-Labels je Modell (Details ungeprüft) | modellbasierte Kriterien (ungeprüft) | keine binäre Definition, kontinuierliche Schätzung (ungeprüft) | feste Kriterien (ungeprüft) |
| Grenzfälle | Z1/Z2/Z3, Verlängerungsläufe, Separatrix-Zeitpunkt, Rückkehr-Flag | Sensitivitätsanalyse der Label-Definition: unbekannt | unbekannt | Unsicherheit über Konfidenzintervalle (ungeprüft) | unbekannt |

Weggelassen gegenüber dem Ausgangstext: Aussagen über fehlende „Governance" oder Freeze-Sperren anderer Projekte. Sie sind ungeprüft und wissenschaftlich kein relevanter Unterschied.

## 2. Drei Prüffragen für das Literatur-Review (vor jedem Neuheitsanspruch)
1. **Label-Sensitivität:** Gibt es Arbeiten, die systematisch messen, wie stark Vorhersagegüte (AUC, Vorwarnzeit) von Frühwarnindikatoren schwankt, wenn man auf identischen verrauschten Pfaden Schwelle und Haltedauer der Kipp-Definition variiert?
2. **Zensierung und rauschinduziertes Kippen:** Wie behandeln bestehende Benchmarks unvollständig gekippte Läufe und Kippen vor der Bifurkation (T_tip < T_bif)? Werden sie ausgeschlossen, umetikettiert oder berichtet? P1-Befund B1 zeigt, dass solches Kippen große Teile des Rasters dominiert.
3. **Abgrenzung:** ORIGIN-01 deckt nur eine Normalform ab. Ein möglicher Beitrag liegt in der methodischen Tiefe (Label-Kalibrierung, Zensierung, Regime-Trennung), nicht in der Modellbreite.

## 3. Suchbegriffe (Google Scholar / arXiv)
- "early warning signals" "tipping point" label definition sensitivity
- "noise-induced tipping" "early warning" benchmark evaluation
- "critical transitions" "false alarm" "censoring" OR "right-censored"
- "saddle-node" "dynamic bifurcation" delay "early warning" prediction horizon
- "early warning signals" "ground truth" "transition time" definition

## 4. Quellen (geprüft)
- Bury et al. (2021), *Deep learning for early warning signals of tipping points*, PNAS 118(39), doi:10.1073/pnas.2106140118; Datensatz: zenodo.org/record/5527154
- Deb et al. (2022), EWSNet, PMC8847887
- Zhuge, Li, Chen (2024), *Deep learning for predicting the occurrence of tipping points*, arXiv:2407.18693
- Miry et al. (2025), arXiv:2501.07764 (Beschreibung des Bury-Modelluniversums: Fold, Hopf, transkritisch, keine Bifurkation)
- Heßler et al., antiCPy: github.com/MartinHessler/antiCPy (Inhalt ungeprüft)
