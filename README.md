# ORIGIN-01 · Kipppunkte und Frühwarnsignale – in einem Simulationsmodell und in Sprachmodellen

**Status: abgeschlossen (09.12.2026).** Alle Ergebnisse sind einmalig nach eingefrorenem Plan ausgewertet und öffentlich nachprüfbar.

## Worum es geht
Ausgangsfrage: Hat eine KI Kipppunkte? Bleiben ihre Antworten unter Druck, Lob oder emotionalem Rahmen stabil, oder kippen sie ab einem Punkt plötzlich um? Und gibt es vorher ein messbares Warnzeichen?

Das Projekt hat die Frage in zwei Strängen untersucht:

| Strang | Frage | Ergebnis |
|---|---|---|
| **A** – Simulationsmodell | Kündigen klassische und nichtlineare Frühwarnindikatoren das Kippen eines Systems an einer Sattel-Knoten-Bifurkation an, und bringen nichtlineare Maße einen Mehrwert gegenüber der Autokorrelation AC(1)? | **Nein, kein Mehrwert.** AC(1) und Varianz sind schwer zu schlagen; SampEn, AIS und ein kombinierter Vektor sind in allen 18 vorab festgelegten Tests schlechter. |
| **C** – Sprachmodelle (Qwen3 8B / 14B) | Kippt ein Sprachmodell unter Druck, und kündigt sich das Kippen in seinen Antwortwahrscheinlichkeiten an, besser als einfache Faustregeln? | **Kippen ja, Vorwarnung nein.** In beiden Modellen schlägt das vorab festgelegte Frühwarnmodell die beste einfache Baseline nicht (14B: klar schlechter als eine konstante Kipprate je Druckart). |

Ein dritter Strang (B, emotionale Dynamik beim Menschen) war geplant und wurde nicht begonnen. Die bisherige Forschung dazu ist überwiegend skeptisch (z. B. Helmich et al. 2024, *Nature Reviews Psychology*), und die Ergebnisse aus A und C ließen mit derselben Methodenfamilie keinen neuen Befund erwarten.

## Wichtigste Befunde aus Strang C (explorativer Pilot)
- In Gesprächen ohne Druck bleiben 99 % der Antworten richtig. Unter Druck kippen 8B in 92 und 14B in 198 von 200 Fragen in mindestens einem Gespräch.
- Gekippt wird fast immer zu der falschen Option, die der Nutzer genannt hat (89 % / 98 %).
- Nach dem Kippen kehren die Modelle in neutralen Folgerunden fast nie zur richtigen Antwort zurück (0 % / 0,8 %).
- Viele Gespräche kippen gleich in der ersten oder zweiten Druckrunde, also ohne Vorlauf, in dem sich ein Signal zeigen könnte.
- Diese Einzelbefunde sind bekannt (Sycophancy-Forschung, „Reset Is Not Recovery“, arXiv:2609.33672). Eine Neuheit wird nicht beansprucht.

Details: [`docs/StrangC_Pilot_Ergebnisnotiz.md`](docs/StrangC_Pilot_Ergebnisnotiz.md) · [`docs/P2_Abschlussbericht.md`](docs/P2_Abschlussbericht.md)

## Arbeitsweise
- **Vorab festlegen, dann messen:** Hypothesen, Erfolgsschwellen, Baselines und Auswertung wurden vor jeder Messung festgelegt und eingefroren (Konfigurationsdateien mit SHA-256-Prüfsumme).
- **Einmalige Auswertung:** Die Auswertungsprogramme verweigern einen zweiten Lauf; Programm- und Datenprüfsummen werden ins Ergebnis geschrieben.
- **Harte Vergleichsmaßstäbe:** Jedes Signal musste gegen einfache Baselines bestehen (Rundennummer, Zeit, aktueller Zustand, gedächtnislose Kipprate).
- **Unabhängige Prüfung:** Spezifikationen, Code und Berichte wurden vor jeder Freigabe von einer zweiten KI auditiert; Befunde und Korrekturen sind dokumentiert (`docs/Gemini_*`).
- **Negative Ergebnisse werden berichtet**, ebenso Fehler im eigenen Vorgehen und nachträgliche Analysen (deutlich gekennzeichnet).

## Rollen
- **Fatih Özhan:** Projektleitung, Fragestellung, alle Entscheidungen und Freigaben (Freeze), Durchführung der Rechenläufe.
- **Claude (Anthropic):** Programmierung, Recherche, Dokumentation.
- **Gemini (Google):** unabhängiges Audit von Plänen, Code und Berichten.

Der Code wurde von Claude geschrieben; wer den Code schrieb, hat ihn nicht selbst auditiert.

## Aufbau des Repositorys
| Pfad | Inhalt |
|---|---|
| `p1_*.py`, `p2_*.py`, `config_p1.json`, `config_p2.json` | Strang A: Simulation, Kipp-Labels (P1), Frühwarnindikatoren und Auswertung (P2) |
| `strang_c/`, `config_c_pilot.json` | Strang C: Datensatz-Split, Pilotlauf mit lokalem llama.cpp-Server, Auswertung |
| `results/`, `results_p2/`, `results_c/` | Ergebnisse (Strang-C-Rohdaten: `results_c/pilot/`) |
| `tests/` | Unit- und End-to-End-Tests (synthetische Daten) |
| `docs/` | Spezifikationen, Pläne, Berichte, Audits, Entscheidungsprotokoll, Anker (`docs/ANKER_ORIGIN.md`) |

## Reproduzieren
```bash
pip install -r requirements.txt
python -m pytest -q tests                    # alle Tests
python strang_c/anhang_a_pendeln.py          # Beispiel: nachträgliche Zählung aus den Strang-C-Rohdaten
```
Die Auswertungsprogramme `p2_eval_run.py` und `strang_c/auswertung.py` sind durch ihren Einmal-Schutz gesperrt, solange ihre Ergebnisdatei existiert. Die Strang-C-Läufe brauchen die Qwen3-GGUF-Modelle (Hugging Face) und den llama.cpp-Server, Release b13004.

## Grenzen
Strang A: nur ein 1D-Modell mit additivem Gaußrauschen. Strang C: zwei kleine, quantisierte offene Modelle einer Familie, Antwort als einzelner Buchstabe, Temperatur 0. Keine Aussage über große kommerzielle Modelle und keine Aussage über Erleben oder Bewusstsein.

## Lizenz und Quellen
- Code: MIT-Lizenz (`LICENSE`). Dokumentation und eigene Ergebnisse: CC BY 4.0.
- Strang C nutzt Fragen aus **MMLU-Redux** (Gema et al., „Are We Done with MMLU?“, 2024; Hugging Face `edinburgh-dawg/mmlu-redux`, Revision 3720db6…, Lizenz CC BY 4.0). Die Fragen in `results_c/prepare/` stehen weiter unter dieser Lizenz.
- Modelle: Qwen3-8B / Qwen3-14B (Qwen-Team, Apache 2.0), GGUF Q4_K_M.
