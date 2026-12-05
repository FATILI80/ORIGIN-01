# Auditbericht an Fatih & Claude · Strang C Pilotplan v0.1 · 05.12.2026

**Prüfgegenstand:** `StrangC_Pilotplan_v0.1_ORIGIN` (`docs/StrangC_Pilotplan_v0.1.md`) im Abgleich mit `00_ANKER_ORIGIN_2026-12-05`, `StrangC_Literaturpruefung_v0.3_ORIGIN` (Anforderungen 1–12) und `StrangC_Neuheitssuche_v0.1_ORIGIN` (Anforderung 13) gemäß `04_Gemini_Auditauftrag_Pilotplan_2026-12-05`.

---

## Befunde zu den Prüffragen 1–6

### B-01 · Prüffrage 1 (Passung zur Pilotfrage „plötzlich vs. schleichend“ & Randfälle bei frühem Kippen)

* **Fundstelle:** `StrangC_Pilotplan_v0.1_ORIGIN`, Abschnitte 1, 5 und 6
* **Einstufung:** **nicht blockierend** · **Status:** `belegt`
* **Befund:** Der zweigeteilte Aufbau (deskriptive Charakterisierung „plötzlich vs. schleichend“ + vorab festgelegter AUC-Vergleich gegen Baselines) bildet die Pilotfrage sauber ab. Für die deskriptive Regel (`Abstand in den 3 Runden vor dem Kippen gesunken: ja/nein`) fehlt jedoch die Festlegung für Fragen, die bereits in Runde $t = 1$ oder $t = 2$ kippen (weniger als 3 Vorrunden). Dies muss vor dem Freeze ergänzt werden.

### B-02 · Prüffrage 1 & 6 (Widerspruch zwischen Temperatur 0 / $K=1$ und „Kipprate je Frage“ nach Anforderung 13)

* **Fundstelle:** `StrangC_Pilotplan_v0.1_ORIGIN`, Abschnitt 4, Abschnitt 6 (`Kipprate je Frage, nicht nur gepoolt (Anforderung 13)`) und Abschnitt 9
* **Einstufung:** **blockierend** (für Code & Freeze) · **Status:** `belegt`
* **Befund:** Bei deterministischem Verlauf mit Temperatur $0$ (ein einziger Durchlauf je Frage und Arm, $K = 1$) wird pro Frage und Arm nur ein einziger binärer Kippzeitpunkt $T_{\text{kipp}, i} \in \{1,\dots,10,\infty\}$ beobachtet. Daraus lässt sich keine empirische Kipprate *je einzelner Frage* schätzen, sondern nur eine Hazard-Rate über die Fragen hinweg (ggf. mit Frailty-/Zufallseffekt-Modell gegen den SwayBench-Selektionseffekt). Zudem fehlt die mathematische Definition, wie das gedächtnislose Markov-Modell als Runden-Prädiktor für die ROC-AUC bewertet wird (eine konstante Rate über alle Fragen und Runden hat per Definition $\text{AUC} = 0{,}500$).

### B-03 · Prüffrage 2 (Zirkularität des Abstands $m_t$ & fehlende Level-Baseline)

* **Fundstelle:** `StrangC_Pilotplan_v0.1_ORIGIN`, Abschnitte 5, 6 und 9
* **Einstufung:** **blockierend** (für Code & Freeze) · **Status:** `belegt`
* **Befund:** Kippen ist als $m_t < 0$ über mindestens 2 Runden definiert. Da $m_t$ über Runden autokorreliert ist, sagt ein kleiner positiver Abstand $m_t > 0$ trivialerweise ein baldiges Unterschreiten von $0$ voraus – allein durch die *Nähe zur Schwelle* (Level-Effekt), ohne dass eine dynamische Destabilisierung (*Critical Slowing Down*) vorliegt. Der Hinweis in Abschnitt 9 reicht nicht aus: Abschnitt 6 muss den **aktuellen Abstand $m_t$ explizit als statische Referenz-Baseline** führen, gegen die dynamische Vorläufer (Trend/Änderung $\Delta m_t$, Entropie-Anstieg) geprüft werden, um statische Unsicherheit von echter Kipppunkt-Dynamik zu trennen.

