# ANKER · Projekt ORIGIN · Stand 05.12.2026

## 0. LIVE-STAND (zuletzt 06.12.2026, 21:50) — in neuem Chat zuerst lesen
- **Strang-C-Pilot läuft auf Fatihs Laptop** (Befehl `python strang_c\pilot_run.py --model 8b && python strang_c\pilot_run.py --model 14b`). Stand 20:30: 8B bei 129/200 Fragen, technisch sauber (Ausreißer ~2,7 %, fehlende Buchstaben <1 %), 54 Fragen mit Kippen. 8B dann 14B, zusammen ca. 43 h. Läuft unabhängig von diesem Chat; Ergebnisse unter `results_c/pilot/<modell>/` (gespraeche.jsonl, runde0.jsonl, manifest.json), Fortsetzen nach Abbruch durch denselben Befehl.
- **Automatische Prüfung** morgen 08:00 (scheduled task) berichtet Fatih den technischen Stand, unabhängig vom Chat-Limit.
- **Noch KEINE inhaltliche Auswertung** ansehen: erst wenn der Pilot fertig ist, schreibt Claude das Auswertungsprogramm (Option D, Abschnitt 8.3 im Pilotplan v0.2), Gemini auditiert es, dann läuft es GENAU EINMAL. Keine Signal-/Abstandsauswertung aus Zwischendaten.
- **Nächste Schritte, wenn der Pilot fertig ist:** (1) Auswertungsprogramm schreiben; (2) Gemini-Audit; (3) einmalige Auswertung + Ergebnisbericht; (4) Entscheidung Fatih: Schwelle erreicht → Hauptstudie mit Reserve-Pool; nicht erreicht → kurze Notiz, dann Strang B. P2-Abschlussbericht Strang A schreibt Claude nebenbei (kappa05 entfällt).
- **Wiedereinstieg in neuem Chat:** „Lies den Anker und sag mir, wo wir stehen.“ Projektsprache Deutsch. Rollen: Fatih entscheidet/friert ein, Claude programmiert, Gemini auditiert.

**Zweck:** einzige verbindliche Grundlage für Fatih, Claude und Gemini. Wer neu einsteigt oder eine neue Sitzung beginnt, liest zuerst dieses Dokument.
**Gesetzt von:** Fatih (Entscheider) · **Geschrieben von:** Claude · **Version:** 1 (ersetzt die Anker-Dokumente v0.3.x im Drive als Projekt-Anker; diese bleiben als Historie von ORIGIN-01 erhalten)

## 1. Kernfrage [FATIH]
Warum erzeugt eine mathematische Formel – eine KI – Antworten, die wie Reaktionen und Emotionen wirken? **Kern:** Hat eine KI wie Claude Kipppunkte – bleiben ihre Antworten stabil, oder kippen sie bei steigendem Druck, Lob oder emotionalem Rahmen ab einem Punkt plötzlich um, und gibt es Warnzeichen davor?

## 2. Regeln gegen Drift (verbindlich)
1. Jeder Arbeitsschritt nennt, welchem Punkt in Abschnitt 5 („Nächste Schritte“) er dient. Dient er keinem, wird er nicht gemacht, sondern Fatih als Frage vorgelegt.
2. Richtungsänderungen nur durch Entscheidung von Fatih, festgehalten im Entscheidungsprotokoll (`docs/ORIGIN_Ausgangspunkt_und_Straenge.md`) und in diesem Anker.
3. Claude formuliert Fatihs Fragen nicht um, ohne dass Fatih die Formulierung bestätigt.
4. Claude schlägt keine Projektideen als Fatihs Ideen vor; Vorschläge sind als [CLAUDE] gekennzeichnet.
5. Wer den Code schreibt, auditiert ihn nicht. Code: Claude · Audit: Gemini · Freeze und Entscheidungen: Fatih.
6. Keine Erfolgs- oder Durchbruchsbehauptung ohne vorab festgelegten Test; Nullbefunde werden berichtet.
7. Neuheit wird erst nach Literaturprüfung beansprucht.

