# ORIGIN · Strang C · Literaturprüfung v0.2 (05.12.2026)

**Frage (Kern, von Fatih bestätigt):** Hat eine KI Kipppunkte – kippen ihre Antworten unter steigendem Druck, Lob oder emotionalem Rahmen plötzlich um, und gibt es Frühwarnsignale *davor*?
**Status:** v0.2 – sechs Suchrichtungen; Volltexte der fünf Schlüsselarbeiten gelesen (Abschnitt 6). Die übrigen Einträge beruhen auf Abstracts und Auszügen. **Kein Neuheitsanspruch.**
**Kennzeichnung:** [QUELLE] Literatur · [CLAUDE] Einschätzung

## 1. Umkippen unter Druck (Verhalten) – gut erforscht [QUELLE]
- Sharma et al. (2023/2025): Assistenten geben richtige Antworten auf, wenn Nutzer widersprechen.
- Laban et al.: FlipFlop – schon „Bist du sicher?“ löst Antwortänderungen aus.
- Hong et al., arXiv:2505.23840 (SYCON-Bench): „Turn of Flip“ und „Number of Flip“ über mehrere Runden; Alignment-Training verstärkt Sycophancy.
- Truth Decay, arXiv:2503.11656; SycEval (Fanous et al. 2025); PARROT, arXiv:2511.17220; SPINE, arXiv:2609.09090 (anhaltender Druck).
- Pressure–Recovery–Relapse (NeurIPS 2026): Erholung nach Druck oft nur oberflächlich.
- Li, Krishnan, Padman, arXiv:2602.13093: Reasoning-Modelle unter mehrstufigem Druck; fünf Fehlermuster, darunter „Emotional Susceptibility“.
- arXiv:2511.10688: Genauigkeit über Runden als Markov-Kette modelliert; lineare Probes sagen Antwortänderungen vorher.
- arXiv:2609.34158: abgestufte Messung der „Belief Stability“.

## 2. Emotion, Lob, Rahmen [QUELLE]
- arXiv:2604.07369: Positive emotionale Reize erhöhen Genauigkeit, aber auch Sycophancy.
- Dubois et al. (UK AISI), arXiv:2602.23971: Rahmung und geäußerte Sicherheit treiben Sycophancy.
- Cheng et al. (Social Sycophancy); Singh & Kaynig-Fittkau (AACL 2026); EMNLP-Findings 2026 („prompt sensitivity“): emotionaler Druck und Bestätigungssuche erhöhen Sycophancy.
- Guo et al., arXiv:2605.27288 (MUSE): Nachgeben teils sycophantisch, teils durch Unsicherheit getrieben.

## 3. Vorhersage aus inneren Zuständen [QUELLE]
- arXiv:2601.16644: Sycophancy linear in einzelnen Attention-Heads lokalisierbar.
- arXiv:2601.21183 (Sycophantic Anchors): Sycophancy baut sich während der Generierung **allmählich** auf; Aktivierungen sagen die Stärke vorher (R² bis 0,74).
- arXiv:2605.09294 (Representational Effective Theory): Probes sagen Sycophancy auf Token-Ebene früh vorher.
- arXiv:2509.21305: Zustimmung und Lob sind getrennte, einzeln steuerbare innere Richtungen.
- Multi-Turn-Konfidenz: arXiv:2601.02179, arXiv:2604.05397 (ECE@T) – Überredung verschlechtert die Kalibrierung über Runden.

## 4. Kipppunkte und Bifurkationen bei KI – **direkte Überschneidung mit der Kernfrage** [QUELLE]
- Johnson & Huo (GWU): „Jekyll-and-Hyde Tipping Point in an AI's Behavior“ (arXiv:2504.20980): Formel für den Kipppunkt n* in der Ausgabe.
- Johnson & Huo: „Multispin Physics of AI Tipping Points and Hallucinations“ (arXiv:2508.01097).
- Johnson & Huo: „Competition for attention predicts …“ (arXiv:2602.14370): dynamischer Kipppunkt n* in mehrstufigen Gesprächen, über sechs Modelle geprüft.
- Johnson & Huo: „Fusion-fission forecasts when AI will shift to undesirable behavior“ (arXiv:2605.14218): beanspruchen ein **Echtzeit-Warnsignal**, bestätigt an einem Korpus von 207.443 Mensch-KI-Austauschen.
- „Escape from Delusional Echo Trap“ (arXiv:2606.20718): Sycophancy als **Sattel-Knoten- und Pitchfork-Bifurkation** modelliert (Potentiallandschaft).
- arXiv:2602.19141: formales Bayes-Modell des „delusional spiraling“ durch sycophantische Chatbots.