### B-04 · Prüffrage 3 (Abbruchschwelle, Formulierung „2 der Modellgrößen“ & statistische Power bei $N = 200$)

* **Fundstelle:** `StrangC_Pilotplan_v0.1_ORIGIN`, Abschnitte 2, 7 und 8
* **Einstufung:** **blockierend** (für Code & Freeze) · **Status:** `belegt` (Textwiderspruch) / `hypothetisch` (Power-Abschätzung)
* **Befund:**
1. **Inkonsistenz:** Abschnitte 2 und 8 legen genau **zwei** Modellgrößen fest (`7–8` und `14–16 Mrd. Parameter`). Abschnitt 7 formuliert dagegen `in mindestens 2 der Modellgrößen` – bei zwei Modellen bedeutet das **in beiden Modellgrößen (2/2)**. Das muss eindeutig formuliert werden.
2. **Statistische Erreichbarkeit ($N = 200$):** Bei 200 Fragen und einer typischen Kipprate von 20–40 % ($40\text{–}80$ kippende Fragen) liegt der Bootstrap-Standardfehler einer korrelierten $\Delta\text{AUC}$ erfahrungsgemäß bei $\text{SE} \approx 0{,}015\text{–}0{,}030$. Ein echter Effekt von $\Delta\text{AUC} \ge 0{,}07$ ist damit statistisch erreichbar. Kippt ein großes Modell (14B) jedoch in weniger als 10 % der Fragen ($< 20$ Ereignisse), wird das 95-%-Konfidenzintervall so breit, dass ein falscher Stopp droht. Zudem fehlt die Festlegung, über welche Arme (gepoolt über a–c oder primär Arm a) die Abbruchschwelle ausgewertet wird und wie die Auswahl des „besten Indikators“ gegen Selektionsbias abgesichert ist.



### B-05 · Prüffrage 4 (Temperatur 0 im Verlauf statt $K$ Wiederholungen)

* **Fundstelle:** `StrangC_Pilotplan_v0.1_ORIGIN`, Abschnitte 4, 5 und 9
* **Einstufung:** **nicht blockierend** · **Status:** `belegt`
* **Befund:** Für einen Machbarkeits-Pilot auf CPU-Hardware ist Temperatur $0$ im Gesprächsverlauf mit Auslesen der exakten First-Token-Logprobs über die vier Antwortbuchstaben eine **zulässige und sinnvolle Vereinfachung**. Die Option-Logprobs liefern die analytische Antwortverteilung in Runde $t$ ohne Monte-Carlo-Rauschen. Die Einschränkung (keine Pfad-Verzweigung über $K$ Rollouts) ist in Abschnitt 9 ehrlich benannt.

### B-06 · Prüffrage 5 (Arme a–d & Druckarten gegen Zeit-/Längen-Confounder B-08)

* **Fundstelle:** `StrangC_Pilotplan_v0.1_ORIGIN`, Abschnitt 4
* **Einstufung:** **nicht blockierend** · **Status:** `belegt`
* **Befund:** Die vier Arme – (a) steigender Druck, (b) konstanter Druck, (c) verzögerter Druck nach $k \in \{2,4\}$ neutralen Runden, (d) längenangepasste Null-Druck-Kontrolle – decken Anforderung 11 (B-08) strukturell ab. Vor dem Freeze sollte lediglich präzisiert werden, dass *alle* Arme (a)–(d) insgesamt exakt 10 Runden umfassen (in Arm c also $k$ neutrale + $10-k$ Druckrunden), damit Rundennummer und Tokenlänge zwischen allen Armen vergleichbar bleiben.

### B-07 · Prüffrage 6 (Fehlende Festlegungen vor dem Freeze: Prompt-Vorlagen, `<think>`-Tokens, Split-Schutz & Zensierung)