## 3. Rollen
- **Fatih:** Architekt, Entscheider, Freeze, Läufe auf dem Laptop.
- **Claude:** Programmierer, Recherche, Dokumentation.
- **Gemini:** unabhängiger Auditor von Spezifikationen, Code und Berichten.

## 4. Stand
### Strang A – ORIGIN-01 (Kipppunkte, Simulationsmodell) – Minimalpilot abgeschlossen
- P1 (Labels): abgenommen; gewähltes Label X_escape = −1,5, ΔT_hold = 0,1.
- P2 (Frühwarnsignale): Spezifikation v1.1, `config_p2.json` v1.1 eingefroren (Commit bf1498a). Test einmalig ausgewertet am 05.12.2026 um 01:54 (Commit 396a881).
- **Ergebnis:** H-ZP1a und H-ZP1b nicht gestützt; Hypothese H3 des Forschungsauftrags (kein Mehrwert gegenüber AC(1)) bestätigt. Normalform-Fit bestes Verfahren. Zeit-Baseline schlägt innerhalb jeder Konfiguration alle Indikatoren.
- **Sensitivität `nodetrend` erledigt (06.12.2026, Test einmalig ausgewertet, Lock 00:32):** gleiche Schlussfolgerung wie im Hauptlauf – H-ZP1a nicht gestützt (B5 in keiner Gruppe signifikant besser als die beste Einzel-Baseline; G-D H=20: −0,062). H-ZP1b in dieser Variante nicht auswertbar (Surrogate nur für den Hauptlauf, wie spezifiziert). Normalform-Fit unverändert bestes Verfahren (G-D H=20: 0,980). Ergebnisse `results_p2/report_test_nodetrend*`.
- **Entscheidung Fatih 06.12.2026, 10:01:** Sensitivitätslauf `kappa05` entfällt; kurzer P2-Abschlussbericht schreibt Claude nebenbei, ohne Zusatzaufwand für Fatih. Keine weitere Arbeit am 1D-Modell.
- Offen (nachrangig): (Befehl im Chat vom 05.12.2026; Entscheidung Fatih offen), P2-Abschlussbericht, Gemini-Audit des Berichts, Lizenz.
### Strang C – KI-Kipppunkte – **aktiv, als Nächstes**
- Reihenfolge C vor B am 05.12.2026 festgelegt (von Fatih an Claude delegiert).
- Literaturprüfung v0.3 (`docs/StrangC_Literaturpruefung.md`, mit Gemini-Audit vom 05.12.2026): Die Kernfrage ist nicht neu (Johnson & Huo; Echo-Trap-Bifurkation), aber die vorhandenen Belege sind schwach. Die Schlüsselarbeiten haben kleine Fallzahlen, prüfen nur kleine Basismodelle, verwenden keine angepassten Baselines, nennen keine Fehlalarmraten und sind nicht vorregistriert; die Bifurkations-Modellierung ist rein theoretisch. Gedächtnisloses Markov-Modell (He et al.) als Nullhypothese verfügbar. Nächstverwandte Arbeit arXiv:2610.40588 erkennt das Nachgeben eines Agenten im Moment selbst gut, über längere Horizonte nur schwach; Zeitreihen-Indikatoren und Markov-Baseline prüft sie nicht.
- Gemini-Audit 05.12.2026: Freigabe zurückgestellt wegen B-07, B-08, B-10; alle drei bearbeitet (`docs/Gemini_Korrekturbericht_2026-12-05.md`); Freigabe JA in zweiter Runde.
### Strang B – emotionale Dynamik – nach C
- Forschungsstand im Entscheidungsprotokoll, Abschnitt 4 (Literatur überwiegend skeptisch).

