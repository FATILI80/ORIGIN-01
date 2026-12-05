### Auditbericht · Strang C Pilotplan v0.2 (Auftrag 05) · 06.12.2026

**Prüfgegenstand:** `StrangC_Pilotplan_v0.2_ORIGIN` im Abgleich mit `00_ANKER_ORIGIN_2026-12-05`, `05_Gemini_Auditauftrag_Pilotplan_v0.2_2026-12-05`, `06_Gemini_Uebergabe_2026-12-06` sowie den Speedtest-Rohdaten `P0_speedtest_server_8b.json` und `P0_speedtest_server_14b.json`.

---

### A. Prüffrage 1: Schließung der Befunde B-01 bis B-07 & technische Vorprüfung

**V2-01 · Befunde B-01, B-02, B-03 und B-06 vollständig geschlossen**

* **Fundstelle:** `StrangC_Pilotplan_v0.2_ORIGIN`, Abschnitte 4, 8.2, 8.5, 8.6, 8.8
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:**
* **B-01:** Die Unterscheidung zwischen „schleichend“ ($m_{T-1}$ unter $m_{T-3}$ für $T \ge 3$), „plötzlich“ und der gesonderten Kategorie „früh gekippt“ ($T \in \{1, 2\}$) in Abschnitt 8.8 schließt die Lücke bei kurzen Vorläufen.
* **B-02:** Die bei Temperatur 0 nicht schätzbare Kipprate je Frage wurde in Abschnitt 8.5 sachgerecht durch gepoolte sowie nach Terzilen des Ausgangsabstands $m_0$ geschichtete Runden-Kippraten (Prüfung auf den Selektionseffekt aus SwayBench, arXiv:2612.02296) und den Anteil kippender Gespräche je Frage ersetzt. Die Markov-Baseline (B4) ist in Abschnitt 8.2 formal als geschichtete konstante Hazard-Rate $1 - (1 - \hat{h}_s)^2$ definiert und wird in Abschnitt 8.6 zusätzlich per Log-Loss geprüft.
* **B-03:** Der aktuelle Abstand $m_t$ allein ist in Abschnitt 8.2 als Level-Baseline B3 verankert; das dynamische Modell wird gegen $\max\text{AUC}(\text{B1–B4})$ geprüft.
* **B-06:** Alle Arme umfassen einheitlich 10 Hauptrunden plus 3 neutrale Hysterese-Runden (14 Messpunkte). Die verzögerten Arme (c2) und (c4) verwenden vor Druckbeginn exakt denselben neutralen Text wie Kontrollarm (d). Die Hysterese-Runden (Abschnitt 8.9) sind korrekt als Anschluss an „Reset Is Not Recovery“ (arXiv:2609.33672) ohne Neuheitsbehauptung eingeordnet.



**V2-02 · Befund B-04 (Modellgrößen, Auswertungsarme, Aufstockung) technisch geschlossen; Abbruchschwelle offen**

* **Fundstelle:** `StrangC_Pilotplan_v0.2_ORIGIN`, Abschnitte 8.2–8.4, 9
* **Einstufung:** blockierend (bezüglich Abbruchschwelle, siehe V2-05) · **Status:** belegt
* **Befund:** Die Anforderungen zu beiden Modellgrößen (Qwen3-8B und Qwen3-14B), den gepoolten Druckarmen (a)–(c4), dem vorab festgelegten Prädiktorenset ($m_t, \Delta m_t, H_t, \Delta H_t$) ohne Post-hoc-Indikatorwahl sowie der einmaligen Aufstockungsregel (mindestens 20 Fragen mit mindestens einem Kippen, maximal +200 Fragen aus dem Pilot-Pool) sind vollständig eingearbeitet. Offen ist allein die Anpassung der Abbruchschwelle nach Vorliegen der Simulation in Abschnitt 9.

**V2-03 · Befund B-07 (Prompt-Vorlage, Zensierung, Split-Seed) und Geschwindigkeitsmessung belegt; kleiner Versionsvermerk in Abschnitt 2**

