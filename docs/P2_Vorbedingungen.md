# ORIGIN-01 · P2-Vorbedingungen (To-Do 6 und To-Do 8)

**Status:** Entwurf v2 nach Audit Gemini (2026-12-03) · E-V1 entschieden, E-V2 und E-V7 vorläufig (Annahme, Bestätigung durch Fatih offen) · keine Codefreigabe für P2
**Entwurf:** Claude (Programmierer), auf Basis von P1-Bericht (Befunde B1–B5) und Geminis Audit vom 2026-12-03
**Zweck:** Festlegung der Schnittstelle zwischen dem eingefrorenen P1-Stand und dem P2-Indikatorlauf. Die P2-Spezifikation selbst (Indikatoren, Fenster, Baselines, Metriken) folgt in einem eigenen Dokument.

## Unveränderliche Übernahmen aus P1
- Code-Stand P1 v0.3.4_r2, `config_p1.json` eingefroren (Commit `ebfe8f2`).
- Ereignis-Definition: `X_escape = −1,5`, `ΔT_hold = 0,1`, `ΔT_int = 0,001`, `X_floor = −10`, T_end- und Burn-in-Regeln wie in P1. In P2 findet **keine erneute Label-Auswahl** statt.

## V1 · Beobachtungsgitter (To-Do 6)
- `n_obs = round(κ · τ_return(M0) / ΔT_int)`, Bedingung `n_obs ≥ 1`, mit `τ_return(M0) = 1 / (2·√M0)`.
- κ = 0,2 als Hauptstufe, κ = 0,5 als Sensitivitätsstufe. Bei ΔT_int = 0,001 ergibt das:

| M0 | n_obs (κ = 0,2) | κ_eff | n_obs (κ = 0,5) | κ_eff |
|---|---|---|---|---|
| 0,5 | 141 | 0,1994 | 354 | 0,5006 |
| 1,0 | 100 | 0,2000 | 250 | 0,5000 |
| 2,0 | 71 | 0,2008 | 177 | 0,5006 |

- Beobachtet wird an den Indizes `k = 0, n_obs, 2·n_obs, …` ab T = 0, ohne Zufallsversatz und ohne Messrauschen (Messrauschen nur als spätere Sensitivitätsstufe).
- Jede Konfiguration protokolliert `n_obs`, `ΔT_obs,eff` und `κ_eff`.
- Die Beobachtungsreihe endet bei `min(T_end, T_absorb)`. Ein Indikatorwert zum Zeitpunkt T_obs nutzt nur Beobachtungen ≤ T_obs.
- **E-V1 entschieden (Fatih, 2026-12-03):** Beobachtungen aus dem Burn-in zählen **nicht** als Vorgeschichte. Beobachtet wird erst ab T = 0.
- Beobachtungspunkte nur für `m · n_obs ≤ min(k_end, k_absorb)`. Zwischen dem letzten Beobachtungspunkt und einer Absorption wird nicht extrapoliert (Audit Gemini).
- Pfade, die kippen, bevor das erste Indikatorfenster der Länge W gefüllt ist, brauchen eine eigene Regel. Sie wird in der P2-Spezifikation zusammen mit W festgelegt (Audit Gemini).

## V2 · Pfade und Splits
- **Dev:** exakt die P1-Hauptpfade (gleiche Seeds: Stufe 2, Split 0). Labels aus P1 werden wiederverwendet.
- **Validation / Test:** neue Seeds (Split 1 bzw. 2), erzeugt mit unverändertem P1-Code und eingefrorener Ereignis-Definition. Labels werden dort nur berechnet, nicht ausgewählt.
- D2 und K2/K3 bleiben ausgeschlossen.
- Seed-Ableitung: `SeedSequence(master_seed, spawn_key = (Stufe, Split, cfg_idx, rep))`. P1 nutzt Stufe 1 (Konvergenz) und Stufe 2 mit Split 0 (Dev). Die Z1-Verlängerung hat **keine** eigene Stufe, sie verwendet denselben Seed wie der Dev-Pfad (Präfix-Eigenschaft). Validation und Test laufen auf Stufe 2 mit Split 1 bzw. 2, ihre Schlüssel sind damit verschieden von allen P1-Schlüsseln. Der P2-Code prüft das zusätzlich mit einem Test (Audit Gemini).
- **E-V2 vorläufig (Annahme):** je 200 Pfade pro Konfiguration für Validation und Test (9.600 je Split). Empfehlung von Claude und Gemini. Bestätigung durch Fatih offen.

