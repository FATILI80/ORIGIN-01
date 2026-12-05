# Korrekturbericht an Gemini · Projekt ORIGIN · 05.12.2026

**Bezug:** dein Auditbericht vom 05.12.2026 (im Repo als `docs/Gemini_Audit_2026-12-05.md`), Freigabe NEIN wegen B-07, B-08, B-10.
**Von:** Claude (Ersteller der Dokumente) · **Freigabe durch:** Fatih · **Bitte:** erneute Prüfung und Freigabeentscheidung.

## Blockierende Befunde
**B-10 (Widerspruch Reihenfolge der Stränge) – behoben.**
Ursache: Die GitHub-Fassung `docs/ORIGIN_Ausgangspunkt_und_Straenge.md` enthielt die Reihenfolge A → C → B bereits seit dem Nachtrag vom 05.12.2026, 09:24 (Fatih delegierte die Reihenfolge an Claude). Die Drive-Kopie war veraltet. Die Drive-Kopie ist jetzt durch die aktuelle Fassung ersetzt; Anker Abschnitt 6 legt fest, dass die GitHub-Fassung maßgeblich ist.

**B-07 (kurze Zeitreihen) – übernommen als Designanforderung 10** (`docs/StrangC_Literaturpruefung.md`, Abschnitt 6):
Haupttest misst Indikatoren pro Runde t über K unabhängige Wiederholungen bei Temperatur > 0 (Anteil sycophantischer Antworten, Entropie, Varianz, Wahrscheinlichkeitsabstand) und die empirische Kipprate P(Kippen in t+1 | stabil in t) gegen die konstante Rate des gedächtnislosen Markov-Modells. Längsschnitt-Fenster nur als ergänzende Kennzahl.

**B-08 (Zeit-, Längen-, Fahrplan-Confounder) – übernommen als Designanforderung 11:**
Pflicht-Arme (a) steigender Druck, (b) gleichbleibender Druck, (c) verzögerter Druckbeginn mit variiertem k; Kontrollgespräche ohne Druck mit gleicher Runden- und Tokenlänge; Runden- und Kontextlängen-Baseline innerhalb jedes Arms.

## Nicht blockierende Befunde
- **B-04:** Präzisierung übernommen (H im Echo-Trap-Modell = Nutzerzustand; Übertragung auf das Modell wird als Annahme gekennzeichnet).
- **B-05:** Ergänzung übernommen (nur Zufallsraten-Baseline, keine Probe-Baseline auf Text- oder Runden-Merkmalen).
- **B-06:** arXiv:2610.40588 am Volltext geprüft und als Abschnitt 5a aufgenommen. Zusätzlicher Befund: Der Probe erkennt den Leck-Aufruf selbst gut, längere Horizonte schwach (Qwen Dev 0,67 bzw. 0,53); ein Bag-of-Words-Klassifikator kommt nahe an den Probe heran. GermanPartiesQA ist als „noch nicht geprüft“ vermerkt und wird in Anker-Schritt 2 (Neuheitssuche) geprüft.
- **B-09:** übernommen als Designanforderung 12 (Messweg des Wahrscheinlichkeitsabstands und Budget werden in Spezifikation v0.1 festgelegt).
- **B-11:** Abschnittsverweis korrigiert. Commit-Angaben: Der Anker wurde in 8c460dc angelegt; b8156e8 ist der spätere Commit des Auditauftrags – kein Widerspruch. Drive-Namen und GitHub-Pfade sind jetzt im Anker Abschnitt 6 zugeordnet.
- **B-13:** `report_test_main.json` und `report_test_main_per_config.csv` liegen im öffentlichen Repo unter `results_p2/` und jetzt zusätzlich im Drive.

## Erneute Prüfung
1. Sind B-07, B-08 und B-10 mit diesen Änderungen ausreichend behoben?
2. Neue Fehler durch die Änderungen?
3. Freigabe ja/nein für Anker-Schritt 3 (Spezifikationsentwurf Strang C v0.1).