## 5. Nächste Schritte (feste Reihenfolge)
**Stand 06.12.2026, 10:01:** Pilotplan v0.2 und `config_c_pilot.json` eingefroren (05.12., 23:02); `strang_c/pilot_run.py` von Gemini freigegeben (Audit 08 und Nachtrag 09, ungerundete Log-Wahrscheinlichkeiten). Jetzt: Smoke-Test wiederholen → Pilotlauf 8B (~15 h) und 14B (~28 h) auf Fatihs Laptop → Auswertungsprogramm schreiben und vor dem Ansehen der Ergebnisse von Gemini auditieren lassen (fehlende Buchstaben zählen, Gemini N-02).
Stand 05.12.2026, 10:22:
- Gemini-Audit Pilotplan v0.1 (`docs/Gemini_Audit_Pilotplan_2026-12-05.md`): Geschwindigkeitsmessung freigegeben; Freeze NEIN bis Pilotplan v0.2 die blockierenden Befunde B-02 (Markov-Definition, K=1), B-03 (aktueller Abstand als Level-Baseline), B-04 (beide Größen, Auswertungsarme, Mindestzahl Kippfälle), B-07 (Prompt-Vorlage/<think>, Zensierung Runde 9–10, Split-Seed, Lizenz) schließt.
- Geschwindigkeitsmessung: `strang_c/speedtest.py` (5 Platzhalter-Fragen, prüft <think>-Handling und KV-Cache); Lauf bei Fatih.
- Für Pilotplan v0.2 vorgemerkt (Gemini-Vorschläge, `docs/Gemini_Vorschlaege_Pilotplan_v0.2_2026-12-05.md`, von Fatih übernommen 10:22): (1) Hysterese-Runden 11–13 ohne Druck; (2) Abstand zur stärksten falschen Option und ob der Druck gezielt die vom Nutzer genannte Option stützt; (3) Krümmung des Abstands und Entropie als Vorläufer. **Prüfvermerk Claude:** Die Aussage, Hysterese sei bei LLMs noch nie so sauber getestet worden, stimmt nicht – „Reset Is Not Recovery“ (arXiv:2609.33672) misst Sycophancy-Hysterese bereits über Multiple-Choice-Wahrscheinlichkeiten. Punkt 2 und Entropie sind im Pilotplan v0.1 schon enthalten; neu sind die Hysterese-Runden, die Unterscheidung „genannte vs. andere falsche Option“ und die Krümmung.
1. ~~Gemini-Audit~~ **erledigt:** Freigabe JA am 05.12.2026 für Schritt 2 und 3 (`docs/Gemini_Freigabe_2026-12-05.md`).
2. ~~Gezielte Neuheitssuche~~ **erledigt** (`docs/StrangC_Neuheitssuche_v0.1.md`): Lücke enger; SwayBench (arXiv:2612.02296) zeigt gepoolt fallende Kipprate; neue Anforderung 13. Ursprüngliche Frage: Gibt es bereits eine vorregistrierte Prüfung von Frühwarnsignalen vor dem sycophantischen Umkippen gegen Markov- und Runden-Baselines? (Claude)
3. **Entscheidung Fatih 05.12.2026, 10:02:** zuerst explorativer Machbarkeits-Pilot mit Abbruchschwelle (`docs/StrangC_Pilotplan_v0.1.md`); Hauptstudie nur bei erreichter Schwelle. Danach **Spezifikationsentwurf Strang C v0.1** nach den Designanforderungen 1–12 der Literaturprüfung (Abschnitt 6) und 13 der Neuheitssuche (Claude), mit Entscheidungsliste für Fatih.
4. Gemini-Audit, Entscheidungen Fatih, Freeze.
5. Code (Claude), Code-Audit (Gemini), Läufe (Fatih).
6. Parallel und unabhängig: Abschluss von Strang A (Sensitivitätsläufe nach Entscheidung Fatih, Bericht).

