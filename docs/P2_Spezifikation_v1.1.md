# ORIGIN-01 · Stufe P2 · Spezifikation v1.1

**Status:** v1.1 · Änderung gegenüber v1.0 nur in der Schwellenregel (D4, Abschnitt 4), den Zellmetriken (Abschnitt 5) und zwei Berichtshinweisen; siehe Abschnitt 12 · Option A entschieden von Fatih (2026-12-04) · **Freeze von `config_p2.json` v1.1 durch Fatih ausstehend**
**Entwurf:** Claude (Programmierer) · **Grundlage:** Spezifikation v0.3.3, Anker v0.3.4, P1-Bericht (B1–B5), `P2_Vorbedingungen.md` (V1–V7 entschieden), Gemini-Audit zu v0.1
**Kennzeichnung:** [QUELLE] = aus Literatur · [FESTLEGUNG] = Designentscheidung · [BERECHNET] = aus Konfiguration nachgerechnet
**Entscheidungen D1–D8:** von Fatih am 2026-12-03 an Claude delegiert und von Claude getroffen (Abschnitt 8). Fatih kann jede davon vor dem Freeze ändern. Den Freeze von `config_p2.json` nimmt Fatih selbst vor.

## 0. Forschungsfrage und Hypothesen
- **H-ZP1a:** Der kombinierte Merkmalsvektor (B5) erreicht in mindestens einer Regime-Gruppe (G-D, G-M, G-R) eine um mindestens ΔAUC_min höhere ROC-AUC als die beste einfache Baseline (Zeit B1a, Varianz B1b, AC(1) B2).
- **H-ZP1b:** Nichtlineare Maße (SampEn B4a, AIS-KSG B4b) liefern gegenüber AC(1) und dem Gauß-Proxy für AIS einen Vorteil, der auf IAAFT-Surrogaten um mindestens ΔAUC_min schrumpft (Vorteil stammt aus Nichtlinearität).
- Beide Hypothesen dürfen scheitern. Ein Nullbefund ist ein gültiges Ergebnis.

## 1. Daten
- Beobachtungsreihen nach V1: `n_obs = round(κ·τ_return(M0)/ΔT_int)`, κ = 0,2 (Haupt), 0,5 (Sensitivität), Beobachtung ab T = 0, Ende bei `min(T_end, T_absorb)`.
- ΔT_obs [BERECHNET]: 0,141 (M0 = 0,5), 0,100 (M0 = 1), 0,071 (M0 = 2).
- Dev: P1-Pfade (Labels übernommen). Validation/Test: je 200 Pfade pro Konfiguration, neue Seeds (V2).
- Ereignis-Definition fest: `X_escape = −1,5`, `ΔT_hold = 0,1`.

