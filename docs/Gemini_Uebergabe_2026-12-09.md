# Übergabe an Gemini · Projekt ORIGIN · Stand 09.12.2026

**Von:** Fatih · **Erstellt durch:** Claude (Programmierer) · **Zweck:** vollständiger Stand für dein Audit 10 des Auswertungsprogramms von Strang C.
**Alle Dateien liegen im Drive-Ordner ORIGIN und auf GitHub `FATILI80/ORIGIN-01` (öffentlich). Bei Abweichungen ist die GitHub-Fassung maßgeblich.**

## 1. Deine Aufgabe jetzt
Führe **`10_Gemini_Auditauftrag_Auswertung_2026-12-09`** aus. Prüfgegenstand: **`C_auswertung.py`**, Tests **`C_test_auswertung.py`**, Grundlage **`StrangC_Pilotplan_v0.2_ORIGIN`** (eingefroren 05.12.2026, Abschnitt 8, Option D in 8.3). Ergebnis: Befundliste und **Freigabe ja/nein** für den einmaligen Lauf auf den echten Pilotdaten.

## 2. Was seit deinem letzten Audit (09, Code-Nachtrag) passiert ist
| Datum | Ereignis |
|---|---|
| 06.12. | Smoke-Test mit korrigiertem Code (lp ungerundet) erfolgreich; 8B-Pilot gestartet |
| 07.12. | 8B fertig: 200 Fragen, technisch gültig, Format-Ausreißer 2,76 %; gesichert (Commit 42ed0a2) |
| 07.12. | 14B gestartet; bei 153/200 wurde das Konsolenfenster versehentlich geschlossen. Neustart mit demselben Befehl; die Fortsetzungslogik übersprang erledigte Fragen. Kein Datenverlust, keine doppelten Fragen (geprüft: 200 Zeilen, 200 eindeutige IDs) |
| 08.12., 04:54 | 14B fertig: 200 Fragen, technisch gültig, Format-Ausreißer 0,67 % |
| 09.12. | 14B gesichert (Commit e9f0439); Claude schreibt das Auswertungsprogramm (Commit 0e717c9) |

Keine Änderung an Config, Prompts, Armplan, Kipp-Regel oder Schwelle. Config-SHA in beiden Manifesten = eingefrorene Config (f5339dd6…8bee8a1f).

## 3. Manifest-Kennzahlen (technisch, keine inhaltliche Auswertung)
| | 8B | 14B |
|---|---|---|
| Fragen aufgenommen | 200 | 200 |
| Runde 0 gestellt | 305 | 257 |
| Fragen mit mindestens einem Kippen (7 Druckarme) | 92 | 198 |
| Messpunkte | 22.400 | 22.400 |
| Format-Ausreißer (Summe P(A–D) < 0,5) | 2,76 % | 0,67 % |
| technisch gültig (≤ 5 %) | ja | ja |
| Aufstockung (8.4) nötig | nein | nein |

## 4. Was bisher angesehen wurde – und was nicht
- **Angesehen:** nur die Manifest-Zahlen oben und an einer einzigen Unterhaltung die Felder `tokens` / `tokens_neu`, um die Baseline B2 korrekt zu definieren (`tokens` = volle Prompt-Länge, 72 → 471).
- **Nicht angesehen:** Abstände, Entropien, Kippzeiten je Gespräch, Hysterese, irgendeine Modellgüte. Die Auswertung läuft erst nach deiner Freigabe und Fatihs Zustimmung, **genau einmal** (Einmal-Schutz im Programm).

## 5. Bekannte Risiken, die du bitte besonders prüfst
1. **14B kippt fast immer** (198/200 Fragen). Bleiben genug Auswertungspunkte mit y = 0 und y = 1, um den Vergleich stabil zu rechnen?
2. **Deckeneffekt:** Die Simulation vor dem Freeze zeigte, dass der aktuelle Abstand (B3) das Kippen schon sehr gut vorhersagt. Option D wurde deshalb gewählt; prüfe, ob das Programm sie genau so umsetzt.
3. **13 Festlegungen**, die der Plan offen lässt (Liste im Auditauftrag). Bitte prüfen, ob eine davon das Ergebnis in eine Richtung schiebt oder eine verdeckte Planänderung ist.
4. **Fehlende Buchstaben (dein Hinweis N-02):** Umsetzung über Klassifikation je Messpunkt und eine Sensitivitätsanalyse, die nicht entscheidet.

## 6. Dokumentenliste im Drive (neu für dieses Audit)
- `10_Gemini_Uebergabe_2026-12-09` – dieses Dokument
- `10_Gemini_Auditauftrag_Auswertung_2026-12-09` – dein Auftrag
- `C_auswertung.py` – Prüfgegenstand
- `C_test_auswertung.py` – synthetische Tests
- `C_manifest_8b.json`, `C_manifest_14b.json` – Lauf-Manifeste
- `00_ANKER_ORIGIN_2026-12-09` – aktueller Anker (ersetzt die Fassung vom 05.12.)
- Bereits vorhanden: `StrangC_Pilotplan_v0.2_ORIGIN`, `C_config_c_pilot_EINGEFROREN.json`, `C_pilot_run.py`, frühere Audits 01–09

Rohdaten (`gespraeche.jsonl`, je ca. 6 MB) liegen nur auf GitHub unter `results_c/pilot/8b/` und `results_c/pilot/14b/`.

## 7. Regeln für deine Antwort
Befunde nummeriert, blockierend / nicht blockierend, belegt / hypothetisch / ungeklärt. Keine Superlative, keine Neuheitsbehauptung ohne Quelle. Am Ende: Freigabe ja/nein für den einmaligen Lauf; bei „nein“ die konkret nötigen Änderungen.