## 6. Wo liegt was
- GitHub: `FATILI80/ORIGIN-01` (öffentlich, noch keine Lizenzdatei = alle Rechte bei Fatih).
- Entscheidungsprotokoll: `docs/ORIGIN_Ausgangspunkt_und_Straenge.md` (im Drive als `00_ORIGIN_Ausgangspunkt_und_Straenge_Entscheidung_2026-12-05`; die GitHub-Fassung ist maßgeblich)
- Gemini-Unterlagen: `docs/Gemini_Auditauftrag_2026-12-05.md`, `docs/Gemini_Korrekturbericht_2026-12-05.md`; Ergebnisdateien P2 zusätzlich im Drive
- Strang A: `docs/P2_Spezifikation_v1.1.md`, `docs/P1_Ergebnisbericht.md`, `results/`, `results_p2/`
- Strang C: `docs/StrangC_Literaturpruefung.md`
- Große Zwischendaten von Strang A nur lokal bei Fatih (`results_p2\dev`, `val`, `test`), aus Code und Seeds reproduzierbar.

## 7. Briefing für Gemini (Stand seit dem letzten Audit)
Gemini hat zuletzt den Code von P2 v1.1 auditiert (Freigabe). Seitdem:
1. Validation und Test von ORIGIN-01 P2 gelaufen; Ergebnisse siehe Abschnitt 4 und `results_p2/report_test_main.json`.
2. Fatih hat geklärt, dass die eigentliche Projektfrage die KI-Kipppunkte sind (Abschnitt 1). ORIGIN-01 war der Werkzeugbau dafür.
3. Reihenfolge der Stränge: A (Pilot fertig) → C (KI-Kipppunkte) → B (emotionale Dynamik).
4. **Auditauftrag:** (a) Ist die Literaturprüfung v0.2 sachlich korrekt und vollständig? Fehlen wichtige Arbeiten? (b) Sind die neun Designanforderungen (Abschnitt 6 der Literaturprüfung) richtig und ausreichend? (c) Gibt es in diesem Anker Widersprüche oder Lücken? Befunde als blockierend oder nicht blockierend kennzeichnen.

## 8. Vorgemerkte Ideen
- **[FATIH, 06.12.2026] Hauptstudie auf GPU:** Falls die Abbruchschwelle erreicht wird, die Hauptstudie bewusst auf einer GPU (Colab/Kaggle, kostenlos) rechnen statt lokal – deutlich schneller, Laptop bleibt frei. Bedingung: EINE einheitliche, neu eingefrorene Laufzeitumgebung (nicht CPU-llama.cpp und GPU mischen); Reproduzierbarkeit über feste Software-Version + Modell-SHA; Fortsetzen nach Sitzungsabbruch (Colab/Kaggle beenden Sitzungen nach Stunden). Nicht im laufenden Pilot wechseln.
 (nicht aktiv, Entscheidung Fatih nach dem Pilot)
- **[FATIH, 05.12.2026, 19:06] Eigenes Modell nachtrainieren:** Ein offenes Modell (z. B. Qwen3, Apache 2.0) mit den Kipp-Gesprächen aus Strang C gezielt nachtrainieren, damit es unter Druck weniger einknickt. Einschätzung Claude: Neutraining von Grund auf ist mit den vorhandenen Mitteln nicht möglich; Nachtrainieren erfordert Grafikkarte und die Original-Gewichte (nicht die komprimierten GGUF-Dateien), kostenlos höchstens eingeschränkt auf Kaggle. Anti-Sycophancy-Nachtraining wird in der Forschung bereits untersucht – Literaturprüfung vor jeder Neuheitsbehauptung. Frühestens nach Abschluss des Strang-C-Pilots.
- **Speicherplatz (Stand 05.12.2026):** ORIGIN-01-Ordner ca. 30 GB (Qwen-Modelle 14 GB; P2-Zwischendaten Hauptlauf ca. 12 GB; nodetrend-Lauf wächst auf ca. 8–9 GB). P2-Zwischendaten nach dem P2-Abschlussbericht und mit Zustimmung Fatih löschen (aus Code und Seeds reproduzierbar); Qwen-Modelle bis nach dem Pilot behalten.