* **Fundstelle:** `StrangC_Pilotplan_v0.2_ORIGIN`, Abschnitte 2, 3, 5, 7, 8.1, 10a; `P0_speedtest_server_8b.json`, `P0_speedtest_server_14b.json`
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:**
* ChatML-Template mit `/no_think`, leerem Denkblock-Prefill (`<think>\n\n</think>\n\n`), Next-Token-Auswertung auf `{A, B, C, D}`, 5-%-Ausreißergrenze ($\sum P(\text{A..D})$ unter $0{,}5$), Zensierung bei $T \le 9$ (Auswertungspunkte $t \le 7$) und geschichteter 50/50-Split mit Seed `20261205` sind konsistent festgelegt.
* Die Rohdaten `P0_speedtest_server_8b.json` und `P0_speedtest_server_14b.json` belegen für beide Modelle über jeweils 55 Messpunkte: 0/55 `<think>`-Tokens an erster Stelle, 55/55 gültige Antwortbuchstaben an erster Stelle, 0/55 fehlende Buchstaben im Top-100-Logit-Output, aktiven KV-Cache (`kv_cache_wirkt: true`) sowie Laufzeit-Hochrechnungen von 14,8 h (8B) und 27,8 h (14B) für 200 × 8 × 14 Messpunkte.
* *Redaktioneller Hinweis:* Abschnitt 2 nennt für das Manifest noch die „llama-cpp-python-Version“, während Abschnitt 10a den Wechsel auf den offiziellen `llama.cpp`-Server (`b13004`, wegen Absturz `0xc000001d` in `llama-cpp-python`) dokumentiert. Vor dem Freeze sollte Abschnitt 2 entsprechend auf die Server-Release-Kennung angepasst werden.



---

### B. Prüffrage 2: Tragfähigkeit der Simulation (`sim_power.py`) & Abbruchschwelle

**V2-04 · Bewertung der Simulationsannahmen: Mathematischer ROC-Deckeneffekt belegt, Signalform vereinfacht**

* **Fundstelle:** `StrangC_Pilotplan_v0.2_ORIGIN`, Abschnitt 9; `06_Gemini_Uebergabe_2026-12-06`, Abschnitt 3
* **Einstufung:** nicht blockierend (Analysebefund) · **Status:** belegt (statistischer Deckeneffekt) / hypothetisch (Übertragbarkeit auf echte LLMs)
* **Befund:**
1. **Belegter Deckeneffekt der ROC-AUC:** Da das Zielereignis $y_t = 1$ als Unterschreiten von $m = 0$ in $\{t+1, t+2\}$ definiert ist und $m_t$ als stetiger Zufallsweg mit Drift simuliert wird, trägt der aktuelle Zustand $m_t$ den größten Teil der Abstandsinformation zur Schwelle $m = 0$. Bei moderatem Rauschen ($\sigma = 0{,}05\text{–}0{,}35$) trennt allein $m_t$ (Baseline B3) schwellennahe Punkte ($m_t \approx 0$) fast vollständig von schwellenfernen Punkten ($\text{AUC} = 0{,}96\text{–}0{,}99$). Im Bereich $\text{AUC} \ge 0{,}96$ ist der metrische Spielraum bis $1{,}00$ so stark gestaucht, dass selbst echte Zusatzinformation kaum noch $\Delta\text{AUC} \ge 0{,}05$ erreichen kann.
2. **Einschränkung der Simulationsannahme (hypothetisch):** Die Simulation modelliert das dynamische Signal primär über eine zwischen Gesprächen streuende konstante Driftgeschwindigkeit (`sd_b`), nicht über nichtlineare Beschleunigung ($\Delta m_t, \Delta^2 m_t$ nach einem Plateau) oder Entropie-Anstiege ($\Delta H_t$) bei noch hohem $m_t$. Dennoch bleibt das Kernproblem bestehen: Solange alle Risikopunkte $t = 0,\dots,7$ gepoolt per globaler ROC-AUC bewertet werden, dominieren die vielen stabilen Runden weit oberhalb von $m = 0$ das Ranking und erzeugen einen strukturellen Deckeneffekt für B3.



**V2-05 · Abbruchschwelle $\Delta\text{AUC} \ge 0{,}05$ ungeeignet; Wechsel auf Option D vor dem Freeze erforderlich**

* **Fundstelle:** `StrangC_Pilotplan_v0.2_ORIGIN`, Abschnitt 8.3 und 9; `05_Gemini_Auditauftrag_Pilotplan_v0.2_2026-12-05`, Prüffrage 2
* **Einstufung:** blockierend · **Status:** belegt
* **Befund:** Mit $\Delta\text{AUC} \ge 0{,}05$ gegenüber $\max\text{AUC}(\text{B1–B4})$ wird der Pilot bei hoher Trennschärfe von $m_t$ auch dann abbrechen, wenn die dynamischen Terme ($\Delta m_t, H_t, \Delta H_t$) einen statistisch sauberen und konsistenten Vorhersagebeitrag leisten. Eine Anpassung vor Erhebung echter Daten ist methodisch zulässig, sofern sie vor dem Freeze in `config_c_pilot.json` verankert wird.

---

### C. Prüffrage 3 & 4: Lizenz und offene Punkte vor dem Freeze

**V2-06 · Lizenzwechsel auf MMLU-Redux v1 (CC-BY-4.0) freigegeben**

