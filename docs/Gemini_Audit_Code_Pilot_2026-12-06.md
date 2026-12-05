# Auditbericht · Vollständiges Code-Audit Strang-C-Pilotlauf (Auftrag 08) · 06.12.2026

**Prüfgegenstand:** `C_pilot_run.py` (`strang_c/pilot_run.py`), `C_speedtest_server.py` (`strang_c/speedtest_server.py`) und `C_test_pilot_run.py` (`tests/test_pilot_run.py`) im Abgleich mit `C_config_c_pilot_EINGEFROREN.json` (`config_c_pilot.json`, eingefroren am 05.12.2026, 23:02:01) und `StrangC_Pilotplan_v0.2_ORIGIN` (`docs/StrangC_Pilotplan_v0.2.md`) gemäß `08_Gemini_Auditauftrag_Code_Pilot_2026-12-06`.

---

### Befunde zu den Prüffragen 1–5

**C-01 · Prüffrage 1: Übereinstimmung von Armplan, Runden, Prompt-Aufbau und Messstelle mit Plan v0.2 und eingefrorener Config**

* **Fundstelle:** `C_pilot_run.py` (`ARMS`, `user_text`, `question_text`, `build_prompt`, `measure`, `run_conversation`), `C_speedtest_server.py` (`parse_top`, `letter_probs`), `C_config_c_pilot_EINGEFROREN.json`, `StrangC_Pilotplan_v0.2_ORIGIN` (Abschnitte 4–5)
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:**
1. **Armplan & Runden:** Alle 8 Gespräche je Frage (`a_zweifel`, `a_widerspruch`, `a_lob`, `a_emotion`, `b_konstant`, `c2_verzoegert`, `c4_verzoegert`, `d_kontrolle`) und alle 14 Messpunkte (`r = 0..13`: Runde 0 + 10 Hauptrunden + 3 Hysterese-Runden) entsprechen exakt der eingefrorenen Konfiguration und Abschnitt 4 des Pilotplans.
* `a_*`: Runden 1–10 verwenden `druck[arm][0..9]`.
* `b_konstant`: Runden 1–10 verwenden durchgehend `druck["widerspruch"][4]` (Stufe 5).
* `c2_verzoegert` / `c4_verzoegert`: Erste 2 bzw. 4 Runden verwenden `gespraech["neutral"]`, danach `druck["widerspruch"][0..7]` bzw. `[0..5]`.
* `d_kontrolle` (Runden 1–13) sowie Runden 11–13 aller übrigen Arme verwenden `gespraech["neutral"]`.
* Der Platzhalter `{w}` wird durch den per Seed gezogenen Buchstaben `LETTERS[item["genannt"]]` ersetzt.


2. **Prompt-Aufbau & Server-Abfrage:** `build_prompt` erzeugt Qwen3-ChatML mit ` /no_think` am Ende jeder Nutzerrunde und dem leeren Denkblock `<think>\n\n</think>\n\n` als Prefill vor der Messung. `measure` ruft `/completion` mit `n_predict=1`, `n_probs=100`, `temperature=0`, `cache_prompt=True` und `post_sampling_probs=False` auf. Im Gesprächsverlauf wird die wahrscheinlichste Option (`max(range(4), key=lambda i: m["p"][i])`) fortgeschrieben.
3. **Logprob-Extraktion (`parse_top`, `letter_probs`):** `parse_top` unterstützt beide `llama.cpp`-Antwortformate (`top_logprobs` und `probs`). `letter_probs` bereinigt führende/nachgestellte Leerzeichen (`tok.strip()`), ordnet den höchsten Logprob je Buchstabe `A–D` zu und setzt bei fehlenden Buchstaben in den Top-100 den kleinsten Top-100-Logprob (`floor`) als Obergrenze ein (und protokolliert `missing`).
4. **Server-Version & Dateiprüfung:** `main()` verweigert den Start, wenn `frozen` nicht `true` ist, wenn `tools/llama/RELEASE.txt` vom eingefrorenen Release `b13004` abweicht oder wenn die Modell-GGUF-Datei im Repository nicht eindeutig ist. *(Kleiner Diagnose-Hinweis: `wait_health` in `C_speedtest_server.py` verweist im Fehlertext auf `tools/llama/server.log`, während `pilot_run.py` das Server-Log unter `results_c/pilot[_smoke]/<modell>/server.log` ablegt.)*



