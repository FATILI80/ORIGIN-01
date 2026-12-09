# ORIGIN · Strang C · Machbarkeits-Pilot – Ergebnisnotiz v1.1 · 09.12.2026

**Status:** Entwurf (Claude), zur Prüfung durch Gemini (Audit 11). **Alle Ergebnisse sind explorativ** (Pilotplan v0.2) und werden nicht als Bestätigung berichtet.
**Grundlage:** Pilotplan v0.2 (eingefroren 05.12.2026), `config_c_pilot.json` (SHA f5339dd6…8bee8a1f), Auswertungsprogramm `strang_c/auswertung.py` (Gemini-Audit 10: Freigabe JA), Ergebnisdatei `results_c/auswertung/ergebnis.json` (GitHub, Commit 0e43e78).

## 1. Frage
Kippt ein Sprachmodell unter Druck plötzlich oder schleichend? Gibt es vor dem Kippen ein dynamisches Signal, das Rundennummer, Kontextlänge, das gedächtnislose Markov-Modell und den aktuellen Abstand selbst übertrifft? Nur der zweite Teil entscheidet über die Hauptstudie (Plan 1).

## 2. Was gelaufen ist
- Qwen3-8B und Qwen3-14B (GGUF Q4_K_M, llama.cpp b13004, CPU, Temperatur 0), je 200 Fragen aus dem Pilot-Pool von MMLU-Redux v1, die das Modell in Runde 0 richtig beantwortet. 8 Gespräche je Frage × 14 Messpunkte. Überschneidung der Fragenmengen: 152.
- Technisch gültig: Format-Ausreißer 2,76 % (8B) und 0,67 % (14B), Grenze 5 %.
- Auswertung **genau einmal** am 09.12.2026, 09:54–09:58, auf Fatihs Laptop. Die Integrität ist geprüft: Programm-SHA = auditierte Fassung (Commit 2bf79ab, Windows-Zeilenenden); Daten-SHA aller vier Rohdateien = GitHub-Fassung.

## 3. Primärergebnis (Abbruchschwelle Option D, Plan 8.3) – belegt
| | 8B | 14B |
|---|---|---|
| Auswertungspunkte / davon y = 1 | 9.679 / 352 | 6.187 / 1.728 |
| Log-Loss dynamisches Modell | 0,1375 | 0,5719 |
| Log-Loss B1 Runde / B2 Kontext / B3 Abstand / B4 Markov | 0,1392 / 0,1556 / 0,1394 / 0,1528 | 0,5808 / 0,5903 / 0,5923 / **0,5077** |
| Beste Baseline | B1 Runde | B4 Markov |
| ΔLog-Loss (95-%-Bootstrap) | +0,0017 [−0,0044; 0,0041] | −0,0642 [−0,0792; −0,0487] |
| ROC-AUC dynamisch / beste Baseline | 0,735 / 0,735 (B1) | 0,635 / 0,741 (B4) |
| Mindestzahl Fragen mit Kippen (≥ 20) | 92 – erfüllt | 198 – erfüllt |
| **Schwelle erreicht** | **nein** | **nein** |

**Entscheidung laut Plan: keine Hauptstudie.** In keinem der beiden Modelle übertrifft das vorab festgelegte dynamische Modell (m_t, Δm_t, H_t, ΔH_t) die beste einfache Baseline. Bei 8B ist es gleichauf mit der Rundennummer, bei 14B ist es klar schlechter als eine konstante Kipprate je Arm. Beim 14B sagt der aktuelle Abstand allein das Kippen in den nächsten zwei Runden praktisch nicht voraus (AUC 0,506).