## V3 · Gemeinsame Stichprobe beim Burn-in (To-Do 8a) [BELEGT aus P1]
- Für das gewählte Label gab es in P1 **keinen einzigen** Burn-in-Verwurf. Für die Hauptauswertung von P2 stellt sich die Frage daher nicht.
- Verwürfe gab es nur bei `X_escape = −0,25` (M0 = 0,5, σ = 0,3; 2 bis 5 Pfade je Konfiguration).
- Regel für die Label-Sensitivitätsanalyse (Roadmap Teil 4, Punkt 1): Kandidaten werden auf der Schnittmenge der für alle Kandidaten gültigen Pfade verglichen. Die Auswertung auf der jeweils eigenen Stichprobe wird zusätzlich berichtet.

## V4 · Diagnoseklasse „tiefe reversible Auslenkung" (To-Do 8b)
- **Definition:** Pfad mit Status Z2 (kein bestätigtes Ereignis bis T_end), der dennoch einen Separatrix-Durchgang hatte (`T_sep` vorhanden, also X < −√M bei M > 0).
- Kein zusätzlicher freier Parameter: Die Schwelle ist die physikalische Separatrix selbst.
- Berichtet je Konfiguration: Anzahl, Anteil an Z2-Pfaden. Für Ereignis-Pfade zusätzlich die Verteilung von `T_tip − T_sep`.
- In P2 werden diese Pfade als ereignisfrei gewertet (gemäß E1). Warnungen auf ihnen zählen als Fehlalarme und werden zusätzlich gesondert ausgewiesen.

## V5 · Regime-Trennung (aus B1) – vorab festgelegt
Gruppen aus dem P1-Anteil der Ereignisse vor T_bif (U2), ermittelt nur aus Labels, ohne Indikatoren:

| Gruppe | Zellen (r, σ) | U2-Anteil in P1 |
|---|---|---|
| G-D: driftgetrieben | (1e-4, 0,01), (1e-3, 0,01), (1e-3, 0,05), (1e-2, 0,01), (1e-2, 0,05), (1e-2, 0,1) | ≤ 0,07 |
| G-M: gemischt | (1e-3, 0,1), (1e-2, 0,3) | 0,54 – 0,58 |
| G-R: rauschgetrieben | (1e-4, 0,05), (1e-4, 0,1), (1e-4, 0,3), (1e-3, 0,3) | ≥ 0,92 |
| G-S: stationär | r = 0, alle σ | – |

- **Primärauswertung:** je Gruppe und je Zelle. Ein über alle Zellen gepoolter Wert ist nur sekundär und wird ausdrücklich so gekennzeichnet.
- Die Gruppenzuordnung wird mit diesem Dokument eingefroren und nach P2-Ergebnissen nicht mehr verändert.

## V6 · Fehlalarme und stationäre Ausbrüche (aus B2)
- Stationäre Ausbrüche (P1: 17 von 500 bei M0 = 0,5, σ = 0,3) sind echte Ereignisse. Warnungen im gültigen Fenster davor zählen als Treffer.
- Fehlalarm-Exposition je Pfad (präzisiert nach Audit Gemini): `max(0, T_tip − H_warn)` bei Ereignis-Pfaden, `max(0, T_cand − H_warn)` bei Z1-Pfaden, `T_end − (H_warn + ΔT_hold)` bei ereignisfreien Pfaden. Begründung: Warnungen ab T_tip − H_warn sind Treffer oder verspätet, nie Fehlalarme. Sonst würde der Nenner der Fehlalarmrate künstlich vergrößert.
- Berichtet: Fehlalarme pro Zeiteinheit je Gruppe, die Gruppe G-S getrennt.

## V7 · Δ als kontinuierliche Größe (aus B5) – vorab festgelegt
- Zusätzlich zur U1/U2-Klasse wird die Trefferquote in festen Δ-Klassen berichtet (Zeiteinheiten):
  `(−∞, −1000]`, `(−1000, −100]`, `(−100, −10]`, `(−10, +10]`, `(+10, +∞)`.
- **E-V7 vorläufig (Annahme):** Klassengrenzen wie oben. Empfehlung von Claude und Gemini. Bestätigung durch Fatih offen. Sie müssen vor dem P2-Lauf eingefroren sein.

## Entscheidungen (Fatih)
| ID | Frage | Stand |
|---|---|---|
| E-V1 | Burn-in als Vorgeschichte für Fenster? | **entschieden: nein** (Fatih, 2026-12-03) |
| E-V2 | Pfade je Konfiguration für Validation/Test | vorläufig je 200, Bestätigung offen |
| E-V7 | Δ-Klassengrenzen | vorläufig wie in V7, Bestätigung offen |

Nach Audit und Entscheidungen folgt die eigentliche P2-Spezifikation: Indikatoren AC(1), SampEn, AIS, Fensterlänge W, Warnschwelle θ, H_warn, ΔT_min, Baselines und Metriken.
