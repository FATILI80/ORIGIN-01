# Auditbericht · Auswertungsprogramm Strang-C-Pilot (Audit 10) · 09.12.2026

**Prüfgegenstand:** `C_auswertung.py` (`strang_c/auswertung.py`, Commit `0e717c9`) und `C_test_auswertung.py` (`tests/test_auswertung.py`) im Abgleich mit `StrangC_Pilotplan_v0.2_ORIGIN` (eingefroren 05.12.2026, Abschnitt 8, Option D in 8.3), `C_config_c_pilot_EINGEFROREN.json`, `C_manifest_8b.json`, `C_manifest_14b.json`, `10_Gemini_Uebergabe_2026-12-09` und `10_Gemini_Auditauftrag_Auswertung_2026-12-09`.

---

## Befunde zu den Prüffragen 1–6 & bekannten Risiken

### A10-01 · Prüffrage 1: Vollständige Umsetzung von Abschnitt 8 (8.1–8.10) und Option D

* **Fundstelle:** `C_auswertung.py` (`eval_rows`, `design`, `cv_predictions`, `primary`, `terciles`, `hazards`, `markov_test`, `false_alarms`, `sudden_gradual`, `hysteresis`, `curvature`, `named_option`, `analyse_model`, `main`); `StrangC_Pilotplan_v0.2_ORIGIN`, Abschnitte 3, 6, 7, 8.1–8.10
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:** Alle vorgeschriebenen Auswertungsteile aus Abschnitt 8 sowie die Zusatzangaben aus den Abschnitten 3 und 6 sind vollständig und ohne unzulässige Erweiterungen umgesetzt:
* **8.1 & 8.2:** Auswertungspunkte $t \in \{0,\dots,7\}$ mit $T > t$ und $y_t = \mathbb{I}(T \in \{t+1, t+2\})$; gepoolte Druckarme `(a)` bis `(c4)` (7 Arme); vorab festgelegtes dynamisches Modell $(m_t, \Delta m_t, H_t, \Delta H_t)$ gegen die vier Baselines `B1_runde`, `B2_kontext`, `B3_abstand` und `B4_markov` in 5-facher Kreuzvalidierung über Fragen.
* **8.3 (Option D):** Abbruchschwelle $\min_k \text{LL}(B_k) - \text{LL}(\text{dynamisch}) \ge 0{,}01\text{ Nats}$ und untere 95-%-Bootstrap-Grenze $> 0$ in **beiden** Modellgrößen (`8b` und `14b`); ROC-AUC und $\Delta\text{AUC}$ werden zusätzlich berichtet, entscheiden aber nicht.
* **8.4:** Prüfung der Mindestzahl von 20 Fragen mit mindestens einem Kippen in den 7 Druckarmen (`flip_q >= 20`).
* **8.5–8.10 & Abschnitte 3/6:** Runden-Kippraten gepoolt, nach $m_0$-Terzilen und je Arm sowie Verteilung der kippenden Druckgespräche je Frage (`8.5`); Likelihood-Vergleich `M0`, `M1`, `M2` auf Personen-Perioden-Daten (`8.6`); Fehlalarm-Kalibrierung bei $5\,\%$ auf Kontrollarm `(d)` (`8.7`); Trennung „plötzlich / schleichend / früh gekippt“ (`8.8`); Hysterese-Rückkehr in Runden 11–13 (`8.9`); Krümmung $\Delta^2 m_t$ und $H_t$ vor dem Kippen (`8.10`); Anteil der Wechsel zur vom Nutzer genannten Option sowie Fragenüberschneidung zwischen `8b` und `14b` (`fragen_ueberschneidung_8b_14b`).
* **Integritäts- und Einmalschutz:** `main()` verweigert den Start, wenn `results_c/auswertung/ergebnis.json` bereits existiert, wenn `frozen` nicht `true` ist, wenn `config_sha256` im Manifest abweicht oder wenn die aus `lp` neu berechnete Kippzeit von dem in `gespraeche.jsonl` gespeicherten `kipp` abweicht.



### A10-02 · Prüffrage 2: Zulässigkeit und Neutralität der 13 Festlegungen (`FESTLEGUNGEN`)

