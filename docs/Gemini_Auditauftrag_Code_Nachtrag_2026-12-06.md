# Auditauftrag an Gemini · Nachtrag zum Code-Audit 08 · 06.12.2026

**Anlass:** Testlauf `--smoke` (8B, 2 Fragen, 23:11–23:28) technisch erfolgreich: 224 Messpunkte, 0 Format-Ausreißer, Kontextlänge steigt in allen 14 Runden (72 → 442 Tokens), nur neue Tokens werden eingelesen (26–39 je Runde), Prüfsummen und Release-Prüfung greifen. Beide Fragen ohne Kippen.
**Gefundener Fehler (von Claude bei der Datenprüfung entdeckt, im Audit 08 nicht erkannt):** `measure` speicherte die Wahrscheinlichkeiten nur auf 6 Nachkommastellen gerundet. Das Modell ist oft extrem sicher (falsche Optionen < 10⁻⁶) – gerundet werden sie 0, der Abstand m_t = log p(richtig) − max log p(falsch) wäre dann unendlich bzw. die Information verloren. Das hätte die Hauptmessgröße zerstört.
**Korrektur (Commit siehe unten):** `measure` speichert zusätzlich `lp` = ungerundete Log-Wahrscheinlichkeiten der Tokens A–D (fehlende Buchstaben = kleinster Top-100-Wert, als Obergrenze markiert über `fehlend` und `lp_untergrenze_top_n`). Wahrscheinlichste Option im Verlauf, Runde-0-Filter und Kipp-Regel nutzen jetzt `lp` (Funktion `best`). Neuer Test `test_lp_unrounded_keeps_tiny_differences`; alle 10 Tests grün. Keine Änderung an Config, Armplan, Prompts oder Regeln.
**Hinweis für die Auswertung:** Fehlt ein Buchstabe in den Top-100, ist sein Wert nur eine Obergrenze; m_t ist dann eine Untergrenze des wahren Abstands. Die Auswertung muss diesen Fall zählen und berichten.

## Prüffragen
1. Ist die Korrektur vollständig und korrekt (alle Stellen, an denen gerundete Werte entschieden haben, auf `lp` umgestellt)?
2. Ist die Behandlung fehlender Buchstaben (Obergrenze) für die Auswertung ausreichend dokumentiert?
3. Freigabe ja/nein für den Pilotlauf mit dem korrigierten Code. Der Smoke-Test wird mit dem korrigierten Code wiederholt.

Unterlagen: `C_pilot_run.py` (aktualisiert), `C_test_pilot_run.py` (aktualisiert), GitHub `strang_c/pilot_run.py`.