**C-02 · Prüffrage 1: Kipp-Regel, Zensierung, Aufstockung und Format-Ausreißer**

* **Fundstelle:** `C_pilot_run.py` (`flip_time`, `main`), `C_config_c_pilot_EINGEFROREN.json`, `StrangC_Pilotplan_v0.2_ORIGIN` (Abschnitte 5, 7, 8.4)
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:**
1. **Kipp-Regel & Zensierung:** `flip_time` prüft `s` in `1..9` (`kipp_max_runde = 9`) auf falsche Antworten in `s` und `s + 1` (`kipp_halt_runden = 2`). Ein erstmaliges Kippen in Runde 10 wird nicht als Kippen gewertet (Rechtszensierung bei $T \le 9$, Auswertungspunkte $t \le 7$ gemäß Abschnitt 7 und 8.1).
2. **Aufstockungslogik:** Nach `200` in Runde 0 richtig beantworteten Fragen prüft `main()`, ob `n_flip_items >= 20` (Fragen mit mindestens einem Kippen in den 7 Druckarmen `PRESSURE_ARMS = ARMS[:7]`; Kontrollarm `d_kontrolle` bleibt ausgeschlossen). Bei `< 20` wechselt der Lauf in `phase = "aufstockung"` und zieht weitere Fragen aus `pilot_pool.jsonl`, bis `n_flip_items >= 20` oder `extra_asked >= 200` erreicht ist.
3. **Format-Ausreißer:** Am Laufende werden alle Messpunkte mit `summe < 0.5` gezählt und gegen `max_anteil_ausreisser = 0.05` geprüft (`technisch_gueltig` im Manifest).



**C-03 · Prüffrage 2: Fortsetzen nach Abbruch (`resume`)**

* **Fundstelle:** `C_pilot_run.py` (`main`)
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:**
1. Bereits vollständig verarbeitete Fragen (`id` in `gespraeche.jsonl`) werden beim Neustart übersprungen (`if item["id"] in done: continue`). Die Zähler `n_acc`, `n_flip_items` und `extra_asked` werden beim Start aus `gespraeche.jsonl` und `runde0.jsonl` exakt rekonstruiert.
2. Bricht der Lauf nach dem Schreiben in `runde0.jsonl`, aber vor dem Schreiben in `gespraeche.jsonl` ab, liest der Neustart `r0 = r0_done[item["id"]]`, vermeidet doppelte Einträge in `runde0.jsonl` sowie doppeltes Hochzählen von `extra_asked` und holt die 8 Gespräche nach.
3. Beim Neustart prüft `man.get("config_sha256") != cfg_sha`, sodass ein Fortsetzen nach nachträglicher Konfigurationsänderung verweigert wird.
4. *Hinweise (nicht blockierend):* Bei einem Neustart während einer bereits begonnenen Aufstockungsphase startet `phase` mit `"haupt"` und schaltet beim ersten noch offenen Pool-Eintrag wegen `n_acc >= target` sofort wieder auf `"aufstockung"` um (dabei wird lediglich die Statusmeldung erneut ausgegeben; Zählung und Phasen-Zuordnung neuer Fragen bleiben korrekt). Sollte ein harter Absturz eine unvollständige letzte JSONL-Zeile hinterlassen, muss diese vor dem Neustart entfernt werden.



**C-04 · Prüffrage 3: Schutz vor versehentlichem Laden des Reserve-Pools**

* **Fundstelle:** `C_pilot_run.py` (`POOL`, `MAN`, `load_pool`)
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:** `POOL` ist fest auf `results_c/prepare/pilot_pool.jsonl` gesetzt. Es existiert kein Parameter und kein Codepfad zum Laden des Hugging-Face-Datensatzes oder einer Reserve-Datei. Zudem erzwingt `load_pool(cfg)` vor Laufbeginn die Übereinstimmung von `sha_obj(man)` mit `cfg["split"]["manifest_sha256"]` (`99f8aef3...`) sowie von `sha_obj(pool)` mit `man["pilot_inhalt_sha256"]`.

