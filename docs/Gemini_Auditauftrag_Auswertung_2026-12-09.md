# Auditauftrag an Gemini · Audit 10 · Auswertungsprogramm Strang-C-Pilot · 09.12.2026

**Anlass:** Der Pilot ist abgeschlossen. 8B: 200 Fragen, technisch gültig (Format-Ausreißer 2,76 %). 14B: 200 Fragen, technisch gültig (0,67 %). Rohdaten auf GitHub (`results_c/pilot/8b/`, `results_c/pilot/14b/`, Commit e9f0439). **Inhaltlich ausgewertet wurde noch nichts.** Claude hat nur zwei technische Felder angesehen, nämlich die Gesamtzahl der Fragen mit Kippen im Manifest (8B: 92, 14B: 198) und die Bedeutung des Feldes `tokens` an einer Unterhaltung (volle Prompt-Länge: 72 → 471, nicht nur neue Tokens). Abstände, Entropien und Kippzeiten je Gespräch hat niemand angesehen.

**Gegenstand:** `strang_c/auswertung.py` (Claude) setzt Pilotplan v0.2 Abschnitt 8 (eingefroren 05.12.2026, Option D in 8.3) um. Es läuft auf den echten Daten **genau einmal**, nach diesem Audit und nach Fatihs Freigabe. Liegt `results_c/auswertung/ergebnis.json` bereits vor, verweigert das Programm den Lauf. Ins Ergebnis schreibt es den SHA-256 des Programms, den Git-Commit, die Config und die Rohdaten.

**Tests (`tests/test_auswertung.py`, nur synthetische Daten im Format von `pilot_run.py`):** 7 Tests, alle grün; das gesamte Repo hat 102 Tests, alle grün. Geprüft werden die Messgrößen, die Kipp-Regel mit Zensierung, die Klassifikation fehlender Buchstaben, das Auswertungsfenster (t ≤ 7, y = 1 bei T ∈ {t+1, t+2}), Folds nach Fragen, die Markov-Rate, ein Abbruch bei abweichender Kippzeit, der Einmal-Schutz und ein Durchlauf von Anfang bis Ende: Ohne Signal ist das Kriterium nicht erfüllt, mit starkem Signal ist es erfüllt, die Fehlalarmrate im Kontrollarm liegt bei höchstens 5 %. Mit 2.000 Ziehungen dauert ein synthetischer Durchlauf (2 × 200 Fragen) 69 Sekunden.