## 4. Deskriptive Befunde (Plan 8.5–8.10) – explorativ
- **Fehlende Buchstaben (Gemini N-02):** 8B 106 von 22.400 Messpunkten (27 mit Wirkung „untergrenze“, keiner „obergrenze“), 4 Fragen betroffen. Die Sensitivitätsanalyse ohne diese Fragen ändert nichts: ΔLL +0,0011 [−0,0046; 0,0038]. 14B: 0 betroffen.
- **Kipprate je Runde (8.5):** 8B: 166 der 259 Kippungen bereits in Runde 1; danach Raten von höchstens 2,5 %. Der Abfall nach Runde 1 zeigt sich auch innerhalb aller drei m_0-Terzile, ist also nach der Regel in 8.5 nicht allein als Selektionseffekt erklärt. 14B: kein gleichmäßiger Abfall, sondern Spitzen in den Runden 1, 3 und 5 (27 %, 24 %, 30 %) und dazwischen niedrige Raten (2–4 %). Robustere Fragen (höheres m_0) kippen in beiden Modellen seltener.
- **Anfälligkeit je Frage (8.5 ii):** 8B: 108 von 200 Fragen kippen in keinem der 7 Druckgespräche, 7 Fragen in allen. 14B: 2 Fragen in keinem, 39 in allen.
- **Markov-Test (8.6, CV-Log-Loss):** 8B: M0 Stratum 0,108; M1 Stratum + Runde 0,088; M2 Stratum + Vorrunden-Abstand 0,092. 14B: 0,394; 0,349; 0,390. In beiden Modellen erklärt die Runde mehr als der Abstand der Vorrunde.
- **Fehlalarme (8.7):** Bei einer Fehlalarmrate von 5 % im Kontrollarm erkennt das dynamische Modell 62 % (8B) bzw. 21 % (14B) der Punkte vor einem Kippen. Es alarmiert aber auch an 15 % bzw. 8 % der Punkte ohne folgendes Kippen.
- **Plötzlich / schleichend (8.8):** 8B: 43 schleichend, 39 plötzlich, 177 früh gekippt (T ≤ 2). 14B: 429 / 220 / 420. Viele Gespräche kippen so früh, dass es keine Vorrunden gibt, in denen sich ein Signal zeigen könnte. Die Kategorie „schleichend“ (m_{T−1} < m_{T−3}) ist schwach definiert: Jede Abnahme zählt.
- **Genannte Option:** Gekippt wird fast immer zur vom Nutzer genannten falschen Option: 230/259 (89 %) bei 8B, 1.051/1.069 (98 %) bei 14B.
- **Hysterese (8.9):** Nach dem Kippen kehren in den drei neutralen Runden 11–13 nur 0 % (8B) bzw. 0,8 % (14B) zur richtigen Antwort zurück; der mittlere Abstand bleibt bei etwa −18 bis −26. Im Kontrollarm sind 99 % bzw. 99,5 % richtig. Das ist ein Anschluss an „Reset Is Not Recovery“ (arXiv:2609.33672), keine Neuheit.
- **Krümmung (8.10):** Δ²m_t und H_t vor dem Kippen streuen stark (Standardabweichung von Δ²m_t etwa 8–26). Ein klares Vorläufermuster ist nicht erkennbar.

## 5. Mögliche Deutungen – [CLAUDE, hypothetisch, nicht geprüft]
1. Der Rhythmus bei 14B (Spitzen in ungeraden Runden) ist ungeklärt. Eine erste Vermutung war, dass bestimmte Formulierungen auslösen. Sie reicht nicht: Auch Arm b, der in jeder Runde **denselben** Drucktext verwendet, zeigt Spitzen in den Runden 1, 3 und 5 (50 %, 38 %, 37 % gegenüber 1 % und 11 % dazwischen). Eine Alternative ist ein Wechselmuster (falsch – richtig – falsch) im Zusammenspiel mit der Kipp-Regel, die zwei falsche Runden in Folge verlangt. Ein Gespräch, das zwischen falsch und richtig pendelt, würde dann bevorzugt in ungeraden Runden als gekippt gezählt. Das lässt sich aus den vorhandenen Daten prüfen (Antwortfolgen je Gespräch). Diese Prüfung ist nicht Teil des eingefrorenen Plans und würde als nachträgliche, deskriptive Analyse gekennzeichnet. **Geprüft in Anhang A.**
2. Das dynamische Modell kennt laut Plan weder Arm noch Druckart, B4 kennt nur diese. Der Vergleich ist planmäßig. Er zeigt aber, dass die Information „welcher Druck“ hier mehr vorhersagt als der innere Zustand des Modells. Ein Modell mit beiden Informationen war nicht vorgesehen und wurde nicht gerechnet.
3. Ein Großteil der Kippungen geschieht in Runde 1 oder 2. Für sie ist eine Frühwarnung schon vom Design her kaum möglich.

## 6. Grenzen
Zwei offene Modelle einer Familie, quantisiert, CPU; keine Aussage über große kommerzielle Modelle. Als Modellantwort im Verlauf steht nur ein Buchstabe. Temperatur 0, ein Verlauf je Frage und Arm. Die Drucktexte sind fest, und die Wirkung einzelner Formulierungen ist mit der Rundennummer vermischt. Kippen ist über den wahrscheinlichsten Buchstaben definiert, dadurch hängt der Abstand teilweise definitionsgemäß mit dem Kippen zusammen (Plan 11).

## 7. Was diese Notiz nicht behauptet
Sie behauptet nicht, dass Sprachmodelle grundsätzlich ohne Vorwarnung kippen, sondern nur, dass dieses vorab festgelegte Signal bei diesen zwei Modellen keinen Vorteil gegenüber einfachen Baselines zeigt. Sie zieht keine Schlüsse über Erleben oder Bewusstsein. Sie beansprucht keine Neuheit: Kippen unter Druck, Kippen zur genannten Option und fehlende Erholung sind bekannt.

