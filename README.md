# ORIGIN-01 · Stufe P1 · Label-Generator (Spezifikation v0.3.3, Anker v0.3.4)

**Status:** Code-Stand v0.3.4 · Konfiguration NICHT eingefroren · keine Evidenz erzeugt
**Autor des Codes:** Claude (auf Anweisung von Fatih). Statisches Audit durch Gemini (v0.3.3, ohne Ausführung).
Die Änderungen in v0.3.4 sind noch nicht von dritter Seite geprüft.

## Was der Code tut
- Simuliert `dX = (M(T) − X²) dT + σ dW`, `M(T) = M0 − r·T`, Euler-Maruyama, Burn-in bei konstantem `M0`.
- Erzeugt nur Ereignislabels nach E1-Main v0.3.3: `T_tip`, `T_confirm`, Z1/Z2/Z3, `Z3_absorbed_before_hold`,
  `Flag_Return_After_Confirm`, `Flag_Below_Separatrix_At_Tip` (inkl. `NOT_APPLICABLE`), U1/U2, `Δ = T_tip − T_bif`,
  `n_rejected_candidates`, Burn-in-Verwurf, Separatrix-Diagnostik `T_sep`, deterministische Referenz `T_tip_det` (σ = 0).
- **Keine Indikatoren, keine gespeicherten Beobachtungsreihen.** Nur Dev-Seeds (bzw. eigener Smoke-Seed-Raum).

## Ablauf
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v          # 31 Tests: 19 Kernel/Simulator, 12 End-to-End/Auswahl (To-Do 7)
python p1_run.py convergence --smoke             # Funktionstest, keine Evidenz
python p1_run.py main --smoke
python p1_run.py select --smoke
# Erst nach Freeze von config_p1.json (status = "FROZEN", frozen_by, frozen_at):
python p1_run.py convergence
python p1_run.py main
python p1_run.py select
```
Ohne Freeze verweigert der Runner alles außer `--smoke`. Beim Start wird die Konfiguration geprüft
(Haltedauern auf dem Gitter, `X_floor < X_escape < 0`, stationäre Kontrolle vorhanden). Jede Stufe schreibt
`manifest_<stufe>.json` mit SHA-256 der Skripte und der Konfiguration sowie Versionen und Kommandozeile.

## Ausgaben (`results/`)
| Datei | Inhalt |
|---|---|
| `convergence_labels.csv`, `convergence_report.json` | Pfadweise Konvergenz dt ↔ dt/10, gewähltes dt, gesperrte Labels |
| `configs.csv` | je Generator-Konfiguration: `T_burn_in`, `T_end`, `T_end_ext`, `T_bif`, `ΔT_obs`, `δ_bif`, `R_noise(M0)` |
| `main_labels.csv` | eine Zeile je Pfad × Label-Kandidat |
| `z1_extension_labels.csv` | gleicher Seed, verlängertes `T_end` (Z1 immer, Z2 bei r > 0) |
| `det_reference.csv` | σ = 0-Referenz je (M0, r) |
| `summary_by_config.csv` | Prävalenz, Z-Raten, Best/Worst-Schranken, Verschiebung durch Verlängerung, Flags, Δ-Quantile, Grauzonenanteil, Rauschvorschub |
| `selection_report.json` | Auswahlregel, Z1-Schranken je Kandidat, P1-Abnahme, einzufrierende Parameter |

## Umfang und Laufzeit (gemessen, 1 Kern)
- 48 Generator-Konfigurationen × 500 Pfade = **24.000 Hauptläufe**, 17 Label-Kandidaten je Pfad.
- Etwa 17–18 Mio. Integrationsschritte/s bei 17 Kandidaten.
- Hauptlauf grob 2 Stunden, Konvergenzstufe grob 15–20 Minuten auf einem Kern. Mehrere Kerne verkürzen das annähernd proportional.

## Änderungen v0.3.3 → v0.3.4
| Quelle | Änderung |
|---|---|
| Gemini A1 | Separatrix-Diagnostik prüft bei Absorption `X < −√M` explizit (vorher implizit über `X_floor`) |
| Gemini A3 | `selection_report.json` weist Z1-Best/Worst-Schranken je Kandidat aus (gepoolt D1 und größte Breite je Konfiguration). Die Breite entspricht der Z1-Rate und ist gepoolt bereits durch `max_z1_rate_D1` begrenzt. |
| Gemini B2 | **Abweichend vom Vorschlag:** keine stille Rundung von `dT_hold` mit `ceil_to`, weil das vorab festgelegte Werte verändern würde. Stattdessen bricht der Start ab, wenn ein Wert nicht auf dem Gitter liegt. |
| Gemini B3 | Fehlt `r = 0`, bricht der Runner ab, statt das R6-Kriterium still zu bestehen |
| Gemini B1, B4 | Kein Fehler (B1: Zufallsstrom ist unabhängig von der Paketgröße, getestet). Keine Änderung. |
| Gemini 3.2 | Zwei Unit-Tests übernommen (U1/`NOT_APPLICABLE`; Absorption exakt bei `T_end`) |
| To-Do 7 | 11 End-to-End-Tests plus 1 Test der Auswahlregel (zusammen 12): alle drei Stufen über die CLI, Determinismus bei 1 und 2 Prozessen, Manifest-Prüfsummen, Zeilenzahlen, Report-Struktur, Schranken-Konsistenz, fünf Sperren |
| Auswahlregel | Unter allen Kandidaten, die die Gates bestehen: 1. flachstes `X_escape`, 2. kürzestes `dT_hold`, 3. geringstes `mean_rejected_D1`, 4. geringste `z1_rate_D1`. Vorher entschied die Rastergrenze mit. Test: `TestSelectionRule`. |
| Entscheidung 1B | `n_rep = 500`, `c_post = 8.0` |
| Entscheidung 2A | Konvergenzregel wie implementiert (bereits in v0.3.3 enthalten) |
| Entscheidung 3C | Raster `X_escape ∈ {−0,25; −0,5; −1; −1,5; −2; −3}`, `dT_hold ∈ {0,1; 0,2; 0,25; 0,5}` unter `dT_hold < 0,5/|X_escape|` → 17 Kandidaten. **Konkrete Werte: Vorschlag Claude.** |

## Eigene Festlegungen über den Text von v0.3.3 hinaus
1. **Konvergenzregel (2A):** größtes zulässiges dt (`dt ≤ 0,01/|X_floor|`), gegen dt/10 verifiziert. Nicht konvergente Labels werden gesperrt.
2. **Burn-in-Verwurf je Label-Kandidat**, weil die Prüfung von `X_escape` abhängt. Absorption im Burn-in verwirft alle.
3. **Gepaarte Labels:** alle Kandidaten auf derselben Rauschrealisierung.
4. **Zahlenwerte** in `config_p1.json` sind Vorschläge bis zum Freeze.
5. Z1-Verlängerung auch für Z2-Fälle in D1, mit automatischer Präfix-Prüfung.

## Bekannte Grenzen
- Euler-Maruyama, starke Ordnung 0,5. Schwellenkreuzungen werden nur auf Gitterpunkten erkannt (keine
  Brownsche-Brücken-Korrektur). Das erzeugt eine kleine systematische Verspätung von `T_tip`, die die Konvergenzstufe misst.
- K2/K3 und D2 sind nicht enthalten (Scope v0.3.3).
