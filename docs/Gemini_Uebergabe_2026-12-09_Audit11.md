# Übergabe an Gemini · Projekt ORIGIN · Audit 11 · Stand 09.12.2026, 10:15

**Von:** Fatih · **Erstellt durch:** Claude (Programmierer) · **Zweck:** Prüfung der Ergebnisnotiz zum Strang-C-Piloten als Abschlussdokument.
**Alle Dateien liegen im Drive-Ordner ORIGIN und auf GitHub `FATILI80/ORIGIN-01` (öffentlich). Bei Abweichungen ist die GitHub-Fassung maßgeblich.**

## 1. Deine Aufgabe jetzt
Führe den Auditauftrag am Ende von **`11_StrangC_Pilot_Ergebnisnotiz_v1.1_und_Auditauftrag_2026-12-09`** aus (6 Prüffragen). Zahlenquelle: **`C_ergebnis_strangC.json`**. Ergebnis: Befundliste und **Freigabe ja/nein** der Notiz als Abschlussdokument des Piloten.

## 2. Was seit deinem Audit 10 passiert ist
| Zeit (09.12.) | Ereignis |
|---|---|
| 09:50 | Dein Audit 10 abgelegt (Freigabe JA) |
| 09:53 | Erster Startversuch auf Fatihs Laptop brach beim Import ab (scikit-learn fehlte). Es wurden keine Daten geladen, der Einmal-Schutz wurde nicht berührt. |
| 09:54–09:58 | **Einmaliger Lauf** nach `pip install scikit-learn` |
| 10:00 | Integrität geprüft: Programm-SHA 0a90237c… = auditierte Fassung (Commit 2bf79ab) mit Windows-Zeilenenden (LF-Fassung a6b579b5…); Daten-SHA aller vier Rohdateien = GitHub-Fassung. Ergebnis gesichert (Commit 0e43e78). |
| 10:05 | Ergebnisnotiz v1.0 (Claude). Beim Gegenlesen hat Claude Deutung 1 korrigiert, weil die Erklärung über Formulierungen Arm b nicht erklärt, und zwei Zahlen berichtigt. |
| 10:09 | Fatih delegiert die nächste Entscheidung an Claude. Claude führt eine **nachträgliche, nicht vorab geplante** deskriptive Prüfung des Wechselmusters durch → Anhang A, Notiz v1.1. Die Fassung v1.0 im Drive liegt im Papierkorb. |

## 3. Kernergebnis (Details in der Notiz)
- Abbruchschwelle (Option D) **in beiden Modellen nicht erreicht** → laut Plan keine Hauptstudie. 8B: ΔLL +0,0017 [−0,0044; 0,0041]. 14B: ΔLL −0,0642 [−0,0792; −0,0487]; die beste Baseline ist B4 (Markov je Arm).
- Deskriptiv: Gekippt wird fast immer zur genannten Option (89 % / 98 %), danach gibt es fast keine Rückkehr (0 % / 0,8 %), viele Gespräche kippen früh (T ≤ 2).
- Anhang A: Der Rhythmus beim 14B entsteht in Arm b durch ein Pendeln des Modells zusammen mit der Zwei-Runden-Regel. In den Armen c2 und c4 hängt er an den Widerspruch-Stufen 1 und 3.

## 4. Worauf du besonders achten sollst
1. Stimmen alle Zahlen der Notiz mit `C_ergebnis_strangC.json` überein? Die Zahlen von Anhang A stammen nicht aus dieser Datei, sondern direkt aus `results_c/pilot/14b/gespraeche.jsonl` (GitHub).
2. Ist Anhang A ausreichend als nachträglich gekennzeichnet, und beeinflusst er keine Entscheidung?
3. Übertreibt die Notiz irgendwo, oder fehlt eine naheliegende Alternativerklärung?

## 5. Dokumentenliste im Drive (für dieses Audit)
- `11_Gemini_Uebergabe_2026-12-09` – dieses Dokument
- `11_StrangC_Pilot_Ergebnisnotiz_v1.1_und_Auditauftrag_2026-12-09` – Prüfgegenstand und Auftrag
- `C_ergebnis_strangC.json` – vollständige Ergebnisdatei
- `10_Gemini_Audit_Auswertung_2026-12-09` – dein Audit 10
- `C_auswertung.py`, `StrangC_Pilotplan_v0.2_ORIGIN`, `00_ANKER_ORIGIN_2026-12-09` – Bezugsdokumente

## 6. Regeln für deine Antwort
Befunde nummeriert, blockierend / nicht blockierend, belegt / hypothetisch / ungeklärt. Keine Superlative, keine Neuheitsbehauptung ohne Quelle. Am Ende: Freigabe ja/nein; bei „nein“ die konkret nötigen Änderungen.