## 2. Indikatoren (kausal, gleitendes Fenster aus W Beobachtungen)
Alle Werte zum Zeitpunkt T_obs nutzen nur die letzten W Beobachtungen ≤ T_obs.
- **Trendbereinigung [FESTLEGUNG]:** lineare Ausgleichsgerade im Fenster abgezogen. Sensitivität: ohne Trendbereinigung.
- **Varianz (B1b):** Stichprobenvarianz der Residuen.
- **AC(1) (B2):** Lag-1-Korrelation der Residuen.
- **AIS, Gauß-Proxy (B3):** `−½·ln(1 − ρ₁²)` aus AC(1).
- **Schiefe, Kurtosis (B3b, sekundär):** der Residuen. Nur beschreibend berichtet, nicht Teil einer Testfamilie.
- **SampEn (B4a):** m = 2, Toleranz r = 0,2 · SD der Residuen [FESTLEGUNG, verbreitete Standardwahl], Verfahren nach Richman & Moorman (2000) [QUELLE]. Ohne Treffer der Länge m+1 undefiniert: keine Warnung, Anteil wird berichtet.
- **Undefinierte Werte allgemein [FESTLEGUNG]:** Ist ein Indikator in einem Fenster undefiniert (SampEn ohne Treffer, KSG bei identischen Punkten, Varianz = 0), erhält der Score den niedrigsten Rang (−∞): keine Warnung, in der AUC als niedrigster Wert. Für B5 gilt das, sobald eines der drei Merkmale undefiniert ist. Konservativ, weil ein Verfahren dadurch nie einen Treffer gewinnt.
- **AIS, KSG (B4b):** Vergangenheitslänge k = 1, Verzögerung τ = 1 Beobachtungsschritt, Schätzer nach Kraskov, Stögbauer, Grassberger (2004), 4 Nachbarn, Maximumsnorm [QUELLE].
- **Normalform-Fit (erweiterte Baseline):** Kleinste Quadrate für m̂ aus `x_{n+1} − x_n ≈ (m − x_n²)·ΔT_obs`; Score = −m̂.
- **Null-Baseline B0 (aus v0.3.3, P2-A5):** Zufallswarnung. An jedem Auswertungspunkt wird mit Wahrscheinlichkeit p gewarnt, Warnschwelle wie bei allen Verfahren nach der Fehlalarmquote q (Abschnitt 4), also Warnwahrscheinlichkeit ≈ q. Fester Seed. Für die AUC hat B0 den Erwartungswert 0,5.
- **Gestrichen mit Begründung:** AR(1)-α (bei Lag 1 praktisch identisch mit AC(1)). TIPMOC (keine geprüfte Implementierung).

## 3. Scores (P2-A3)
- **Skalenfreie Indikatoren ohne Pfad-Referenz [FESTLEGUNG]:** AC(1), beide AIS, SampEn, −m̂ gehen direkt als Score ein: `S = Vorzeichen · I(T_obs)`. Begründung: Durch die Wahl ΔT_obs = κ·τ_return ist die stationäre AC(1) ≈ e^(−κ) für alle M0 gleich; SampEn arbeitet mit relativer Toleranz; m̂ ist eine physikalische Größe. Eine Pfad-Referenz würde nur Schätzrauschen hinzufügen (Varianz der Differenz zweier unabhängiger Schätzungen ist doppelt so groß).
- **Varianz mit Pfad-Referenz:** `S = ln(Var(T_obs) / Var_ref)`, Var_ref = erstes vollständiges Fenster. Begründung: Die Varianz skaliert mit σ²/√M0, σ variiert innerhalb einer Gruppe um bis zu Faktor 10 (Varianz Faktor 100), und der Beobachter kennt σ nicht. Das zusätzliche Referenzrauschen wird in Kauf genommen und dokumentiert.
- **Sensitivität:** alle Indikatoren mit Referenz (Differenz zum ersten vollständigen Fenster).
- **Vorzeichen vorab fest (D8):** +1 für Varianz, AC(1), beide AIS, −m̂, Kurtosis; −1 für SampEn und Schiefe. Bei Schiefe und Kurtosis ist das eine Festlegung ohne gesicherte Literaturrichtung für dieses Modell; deshalb nur sekundär. Gegenrichtung in Dev ist ein Befund, keine Korrektur.
- **Zeit-Baseline B1a:** Score = T_obs.
- **Kombination B5:** logistische Regression auf [AC(1), SampEn, AIS-KSG], nur auf Dev-Auswertungspunkten trainiert, je Regime-Gruppe und H_warn. **Training mit denselben Gewichten wie die ROC-AUC (Abschnitt 5, P2-A7)**, damit die Koeffizienten nicht fast nur an die langsamen Zellen angepasst werden. Merkmale vorher mit Mittelwert und SD aus Dev standardisiert; L2-Regularisierung mit festem C = 1,0 [FESTLEGUNG], keine Suche über C.

