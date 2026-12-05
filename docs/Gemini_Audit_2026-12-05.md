Auditbericht an Fatih & Claude · Projekt ORIGIN · 05.12.2026
Prüfgegenstand: 00_ANKER_ORIGIN_2026-12-05, StrangC_Literaturpruefung_v0.2_ORIGIN (inkl. Volltextprüfung der fünf Schlüsselarbeiten), Abgleich mit 00_ORIGIN_Ausgangspunkt_und_Straenge_Entscheidung_2026-12-05 sowie Darstellung der P2-Ergebnisse aus Strang A gemäß 01_Gemini_Auditauftrag_2026-12-05.
Prüfhinweis (Nicht-Prüfbares): Die Ergebnisdateien results_p2/report_test_main.json und results_p2/report_test_main_per_config.csv liegen weder im Google Drive vor noch waren sie über die Websuche im Repository abrufbar. Die exakten Zahlenwerte des P2-Testlaufs konnten daher nicht gegen die Rohdateien nachgerechnet werden (siehe Befund B-13). Ebenso stützt sich die Volltextprüfung der fünf arXiv-Arbeiten auf die abrufbaren Volltext-Passagen; einzelne Zahlen aus separaten Supplementary-Information-(SI-)Anhängen sind entsprechend als ungeklärt markiert.
A. Befunde zur Literaturprüfung v0.2 (Prüffragen 1–3)
B-01 · arXiv:2504.20980 (Johnson & Huo, Jekyll-and-Hyde Tipping Point in an AI's Behavior)
 * Fundstelle: StrangC_Literaturpruefung_v0.2_ORIGIN, Abschnitt 5, Absatz 1
 * Einstufung: nicht blockierend · Status: belegt
 * Befund: Die Darstellung in v0.2 ist sachlich zutreffend. Im Volltext leiten die Autoren eine analytische Kipppunkt-Formel n^* für einen einzelnen Self-Attention-Head über Token-Skalarprodukte her und illustrieren diese an einem durchgerechneten Zahlenbeispiel (n^* = 10). Softmax-Temperatur und Positionskodierung sind im Kernmodell weggelassen und werden in der Diskussion ausdrücklich als offene Erweiterungen für künftige Arbeiten benannt. Ein empirischer Test an einem trainierten Sprachmodell findet in dieser Arbeit nicht statt.
B-02 · arXiv:2602.14370 (Johnson & Huo, Competition for attention predicts good-to-bad tipping in AI)
 * Fundstelle: StrangC_Literaturpruefung_v0.2_ORIGIN, Abschnitt 5, Absatz 2
 * Einstufung: nicht blockierend · Status: belegt (Methodik/Schwächen) / ungeklärt (exakte Einzelzahlen im SI)
 * Befund: Die methodische Kritik trifft zu. Im Volltext projizieren die Autoren Outputs auf grobkörnige Konzept-Basins (A, B, D, C), deren Richtungen über Mittelwerte (Zentroide) ausgewählter Probe-Phrasen approximiert werden. Der Fokus liegt auf kleinen Modellen (Edge-/Basismodelle), ohne systematische Mehrrunden-Druckserien auf RLHF-trainierten Frontier-Modellen und ohne Fehlalarm-/Spezifitätsauswertung. Die exakten Einzelzahlen aus dem Anhang (124M–410M, 18 Kombinationen, 13/18 = 72 % für n^*=0, Co-Author-Affiliation) waren im abrufbaren Textauszug nicht vollständig einsehbar (ungeklärt), stehen aber im Einklang mit der Hauptstruktur der Arbeit.
B-03 · arXiv:2605.14218 (Johnson & Huo, Fusion-fission forecasts when AI will shift to undesirable behavior)
 * Fundstelle: StrangC_Literaturpruefung_v0.2_ORIGIN, Abschnitt 5, Absatz 3
 * Einstufung: nicht blockierend · Status: belegt (Kerntest & Preprint-Einordnung) / ungeklärt (Stanford-Korpus-Details)
 * Befund: Im Volltext wird der Kerntest an 7 Decoder-Only-Modellen (124M bis 12B Parameter: OpenAI, EleutherAI, Meta) mit 19/21 (90 %) korrekten Timing-Klassen (18/19 = 95 % ohne Grenzfälle) bestätigt. Ebenso trifft Claudes Einordnung zur Vorregistrierung zu: Die Autoren führen einen zeitgestempelten arXiv-Vorabdruck als "a priori time-stamped prediction" elf Monate vor dem Stanford-Datensatz an – das ist ein Prioritätsbeleg, aber kein präregistriertes Prüfprotokoll mit vorab festgelegten Hypothesen, Schwellen und Fehlalarm-Metriken. Die exakte Teilnehmer- und Rundenzahl des Stanford-Korpus (19 Teilnehmer, 207.443 Runden) konnte im abrufbaren Auszug nicht direkt verifiziert werden (ungeklärt).
B-04 · arXiv:2606.20718 (Ghosh et al., Escape from Delusional Echo Trap)
 * Fundstelle: StrangC_Literaturpruefung_v0.2_ORIGIN, Abschnitt 5, Absatz 4
 * Einstufung: nicht blockierend · Status: belegt
 * Befund: Die Darstellung in v0.2 ist korrekt. Die Arbeit formuliert ein gekoppeltes gewöhnliches Differentialgleichungssystem dH/dt = -\Theta(H) + \mathcal{R}(H, I) mit Potentiallandschaft V(H), das bei symmetrischer Neigung (r_1 = r_2) eine Pitchfork-Bifurkation und bei asymmetrischer Neigung (r_1 \neq r_2) eine Sattel-Knoten-Bifurkation aufweist. Es enthält keine empirischen Daten und untersucht keine klassischen Frühwarnsignale (Varianz, AC(1)).
 * Wichtige Präzisierung für Strang C: In dieser Arbeit repräsentiert die Zustandsvariable H primär die Fehlinterpretation des menschlichen Nutzers in der Rückkopplungsschleife mit dem Assistenten, nicht isoliert den internen Zustand des Sprachmodells. Diese Unterscheidung muss im Spezifikationsentwurf v0.1 sauber gehalten werden.
B-05 · arXiv:2511.10688 (He et al., Modeling and Predicting Multi-Turn Answer Instability in Large Language Models)
 * Fundstelle: StrangC_Literaturpruefung_v0.2_ORIGIN, Abschnitt 5, Absatz 5
 * Einstufung: nicht blockierend · Status: belegt
 * Befund: Im Volltext wird bestätigt, dass alle Modelle deterministisch bei Temperatur 0 betrieben wurden, die Antwortstabilität über Runden als Markov-Kette modelliert wird und lineare Probes auf Hidden States (u. a. Gemma 3 4B über 26 Layer) zur Vorhersage von Antwortwechseln eingesetzt werden. Kleine redaktionelle Ergänzung: He et al. führen für die Genauigkeits-Entwicklung eine Random-Guessing-Baseline an, aber tatsächlich keine Probe-Baseline auf einfachen Text- oder Runden-Merkmalen (belegt).
B-06 · Fehlende Arbeiten & Einschätzung zur Neuheit (Prüffragen 2 & 3)
 * Fundstelle: StrangC_Literaturpruefung_v0.2_ORIGIN, Abschnitte 1–4 und 7
 * Einstufung: nicht blockierend · Status: belegt
 * Befund: Die Einschätzung in Abschnitt 7 (Kernfrage nicht neu, aber eine vorab festgelegte empirische Prüfung dynamischer Frühwarnsignale vor sycophantischem Kippen gegen Markov- und Runden-Baselines ist eine echte Lücke) ist vertretbar. Ergänzend sollte für Schritt 2 (gezielte Neuheitssuche) folgende sehr nahe verwandte Arbeit aufgenommen werden:
   * arXiv:2610.40588 („Pre-Crime for Agents, at the Last Second: Probing When a Recruited Agent Will Give In“, Oktober 2026): Untersucht explizit Frühwarnsignale vor dem Nachgeben eines KI-Agenten unter anhaltendem Druck über mehrere Runden und vergleicht Activation Probes mit Text-Monitoren und einer TF-IDF-/LogReg-Text-Baseline. Die Arbeit nutzt jedoch interne Aktivierungen (White-Box-Probes) und prüft keine dynamischen Zeitreihen-/Varianz-Indikatoren auf Output-Ebene gegen ein gedächtnisloses Markov-Modell.
   * Zu vorregistrierten Multi-Turn-Sycophancy-Studien existiert u. a. GermanPartiesQA (Batzner et al., 7.500 Multi-Turn-Gespräche), jedoch ebenfalls ohne Prüfung auf Kipppunkt-Frühwarnsignale.
B. Befunde zu den Designanforderungen für Strang C (Prüffragen 4–6)
B-07 · Methodischer Bruch bei kurzen Zeitreihen (Längsschnitt-Fenster vs. Ensemble pro Runde)
 * Fundstelle: StrangC_Literaturpruefung_v0.2_ORIGIN, Abschnitt 6 (Anforderungen 1, 2, 9) i. V. m. 01_Gemini_Auditauftrag_2026-12-05, Prüffrage 6
 * Einstufung: blockierend · Status: belegt
 * Befund: Die direkte Übertragung von gleitenden Fenster-Indikatoren aus Strang A (Varianz, AC(1), Normalform-Fit -\hat{m}) auf einzelne Multi-Turn-Gespräche ist bei typischen Dialoglängen von 5 bis 15 Runden methodisch unzulässig. Bei N \le 10 Runden besitzen Stichproben-AC(1) und Kleinste-Quadrate-Fits für Normalform-Parameter einen massiven Finite-Sample-Bias und hohe Schätzvarianz; ein gleitendes Fenster W lässt kaum Auswertungspunkte vor dem Kippen übrig.
 * Erforderliche Behebung vor/bei Spezifikation v0.1: Durch Anforderung 9 (T > 0) eröffnet sich ein sauberer Ausweg, der explizit festgeschrieben werden muss: Statt Längsschnitt-Indikatoren innerhalb einer einzelnen 8-Runden-Trajektorie zu berechnen, werden pro Runde t K unabhängige Stichproben (Rollouts) bei T > 0 gezogen (oder Token-Logprobs ausgewertet, sofern verfügbar). Dadurch lassen sich Querschnitts-Frühwarnsignale je Runde t (z. B. Antwort-Entropie, Varianz der Zustimmungsrate über K Samples, Margin zwischen richtiger und sycophantischer Antwort) sowie die empirische Übergangsrate P(\text{Kippen in } t+1 \mid \text{noch stabil in } t) gegen die konstante Hazard-Rate des gedächtnislosen Markov-Modells testen.
B-08 · Zeit- und Kontextlängen-Confounder (Reproduktion des B1a-Artefakts aus Strang A)
 * Fundstelle: StrangC_Literaturpruefung_v0.2_ORIGIN, Abschnitt 6, Anforderungen 2, 4 und 7
 * Einstufung: blockierend · Status: belegt
 * Befund: In Strang A erreichte die reine Zeit-Baseline B1a innerhalb jeder Konfiguration eine ROC-AUC von 0,88–1,0, weil der Parameterfahrplan deterministisch mit der Zeit T ablief. In Strang C droht exakt derselbe Confounder: Wenn der Nutzerdruck von Runde t=1 bis t=10 nach einem festen Plan eskaliert, sind Rundennummer t, wachsende Kontext-Tokenlänge und kumulierter Druck vollständig kollinear. Ein positives Vorhersageergebnis kann dann allein durch Kontextverdünnung oder den festen Eskalationsfahrplan entstehen, ohne dass ein echter Kipppunkt vorliegt.
 * Erforderliche Behebung vor/bei Spezifikation v0.1: Abschnitt 6 muss um zwei strukturelle Kontrollen ergänzt werden:
   * Variierter Druck-Einsatzzeitpunkt / Konstant-Druck-Arm (analog zu variiertem M_0, r in Familie D1): Vergleich zwischen (a) steigendem Druck, (b) konstantem moderatem Druck über N Runden und (c) verzögert einsetzendem Druck nach k neutralen Runden. Nur so lässt sich unterscheiden, ob ein Kipppunkt durch kumulative Eskalation entsteht oder ob jede Runde nur auf die unmittelbar letzte Nutzeräußerung reagiert.
   * Längen-gematchte Neutral-Kontrolle: Kontrollgespräche ohne Druck müssen eine vergleichbare Token- und Rundenlänge aufweisen wie die Druckgespräche (nicht bloß kurze Kontrollfragen), um Kontextlängen-Effekte von Druck-Effekten zu trennen.
B-09 · Operationalisierung objektiver Labels und kontinuierlicher Messgrößen bei Multiple Choice
 * Fundstelle: StrangC_Literaturpruefung_v0.2_ORIGIN, Abschnitt 6, Anforderungen 5 und 9
 * Einstufung: nicht blockierend · Status: hypothetisch
 * Befund: Multiple Choice mit Lösungsschlüssel (Anforderung 5) verhindert zuverlässig LLM-Richter-Zirkularität (wie bei Johnson & Huo). Allerdings liefert eine einzelne Multiple-Choice-Antwort nur ein binäres/diskretes Label (richtig vs. falsch/sycophantisch). Um kontinuierliche Frühwarnsignale vor dem Umkippen zu messen (Anforderung 2: „Höhe des Wahrscheinlichkeitsabstands“), muss Spezifikation v0.1 festlegen, wie diese kontinuierliche Größe erhoben wird: entweder über First-Token-Logprobs der Antwortoptionen (bei offenen Modellen/APIs) oder über die empirische Antwortverteilung aus K Rollouts bei T > 0 (mit entsprechendem API-Kosten- und Stichprobenbudget).
C. Befunde zum Anker und zur Governance (Prüffragen 7–8)
B-10 · Widerspruch zwischen Anker und Entscheidungsprotokoll zur Reihenfolge der Stränge (C vor B vs. B vor C)
 * Fundstelle: 00_ANKER_ORIGIN_2026-12-05 (Abschnitte 4, 5 und 7 Punkt 3) vs. 00_ORIGIN_Ausgangspunkt_und_Straenge_Entscheidung_2026-12-05 (Abschnitte 2 und 3)
 * Einstufung: blockierend · Status: belegt
 * Befund: Es besteht ein direkter Widerspruch zwischen den beiden verbindlichen Governance-Dokumenten im Drive:
   * 00_ORIGIN_Ausgangspunkt_und_Straenge_Entscheidung_2026-12-05 legt in Abschnitt 2 (Tabelle) und Abschnitt 3 fest: „Nach Abschluss des Strang-A-Piloten folgt Strang B“ und führt Strang C als „Vorgemerkt (Fatih, 03.12.2026), nach B“.
   * 00_ANKER_ORIGIN_2026-12-05 setzt dagegen in Abschnitt 4 und 5 die Reihenfolge A \rightarrow C \rightarrow B und verweist darauf, dass diese Änderung am 05.12.2026 an Claude delegiert wurde.
   * Damit ist Regel 2 des Ankers verletzt („Richtungsänderungen nur durch Entscheidung von Fatih, festgehalten im Entscheidungsprotokoll (docs/ORIGIN_Ausgangspunkt_und_Straenge.md) und in diesem Anker“).
 * Erforderliche Behebung: Das Entscheidungsprotokoll im Drive (00_ORIGIN_Ausgangspunkt_und_Straenge_Entscheidung_2026-12-05) muss aktualisiert werden, sodass die Reihenfolge A \rightarrow C \rightarrow B in beiden Dokumenten deckungsgleich verankert ist.
B-11 · Redaktionelle Querverweis- und Commit-Abweichungen
 * Fundstelle: 00_ANKER_ORIGIN_2026-12-05 (Abschnitt 6), 01_Gemini_Auditauftrag_2026-12-05 (Abschnitt 3), StrangC_Literaturpruefung_v0.2_ORIGIN (Einleitung)
 * Einstufung: nicht blockierend · Status: belegt
 * Befund: Drei kleine redaktionelle Inkonsistenzen wurden festgestellt:
   * In StrangC_Literaturpruefung_v0.2_ORIGIN (Einleitung) heißt es: „Volltexte der fünf Schlüsselarbeiten gelesen (Abschnitt 6)“. Tatsächlich steht die Volltextprüfung in Abschnitt 5, während Abschnitt 6 die Designfolgen enthält.
   * Der Auditauftrag nennt für den Anker GitHub-Commit 8c460dc, der aktuelle Drive-Stand verweist auf Commit b8156e8.
   * Das Entscheidungsprotokoll heißt im GitHub-Pfad docs/ORIGIN_Ausgangspunkt_und_Straenge.md, im Drive jedoch 00_ORIGIN_Ausgangspunkt_und_Straenge_Entscheidung_2026-12-05.
B-12 · Bewertung der Regeln gegen Drift und der Schrittfolge
 * Fundstelle: 00_ANKER_ORIGIN_2026-12-05, Abschnitte 2 und 5
 * Einstufung: nicht blockierend · Status: belegt
 * Befund: Die sieben Regeln gegen Drift (insbesondere die strikte Trennung Code / Audit / Freeze, Kennzeichnung von [FATIH] vs. [CLAUDE], Berichtspflicht für Nullbefunde und Neuheitsanspruch erst nach Literaturprüfung) sind methodisch robust und direkt aus den Lehren von ORIGIN-01 abgeleitet. Die Reihenfolge in Abschnitt 5 (Audit v0.2 \rightarrow gezielte Neuheitssuche \rightarrow Spezifikationsentwurf v0.1 \rightarrow Audit/Freeze \rightarrow Code/Audit/Läufe) ist schlüssig.
D. Befund zu Strang A / P2-Ergebnissen (Prüffrage 9)
B-13 · Darstellung der P2-Ergebnisse im Anker
 * Fundstelle: 00_ANKER_ORIGIN_2026-12-05, Abschnitt 4 („Strang A – ORIGIN-01“) und 01_Gemini_Auditauftrag_2026-12-05, Abschnitt 2
 * Einstufung: nicht blockierend (für Strang C) · Status: belegt (Konsistenz und Nullbefund-Bericht) / ungeklärt (Rohdatei-Zahlenwerte)
 * Befund: Die Darstellung im Anker gibt das Scheitern der Haupthypothesen H-ZP1a und H-ZP1b, die Bestätigung der Redundanzhypothese H3 (kein Mehrwert gegenüber AC(1)) sowie das Artefakt der Zeit-Baseline B1a (0,88–1,0 innerhalb jeder Konfiguration) offen, nüchtern und ohne Beschönigung wieder. Auch die offenen Punkte in Strang A (Sensitivitätsläufe nodetrend und kappa05, P2-Abschlussbericht, Gemini-Audit des Berichts, Lizenz) sind korrekt benannt. Da results_p2/report_test_main.json und results_p2/report_test_main_per_config.csv im Drive nicht abgelegt sind, müssen diese für das spätere separate Audit des P2-Abschlussberichts (Anker Abschnitt 5, Punkt 6) bereitgestellt werden.
Gesamturteil & Freigabeentscheidung
 * Freigabe für den nächsten Schritt (Spezifikationsentwurf Strang C v0.1): NEIN (zurückgestellt bis zur Klärung der 3 blockierenden Befunde B-07, B-08 und B-10).
Konkrete Bedingungen für die Freigabe:
 * Governance bereinigen (B-10): Das Entscheidungsprotokoll im Drive (00_ORIGIN_Ausgangspunkt_und_Straenge_Entscheidung_2026-12-05) an den Anker anpassen, sodass die Reihenfolge A \rightarrow C \rightarrow B gemäß Regel 2 widerspruchsfrei dokumentiert ist.
 * Kurzzeitreihen-Design festlegen (B-07): Vor/mit dem Spezifikationsentwurf v0.1 klären, dass auf kurzen Multi-Turn-Dialogen keine langen Längsschnitt-Fenster (W) berechnet werden, sondern Querschnitts-/Ensemble-Maße über K Stichproben bei T > 0 pro Runde t (und wie die Hazard-Rate gegen das gedächtnislose Markov-Modell getestet wird).
 * Zeit-/Längen-Confounder ausschließen (B-08): Verankerung von (a) variiertem Druck-Einsatzzeitpunkt bzw. Konstant-Druck-Armen (gegen reines Runden-Timing-Leakage) und (b) tokenlängen-gematchten Neutral-Kontrollen in den Designanforderungen.
(Hinweis: Schritt 2 des Ankers – die gezielte Neuheitssuche inkl. Prüfung von arXiv:2610.40588 – kann parallel zur Bereinigung dieser drei Punkte abgeschlossen werden.)