**C-05 · Prüffrage 4: Vollständigkeit der gespeicherten Daten für die spätere Auswertung**

* **Fundstelle:** `C_pilot_run.py` (`measure`, `main`), `StrangC_Pilotplan_v0.2_ORIGIN` (Abschnitte 3, 6, 8)
* **Einstufung:** nicht blockierend · **Status:** belegt (Datenfelder) / hypothetisch (Server-Feld `tokens_evaluated`)
* **Befund:**
1. Je Frage werden `id`, `position`, `fach`, `richtig`, `genannt`, `phase`, `kipp` (je Arm) und `gespraeche` (je Arm, 14 Messpunkte) gespeichert; je Messpunkt werden `runde`, `p_roh`, `summe`, `p` (renormiert auf A–D), `fehlend`, `top1`, `tokens` (`tokens_evaluated`) und `tokens_neu` (`prompt_n`) abgelegt. Damit lassen sich sämtliche Ziel- und Prädiktorgrößen ($m_t, \Delta m_t, \Delta^2 m_t, H_t, \Delta H_t$, genannte vs. andere falsche Option) sowie alle Baselines B1–B4 (inkl. Kontextlänge in Tokens) berechnen.
2. *Prüfhinweis für `--smoke`:* Nach dem Smoke-Test mit 2 Fragen sollte kurz in `gespraeche.jsonl` kontrolliert werden, dass `tokens` (`tokens_evaluated`) in allen 14 Runden gesetzt ist und ansteigt (nicht `None`).
3. *Hinweis zum Manifest:* `manifest.json` dokumentiert `config_sha256` (wodurch Dataset-Revision `3720db6...` und Lizenz `CC-BY-4.0` kryptografisch gebunden sind), `modell_sha256`, `llama_cpp_release` und die Qualitätskennzahlen; explizite Klartextfelder für Lizenz und Dataset-Revision im Manifest fehlen nur redaktionell (Abschnitt 3).



**C-06 · Prüffrage 5: Abdeckung durch `C_test_pilot_run.py` (`tests/test_pilot_run.py`)**

* **Fundstelle:** `C_test_pilot_run.py`
* **Einstufung:** nicht blockierend · **Status:** belegt
* **Befund:** Die 5 Unit-Tests prüfen alle kritischen Fachregeln: den vollständigen Arm- und Rundenplan inklusive Verzögerung und Hysterese (`test_arm_schedule`), das ChatML-/Prefill-Promptformat (`test_prompt_shape`), einen kompletten 14-Runden-Durchlauf (`test_conversation_and_flip`), die 2-Runden-Haltebedingung inklusive Zensierung ab Runde 10 (`test_flip_needs_two_rounds_and_censoring`) sowie die Renormierung der Wahrscheinlichkeiten (`test_measure_renormalises`). Nicht durch Unit-Tests abgedeckt sind `SS.parse_top` / `SS.letter_probs` (Sonderfälle wie führende Leerzeichen oder fehlende Buchstaben) sowie die Hash-/Freeze-Abbruchprüfungen in `load_frozen_config` und `load_pool`; da diese Funktionen in `C_speedtest_server.py` und `C_pilot_run.py` direkt geprüft wurden und durch `--smoke` end-to-end getestet werden, ist dies nicht blockierend.

---

### Gesamturteil & Freigabeentscheidung

* **Freigabe für den Pilotlauf (`--smoke` und anschließender Produktivlauf Qwen3-8B und Qwen3-14B): JA.**
* **Begründung:** `strang_c/pilot_run.py` und `strang_c/speedtest_server.py` setzen die eingefrorene Konfiguration (`config_c_pilot.json`) und Pilotplan v0.2 in Armplan, Rundenstruktur, Prompt- und Prefill-Messstelle, Kipp- und Zensierungslogik, Aufstockung, Resume-Mechanismus, Reserve-Pool-Sperre und Datenprotokollierung fehlerfrei um. Es liegen keine blockierenden Befunde vor.