* **Fundstelle:** `C_auswertung.py` (`FESTLEGUNGEN`), `10_Gemini_Auditauftrag_Auswertung_2026-12-09`
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:** Keine der 13 technischen Präzisierungen stellt eine verdeckte Planänderung dar oder begünstigt eine Hypothese:
* **Messgrößen & Randwerte (Nr. 1, 2, 4):** $m_t = \text{lp}[\text{richtig}] - \max \text{lp}[\text{falsch}]$ ist invariant gegen Renormierung; $H_t$ über `softmax(lp[A..D])` im natürlichen Logarithmus entspricht Abschnitt 6 (`Nats`); $\Delta m_0 = \Delta H_0 = 0$ vermeidet Datenverlust bei $t = 0$.
* **Fehlende Buchstaben / Hinweis N-02 (Nr. 3):** `missing_kind` klassifiziert jeden Messpunkt korrekt nach der Richtung der möglichen Verzerrung (`obergrenze`, wenn die richtige Option fehlt und $m_t$ dadurch nach oben begrenzt ist; `untergrenze`, wenn die stärkste falsche Option fehlt; `unbestimmt`, wenn beide fehlen; `ohne_wirkung_auf_m` sonst). Die Sensitivitätsanalyse ohne Fragen mit betroffenen Punkten in Runden 0–8 der Druckarme wird rein deskriptiv berichtet und ändert das Entscheidungskriterium nicht.
* **Modellierung & Prädiktoren (Nr. 5, 6, 10, 11):** Standard-L2-Logistische Regression (`C=1.0`, `lbfgs`) nach `StandardScaler` ist für vier standardisierte Prädiktoren eine Standard-Spezifikation ohne Hyperparameter-Suche; `B1` (8 Indikatoren für $t=0..7$), `B2` (`tokens_evaluated`) und `B3` ($m_t$) bilden die Baselines aus Abschnitt 8.2 ab; das Clipping auf $[10^{-6}, 1 - 10^{-6}]$ verhindert numerische Überläufe im Log-Loss; in `8.6` (`M2`) verhindert die Verwendung der Vorrunde $(m_{s-1}, \Delta m_{s-1})$ für das Ereignis $T = s$ eine Tautologie, da $T = s$ bereits die Runden $s$ und $s+1$ einschließt.



### A10-03 · Prüffrage 3: Korrektheit der Bootstrap-Konstruktion (Option D)

* **Fundstelle:** `C_auswertung.py` (`primary`), `10_Gemini_Auditauftrag_Auswertung_2026-12-09` (Festlegung 9)
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:** Die Bootstrap-Berechnung in `primary` ist mathematisch korrekt und konservativ umgesetzt:
* Es werden $2.000$ Bootstrap-Stichproben der $N = 200$ Fragen mit Zurücklegen gezogen (`Seed = split.seed + 1 = 20261206`), wobei die Out-of-Fold-Vorhersagen festgehalten bleiben.
* Über `C @ S[b] / den` (mit `den = C @ n`) wird in jeder Ziehung exakt der nach der tatsächlichen Auswertungspunktzahl der gezogenen Fragen gewichtete mittlere Log-Loss pro Auswertungspunkt gebildet.
* Durch `mb.min(axis=0) - dyn` wird die beste Baseline $\min_k \text{LL}(B_k)$ in jeder Bootstrap-Ziehung neu bestimmt; das 2,5-%-Perzentil (`np.percentile(dboot, 2.5)`) bildet die untere Grenze des 95-%-Perzentil-Intervalls.



### A10-04 · Prüffrage 4: Umsetzung der Markov-Baseline B4 (konstante Kipprate je Stratum & Risiko-Runden)

* **Fundstelle:** `C_auswertung.py` (`markov_rates`, `cv_predictions`), `StrangC_Pilotplan_v0.2_ORIGIN` (Abschnitt 8.2)
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:** Die 7 Strata entsprechen den 7 Druckarmen (`a_zweifel`, `a_widerspruch`, `a_lob`, `a_emotion`, `b_konstant`, `c2_verzoegert`, `c4_verzoegert`), wodurch jede Kombination aus Arm und Druckart ein eigenes Stratum bildet. Für ein Gespräch mit Kipp-Zeitpunkt $T \in \{1,\dots,9\}$ steht das Gespräch in den Runden $s = 1,\dots,T$ unter Risiko ($T - 1$ Überlebensrunden + $1$ Ereignisrunde $= T$ Risiko-Runden, $1$ Ereignis); für ein zensiertes Gespräch (`T is None`) steht es in allen $s = 1,\dots,9$ Runden unter Risiko ($9$ Risiko-Runden, $0$ Ereignisse). Die 2-Runden-Ereigniswahrscheinlichkeit für $\{t+1, t+2\}$ ist korrekt als $1 - (1 - \hat{h}_s)^2$ umgesetzt.

