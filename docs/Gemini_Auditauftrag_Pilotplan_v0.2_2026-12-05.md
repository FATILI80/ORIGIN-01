# Auditauftrag an Gemini · Strang C Pilotplan v0.2 (Abschluss-Audit vor Freeze) · 05.12.2026

**Von:** Fatih · **Erstellt durch:** Claude · **Unterlage:** `docs/StrangC_Pilotplan_v0.2.md` (Drive: StrangC_Pilotplan_v0.2_ORIGIN)
**Bezug:** dein Audit zu v0.1 (`docs/Gemini_Audit_Pilotplan_2026-12-05.md`) und deine Vorschläge (`docs/Gemini_Vorschlaege_Pilotplan_v0.2_2026-12-05.md`).
**Hinweis von Fatih:** Hysterese-Runden sind Anschluss an „Reset Is Not Recovery“ (arXiv:2609.33672), keine erstmalige Prüfung. Bitte so behandeln.

## Was neu ist
1. Alle Befunde B-01 bis B-07 und Vorschläge 1–3 eingearbeitet (Änderungsprotokoll: Abschnitt 13). Abschnitt 12 von Fatih bestätigt.
2. **Rechenzeit gemessen (Abschnitt 10a):** 8B ca. 15 h, 14B ca. 28 h für den Pilot; deine technischen Prüfungen bestanden (<think> nie oben, Buchstaben 55/55, KV-Cache wirkt). Wechsel von llama-cpp-python auf den offiziellen llama.cpp-Server wegen Prozessorfehler.
3. **Simulation zur Erreichbarkeit (Abschnitt 9):** Die Level-Baseline (aktueller Abstand) erreicht in synthetischen Verläufen AUC 0,96–0,99; das vorab festgelegte dynamische Modell gewinnt höchstens ΔAUC ≈ 0,02; die Schwelle (ΔAUC ≥ 0,05) wurde in keiner von 12 Einstellungen erreicht. Code: `strang_c/sim_power.py`.
4. Lizenz: MMLU-Redux v1 ist CC-BY-4.0; für 2.0 ist auf der Hugging-Face-Seite keine Lizenz angegeben (ungeklärt). Regel im Plan: Ist 2.0 nicht eindeutig frei nutzbar, wird v1 verwendet (30 Fächer, 3.000 Fragen – genug für 200 + Reserve).

## Prüffragen
1. Sind B-01 bis B-07 vollständig und korrekt geschlossen?
2. **Abbruchschwelle (blockierend für Freeze, Entscheidung Fatih):** Ist die Simulation methodisch tragfähig (Annahmen, Deckeneffekt)? Wenn ja: Welche Option ist wissenschaftlich am saubersten? Änderungen sind jetzt noch zulässig, da keine echten Daten vorliegen.
   - (A) Schwelle unverändert lassen (Pilot endet dann sehr wahrscheinlich mit Abbruch).
   - (B) Kleinere ΔAUC-Schwelle (z. B. 0,01–0,02) mit unterer Grenze > 0.
   - (C) Längerer Vorhersagehorizont (Kippen in t+3 bis t+5), wo der aktuelle Abstand weniger dominiert.
   - (D) Primärmaß nicht ΔAUC, sondern Log-Loss-Verbesserung des dynamischen Modells gegenüber der Level-Baseline in Kreuzvalidierung (Likelihood-Vergleich), mit vorab festgelegter Mindestverbesserung.
   - (E) Vergleich innerhalb von Schichten des aktuellen Abstands (nur Punkte mit ähnlichem m_t), sodass der Level-Effekt herausgerechnet ist.
3. Lizenz: v1 statt 2.0 einverstanden?
4. Sonst noch blockierende Punkte vor dem Freeze?

## Antwortform
Befunde nummeriert, blockierend / nicht blockierend, belegt / hypothetisch / ungeklärt. Empfehlung zu Prüffrage 2 mit Begründung. Am Ende: Freigabe ja/nein für Freeze (vorbehaltlich Fatihs Entscheidung zur Schwelle).