## 4. Warnungen und Episoden (P2-A1, P2-A2)
- **Auswertungsraster:** Indikatoren an jedem s-ten Beobachtungspunkt (D7, s = 20). ΔT_eval [BERECHNET]: 2,82 / 2,00 / 1,42 Zeiteinheiten für M0 = 0,5 / 1 / 2.
- **Warnung:** `W(T_eval) = 1`, wenn `S > θ`.
- **Schwelle θ [FESTLEGUNG, v1.1]:** je Verfahren, je Regime-Gruppe (einschließlich G-S) und je H_warn auf Dev kalibriert: kleinstes θ, bei dem die **gewichtete Fehlalarmquote auf negativen Auswertungspunkten ≤ q = 0,05** ist (Anteil des Negativ-Gewichts mit S > θ; Gewichte wie für die ROC-AUC, Abschnitt 5). v1.0 begrenzte stattdessen Fehlalarm-Episoden pro Zeit; das war bei langen Pfaden wirkungslos (θ = −∞ in G-D, G-R, G-S auf Dev), siehe Abschnitt 12. Begründung: Bei einem globalen θ würde die rauschstarke Gruppe das Budget verbrauchen. **Einschränkung:** Die Gruppenzuordnung setzt Wissen über r und σ voraus, das ein realer Beobachter nicht hat. Der Vorteil gilt für alle Verfahren gleich; er wird im Bericht genannt. 
- **Episode:** Folge von Auswertungspunkten mit W = 1 auf dem Auswertungsraster. **Lückentoleranz 1 Auswertungsschritt** [FESTLEGUNG]: Ein einzelner Aussetzer trennt keine Episode. Sensitivität: Lückentoleranz 0.
- **Fehlalarm:** eine Episode, die vor `T_tip − H_warn` beginnt (bzw. auf ereignisfreien Pfaden irgendwo innerhalb der Exposition).
- **Treffer:** mindestens ein Auswertungspunkt in `[T_tip − H_warn, T_tip − ΔT_min]` mit W = 1.
- **Episode über die Grenze [FESTLEGUNG]:** Beginnt eine Episode vor `T_tip − H_warn` und reicht ins Zielintervall, zählt sie als **ein Fehlalarm und ein Treffer**. Begründung: Eine Dauerwarnung soll nicht als rechtzeitig belohnt werden, ohne ihren Fehlalarm zu bezahlen.
- **Vorwarnzeit:** `T_tip −` erster Auswertungspunkt im Zielintervall mit W = 1.
- **Fehlalarm-Exposition (aus V6, ausgeschrieben):** `max(0, T_tip − H_warn)` bei Ereignis-Pfaden, `max(0, T_cand − H_warn)` bei Z1-Pfaden, `T_end − (H_warn + ΔT_hold)` bei ereignisfreien Pfaden. Fehlalarmrate = Fehlalarm-Episoden / Exposition. In v1.1 wird sie nur berichtet (mit Lückentoleranz 1 und 0), nicht mehr zur Kalibrierung verwendet.

