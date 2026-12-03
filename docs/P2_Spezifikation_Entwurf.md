# ORIGIN-01 · Stufe P2 · Spezifikation (Entwurf v0.1)

**Status:** Entwurf · Audit durch Gemini ausstehend · Entscheidungen D1–D8 durch Fatih offen · **keine Codefreigabe**
**Entwurf:** Claude (Programmierer) · **Grundlage:** Spezifikation v0.3.3, Anker v0.3.4, P1-Bericht (B1–B5), `P2_Vorbedingungen.md` (E-V1, E-V2, E-V7 entschieden)
**Kennzeichnung:** [QUELLE] = aus Literatur · [FESTLEGUNG] = Designentscheidung · [VORSCHLAG] = noch zu entscheiden

## 0. Forschungsfrage und Hypothesen (aus v0.3.3, unverändert)
- **H-ZP1a:** Der kombinierte Merkmalsvektor (B5) erreicht in mindestens einer Regime-Gruppe bei gleichem Fehlalarm-Budget eine um mindestens ΔAUC_min höhere ROC-AUC als die beste einfache Baseline (Zeit B1a, Varianz B1b, AC(1) B2).
- **H-ZP1b:** Nichtlineare Maße (SampEn, AIS nach KSG) liefern gegenüber dem Gauß-Proxy für AIS und AC(1) einen Beitrag, der auf linear erhaltenden Surrogaten verschwindet.
- Beide Hypothesen dürfen scheitern. Ein Nullbefund ist ein gültiges Ergebnis.

## 1. Daten
- Beobachtungsreihen nach V1 (`P2_Vorbedingungen.md`): `n_obs = round(κ·τ_return(M0)/ΔT_int)`, κ = 0,2 (Haupt), 0,5 (Sensitivität), Beobachtung ab T = 0, kein Burn-in als Vorgeschichte, Ende bei `min(T_end, T_absorb)`.
- Dev: P1-Pfade (Labels übernommen). Validation/Test: je 200 Pfade pro Konfiguration, neue Seeds (V2).
- Ereignis-Definition fest: `X_escape = −1,5`, `ΔT_hold = 0,1`.

## 2. Indikatoren (kausal, gleitendes Fenster aus W Beobachtungen)
Alle Werte zum Zeitpunkt T_obs nutzen nur die letzten W Beobachtungen ≤ T_obs.
- **Trendbereinigung [FESTLEGUNG]:** Im Fenster wird eine lineare Ausgleichsgerade abgezogen (nur Fensterdaten). Als Sensitivität wird zusätzlich ohne Trendbereinigung gerechnet (Pflicht aus v0.2 für AC(1)).
- **Varianz (B1b):** Stichprobenvarianz der Residuen.
- **AC(1) (B2):** Lag-1-Korrelation der Residuen.
- **AIS, Gauß-Proxy (B3):** `−½·ln(1 − ρ₁²)` aus AC(1). Zusätzlich Schiefe und Kurtosis als B3b.
- **SampEn (B4a):** m = 2, Toleranz r = 0,2 · Standardabweichung der Residuen im Fenster [FESTLEGUNG, verbreitete Standardwahl]. Verfahren nach Richman & Moorman (2000) [QUELLE]. Ohne Treffer der Länge m+1 ist der Wert undefiniert: dann keine Warnung, der Anteil solcher Fenster wird berichtet.
- **AIS, KSG (B4b):** Vergangenheitslänge k = 1, Schätzer nach Kraskov, Stögbauer, Grassberger (2004) mit 4 Nachbarn, Maximumsnorm [QUELLE].
- **Normalform-Fit (erweiterte Baseline):** Kleinste-Quadrate-Schätzung von m̂ aus `x_{n+1} − x_n ≈ (m − x_n²)·ΔT_obs` im Fenster; Score = −m̂.
- **Gestrichen mit Begründung:** AR(1)-α-Schätzer (bei Lag 1 praktisch identisch mit AC(1), wäre eine doppelte Baseline). TIPMOC (keine geprüfte Implementierung verfügbar; wird nachgeholt, sobald eine Referenzimplementierung vorliegt).

## 3. Scores und Warnungen
- **Score [FESTLEGUNG]:** `S(T_obs) = Vorzeichen · (I(T_obs) − I_ref)` mit I_ref = Wert im ersten vollständigen Fenster des Pfades.
- **Vorzeichen vorab festgelegt** und nach Ergebnissen nicht mehr umgedreht: +1 für Varianz, AC(1), AIS (beide), −m̂; −1 für SampEn (erwartet: regelmäßiger vor dem Kippen). Zeigt sich in Dev die Gegenrichtung, ist das ein Befund und wird nicht korrigiert.
- **Zeit-Baseline B1a:** Score = T_obs.
- **Kombination B5:** logistische Regression auf [AC(1), SampEn, AIS-KSG], trainiert ausschließlich auf Dev-Fenstern.
- **Warnung:** `W(T_obs) = 1`, wenn `S > θ`. θ wird je Verfahren auf Dev so gewählt, dass die Fehlalarmrate dem Budget α entspricht (Budget-Parität, D4). Warnepisoden und Treffer-Regel wie in v0.3.3.
- **Auswertungsraster:** Indikatoren werden an jedem s-ten Beobachtungspunkt berechnet (D7), aus Laufzeitgründen bei langen Pfaden.