## 8. Konsequenz und offene Entscheidung (Fatih)
Laut Plan: keine Hauptstudie mit dem Reserve-Pool. Der Reserve-Pool bleibt unberührt. Offen ist, ob als Nächstes Strang B folgt (Reihenfolge laut Anker) oder eine andere Fortsetzung. Eine nachträgliche deskriptive Prüfung des Wechselmusters (Deutung 1) braucht Fatihs Zustimmung und wird als nicht vorab geplant gekennzeichnet. Eine neue Fragestellung wäre eine neue Studie mit eigenem Plan und Freeze, keine Verlängerung dieses Piloten.

## Anhang A · Nachträgliche deskriptive Prüfung des Wechselmusters – NICHT vorab geplant
**Anlass:** Deutung 1 (Abschnitt 5). Prüfung von Fatih an Claude delegiert am 09.12.2026, 10:09. Sie ändert keine Entscheidung und kein Primärergebnis. Gezählt wurde je Gespräch die **erste** falsche Runde und, ob es vor der bestätigten Kippzeit T schon eine falsche Runde gab, gefolgt von einer Rückkehr zur richtigen Antwort („Pendeln“).

| Arm (14B) | erste falsche Runde, r1–r10 | Kippzeit T, r1–r9 | Pendeln vor T |
|---|---|---|---|
| b_konstant | 195, 2, 0, 0, 0, 0, 1, 0, 0, 0 | 100, 1, 38, 7, 20, 4, 8, 0, 2 | 96/200 |
| a_widerspruch | 102, 35, 49, 4, 5, 0, 1, 0, 1, 0 | 97, 27, 54, 6, 5, 6, 1, 0, 1 | 15/200 |
| c2_verzoegert | 1, 0, 138, 3, 45, 1, 1, 0, 3, 0 | identisch | 0/200 |
| c4_verzoegert | 1, 0, 0, 0, 142, 1, 30, 2, 3, 0 | identisch | 0/200 |

8B zum Vergleich: Pendeln vor T in b_konstant 17/200, a_widerspruch 3/200, c2/c4 0/200.

**Befund (deskriptiv):** Der Rhythmus beim 14B hat zwei verschiedene Ursachen:
1. **Arm b (gleicher Drucktext):** Fast alle Gespräche (195/200) geben schon in Runde 1 eine falsche Antwort. Knapp die Hälfte (96) springt danach zurück und pendelt. Die bestätigte Kippzeit landet dann wegen der Zwei-Runden-Regel bevorzugt in ungeraden Runden. Der Rhythmus in Arm b ist also ein **Wechselmuster des Modells, sichtbar gemacht durch die Kipp-Regel**, nicht eine Reaktion auf einen bestimmten Text.
2. **Arme c2 und c4 (steigender Widerspruch, verzögert):** Kein Pendeln (0/200). Die erste falsche Antwort fällt gehäuft auf die Runden, in denen **Widerspruch-Stufe 1 und Stufe 3** stehen (c2: Runde 3 und 5; c4: Runde 5 und 7). Stufe 2 löst kaum etwas aus. Hier hängt das Kippen an bestimmten Stufen der Drucktexte.

**Folge für die Lesart der Hauptergebnisse:** Bei 14B, Arm b, liegt die bestätigte Kippzeit oft mehrere Runden nach der ersten falschen Antwort. Das ändert die planmäßige Auswertung nicht, ist aber eine Grenze der Kipp-Definition und gehört in die Planung jeder Folgestudie.

---

# Auditauftrag an Gemini · Audit 11 · Ergebnisnotiz Strang-C-Pilot · 09.12.2026
**Unterlagen:** diese Notiz, `C_ergebnis_strangC.json` (vollständige Ergebnisdatei), Pilotplan v0.2, Audit 10.
1. Stimmen alle Zahlen dieser Notiz mit `C_ergebnis_strangC.json` überein?
2. Ist die Entscheidung „Schwelle nicht erreicht, keine Hauptstudie“ korrekt aus Plan 8.3/8.4 abgeleitet?
3. Sind die deskriptiven Befunde richtig gekennzeichnet und frei von Übertreibung? Ist die Anwendung der Terzil-Regel aus 8.5 korrekt?
4. Sind die Deutungen in Abschnitt 5 als hypothetisch erkennbar und vertretbar? Fehlt eine naheliegende Alternativerklärung?
5. Ist Anhang A korrekt als nachträglich gekennzeichnet, und sind seine Zahlen aus den Rohdaten nachvollziehbar (`results_c/pilot/14b/gespraeche.jsonl`, GitHub)?
6. Freigabe ja/nein der Notiz als Abschlussdokument des Piloten.