## 5. Fenster-Labels und Metriken
- **Positiv:** `T_eval ∈ [T_tip − H_warn, T_tip − ΔT_min]`.
- **Negativ:** `T_eval < T_tip − H_warn` auf Ereignispfaden sowie alle Auswertungspunkte auf ereignisfreien Pfaden bis `T_end − (H_warn + ΔT_hold)`.
- **Ausgeschlossen:** `T_eval > T_tip − ΔT_min`.
- **Gewichtung der AUC [FESTLEGUNG, ergänzt von Claude]:** Pfade mit r = 1e-4 haben bis zu ~14.000 Auswertungspunkte, Pfade mit r = 1e-2 nur ~20–150 [BERECHNET]. Ungewichtet würde die gepoolte Gruppen-AUC fast nur die langsamen Zellen messen. Deshalb gewichtete ROC-AUC (P2-A6 präzisiert):
  - **Zelle** heißt hier Konfiguration (M0, r, σ). C_k = Zahl der Konfigurationen der Gruppe, die in Klasse k (positiv bzw. negativ) mindestens einen Pfad mit gültigem Auswertungspunkt haben.
  - Jede solche Konfiguration erhält in Klasse k das Gewicht 1/C_k. Es wird gleichmäßig auf die Pfade verteilt, die in Klasse k **mindestens einen** gültigen Auswertungspunkt haben (P_c,k Pfade → je 1/(C_k·P_c,k)), und innerhalb eines Pfades gleichmäßig auf dessen Punkte dieser Klasse.
  - Pfade ohne Punkte einer Klasse (früher Rausch-Kipp mit `T_tip − H_warn ≤ 0`: keine Negativen; nicht bewertbar: keine Positiven) tragen zu dieser Klasse nichts bei. Ihre Häufigkeit wird je Konfiguration berichtet. Nicht bewertbare Ereignisse zählen bei der Trefferquote weiter als verpasst (D6).
  - Positive und Negative haben damit je Gesamtgewicht 1 (Verhältnis 1:1).
  - **PR-AUC [FESTLEGUNG]:** gleiche Gewichte innerhalb jeder Klasse, aber Klassenverhältnis = natürliche Prävalenz der Gruppe (ungewichtetes Verhältnis aller positiven zu allen negativen Punkten). Begründung: Bei 1:1 wäre die PR-AUC nur eine Umformung der ROC-AUC und würde die seltenen Positiven nicht abbilden. Die Referenzlinie (Prävalenz) wird mitberichtet.
  - Ungewichtete AUC als Sensitivität.
- **Metriken je Gruppe (G-D, G-M, G-R, G-S getrennt) und je Zelle:** ROC-AUC und PR-AUC; beim Arbeitspunkt q Trefferquote, gewichtete Fehlalarmquote, Fehlalarm-Episoden pro Zeiteinheit, Verteilung der Vorwarnzeit; Trefferquote je Δ-Klasse (E-V7). **Zelle = Konfiguration (M0, r, σ):** ROC-AUC (Pfade gleich gewichtet), PR-AUC, Trefferquote und Fehlalarmquote je Konfiguration, rein beschreibend (v1.1, im Code von v1.0 gefehlt).
- **Unsicherheit:** gepaarter Bootstrap über Pfade (Ziehen innerhalb jeder Zelle), 2.000 Wiederholungen, 95-%-Intervalle.

## 6. Entscheidungsregeln und Testfamilien (P2-A4)
- **H-ZP1a:** B5 ist in Gruppe G besser, wenn ΔAUC (B5 − beste von B1a, B1b, B2) ≥ ΔAUC_min und die untere 95-%-Grenze > 0 ist. **Testfamilie:** 3 Gruppen (G-D, G-M, G-R) × 2 Warnhorizonte = **6 Tests, Holm-Korrektur**.
- **H-ZP1b:** Für B4a und B4b je gegen die bessere von B2 und B3:
  - (a) Originaldaten: ΔAUC ≥ ΔAUC_min, untere Grenze > 0.
  - (b) Surrogatkontrolle: `ΔAUC_orig − ΔAUC_surr ≥ ΔAUC_min`, untere Grenze > 0 (gepaarter Bootstrap).
  - Gestützt nur, wenn (a) und (b) gelten. **Testfamilie:** 2 Indikatoren × 3 Gruppen × 2 Warnhorizonte = **12 Tests, Holm-Korrektur** (für (a) und (b) jeweils getrennt).
- **Surrogate [QUELLE]:** IAAFT nach Schreiber & Schmitz (1996). Erhält das Leistungsspektrum und die exakte Randverteilung; eine reine Phasenrandomisierung würde eine Gauß-Verteilung erzwingen und schiefe Randverteilungen als „Nichtlinearität" erscheinen lassen. Anwendung je Fenster auf die trendbereinigten Residuen, 1 Surrogat pro Fenster, höchstens 100 Iterationen oder bis sich die Rangfolge nicht mehr ändert. Fester Seed.
- **G-S** dient nur als Fehlalarm-Referenz und ist nicht Teil der Testfamilien.

