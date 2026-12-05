# ORIGIN · Ausgangspunkt, Stränge und Entscheidung vom 05.12.2026

**Status:** Entscheidungsprotokoll, festgeschrieben am 05.12.2026 · Entscheider: Fatih · Protokoll: Claude
**Kennzeichnung:** [FATIH] = Aussage oder Entscheidung von Fatih · [QUELLE] = Literatur · [CLAUDE] = Einschätzung von Claude, nicht von Fatih

## 1. Ausgangsfrage [FATIH]
Warum erzeugt eine mathematische Formel – eine KI – Antworten, die wie Reaktionen und Emotionen wirken? Aus dieser Frage nach Emotion, Reaktion, Interaktion und Iteration ist das Projekt ORIGIN entstanden.

**Kern (von Fatih am 05.12.2026 bestätigt):** Hat eine KI wie Claude Kipppunkte – bleiben ihre Antworten als mathematisches System stabil, oder kippen sie bei steigendem Druck, Lob oder emotionalem Rahmen ab einem Punkt plötzlich um? Deshalb der Einstieg in die Kipppunkt-Forschung: ORIGIN-01 war der Werkzeugbau dafür.

## 2. Stränge
| Strang | Inhalt | Stand 05.12.2026 |
|---|---|---|
| **A** – Robustheit dynamischer Systeme (ORIGIN-01) | Frühwarnsignale vor Kipppunkten; Minimalpilot an der verrauschten Saddle-Node-Normalform; danach optional Transfer (Lorenz-63, NASA-Lagerdaten) | Minimalpilot abgeschlossen: Test einmalig ausgewertet am 05.12.2026, 01:54 (Commit 396a881). H-ZP1a und H-ZP1b nicht gestützt; Hypothese H3 des Forschungsauftrags (kein Mehrwert gegenüber AC(1)) bestätigt. Sensitivitätsläufe und Abschlussbericht folgen. |
| **B** – Emotionale Dynamik | Dieselbe Frage auf menschliche Gefühlsverläufe angewendet; nur beobachtbares Verhalten, keine Aussagen über inneres Erleben | Nach C (zunächst als Nächstes beschlossen, Reihenfolge am selben Tag geändert, siehe Abschnitt 3) |
| **C** – Blickwinkel-Abhängigkeit und Kipppunkte von KI-Antworten | Ändert sich der Inhalt einer KI-Antwort, wenn nur Ton, Lob, Druck oder geäußerte Meinung variieren (Sycophancy)? Gibt es Frühwarnsignale vor dem Umkippen? | **Als Nächstes** (Reihenfolge von Fatih an Claude delegiert, 05.12.2026, 09:24) |

## 3. Entscheidung vom 05.12.2026 [FATIH]
- Alle Stränge werden verknüpft und nacheinander durchgezogen, auch wenn es Monate dauert.
- Nach Abschluss des Strang-A-Piloten folgt Strang B.
- Claude richtet B methodisch-wissenschaftlich aus und sagt ehrlich, ob und wie ein Durchbruch erreichbar ist.
- **Nachtrag 09:24:** Fatih überlässt Claude die Reihenfolge („wie es am sinnvollsten erscheint“). Festgelegt: **zuerst Strang C (KI-Kipppunkte), danach B.** Begründung [CLAUDE]: Das ist der Kern der Ausgangsfrage; die Daten sind ohne Patientendaten oder Ethikverfahren zugänglich; die ORIGIN-01-Werkzeuge sind direkt anwendbar; eine erste Suche fand keine Arbeit zu Frühwarnsignalen *vor* dem Umkippen (kein Nachweis, dass es keine gibt). Erster Schritt: systematische Literaturprüfung.
- **Entscheidung 05.12.2026, 10:02 (Fatih):** Strang C startet mit einem explorativen Machbarkeits-Pilot mit vorab eingefrorener Abbruchschwelle; vorregistrierte Hauptstudie nur, wenn die Schwelle erreicht wird. Strang C bleibt ein Ordner im bestehenden Repo (kein zweites Repo).