## 4. Fenster-Labels und Metriken
- **Positiv:** `T_obs ∈ [T_tip − H_warn, T_tip − ΔT_min]`.
- **Negativ:** `T_obs < T_tip − H_warn` auf Ereignispfaden sowie alle Fenster auf ereignisfreien Pfaden bis `T_end − (H_warn + ΔT_hold)`.
- **Ausgeschlossen:** `T_obs > T_tip − ΔT_min`.
- **Fehlalarm-Exposition:** wie in V6, Ende bei `max(0, T_tip − H_warn)`.
- **Metriken je Regime-Gruppe (G-D, G-M, G-R, G-S) und je Zelle:** ROC-AUC und PR-AUC auf Fenster-Ebene; Trefferquote, Fehlalarme pro Zeiteinheit und Verteilung der Vorwarnzeit bei Budget-Parität; Trefferquote je Δ-Klasse (E-V7).
- **Unsicherheit:** gepaarter Bootstrap über Pfade (nicht über Fenster), 2.000 Wiederholungen, 95-%-Intervalle.
- **Entscheidungsregel H-ZP1a:** Verfahren A ist in Gruppe G besser als B, wenn ΔAUC ≥ ΔAUC_min (D5) und die untere Grenze des 95-%-Intervalls > 0 ist. Primäre Testfamilie: B5 gegen die beste der Baselines B1a, B1b, B2 in G-D, G-M und G-R (3 Tests, Holm-Korrektur).
- **H-ZP1b:** gleicher Vergleich B4 gegen B3 bzw. B2; zusätzlich auf phasenrandomisierten Surrogaten, die die lineare Autokorrelation erhalten. Bleibt der Vorteil auf Surrogaten bestehen, stammt er nicht aus Nichtlinearität.

## 5. Kippen vor voller Fensterfüllung
- Ein Ereignis heißt **nicht bewertbar**, wenn `T_tip − ΔT_min` vor dem ersten vollständigen Fenster liegt.
- Häufigkeit je Zelle wird berichtet. Behandlung in der Primärauswertung: D6.

## 6. Verwendung der Splits
- **Dev:** Wahl von W (aus der Kandidatenmenge D1), θ, Gewichte für B5.
- **Validation:** einmalige Prüfung der Dev-Festlegungen. Keine erneute Auswahl.
- **Test:** einmalige Endauswertung nach Einfrieren von `config_p2.json`.

## 7. Entscheidungen für Fatih (vor dem Freeze)
| ID | Frage | Vorschlag | Begründung |
|---|---|---|---|
| D1 | Kandidaten für die Fensterlänge W (Beobachtungspunkte) | {100, 200, 400}, Wahl je Verfahren auf Dev | deckt kurze und lange Fenster ab; Auswahl nur auf Dev |
| D2 | Warnhorizont H_warn (Zeiteinheiten) | zwei feste Varianten: 20 und 200 | 20 passt zu schnellen Driftzellen (Kippen ≈ 60 nach T = 0), 200 zu langsamen |
| D3 | Mindestvorlauf ΔT_min | 1 Zeiteinheit (≈ 7–14 Beobachtungen) | eine Warnung unmittelbar vor dem Kippen ist wertlos |
| D4 | Fehlalarm-Budget α | 1 Fehlalarm-Episode pro 1.000 Zeiteinheiten | gleiches Budget für alle Verfahren |
| D5 | Mindesteffekt ΔAUC_min | 0,05 | spürbarer Unterschied; **kein Literaturstandard**, reine Festlegung |
| D6 | nicht bewertbare Ereignisse | primär als verpasst gezählt, zusätzlich Auswertung ohne sie | konservativ, passt zum ITT-Estimand aus P1 |
| D7 | Auswertungsraster s | jeder 20. Beobachtungspunkt | Laufzeit; die Auflösung bleibt deutlich feiner als H_warn |
| D8 | Vorzeichen der Scores | wie in Abschnitt 3 | vorab festgelegt, kein späteres Umdrehen |

## 8. Literaturstand zur Label-Sensitivität (erste Suche, unvollständig)
- Eine erste Websuche fand keine Arbeit, die systematisch misst, wie die Frühwarn-Güte von der Definition des Kipp-Zeitpunkts abhängt. Das ist **kein Nachweis**, dass es keine gibt.
- Eine Arbeit zu Klima-Netzwerken betont, dass die genaue Definition des Kipp-Intervalls für die Analyse von Kippdetektion und die Robustheit der Frühwarnsignale wichtig ist (arXiv:2407.18727).
- Vor jedem Neuheitsanspruch: systematische Suche mit den Begriffen aus `Literatur_Vergleichsmatrix.md`.

## 9. Quellen
- Richman, J. S., Moorman, J. R. (2000), *Am. J. Physiol. Heart Circ. Physiol.* 278, H2039–H2049.
- Kraskov, A., Stögbauer, H., Grassberger, P. (2004), *Phys. Rev. E* 69, 066138.
- Lizier, J. T., Prokopenko, M., Zomaya, A. Y. (2012), *Information Sciences* 208, 39–54 (AIS).
- Bury, T. M. et al. (2021), *PNAS* 118(39), doi:10.1073/pnas.2106140118.