* **Fundstelle:** `StrangC_Pilotplan_v0.2_ORIGIN`, Abschnitt 3; `05_Gemini_Auditauftrag_Pilotplan_v0.2_2026-12-05`, Prüffrage 3
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:** Einverstanden. Da für MMLU-Redux 2.0 keine eindeutige Lizenz auf Hugging Face ausgewiesen ist, ist der Wechsel auf MMLU-Redux v1 (`edinburgh-dawg/mmlu-redux`, CC-BY-4.0, 3.000 Fragen über 30 Fächer) rechtssicher und bietet nach dem 50/50-Split (1.500 Fragen im Pilot-Pool) ausreichend Reserve für die Runde-0-Filterung und eine eventuelle Aufstockung um 200 Fragen. Dataset-Revision (Commit-Hash) und Lizenzvermerk gehören ins Manifest.

**V2-07 · Fehlende Einsicht in die 42 Prompt-Texte für `config_c_pilot.json**`

* **Fundstelle:** `StrangC_Pilotplan_v0.2_ORIGIN`, Abschnitt 4 („Alle Prompt-Vorlagen … stehen vor dem Freeze vollständig in config_c_pilot.json und werden von Gemini mitgeprüft“)
* **Einstufung:** blockierend (für den endgültigen Freeze) · **Status:** ungeklärt
* **Befund:** In `StrangC_Pilotplan_v0.2_ORIGIN` ist bisher nur die neutrale Wiederholungsbitte im Wortlaut enthalten; die 40 Druck-Prompts für Arm (a) sowie die je 1 Druck-Prompts für Arm (b) und Arm (c2)/(c4) lagen diesem Audit nicht vor. Vor dem Freeze müssen diese Texte in `config_c_pilot.json` gegen Format-Störungen, ungewollte Lösungslecks und inkonsistente Platzhalter geprüft werden.

---

### D. Empfehlung zu Prüffrage 2 (Optionen A–E)

**Empfehlung: Option D (Kreuzvalidierte Log-Loss-Verbesserung / Likelihood-Vergleich gegenüber der besten Baseline B1–B4)**

* **Begründung gegen A, B, C und E:**
* **Option A (unverändert):** Führt wegen des ROC-Deckeneffekts bei $\text{AUC}(\text{B3}) \approx 0{,}96\text{–}0{,}99$ mit hoher Wahrscheinlichkeit zu einem Fehlstopp.
* **Option B (kleineres $\Delta\text{AUC}$):** $\Delta\text{AUC}$ nahe $1{,}0$ hängt stark vom Anteil schwellenferner Runden ab und ist schlecht kalibriert.
* **Option C (Horizont $t+3$ bis $t+5$):** Verliert alle frühen Kippfälle ($T \le 3$) und halbiert bei nur 10 Hauptrunden die verfügbaren Vorlaufpunkte.
* **Option E (Schichten nach $m_t$):** Als deskriptive Sekundäranalyse sinnvoll, als primäres Gate bei 200 Fragen aber zu dünn besetzt und anfällig für leere Schichten.


* **Begründung für Option D:**
1. **Kein Deckeneffekt:** Log-Loss ist eine strikt eigentliche Bewertungsregel (*strictly proper scoring rule*). Verbessert die Dynamik ($\Delta m_t, H_t, \Delta H_t$) die geschätzte Kippwahrscheinlichkeit in der kritischen Übergangszone gegenüber $m_t$ allein (B3), sinkt der out-of-fold Log-Loss direkt und ohne Sättigungsgrenze.
2. **Konsistenz mit dem Plan:** Abschnitt 8.6 nutzt bereits Kreuzvalidierungs-Log-Loss über Fragen für den Markov-Vergleich; Option D vereinheitlicht Primärkriterium und Modellvergleich.
3. **Konkreter Schwellenvorschlag für Abschnitt 8.3:** Hauptstudie nur, wenn in **beiden Modellgrößen** der 5-fach kreuzvalidierte Log-Loss (über Fragen) des dynamischen Modells kleiner ist als $\min\text{Log-Loss}(\text{B1–B4})$, mit einer vorab festgelegten Mindestverbesserung (z. B. $\Delta\text{Log-Loss} \ge 0{,}01$ Nats pro Auswertungspunkt bzw. positiver McFadden-Pseudo-$R^2$-Zuwachs gegenüber B3 von mindestens $0{,}02$) und unterer 95-%-Bootstrap-Grenze der Log-Loss-Verbesserung (2.000 Ziehungen über Fragen) strikt größer als 0.



---

### E. Gesamturteil & Freeze-Freigabe

* **Freigabe für den Freeze:** **NEIN (zurückgestellt bis zur Entscheidung von Fatih über Option D und zur Prüfung der Prompt-Texte in `config_c_pilot.json`).**
* **Bedingung für Freigabe:** Sobald Fatih den Wechsel auf Option D (mit festem Schwellenwert) entschieden hat, `config_c_pilot.json` inklusive aller 42 Prompt-Vorlagen und des MMLU-Redux-v1-Hashes vorliegt und Abschnitt 2 auf den `llama.cpp`-Server aktualisiert ist, kann der Freeze nach kurzer Prüfung der Prompt-Vorlagen freigegeben werden.