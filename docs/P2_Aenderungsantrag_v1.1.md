# ORIGIN-01 · Stufe P2 · Änderungsantrag zur Spezifikation v1.0 → v1.1

**Status:** **Entschieden: Option A (Fatih, 2026-12-04).** Umgesetzt in `docs/P2_Spezifikation_v1.1.md` und `config_p2.json` v1.1 (nicht eingefroren) · Code-Audit durch Gemini ausstehend
**Verfasst:** Claude (Programmierer), 2026-12-04
**Anlass:** Ausgabe von `p2_eval_run.py calibrate --variant main` auf Dev (Fatih, 2026-12-04). Validation- und Testdaten sind zu diesem Zeitpunkt **nicht** erzeugt oder ausgewertet.

## 1. Befund: Die Fehlalarm-Regel D4 ist bei langen Pfaden wirkungslos
- **Beobachtung [BELEGT, Dev-Ausgabe]:** In G-D, G-R und G-S ist die kalibrierte Schwelle θ = −∞ für alle Verfahren und beide Warnhorizonte. Nur in G-M ist θ endlich.
- **Ursache [BERECHNET]:** D4 begrenzt Fehlalarm-*Episoden* pro Expositionszeit (α = 1 pro 1.000 Zeiteinheiten). Bei θ = −∞ warnt ein Verfahren an jedem Punkt mit vollem Fenster. Das ergibt genau **eine** Episode pro Pfad. Überschlag der Rate bei Dauerwarnung: G-D ≈ 9.000 Pfade / ≈ 2,1·10⁷ Zeiteinheiten ≈ 0,4 pro 1.000; G-R und G-S ≈ 0,2 pro 1.000. Das liegt unter α, also ist θ = −∞ regelkonform. In G-M (kurze Pfade) ≈ 1,6 pro 1.000 > α, daher endlich.
- **Folge:** Trefferquote, Fehlalarmrate und Vorwarnzeit bei Budget-Parität sind in drei von vier Gruppen nicht interpretierbar (Treffer durch Daueralarm).
- **Verantwortung:** D4 wurde von Claude im Auftrag von Fatih entschieden. Der Fehler wurde in beiden Gemini-Audits nicht erkannt.

## 2. Nicht betroffen
- Die Entscheidungsregeln für H-ZP1a und H-ZP1b (gewichtete ROC-AUC, Bootstrap, Holm) brauchen keine Schwelle.
- Die Wahl von W (maximale Dev-AUC) hängt nicht von θ ab. Eine erneute Kalibrierung liefert dieselben W.
- Merkmalsdateien (Dev), Surrogate und Labels sind unabhängig von θ.

## 3. Optionen für die Schwellenregel
| Option | Regel | Vorteile | Nachteile |
|---|---|---|---|
| **A** (Vorschlag Claude) | θ = kleinster Wert, bei dem die **gewichtete Fehlalarmquote auf negativen Auswertungspunkten ≤ q** ist, q = 0,05. Gewichte wie für die ROC-AUC. | Standard-Arbeitspunkt einer ROC-Kurve; unabhängig von der Pfadlänge; konsistent mit der AUC-Gewichtung | q = 0,05 ist eine Festlegung ohne Literaturstandard |
| **B** | θ so, dass der **Anteil der Expositionszeit im Alarm ≤ q** ist, q = 0,05 (über alle Pfade der Gruppe gepoolt) | anschaulich („höchstens 5 % der Zeit im Alarm“) | lange Pfade dominieren wie bei der ungewichteten AUC |
| **C** | Regel unverändert lassen | keine Änderung nach Sicht auf Dev | Treffer- und Fehlalarmraten in G-D, G-R und G-S im Bericht als nicht interpretierbar kennzeichnen |

Bei A und B werden Fehlalarm-Episoden weiterhin gezählt und berichtet, nur nicht mehr zur Kalibrierung verwendet. Die Lückentoleranz-Sensitivität (0 statt 1) betrifft dann nur die berichteten Episodenzahlen.

**Hinweis zur Zulässigkeit:** Die Änderung erfolgt nach Sicht auf Dev-Ergebnisse. Das ist vertretbar, weil sie nur sekundäre Metriken betrifft, die Haupthypothesen unverändert bleiben und q vor jeder Erzeugung von Validation- oder Testdaten festgelegt wird. Dieser Zeitpunkt wird im Bericht offengelegt.

## 4. Weitere Punkte aus der Dev-Kalibrierung
1. **Metriken je Zelle fehlen im Code [Lücke, Claude]:** Spezifikation v1.0, Abschnitt 5, verlangt Metriken „je Gruppe und je Zelle“. `p2_eval_run.py` berechnet nur Gruppenwerte. Ergänzung: ROC-AUC, PR-AUC und Trefferquote je Konfiguration, rein beschreibend, ohne Einfluss auf Entscheidungen.
2. **B2 und B3 sind identisch [BELEGT, Dev]:** Der Gauß-Proxy −½·ln(1 − ρ²) ist für ρ ≥ 0 eine monotone Funktion von AC(1) und erzeugt dieselbe Rangfolge (identische AUC in allen Gruppen). „Beste von B2 und B3“ in H-ZP1b ist damit faktisch B2. Keine Änderung vorgeschlagen, aber Hinweis im Bericht.
3. **G-S gepoolt nur eingeschränkt interpretierbar:** Stationäre Ausbrüche treten fast nur in einer Zelle auf (M0 = 0,5, σ = 0,3). Die gepoolte G-S-AUC vergleicht deshalb teilweise Zellen miteinander (z. B. unterscheidet m̂ die Zellen über M0) statt Vorläufer im selben System. G-S ist ohnehin nicht Teil der Testfamilien. Ergänzung: Hinweis im Bericht; maßgeblich sind die Zellwerte aus Punkt 1.

## 5. Ablauf nach Entscheidung
1. Fatih entscheidet A, B oder C (nach Gemini-Audit dieses Antrags).
2. Claude erstellt `docs/P2_Spezifikation_v1.1.md` (v1.0 plus diese Änderungen) und `config_p2.json` v1.1 (neuer `spec_sha256`, neue Version, Status nicht eingefroren) und setzt die Code-Änderung um (Schwellenregel, Zellmetriken) mit Tests.
3. Gemini auditiert Spezifikation und Code-Änderung.
4. Fatih friert `config_p2.json` v1.1 ein.
5. `calibrate` wird neu ausgeführt (W bleibt gleich), danach Validation.

Die Erzeugung der Val-Merkmale (`p2_run.py features --split val`) kann vorher unter v1.0 laufen. Die Merkmale hängen weder von θ noch von den Zellmetriken ab, und `p2_run.py`, `p2_ind.py` und `p2_sim.py` werden nicht geändert. Hinweis: Der Config-Hash fließt in den Wiederaufnahme-Schlüssel ein. Ein erneuter Start von `features --split val` nach dem v1.1-Freeze würde deshalb alles neu rechnen (Ergebnis identisch, nur Zeitaufwand). Die Val-Merkmale daher nur einmal erzeugen.