## 7. Kippen vor voller Fensterfüllung, Splits, Einschränkungen
- **Nicht bewertbar:** `T_tip − ΔT_min` liegt vor dem ersten vollständigen Fenster. Häufigkeit je Zelle wird berichtet. Behandlung: D6.
- **W-Wahl:** je Verfahren, je Gruppe und je H_warn auf Dev. Da nicht bewertbare Ereignisse als verpasst zählen, bestraft die Dev-Auswahl zu lange Fenster automatisch.
- **Splits:** Dev für W, θ, B0-p und B5-Gewichte. Validation: einmalige Prüfung, keine neue Auswahl. Test: einmalige Endauswertung nach Freeze.
- **Einschränkung K2 (aus v0.3.3, P2-A5):** Szenarien mit subkritischer Drift (K2) sind ausgeschlossen. Die Fehlalarmrate wird daher ohne Systeme geschätzt, die sich der Bifurkation nähern, ohne sie zu überschreiten. In solchen Systemen kann sie höher liegen. Dieser Hinweis steht verbindlich im P2-Bericht.

## 8. Entscheidungen D1–D8 (getroffen 2026-12-03, delegiert von Fatih)
| ID | Entscheidung | Begründung |
|---|---|---|
| D1 | W ∈ {100, 200, 400}, Wahl je Verfahren, Gruppe und H_warn auf Dev | W = 400 ist in schnellen Zellen nahezu nutzlos (bei M0 = 0,5 erst bei T = 56,4 gefüllt, Kippen bei ≈ 60,2) und wird dort durch die Dev-Auswahl verdrängt; in langsamen Zellen kann es nützen. Kein Ausschluss vorab nötig. |
| D2 | H_warn ∈ {20, 200}, beide primär | Kippzeiten [BERECHNET]: schnelle Zellen ≈ 60–210, mittlere ≈ 523–2.023, langsame ≈ 5.050–20.050 |
| D3 | ΔT_min = 1 | entspricht 7–14 Beobachtungen |
| D4 | **v1.1:** θ je Gruppe so, dass die gewichtete Fehlalarmquote auf negativen Punkten ≤ q = 0,05 ist (v1.0: α = 1 Episode pro 1.000 Zeiteinheiten, verworfen) | siehe Abschnitte 4 und 12; q = 0,05 ist eine Festlegung ohne Literaturstandard |
| D5 | ΔAUC_min = 0,05 | **kein Literaturstandard**, reine Festlegung |
| D6 | nicht bewertbar = verpasst (primär), Auswertung ohne sie als Sensitivität | konservativ, ITT wie in P1 |
| D7 | s = 20 | ΔT_eval 1,4–2,8 ≪ H_warn |
| D8 | Vorzeichen wie Abschnitt 3 | kein nachträgliches Umdrehen |

## 9. Korrekturen am Gemini-Audit zu v0.1 (zur Nachvollziehbarkeit)
- P2-A2, Exposition: V6 in `P2_Vorbedingungen.md` enthält bereits `max(0, T_tip − H_warn)`; v0.1 verwies korrekt darauf. Jetzt zusätzlich ausgeschrieben.
- P2-A3, „fast alle Pfade unbewertbar": Bei M0 = 0,5, r = 0,01, W = 400 ist das erste Fenster bei T = 56,4 gefüllt; driftgetriebene Pfade kippen bei ≈ 60,2, also bleibt `T_tip − 1 = 59,2` bewertbar, aber mit nur ≈ 1 Auswertungspunkt. Die Schlussfolgerung (W = 400 dort nutzlos) stimmt, die Begründung war überzogen. Für (1e-2, σ = 0,3) mit vielen frühen Rausch-Kipps trifft sie eher zu.
- D2, Kippzeiten: schnelle Zellen ≈ 60–210 (nicht 60–123), mittlere ab ≈ 523 (nicht 550).
- Ergänzt von Claude: AUC-Gewichtung (Abschnitt 5); Testfamilie über beide Warnhorizonte (Abschnitt 6).
- Schlussprüfung Gemini (v1.0-Entwurf): Freigabe-Empfehlung. Eingearbeitet: P2-A6 (Gewichte nur auf Pfade mit Punkten der Klasse, PR-AUC-Klassenverhältnis), P2-A7 (B5-Training gewichtet).
- Zusätzlich von Claude bei der Einarbeitung ergänzt (nicht von Gemini geprüft): Regel für undefinierte Indikatorwerte (Abschnitt 2), Standardisierung und festes C = 1,0 für B5 (Abschnitt 3), Definition „Zelle = Konfiguration" für die Gewichtung.