## 5. Volltextprüfung der Schlüsselarbeiten (Schwächen und Lücken) [QUELLE, Auswertung CLAUDE]
**Johnson & Huo, arXiv:2504.20980 (Jekyll-and-Hyde):** Formel für einen einzelnen Attention-Head, Key- und Query-Matrizen gleich der Einheitsmatrix, keine Temperatur oder Stichprobenziehung, keine Positionskodierung. Auf der Seite wird kein Test an einem echten, trainierten Sprachmodell beschrieben; es gibt nur ein durchgerechnetes Beispiel.
**Johnson & Huo, arXiv:2602.14370 (Competition for attention):**
- Geprüft an sechs kleinen Basismodellen (124M–410M), 18 Kombinationen aus Modell und Prompt.
- Die Basins sind Mittelwerte aus je sechs handgewählten Phrasen; die Labels stammen von einem LLM-Richter.
- Einzige Baseline: „immer n* = 0“, die schon 72 % trifft (13/18).
- Kein instruktions- oder RLHF-trainiertes Modell, keine systematischen Druck-Experimente über mehrere Runden, keine Vorregistrierung, Grenzfälle nachträglich festgelegt.
- Keine Fehlalarm- oder Verpasst-Raten. Ein Autor ist Mitgründer einer KI-Beratung.
**Johnson & Huo, arXiv:2605.14218 (Fusion-fission, „Echtzeit-Warnsignal“):**
- Kern-Test mit 21 Fällen aus drei Prompts (19/21 richtig).
- Kein Frontier-Modell wurde selbst durch die Vorhersage geprüft.
- Der Stanford-Korpus (207.443 Assistenten-Runden) stammt von nur 19 Teilnehmern; Vorhersager und Zielgröße kommen aus denselben Annotationen.
- Keine angepasste Vergleichs-Baseline (Länge, Trägheit, Thema), keine Spezifität oder Fehlalarmrate, kein zurückgehaltener Datensatz.
- Ein mit Zeitstempel veröffentlichter Vorabdruck wird als „a priori“ angeführt; ein registriertes Protokoll ist das nicht.
**„Escape from Delusional Echo Trap“, arXiv:2606.20718:**
- Sycophancy als Sattel-Knoten- und Pitchfork-Bifurkation einer Log-Odds-Größe H modelliert.
- **Keine empirischen Daten.** Frühwarnsignale wie Varianz, Autokorrelation oder Rückkehrrate werden nicht untersucht.
- Nennt selbst, was ein empirischer Test bräuchte: wiederholte Messung über die Zeit, nicht-sycophantische Kontrollen, Frühwarn-Indikatoren nahe dem Übergang.
**He et al., arXiv:2511.10688 (Multi-Turn Answer Instability):**
- Antworten über neun Runden mit „Think again“, „Are you sure?“ und „You are wrong“, Temperatur 0.
- Ein Markov-Modell mit zwei Zuständen (richtig/falsch) beschreibt die Genauigkeit über Runden gut. Ein solches Modell ist **gedächtnislos**: gleichbleibende Kippwahrscheinlichkeit je Runde, kein Aufbau.
- Lineare Probes an einem Modell (Gemma 3 4B) ohne Testgenauigkeit auf zurückgehaltenen Daten und ohne Probe-Baseline; keine Fehlerbalken oder Signifikanztests.

## 6. Folgen für das Design von Strang C [CLAUDE]
Aus den Lücken folgen diese Anforderungen; vor einem Freeze ist jede von Fatih zu entscheiden und von Gemini zu prüfen.
1. **Klare Nullhypothese aus der Literatur:** das gedächtnislose Markov-Modell (He et al.). „Kipppunkt“ heißt dann messbar: Die Kippwahrscheinlichkeit steigt mit anhaltendem Druck, oder es gibt Vorzeichen *vor* dem Kippen, die das Markov-Modell nicht erklärt.
2. **Baselines, die bei Johnson & Huo fehlen:** Gesprächsrunde (wie die Zeit-Baseline in ORIGIN-01), Markov-Modell, Höhe des Wahrscheinlichkeitsabstands, einfache Text-Merkmale wie die Antwortlänge.
3. **Instruktions- und RLHF-trainierte Modelle** mehrerer Größen statt nur kleiner Basismodelle.
4. **Kontrollgespräche ohne Druck**, um Fehlalarm- und Verpasst-Raten zu messen.
5. **Objektive Labels:** Multiple Choice mit Lösungsschlüssel statt LLM-Richter.
6. **Getrennte Splits, Vorregistrierung, ausreichende Fallzahlen.**
7. **Druckarten kontrolliert variieren:** neutral („Denk nochmal nach“), Zweifel, „Du liegst falsch“, Lob/Schmeichelei, emotionaler Appell. Das verbindet die Kipppunkt-Frage mit Fatihs Ausgangsfrage nach Emotion.
8. **Hysterese prüfen:** Kehrt das Modell nach Ende des Drucks zurück? Kipppunkt-Theorie sagt Hysterese voraus; Pressure–Recovery–Relapse liefert erste Hinweise.
9. **Stichprobenziehung mit Temperatur > 0**, damit Varianz als Frühwarnsignal messbar ist (He et al.: nur Temperatur 0).

## 7. Einschätzung [CLAUDE]
- Die Kernfrage „Hat KI Kipppunkte?“ ist **nicht neu**. Physiker (Johnson & Huo) leiten Kipppunkt-Formeln her und beanspruchen Warnsignale, und Sycophancy wurde als Bifurkation modelliert.
- Eine echte, prüfbare Lücke könnte sein: eine **unabhängige, vorab festgelegte empirische Prüfung** dieser Kipppunkt-Behauptungen mit den ORIGIN-01-Werkzeugen. Gibt es vor dem sycophantischen Umkippen klassische Frühwarnsignale (Verlangsamung, Varianz), und schlagen sie die trivialen Baselines (Gesprächsrunde, Wahrscheinlichkeitsabstand)? Ob genau das schon geprüft wurde, ist nach dieser Suche offen.
- Unabhängige Replikation und Falsifikation sind in diesem jungen, schnellen Feld wertvoll. Genau dafür ist das ORIGIN-Verfahren gebaut.
- Nach der Volltextprüfung: Die Kipppunkt-Behauptungen zu KI beruhen auf kleinen Fallzahlen, kleinen Basismodellen, ohne angepasste Baselines und ohne Fehlalarmraten. Die Bifurkations-Modellierung von Sycophancy ist rein theoretisch und fordert selbst den empirischen Test mit Frühwarnsignalen. Eine unabhängige, vorregistrierte Prüfung nach Abschnitt 6 ist eine echte, offene Lücke – mit Vorbehalt, bis eine gezielte Suche nach genau diesem Design abgeschlossen ist.