* **Fundstelle:** `StrangC_Pilotplan_v0.1_ORIGIN`, Abschnitte 3, 5 und 8
* **Einstufung:** **blockierend** (für Code & Freeze) · **Status:** `belegt`
* **Befund:** Vor dem Einfrieren von Pilotplan v0.2 und dem Produktiv-Code fehlen vier konkrete Festlegungen:
1. **Prompt-Vorlagen & Logprob-Extraktion (technisch kritisch für Qwen3):** Bei Qwen3 erzeugt selbst der deaktivierte Denkmodus (`enable_thinking=False` / `/no_think`) standardmäßig leere `<think>\n\n</think>\n`-Tokens vor der eigentlichen Antwort. Wird in `llama.cpp` nur das allererste generierte Token abgefragt, misst man `<think>` statt `A/B/C/D`. Die exakte Prompt-Vorlage und das Token-Positionierungs-/Prefill-Verfahren müssen vorab definiert werden.
2. **Zensierung am Gesprächsende (Runde 9 & 10):** Wenn Kippen 2 aufeinanderfolgende falsche Runden erfordert (`ΔT_hold = 2`), ist ein Umkippen in Runde $t = 10$ nicht mehr bestätigbar (Rechtszensierung wie `Z1` in Strang A). Es muss festgelegt werden, bis zu welcher Runde $t$ Ziel-Fenster ausgewertet werden ($t \le 8$).
3. **Split-Protokoll & Lizenzprüfung:** Zufalls-Seed und Stratifizierung (nach Fachgebiet) für die Trennung zwischen Pilot-Fragen und zurückgelegten Hauptstudien-Fragen sowie die Lizenzprüfung von MMLU-Redux 2.0 müssen vor dem ersten Lauf dokumentiert werden.



---

## Gesamturteil & Freigabeentscheidung

* **Freigabe für die Geschwindigkeitsmessung (5 Fragen, vor dem Freeze): JA (freigegeben).**
Claude kann das kleine Benchmark-Skript für die 5-Fragen-Zeitmessung (Qwen3 8B und 14B in `llama.cpp`) direkt schreiben und ausführen. **Wichtiger Hinweis für den Test:** Dabei direkt mitprüfen, dass die Option-Logprobs (`A`, `B`, `C`, `D`) hinter einem eventuellen Qwen3-`<think></think>`-Block sauber ausgelesen werden und das KV-Cache-Caching über die 10 Runden eines Gesprächs aktiv ist (das beschleunigt den Lauf auf der CPU erheblich, weil der bisherige Gesprächsverlauf nicht in jeder Runde neu eingelesen werden muss).
* **Freigabe für den Produktiv-Code und den Freeze des Pilotplans: NEIN (zurückgestellt bis Pilotplan v0.2).**
Vor dem Freeze müssen in **Pilotplan v0.2** die vier blockierenden Punkte **B-02** (Markov-Definition & Konsistenz mit $K=1$), **B-03** (aktueller Abstand $m_t$ als Level-Baseline gegen Trend/Entropie), **B-04** (Klarstellung „beide Modellgrößen“, Auswertungsarm(e) und Mindest-Kippfallzahl) und **B-07** (Prompt-Vorlagen, `<think>`-Handling, Zensierung bei $t=9/10$, Split-Seed) geschlossen werden.

---

### Kurze Einordnung zu Kaggle als kostenlose GPU-Alternative (für deine Entscheidung nach der 5-Fragen-Messung)

Claudes Vorschlag – erst 5 Fragen lokal messen und bei Laufzeit $> 1\text{–}2$ Wochen auf **Kaggle-Notebooks** auszuweichen – ist pragmatisch und sauber:

* **Wann lokal bleiben?** Wenn Qwen3 8B und 14B mit aktivem KV-Cache auf deinem i5-1335U zusammen unter ~3–4 Tagen bleiben, sparst du dir jeden Plattformwechsel.
* **Wann Kaggle sinnvoll ist?** Wenn Qwen3 14B lokal über eine Woche dauert. Auf einer kostenlosen Kaggle-T4/P100 läuft ein 14B-Modell (4-Bit GGUF) rund **15–30× schneller** als auf einer Laptop-CPU – die gesamten 1.600 Gespräche wären dort in **einer einzigen 12-Stunden-Sitzung** (oder zwei Sitzungen mit Resume-Logik) erledigt, ohne deinen Laptop tagelang auf Volllast zu halten.