## 10. Literaturstand zur Label-Sensitivität (erste Suche, unvollständig)
- Keine Arbeit gefunden, die systematisch misst, wie die Frühwarn-Güte von der Definition des Kipp-Zeitpunkts abhängt. **Kein Nachweis**, dass es keine gibt.
- arXiv:2407.18727 betont die Bedeutung der Definition des Kipp-Intervalls für Kippdetektion und Robustheit von Frühwarnsignalen.
- Vor jedem Neuheitsanspruch: systematische Suche (Begriffe in `Literatur_Vergleichsmatrix.md`).

## 11. Quellen
- Richman, J. S., Moorman, J. R. (2000), *Am. J. Physiol. Heart Circ. Physiol.* 278, H2039–H2049.
- Kraskov, A., Stögbauer, H., Grassberger, P. (2004), *Phys. Rev. E* 69, 066138.
- Lizier, J. T., Prokopenko, M., Zomaya, A. Y. (2012), *Information Sciences* 208, 39–54.
- Schreiber, T., Schmitz, A. (1996), *Phys. Rev. Lett.* 77, 635–638 (IAAFT).
- Bury, T. M. et al. (2021), *PNAS* 118(39), doi:10.1073/pnas.2106140118.

## 12. Änderungen v1.0 → v1.1 (2026-12-04)
- **Anlass:** Dev-Kalibrierung (`calibrate --variant main`, Fatih, 2026-12-04). Validation- und Testdaten waren zu diesem Zeitpunkt weder erzeugt noch ausgewertet.
- **D4 / Schwellenregel:** Die Episodenregel ergab bei θ = −∞ (Dauerwarnung) nur eine Episode pro Pfad und blieb bei langen Pfaden unter α (Überschlag: G-D ≈ 0,4, G-R und G-S ≈ 0,2 Episoden pro 1.000 Zeiteinheiten). Ersetzt durch die gewichtete Fehlalarmquote q = 0,05 auf negativen Punkten (Option A des Änderungsantrags `P2_Aenderungsantrag_v1.1.md`). Die Entscheidung in v1.0 traf Claude im Auftrag von Fatih; beide Gemini-Audits hatten den Fehler nicht erkannt.
- **Zellmetriken:** Abschnitt 5 verlangte sie bereits in v1.0; im Code fehlten sie. Ergänzt, nur beschreibend.
- **Berichtshinweis B2 = B3:** Der Gauß-Proxy ist für ρ ≥ 0 eine monotone Funktion von AC(1) und hat dieselbe Rangfolge; „beste von B2 und B3“ in H-ZP1b ist faktisch B2.
- **Berichtshinweis G-S:** Stationäre Ausbrüche fast nur in einer Zelle; gepoolte G-S-AUC vergleicht teilweise Zellen statt Vorläufer. Maßgeblich sind die Zellwerte.
- **Unverändert:** Hypothesen, Testfamilien, Entscheidungsregeln (AUC), Wahl von W, alle Indikatoren, Labels, Splits, Seeds.
- **Offenlegung:** Die Änderung erfolgte nach Sicht auf Dev-Ergebnisse. Sie betrifft nur sekundäre Metriken; q wurde vor jeder Erzeugung oder Auswertung von Validation- oder Testdaten festgelegt.