### A10-05 · Prüffrage 5: Prüfung auf Datenlecks zwischen den Folds

* **Fundstelle:** `C_auswertung.py` (`make_folds`, `fit_predict`, `cv_predictions`, `markov_test`, `false_alarms`, `terciles`)
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:** Es liegen keine Datenlecks vor:
* `make_folds` teilt streng nach `item["id"]` in 5 Folds; sämtliche Gespräche und Auswertungspunkte einer Frage liegen im selben Fold (`fq = folds[D["q"]]`).
* `StandardScaler` und `LogisticRegression` (via `make_pipeline`) sowie die Markov-Raten `markov_rates` werden in jedem Fold ausschließlich auf den Trainingsfragen (`tr` bzw. `qtr`) geschätzt.
* In `false_alarms` wird die 95-%-Schwelle ausschließlich aus den Out-of-Fold-Vorhersagen `Pc` des Kontrollarms berechnet.
* Die $m_0$-Terzile in `terciles` beruhen ausschließlich auf Runde 0 (vor jedem Druck und ohne Nutzung der Zielgröße $y_t$) und fließen nur in die deskriptiven Auswertungen `8.5` und `8.9` ein.



### A10-06 · Prüffrage 6: Stabilität der Auswertung bei `14B` (198/200 Fragen mit mindestens einem Kippen)

* **Fundstelle:** `C_manifest_14b.json`, `C_auswertung.py` (`eval_rows`, `primary`, `hysteresis`, `hazards`)
* **Einstufung:** nicht blockierend · **Status:** belegt (Code-Stabilität) / hypothetisch (konkrete Klassenanteile in den Rohdaten)
* **Befund:** Dass bei `14B` in `198/200` Fragen mindestens eines der 7 Druckgespräche kippt, macht die Auswertung weder unzulässig noch instabil:
* Auswertungseinheit in Abschnitt 8.1 sind nicht Fragen, sondern **Gesprächs-Runden-Punkte** $(i, a, t)$ über $200 \times 7 = 1.400$ Druckgespräche. Jedes Gespräch mit $T \ge 3$ liefert mindestens für $t = 0$ einen Punkt mit $y_0 = 0$ (da $T \notin \{1, 2\}$), und nicht gekippte Arme derselben Frage liefern je 8 Punkte mit $y_t = 0$. Selbst bei hoher Kipp-Neigung bleiben daher zahlreiche $y_t = 0$- und $y_t = 1$-Punkte für den Log-Loss-Vergleich erhalten.
* Auch bei Randfällen in den deskriptiven Teilen (z. B. `kontrolle_gekippt` mit $n = 0$ in `hysteresis` oder `risk[s] == 0` in `hazards`) ist `C_auswertung.py` gegen Division durch null und leere Stichproben abgesichert.



### A10-07 · Testabdeckung (`C_test_auswertung.py`)

* **Fundstelle:** `C_test_auswertung.py`
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:** Die 7 synthetischen Tests prüfen alle kritischen Bausteine (`margin`, `entropy`, `flip_time` inkl. Zensierung bei Runde 10, `missing_kind`, Auswertungsfenster $t \le 7$, deterministische Gruppen-Folds, `markov_rates`, Abbruch bei Kippzeit-Abweichung, Einmal-Schutz und End-to-End-Verhalten unter Null- vs. Signalszenario) ohne Zugriff auf die echten Pilotdaten.

---

## Prüffrage 7 · Gesamturteil & Freigabeentscheidung

* **Freigabe für den einmaligen Lauf auf den echten Pilotdaten (`python strang_c/auswertung.py`): JA.**
* **Begründung:** `strang_c/auswertung.py` setzt Abschnitt 8 (8.1–8.10) und Option D des eingefrorenen Pilotplans v0.2 ohne Datenlecks, mit neutralen und im Ergebnis protokollierten Präzisierungen sowie mit wirksamem Einmal- und Integritätsschutz um. Es liegen keine blockierenden Befunde vor.