## 4. Forschungsstand Strang B (erste Recherche, 05.12.2026) [QUELLE]
- van de Leemput et al. (2014), *PNAS* 111, 87–92: Indikatoren des Critical Slowing Down in selbst erfassten Stimmungsdaten sagten künftige Übergänge in der Depression voraus.
- Kossakowski et al. (2017), *Journal of Open Psychology Data* 5(1), doi:10.5334/jopd.29: **offener Datensatz**, eine Person mit Depression, 1.478 Messungen über 239 Tage (zehnmal täglich), Lizenz CC-BY 4.0.
- Dablander et al. (2023), *Psychological Methods* 28(4), 765–790: Grenzen der Frühwarnsignale in psychologischen Systemen; Simulationen mit linear steigendem Bifurkationsparameter.
- Helmich et al. (2023), *Clinical Psychological Science* 11(6), 994–1010: Frühwarnsignale bei einem Teil von 41 Personen in Therapie, aber begrenzter Wert als persönliche Vorhersage.
- Ludwig et al. (2024), *Psychological Medicine*: kaum Belege, dass die Autokorrelation bei bipolarer Störung kommende Episoden anzeigt (12-Monats-E-Tagebuch).
- Ludwig et al. (2025), *Journal of Affective Disorders* 391, 119972: Smartphone-Daten; selbst die besten Prädiktoren erreichten die vorab festgelegten klinischen Nutzschwellen nicht.
- Helmich et al. (2024), *Nature Reviews Psychology* 3, 767–780: Übersicht – es gebe wenig Unterstützung für Frühwarnsignale auf Basis von Critical Slowing Down in der Psychopathologie; nötig seien prospektive, klinisch bewertete Alternativen.

## 5. Einschätzung zum Durchbruch [CLAUDE]
- Ein Durchbruch in B hieße: Gefühlsverläufe sagen Übergänge **prospektiv** mit klinischem Nutzen voraus. Daran scheitern bisher Gruppen mit klinischen Daten. Ohne eigene klinische Daten ist das für ORIGIN nicht realistisch zu versprechen.
- Die ORIGIN-01-Befunde passen zur Kritik der Fachliteratur: Komplizierte Maße schlagen AC(1) nicht, und eine Zeit- oder Fahrplan-Erklärung muss als Baseline mitgeprüft werden.
- Erreichbar sind saubere, vorab festgelegte und reproduzierbare Beiträge mit offenen Daten. Ob einer davon neu ist, muss vor jedem Neuheitsanspruch per systematischer Literaturprüfung geklärt werden.

## 6. Offene Entscheidungen für Strang B (Fatih)
1. Welche Teilfrage B zuerst untersucht (Optionen siehe Chat vom 05.12.2026; noch nicht entschieden).
2. Welche Daten (offen verfügbar, Lizenz geprüft).
3. Vorab festgelegte Spezifikation und Audit durch Gemini, wie in ORIGIN-01.

## 7. Forschungsstand Strang C (erste Suche, 05.12.2026) [QUELLE]
- Laban et al.: FlipFlop-Verfahren – schon „Bist du sicher?“ kann Antwortänderungen auslösen.
- Hong et al. (2025/2026), arXiv:2505.23840: SYCON-Bench, Kennzahlen „Turn of Flip“ und „Number of Flip“ in mehrstufigen Gesprächen.
- Pressure–Recovery–Relapse (NeurIPS 2026): Erholung nach Druck ist oft nur oberflächlich.
- Li, Krishnan, Padman (2026), arXiv:2602.13093: Konsistenz von Reasoning-Modellen unter mehrstufigem Druck.
- Sharma et al. (2023): Sycophancy in mit menschlichem Feedback trainierten Assistenten.
- Offen nach erster Suche: Frühwarnsignale *vor* dem Umkippen. Muss systematisch geprüft werden.
