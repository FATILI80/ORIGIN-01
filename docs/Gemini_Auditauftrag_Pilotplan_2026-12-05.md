# Auditauftrag an Gemini · Strang C Pilotplan v0.1 · 05.12.2026

**Von:** Fatih · **Erstellt durch:** Claude · **Unterlage:** `docs/StrangC_Pilotplan_v0.1.md` (Drive: StrangC_Pilotplan_v0.1_ORIGIN)
**Hintergrund:** Nach deiner Freigabe hat Fatih entschieden, Strang C mit einem explorativen Machbarkeits-Pilot mit vorab eingefrorener Abbruchschwelle zu beginnen (Grund: kein Großaufwand ohne Hinweis auf ein Signal). Die Neuheitssuche (`docs/StrangC_Neuheitssuche_v0.1.md`) fand SwayBench (arXiv:2612.02296) mit gepoolt fallender Kipprate; daraus Anforderung 13.

**Entschieden von Fatih:** Abbruchschwelle wie Abschnitt 7; 200 Fragen; zwei Modellgrößen (ca. 7–8 und 14–16 Mrd. Parameter); Lauf lokal auf dem Prozessor (i5-1335U, 32 GB RAM, keine Grafikkarte).
**Noch offen (Vorschläge Claude):** Qwen3 8B/14B; MMLU-Redux 2.0 (nur fehlerfreie Fragen).

## Prüffragen
1. Misst der Plan, was die Pilotfrage verlangt (plötzlich vs. schleichend; Signal besser als Runde, Kontextlänge, Markov)?
2. Ist der Abstand m_t als Indikator zirkulär, weil Kippen als m_t < 0 definiert ist? Reicht der Vergleich gegen die Baselines (Abschnitt 9), oder braucht es eine zusätzliche Baseline „aktueller Abstand allein“ gegen „Trend des Abstands“?
3. Ist die Abbruchschwelle sinnvoll (0,05 AUC, untere 95-%-Grenze > 0, beide Größen)? Ist sie bei 200 Fragen statistisch erreichbar, oder droht ein falscher Stopp mangels Fallzahl?
4. Temperatur 0 im Verlauf statt K Wiederholungen (Abschnitt 9): zulässige Vereinfachung für einen Pilot?
5. Sind die Arme a–d und die Druckarten ausreichend, um den Zeit- und Längen-Confounder (B-08) auszuschließen?
6. Fehlt etwas, das vor dem Freeze festgelegt werden muss (Leckage zwischen Pilot- und zurückgelegten Fragen, Prompt-Vorlagen, Kipp-Definition)?

## Antwortform
Befunde nummeriert, blockierend / nicht blockierend, belegt / hypothetisch / ungeklärt. Am Ende: Freigabe ja/nein für Geschwindigkeitsmessung und Code.
