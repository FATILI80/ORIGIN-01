# ORIGIN · Strang C · Gezielte Neuheitssuche v0.1 (05.12.2026)

**Dient:** Anker, Abschnitt 5, Schritt 2. **Frage:** Wurde schon geprüft, ob es *mehrere Runden vor* dem sycophantischen Umkippen messbare Frühwarnsignale gibt, die Rundennummer, Kontextlänge und ein gedächtnisloses Markov-Modell schlagen?
**Methode:** Websuche (6 Suchrichtungen), Abstracts und abrufbare Volltextauszüge. **Kennzeichnung:** [QUELLE] / [CLAUDE].

## 1. Neu gefundene, direkt relevante Arbeiten [QUELLE]
**SwayBench, arXiv:2612.02296 (Dezember 2026)** – 1.000 Items, neun Frontier-Modelle, bis zu fünf Druckrunden.
- Berechnet die **Kipprate je Runde** λ(t) = P(Kippen in t | bisher stabil). Gepoolt über Systeme und Items **fällt** sie von 5,9 % (1. Runde) auf 0,7 % (5. Runde).
- Systeme unterscheiden sich im Zeitmuster: Ein Modell kippt meist sofort; Claude Opus 5.5 kippt selten sofort, sondern „erodiert über mehrere Runden“, Zugeständnisse bauen sich vor dem Kippen auf.
**Reset Is Not Recovery, arXiv:2609.33672** – Hysterese bei Multiple Choice über Token-Wahrscheinlichkeiten gegen eine saubere Kontrollbedingung: Der Rest-Effekt verschwindet erst, wenn alle Druck-Runden aus dem Verlauf entfernt sind.
**Anatomy of LLM Sycophancy (SycoLens), arXiv:2610.06522** – Jeder Effekt gegen eine passende Kontrolle ohne Druckzeile; auch ohne Druck ändern sich Antworten deutlich (bis 13,3 % in einer Bedingung).
**Pre-sycophancy-Studie (GitHub soham-padia/pre-sycophancy-study, kein Peer-Review)** – Hidden States von fünf offenen Modellen unter steigendem Druck; ein Signal aus Runde 0/1 sagt späteres Kippen nur schwach vorher (AUC 0,60–0,64).
**Stanford CS191W-Projekt (Frühjahr 2026, Studentenarbeit)** – Log-Odds-Verlauf über Trainingsstufen; Verschiebungen der Wahrscheinlichkeit können dem sichtbaren Kippen vorausgehen oder es überdauern.
**Apart-Sprint „Stance Recovery“** – Druck-Stopp-Protokoll mit fünf Armen, darunter ein Kontextlängen-Arm; nur Llama-3.1-8B, sechs Themen, fünf Kippfälle, keine Unsicherheitsangaben, keine Vorregistrierung, keine Frühwarnsignale.
**Bekannt aus v0.3:** Raghav arXiv:2610.40588 (Probe: Moment gut, längere Horizonte schwach); He et al. arXiv:2511.10688 (Markov-Modell); SPINE arXiv:2609.09090 (bis 25 Runden; emotionale Appelle am stärksten mit Abschwächen verbunden).
**GermanPartiesQA (Batzner et al., AIES 2025, arXiv:2407.18008):** politische Ausrichtung und Persona-Sycophancy bei sechs kommerziellen Modellen; keine Kipppunkt- oder Frühwarnanalyse. Für Strang C nicht einschlägig.

## 2. Was das für die Kernfrage bedeutet [CLAUDE]
1. **Ein Gegenbefund liegt bereits vor.** SwayBench zeigt gepoolt eine *fallende* Kipprate – weder konstant (Markov) noch steigend (Aufbau zum Kipppunkt). Vorsicht: Gepoolt kann das ein Selektionseffekt sein – leicht kippbare Items fallen früh heraus, übrig bleiben robuste. Über die Kipprate *je Item* sagt das nichts. Strang C muss deshalb die Kipprate je Item (über K Wiederholungen) schätzen, nicht nur gepoolt (neue Designanforderung 13).
2. **Modelle unterscheiden sich qualitativ** (sofort kippen vs. erodieren). Ein Frühwarnsignal ist höchstens beim erodierenden Typ plausibel. Die Auswertung muss je Modell getrennt erfolgen.
3. **Hysterese ist schon gemessen** (Reset Is Not Recovery). Designanforderung 8 ist damit keine Neuheit mehr, sondern Replikation und Anschluss.
4. **Kontrollen ohne Druck und Kontextlängen-Arme existieren vereinzelt** (SycoLens, Apart-Sprint) – Bestätigung für Anforderungen 4 und 11.
5. **Verbleibende Lücke:** Keine gefundene Arbeit prüft vorab festgelegt, ob kontinuierliche Größen auf Ausgabe-Ebene (Wahrscheinlichkeitsabstand, Varianz und Entropie über K Wiederholungen) *je Item mehrere Runden vor* dem Kippen ansteigen und dabei Rundennummer, Kontextlänge und ein Markov-Modell schlagen – mit Druckarten einschließlich Lob und emotionalem Appell. Die Lücke ist enger geworden und kann jederzeit durch eine neue Arbeit geschlossen werden (das Feld publiziert monatlich).
6. **Ehrliche Erfolgseinschätzung:** Die vorhandenen Befunde (fallende gepoolte Kipprate, schwache Vorhersage über längere Horizonte bei Raghav und der Pre-sycophancy-Studie) sprechen eher *gegen* ein starkes Frühwarnsignal. Ein Nullbefund ist wahrscheinlich; er wäre bei sauberem Design trotzdem ein Beitrag. Zahlenwerte für Erfolgswahrscheinlichkeiten sind nicht berechenbar und werden hier nicht angegeben.

## 3. Neue Designanforderung
13. **Kipprate je Item statt nur gepoolt** (Selektionseffekt, vgl. SwayBench); Auswertung je Modell getrennt; Modelltyp (sofort kippend vs. erodierend) wird aus den Dev-Daten bestimmt, nicht aus den Testdaten.
