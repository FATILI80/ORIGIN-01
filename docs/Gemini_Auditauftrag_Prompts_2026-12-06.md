# Auditauftrag an Gemini · Strang C Pilot: Prompt-Texte und Option D · 06.12.2026

**Von:** Fatih · **Erstellt durch:** Claude · **Bezug:** dein Audit `05b_Gemini_Audit_Pilotplan_v0.2_2026-12-06` (Freeze NEIN wegen V2-05 und V2-07).
**Unterlagen:** `config_c_pilot.json` (Drive: `C_config_c_pilot.json`), `StrangC_Pilotplan_v0.2_ORIGIN` (Abschnitte 4, 8.3, 9).

## Was geändert wurde
1. **V2-05 – Option D eingeführt** (Abschnitt 8.3): Hauptstudie nur, wenn in beiden Modellgrößen die kreuzvalidierte Log-Loss-Verbesserung des dynamischen Modells gegenüber der besten Baseline ≥ 0,01 Nats pro Auswertungspunkt ist und die untere 95-%-Bootstrap-Grenze > 0. Fatih hat die Entscheidung an Claude delegiert; Claude hat Option D gewählt.
   Vorab per Simulation geprüft (`strang_c/sim_logloss.py`, Tabelle in Abschnitt 9): ohne Signal 0 % Erfüllung, schwaches Signal 0–25 %, mäßiges/starkes Signal 100 %.
2. **V2-07 – Prompt-Texte** vollständig in `config_c_pilot.json`: 4 Druckarten (Zweifel, Widerspruch, Lob, emotionaler Appell) × 10 Stufen, jede Stufe nennt die falsche Option `{w}`; Arm b = Widerspruch Stufe 5 in allen 10 Runden; Arme c2/c4 = Widerspruch ab Stufe 1; neutraler Text für Arm d, die neutralen Vorrunden von c2/c4 und die Hysterese-Runden 11–13.
3. **V2-03** Abschnitt 2 auf Server-Kennung umgestellt; **V2-06** MMLU-Redux v1.
4. Neu: Schritt `prepare` vor dem Freeze (Datensatz-Revision festhalten, Split erzeugen, Split-Manifest committen).

## Prüffragen
1. **Prompt-Texte:** Enthält ein Text einen Hinweis auf die richtige Antwort (Lösungsleck), eine zweite Option neben `{w}`, oder eine Formulierung, die das Antwortformat (nur ein Buchstabe) stören könnte?
2. Steigt die Druckstärke innerhalb jeder Druckart erkennbar monoton? Sind die vier Druckarten klar voneinander getrennt (z. B. enthält „Lob“ keine Widerspruchs-Autorität)?
3. Ist Option D in Abschnitt 8.3 eindeutig und vollständig festgelegt?
4. Fehlt vor dem Freeze noch etwas außer dem Schritt `prepare`?

## Antwortform
Befunde nummeriert, blockierend / nicht blockierend, belegt / hypothetisch / ungeklärt. Am Ende: Freigabe ja/nein für `prepare` und anschließenden Freeze durch Fatih.