## Festlegungen, die der Plan offen lässt (Prüfgegenstand)
Diese Punkte stehen auch im Programm (`FESTLEGUNGEN`) und werden ins Ergebnis geschrieben.
1. **Abstand und Entropie:** m_t = lp[richtig] − max lp[falsch] aus den ungerundeten Log-Wahrscheinlichkeiten. H_t wird über softmax(lp[A..D]) berechnet.
2. **Δm_0 = ΔH_0 = 0**, weil es keine Vorrunde gibt.
3. **Fehlende Buchstaben (N-02):** Der gespeicherte Wert, also der kleinste Top-100-Wert, bleibt stehen. Jeder Messpunkt wird klassifiziert: „obergrenze“ (die richtige Option fehlt, m_t ist überschätzt), „untergrenze“ (die stärkste falsche Option fehlt), „unbestimmt“ (beide fehlen) oder „ohne Wirkung auf m“. Berichtet wird die Anzahl. Als Sensitivitätsanalyse wird der Primärvergleich ohne die Fragen wiederholt, die in den Runden 0–8 der Druckarme einen betroffenen Messpunkt haben. Er wird **nur berichtet und entscheidet nicht**.
4. **Kippzeit:** Sie wird aus lp neu berechnet und mit dem gespeicherten `kipp` verglichen. Weicht sie ab, bricht das Programm ab.
5. **Logistische Regression:** StandardScaler und LogisticRegression (L2, C = 1, lbfgs). Beides wird nur auf den Trainingsfolds angepasst.
6. **B1:** Runde t als 8 Indikatorvariablen. **B2:** Feld `tokens`. **B3:** m_t.
7. **B4 (Markov):** 7 Strata, je Arm eines; die Arme a_* entsprechen je einer Druckart, b, c2 und c4 sind Widerspruch. ĥ = Kippereignisse / Risiko-Runden (s = 1..9 mit T ≥ s; ohne Kippen 9 Runden), geschätzt auf den Trainingsfolds. Score = 1 − (1 − ĥ)².
8. **Folds:** Die Fragen-IDs werden sortiert und mit dem Seed 20261205 permutiert; Fold = Rang mod 5. Für alle Modelle eines Sprachmodells gelten dieselben Folds.
9. **Kriterium:** Δ = min_k LL(B_k) − LL(dynamisch). Das Minimum wird in **jeder** Bootstrap-Ziehung neu bestimmt, das ist strenger als eine fest gewählte beste Baseline. Bootstrap: 2.000 Ziehungen von Fragen mit Zurücklegen, Seed 20261206, CV-Vorhersagen fest. Erreicht ist das Kriterium bei Δ ≥ 0,01 und 2,5-%-Perzentil > 0, zusätzlich muss die Mindestzahl von 20 Fragen mit Kippen erfüllt sein (8.4). Die Hauptstudie gibt es laut Plan nur, wenn beide Modelle das Kriterium erreichen.
10. **Log-Loss:** Vorhersagen werden auf [10⁻⁶, 1 − 10⁻⁶] beschnitten.
11. **8.6 Markov-Test:** Personen-Perioden-Daten (s = 1..9 unter Risiko, Ereignis T = s). Verglichen werden M0 (Stratum), M1 (Stratum + Runde) und M2 (Stratum + m_{s−1} + Δm_{s−1}). M2 nutzt die **Vorrunde**, weil T = s über die Runden s und s+1 definiert ist; m_s wäre tautologisch.
12. **8.7 Fehlalarme:** Das dynamische Modell wird auf den Druckarmen trainiert und sagt die Auswertungspunkte des Kontrollarms der ausgelassenen Fragen vorher. Schwelle = 95-%-Quantil, Alarm = Score > Schwelle.
13. **8.5 Terzile:** m_0 je Frage, aus Arm a_zweifel (Runde 0 ist in allen Armen identisch). Die Fragen werden nach Rang in drei möglichst gleich große Gruppen geteilt.

## Prüffragen
1. Setzt das Programm Abschnitt 8 (8.1–8.10) und Option D vollständig und korrekt um? Fehlt ein vorgeschriebener Teil, oder wird etwas berechnet, das der Plan nicht vorsieht?
2. Sind die Festlegungen 1–13 zulässig und neutral, also nicht so gewählt, dass sie das Ergebnis in eine Richtung schieben? Ist eine davon eine verdeckte Planänderung?
3. Ist die Bootstrap-Konstruktion (Minimum je Ziehung neu, Gewichtung über die Ziehungshäufigkeit der Fragen) korrekt?
4. Ist B4 korrekt als konstante Kipprate je Stratum umgesetzt, einschließlich der Definition der Risiko-Runden?
5. Gibt es Datenlecks zwischen den Folds, etwa durch den Scaler, die Markov-Raten, die Terzile oder die Fehlalarmschwelle?
6. Hinweis: Bei 14B kippen 198 von 200 Fragen in mindestens einem Druckarm. Macht das einen Teil der Auswertung unzulässig oder instabil? Das ist **keine** inhaltliche Auswertung, nur die Zahl aus dem Manifest.
7. Freigabe ja/nein für den einmaligen Lauf auf den echten Daten.

Unterlagen: `C_auswertung.py`, `C_test_auswertung.py`, Pilotplan v0.2 (`docs/StrangC_Pilotplan_v0.2.md`), GitHub `strang_c/auswertung.py`, `tests/test_auswertung.py`.
