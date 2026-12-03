"""ORIGIN-01 · Stufe P1 · Runner (Spezifikation v0.3.3)

Stufen (Reihenfolge verbindlich):
  python p1_run.py convergence  --config config_p1.json --out results
  python p1_run.py main         --config config_p1.json --out results
  python p1_run.py select       --config config_p1.json --out results
Funktionstest ohne Evidenzwert:  zusaetzlich --smoke  (eigener Seed-Raum, Ausgabe nach results_smoke)

Sperren:
  - Ohne status == "FROZEN" (inkl. frozen_by / frozen_at) laeuft nur --smoke.
  - Nur split "dev" (bzw. "smoke"). Val/Test/D2 werden hier nie erzeugt.
  - Keine Indikatorberechnung, keine Speicherung von Beobachtungsreihen.
"""
import argparse
import csv
import hashlib
import json
import math
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

import p1_sim as S

HERE = os.path.dirname(os.path.abspath(__file__))
SPLIT_IDS = {"dev": 0, "smoke": 9}
STAGE_IDS = {"convergence": 1, "main": 2}

FIELDS = ["stage", "split", "cfg_idx", "rep", "M0", "r", "sigma", "dt", "X_escape", "dT_hold",
          "T_end", "T_bif", "status", "burnin_discard", "n_rejected_candidates", "T_tip",
          "T_confirm", "absorbed", "T_absorb", "Z3_absorbed_before_hold",
          "Flag_Return_After_Confirm", "Flag_Below_Separatrix_At_Tip", "U_class", "Delta",
          "T_sep", "T_cand_open"]


# ----------------------------------------------------------------- Hilfsfunktionen
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def ceil_to(x, q=0.01):
    return math.ceil(round(x / q, 9)) * q


def tau_return(M0):
    return 1.0 / (2.0 * math.sqrt(M0))


def validate_config(cfg):
    """Audit B2: Gitterverträglichkeit VOR jedem Lauf pruefen, statt Werte still zu runden.
    Jede Haltedauer muss ein ganzzahliges Vielfaches der groebsten Konvergenz-Schrittweite sein."""
    c = cfg["convergence"]
    dt_max = c["dt_fine"] * max(c["factors"])
    errors = []
    for h in cfg["label_grid"]["dT_hold"]:
        n = h / dt_max
        if abs(n - round(n)) > 1e-9 or round(n) < 1:
            errors.append(f"dT_hold={h} ist kein ganzzahliges Vielfaches von dt={dt_max}")
    for x in cfg["label_grid"]["X_escape"]:
        if not (cfg["X_floor"] < x < 0):
            errors.append(f"X_escape={x} muss in ({cfg['X_floor']}, 0) liegen")
    if 0.0 not in cfg["generator_grid"]["r"]:
        errors.append("r = 0 (stationaere Kontrolle R6) fehlt im generator_grid")
    if not label_candidates(cfg)[0]:
        errors.append("kein Label-Kandidat erfuellt dT_hold < 0.5/|X_escape|")
    if errors:
        sys.exit("Konfiguration ungueltig:\n  " + "\n  ".join(errors))


def label_candidates(cfg):
    xe, ho = [], []
    for x, h in product(cfg["label_grid"]["X_escape"], cfg["label_grid"]["dT_hold"]):
        if h < 0.5 / abs(x):
            xe.append(x)
            ho.append(h)
    return xe, ho


def T_burn(cfg, M0):
    return round(ceil_to(cfg["T_burn_in_factor"] * tau_return(M0)), 2)


def T_end(cfg, M0, r, max_hold, T_stat):
    if r > 0:
        return round(ceil_to(M0 / r + cfg["T_end_rule"]["c_post"] * r ** (-1 / 3) + max_hold), 2)
    return T_stat


def T_end_ext(cfg, r, T_e):
    if r > 0:
        return round(ceil_to(T_e + cfg["z1_extension"]["c_post_extra"] * r ** (-1 / 3)), 2)
    return round(T_e + cfg["z1_extension"]["stationary_extra"], 2)


def dT_obs(cfg, M0, kappa=None):
    k = cfg["observation"]["kappa"] if kappa is None else kappa
    return k * tau_return(M0)


def delta_bif(cfg, M0, r, sigma):
    if r <= 0:
        return None
    return max(dT_obs(cfg, M0), sigma ** (4 / 3) / r, r ** (-1 / 3))


def seed_for(cfg, stage, split, cfg_idx, rep):
    return np.random.SeedSequence(entropy=cfg["master_seed"],
                                  spawn_key=(STAGE_IDS[stage], SPLIT_IDS[split], cfg_idx, rep))


def write_csv(path, rows, fields=FIELDS):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def manifest(out, stage, cfg_path, extra):
    files = ["p1_kernel.py", "p1_sim.py", "p1_run.py"]
    m = dict(stage=stage, time_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
             argv=sys.argv, python=sys.version, platform=platform.platform(),
             numpy=np.__version__, config=os.path.abspath(cfg_path),
             sha256={f: sha256(os.path.join(HERE, f)) for f in files})
    m["sha256"]["config"] = sha256(cfg_path)
    import numba
    m["numba"] = numba.__version__
    m.update(extra)
    with open(os.path.join(out, f"manifest_{stage}.json"), "w") as f:
        json.dump(m, f, indent=2, ensure_ascii=False)


# ----------------------------------------------------------------- Worker
def _work(task):
    (stage, split, cfg_idx, rep, M0, r, sigma, dt_fine, factors, Tb, Te, Tx, x_floor,
     xe, ho, seed_entropy, seed_key) = task
    ss = np.random.SeedSequence(entropy=seed_entropy, spawn_key=seed_key) if seed_key else None
    meta = dict(stage=stage, split=split, cfg_idx=cfg_idx, rep=rep)
    raws = S.simulate(ss, M0, r, sigma, dt_fine, factors, Tb, Te, x_floor, xe, ho)
    rows = []
    for raw in raws:
        rows += S.label_rows(raw, M0, r, sigma, xe, ho, Te, meta)
    ext_rows = []
    if Tx is not None:
        need = any(rw["status"] == "Z1" or (rw["status"] == "Z2" and r > 0) for rw in rows)
        if need:
            ss2 = np.random.SeedSequence(entropy=seed_entropy, spawn_key=seed_key)
            raw2 = S.simulate(ss2, M0, r, sigma, dt_fine, factors, Tb, Tx, x_floor, xe, ho)[0]
            meta2 = dict(meta, stage="extension")
            ext_rows = S.label_rows(raw2, M0, r, sigma, xe, ho, Tx, meta2)
            # Praefix-Pruefung: vor T_end bestaetigte Ereignisse muessen identisch sein
            for a, b in zip(rows, ext_rows):
                if a["status"] == "EVENT" and a["T_confirm"] <= Te:
                    if (a["T_tip"], a["T_confirm"]) != (b["T_tip"], b["T_confirm"]):
                        raise RuntimeError(f"Praefix-Verletzung cfg={cfg_idx} rep={rep}")
    return rows, ext_rows


def run_pool(tasks, workers):
    rows, ext = [], []
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, (r1, r2) in enumerate(ex.map(_work, tasks, chunksize=1), 1):
            rows += r1
            ext += r2
            if i % max(1, len(tasks) // 20) == 0 or i == len(tasks):
                print(f"  {i}/{len(tasks)} Pfade  ({time.time() - t0:.0f} s)", flush=True)
    return rows, ext


# ----------------------------------------------------------------- Stufen
def stage_convergence(cfg, split, out, workers):
    c = cfg["convergence"]
    xe, ho = label_candidates(cfg)
    max_hold = max(ho)
    grid = list(product(c["M0"], c["r"], c["sigma"]))
    tasks = []
    for gi, (M0, r, sg) in enumerate(grid):
        Te = T_end(cfg, M0, r, max_hold, cfg["T_end_rule"]["T_stationary"])
        for rep in range(c["n_rep"]):
            key = (STAGE_IDS["convergence"], SPLIT_IDS[split], gi, rep)
            tasks.append(("convergence", split, gi, rep, M0, r, sg, c["dt_fine"], c["factors"],
                          T_burn(cfg, M0), Te, None, cfg["X_floor"], xe, ho,
                          cfg["master_seed"], key))
    print(f"Konvergenz: {len(tasks)} Pfade, Aufloesungen {[c['dt_fine'] * m for m in c['factors']]}")
    rows, _ = run_pool(tasks, workers)
    write_csv(os.path.join(out, "convergence_labels.csv"), rows)

    # Auswertung paarweise dt vs dt/10
    by = {}
    for rw in rows:
        by.setdefault((rw["cfg_idx"], rw["rep"], rw["X_escape"], rw["dT_hold"]), {})[round(rw["dt"], 10)] = rw
    dts = sorted({round(c["dt_fine"] * m, 10) for m in c["factors"]})
    min_obs = min(dT_obs(cfg, M0) for M0 in cfg["generator_grid"]["M0"])
    tol_t = c["tol_ttip_p95_factor"] * min_obs
    report = dict(tol_status_mismatch=c["tol_status_mismatch"], tol_ttip_p95=tol_t, pairs=[])
    passing = []
    for coarse, fine in zip(dts[1:], dts[:-1]):
        pair = dict(dt=coarse, dt_ref=fine, per_label=[], passes=True)
        for x, h in zip(xe, ho):
            mism, n, dts_abs = 0, 0, []
            for key, d in by.items():
                if key[2] != x or key[3] != h or coarse not in d or fine not in d:
                    continue
                a, b = d[coarse], d[fine]
                if a["status"] == "DISCARD_BURNIN" or b["status"] == "DISCARD_BURNIN":
                    continue
                n += 1
                if a["status"] != b["status"]:
                    mism += 1
                elif a["status"] == "EVENT":
                    dts_abs.append(abs(a["T_tip"] - b["T_tip"]))
            rate = mism / n if n else float("nan")
            p95 = float(np.percentile(dts_abs, 95)) if dts_abs else 0.0
            ok = (n > 0) and rate <= c["tol_status_mismatch"] and p95 <= tol_t
            pair["per_label"].append(dict(X_escape=x, dT_hold=h, n=n, status_mismatch=rate,
                                          ttip_abs_p95=p95,
                                          ttip_abs_max=max(dts_abs) if dts_abs else 0.0,
                                          passes=ok))
            pair["passes"] = pair["passes"] and ok
        pair["floor_rule_ok"] = coarse <= 0.01 / abs(cfg["X_floor"]) + 1e-15
        report["pairs"].append(pair)
        n_ok = sum(l["passes"] for l in pair["per_label"])
        if pair["floor_rule_ok"] and n_ok > 0:
            passing.append((coarse, [(l["X_escape"], l["dT_hold"]) for l in pair["per_label"] if l["passes"]]))
    # Regel: groesstes zulaessiges, gegen dt/10 verifiziertes dt mit >= 1 konvergentem Label.
    # Labels, die bei diesem dt nicht konvergieren, sind fuer die Auswahl gesperrt.
    if passing:
        dt_c, eligible = max(passing, key=lambda p: p[0])
        report["chosen_dt"] = dt_c
        report["eligible_labels"] = eligible
        report["excluded_labels"] = [(x, h) for x, h in zip(xe, ho) if (x, h) not in eligible]
        report["verdict"] = "KONVERGIERT" if not report["excluded_labels"] else \
            "KONVERGIERT MIT AUSSCHLUSS (nicht konvergente Labels gesperrt)"
    else:
        report["chosen_dt"] = None
        report["eligible_labels"] = []
        report["verdict"] = "NICHT KONVERGIERT - Eskalation, kein Hauptlauf"
    with open(os.path.join(out, "convergence_report.json"), "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"Konvergenz: {report['verdict']}, dt = {report['chosen_dt']}")
    return report


def stage_main(cfg, split, out, workers, smoke):
    rep_path = os.path.join(out, "convergence_report.json")
    if not os.path.exists(rep_path):
        sys.exit("Zuerst Stufe 'convergence' ausfuehren.")
    conv = json.load(open(rep_path))
    dt = conv["chosen_dt"]
    if dt is None:
        sys.exit("Konvergenz nicht bestanden - Hauptlauf gesperrt.")
    g = cfg["smoke"]["generator_grid"] if smoke else cfg["generator_grid"]
    n_rep = cfg["smoke"]["main_n_rep"] if smoke else cfg["main"]["n_rep"]
    T_stat = cfg["smoke"]["T_stationary"] if smoke else cfg["T_end_rule"]["T_stationary"]
    xe, ho = label_candidates(cfg)
    max_hold = max(ho)
    grid = list(product(g["M0"], g["r"], g["sigma"]))
    tasks, det_tasks, cfg_rows = [], [], []
    for gi, (M0, r, sg) in enumerate(grid):
        Tb = T_burn(cfg, M0)
        Te = T_end(cfg, M0, r, max_hold, T_stat)
        Tx = T_end_ext(cfg, r, Te)
        cfg_rows.append(dict(cfg_idx=gi, M0=M0, r=r, sigma=sg, T_burn_in=Tb, T_end=Te,
                             T_end_ext=Tx, T_bif=(M0 / r if r > 0 else ""),
                             dT_obs=dT_obs(cfg, M0),
                             dT_obs_sens=dT_obs(cfg, M0, cfg["observation"]["kappa_sens"]),
                             delta_bif=delta_bif(cfg, M0, r, sg) or "",
                             R_noise_M0=3 * sg ** 2 / (8 * M0 ** 1.5)))
        for rep in range(n_rep):
            key = (STAGE_IDS["main"], SPLIT_IDS[split], gi, rep)
            tasks.append(("main", split, gi, rep, M0, r, sg, dt, [1], Tb, Te, Tx,
                          cfg["X_floor"], xe, ho, cfg["master_seed"], key))
    for (M0, r) in sorted({(M0, r) for (M0, r, _) in grid}):
        Te = T_end(cfg, M0, r, max_hold, T_stat)
        det_tasks.append(("det", split, -1, -1, M0, r, 0.0, dt, [1], T_burn(cfg, M0), Te, None,
                          cfg["X_floor"], xe, ho, cfg["master_seed"], None))
    write_csv(os.path.join(out, "configs.csv"), cfg_rows, list(cfg_rows[0].keys()))
    print(f"Hauptlauf: {len(tasks)} Pfade bei dt = {dt}")
    rows, ext = run_pool(tasks, workers)
    det, _ = run_pool(det_tasks, workers)
    write_csv(os.path.join(out, "main_labels.csv"), rows)
    write_csv(os.path.join(out, "z1_extension_labels.csv"), ext)
    write_csv(os.path.join(out, "det_reference.csv"), det)
    summarize(cfg, out, rows, ext, det, cfg_rows)
    return dt


def _f(v):
    return float(v) if v not in ("", None) else None


def summarize(cfg, out, rows, ext, det, cfg_rows):
    cinfo = {c["cfg_idx"]: c for c in cfg_rows}
    det_tip = {(d["M0"], d["r"], d["X_escape"], d["dT_hold"]):
               (d["T_tip"] if d["status"] == "EVENT" else None) for d in det}
    ext_by = {(e["cfg_idx"], e["rep"], e["X_escape"], e["dT_hold"]): e for e in ext}
    groups = {}
    for rw in rows:
        groups.setdefault((rw["cfg_idx"], rw["X_escape"], rw["dT_hold"]), []).append(rw)
    out_rows = []
    for (gi, x, h), rs in sorted(groups.items()):
        ci = cinfo[gi]
        valid = [r for r in rs if r["status"] != "DISCARD_BURNIN"]
        nv = len(valid)
        ev = [r for r in valid if r["status"] == "EVENT"]
        z1 = sum(r["status"] == "Z1" for r in valid)
        z2 = sum(r["status"] == "Z2" for r in valid)
        ext_ev = 0
        for r in valid:
            e = ext_by.get((gi, r["rep"], x, h))
            st = e["status"] if e is not None else r["status"]
            ext_ev += st == "EVENT"
        deltas = [r["Delta"] for r in ev if r.get("Delta", "") != ""]
        dbif = _f(ci["delta_bif"])
        tdet = det_tip.get((ci["M0"], ci["r"], x, h))
        adv = [tdet - r["T_tip"] for r in ev] if tdet is not None else []
        sep_off = [r["T_tip"] - r["T_sep"] for r in ev if r.get("T_sep", "") != ""]
        below = [r["Flag_Below_Separatrix_At_Tip"] for r in ev]
        prev = len(ev) / nv if nv else float("nan")

        def q(a, p):
            return float(np.percentile(a, p)) if a else ""

        out_rows.append(dict(
            cfg_idx=gi, M0=ci["M0"], r=ci["r"], sigma=ci["sigma"], X_escape=x, dT_hold=h,
            n_total=len(rs), n_discarded_burnin=len(rs) - nv, n_valid=nv,
            prevalence=prev, z1_rate=z1 / nv if nv else "", z2_rate=z2 / nv if nv else "",
            prevalence_bounds_lo=prev, prevalence_bounds_hi=(len(ev) + z1) / nv if nv else "",
            prevalence_ext=ext_ev / nv if nv else "", prevalence_shift_ext=(ext_ev - len(ev)) / nv if nv else "",
            absorbed_rate=(sum(r["absorbed"] for r in ev) / len(ev)) if ev else "",
            z3_before_hold_rate=(sum(r["Z3_absorbed_before_hold"] for r in ev) / len(ev)) if ev else "",
            return_after_confirm_rate=(sum(r["Flag_Return_After_Confirm"] for r in ev) / len(ev)) if ev else "",
            mean_rejected=(sum(r["n_rejected_candidates"] for r in valid) / nv) if nv else "",
            n_U1=sum(r["U_class"] == "U1" for r in ev), n_U2=sum(r["U_class"] == "U2" for r in ev),
            Delta_p05=q(deltas, 5), Delta_median=q(deltas, 50), Delta_p95=q(deltas, 95),
            delta_bif=ci["delta_bif"],
            frac_greyzone=(sum(abs(d) < dbif for d in deltas) / len(deltas)) if (deltas and dbif) else "",
            T_tip_det=tdet if tdet is not None else "",
            noise_advance_median=q(adv, 50),
            tip_minus_sep_median=q(sep_off, 50),
            below_sep_true=below.count("True"), below_sep_false=below.count("False"),
            below_sep_na=below.count(S.NOT_APPLICABLE)))
    write_csv(os.path.join(out, "summary_by_config.csv"), out_rows, list(out_rows[0].keys()))
    print(f"Zusammenfassung: {len(out_rows)} Zeilen -> summary_by_config.csv")


def _num(row):
    for k in ("M0", "r", "sigma", "X_escape", "dT_hold", "prevalence", "z1_rate",
              "return_after_confirm_rate", "mean_rejected", "prevalence_shift_ext", "n_valid",
              "prevalence_bounds_lo", "prevalence_bounds_hi"):
        if row.get(k, "") != "":
            row[k] = float(row[k])
    return row


def stage_select(cfg, out, smoke):
    rows = [_num(r) for r in read_csv(os.path.join(out, "summary_by_config.csv"))]
    sel = cfg["selection"]
    if not any(r["r"] == 0.0 for r in rows):
        # Audit B3: ohne stationaere Kontrolle darf das R6-Kriterium nicht still bestanden werden
        sys.exit("Keine stationaeren Laeufe (r = 0) in den Ergebnissen - R6-Kriterium nicht pruefbar.")
    sig_r6 = min(r["sigma"] for r in rows if r["r"] == 0.0)
    xe, ho = label_candidates(cfg)
    conv = json.load(open(os.path.join(out, "convergence_report.json")))
    eligible = {(float(x), float(h)) for x, h in conv["eligible_labels"]}
    cands = []
    for x, h in zip(xe, ho):
        if (x, h) not in eligible:
            cands.append(dict(X_escape=x, dT_hold=h, passes=False,
                              reason="numerisch nicht konvergent (Konvergenzstufe)"))
            continue
        sub = [r for r in rows if r["X_escape"] == x and r["dT_hold"] == h]
        d1 = [r for r in sub if r["r"] > 0]
        r6 = [r for r in sub if r["r"] == 0.0 and r["sigma"] == sig_r6]

        def wmean(rs, key):
            pairs = [(r[key], r["n_valid"]) for r in rs if r.get(key, "") != ""]
            w = sum(n for _, n in pairs)
            return sum(v * n for v, n in pairs) / w if w else 0.0

        r6_rate = wmean(r6, "prevalence")
        mrej = wmean(d1, "mean_rejected")
        z1 = wmean(d1, "z1_rate")
        ret = wmean(d1 + [r for r in sub if r["r"] == 0.0], "return_after_confirm_rate")
        max_shift = max((abs(r["prevalence_shift_ext"]) for r in d1 if r.get("prevalence_shift_ext", "") != ""), default=0.0)
        # Audit A3: Z1-Best/Worst-Schranken ausweisen. Breite (hi - lo) == Z1-Rate, gepoolt
        # bereits durch max_z1_rate_D1 begrenzt; die groesste Breite je Konfiguration wird berichtet.
        lo = wmean(d1, "prevalence_bounds_lo")
        hi = wmean(d1, "prevalence_bounds_hi")
        widths = [r["prevalence_bounds_hi"] - r["prevalence_bounds_lo"] for r in d1
                  if r.get("prevalence_bounds_hi", "") != "" and r.get("prevalence_bounds_lo", "") != ""]
        ok = (r6_rate <= sel["max_r6_event_rate"] and mrej <= sel["max_mean_rejected_D1"]
              and z1 <= sel["max_z1_rate_D1"])
        cands.append(dict(X_escape=x, dT_hold=h, r6_event_rate=r6_rate, mean_rejected_D1=mrej,
                          z1_rate_D1=z1, return_after_confirm_rate=ret,
                          max_prevalence_shift_ext_D1=max_shift,
                          prevalence_bounds_D1=[lo, hi],
                          max_bounds_width_per_config_D1=max(widths, default=0.0),
                          passes=ok))
    passing = [c for c in cands if c["passes"]]
    # Auswahlregel (Anker v0.3.4): unter allen Kandidaten, die alle Gates bestehen,
    # 1. flachstes X_escape, 2. kuerzestes dT_hold, 3. geringstes mean_rejected_D1, 4. geringste z1_rate_D1.
    # Verhindert, dass die Rastergrenze die Wahl bestimmt (beide Qualitaetsmasse sinken mit der Tiefe).
    passing.sort(key=lambda c: (abs(c["X_escape"]), c["dT_hold"],
                                c["mean_rejected_D1"], c["z1_rate_D1"]))
    chosen = passing[0] if passing else None
    lim = cfg["z1_extension"]["max_prevalence_shift"]
    accept = dict(
        konvergenz=conv["chosen_dt"] is not None,
        label_kandidat_gewaehlt=chosen is not None,
        z1_bias_innerhalb_grenze=(chosen is not None and chosen["max_prevalence_shift_ext_D1"] <= lim),
        z1_schranken_ausgewiesen=(chosen is not None and "prevalence_bounds_D1" in chosen),
        praefix_pruefung="bestanden (sonst waere der Hauptlauf mit Fehler abgebrochen)")
    accept["P1_abgenommen"] = all(v is True for k, v in accept.items() if k != "praefix_pruefung")
    rep = dict(evidence=("KEINE - Smoke-Test" if smoke else "P1 Dev-Lauf"),
               r6_sigma=sig_r6, candidates=cands, chosen=chosen, acceptance=accept,
               frozen_after_P1=(dict(
                   X_escape=chosen["X_escape"], dT_hold=chosen["dT_hold"], dT_int=conv["chosen_dt"],
                   dT_obs_rule=cfg["observation"]["formula"], kappa=cfg["observation"]["kappa"],
                   T_end_rule=cfg["T_end_rule"]["formula"], X_floor=cfg["X_floor"],
                   T_burn_in_rule=f"{cfg['T_burn_in_factor']} * tau_return(M0)",
                   delta_bif_rule=cfg["delta_bif_rule"], estimand=cfg["estimand"],
                   z1_bias_limit=lim) if chosen else None))
    with open(os.path.join(out, "selection_report.json"), "w") as f:
        json.dump(rep, f, indent=2, ensure_ascii=False)
    print("Auswahl:", "kein Kandidat besteht" if chosen is None else
          f"X_escape={chosen['X_escape']}, dT_hold={chosen['dT_hold']}")
    print("P1 abgenommen:", accept["P1_abgenommen"])


# ----------------------------------------------------------------- CLI
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["convergence", "main", "select"])
    ap.add_argument("--config", default=os.path.join(HERE, "config_p1.json"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    validate_config(cfg)
    if cfg["split"] != "dev":
        sys.exit("P1 laeuft ausschliesslich auf Dev-Seeds.")
    if a.smoke:
        split = "smoke"
        sm = cfg["smoke"]
        cfg["convergence"].update(sm["convergence"])
        cfg["T_end_rule"]["T_stationary"] = sm["T_stationary"]
        out = a.out or os.path.join(HERE, "results_smoke")
    else:
        if not (cfg.get("status") == "FROZEN" and cfg.get("frozen_by") and cfg.get("frozen_at")):
            sys.exit("Konfiguration ist nicht eingefroren (status/frozen_by/frozen_at). "
                     "Nur --smoke erlaubt.")
        split = "dev"
        out = a.out or os.path.join(HERE, "results")
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    if a.stage == "convergence":
        rep = stage_convergence(cfg, split, out, a.workers)
        extra = dict(verdict=rep["verdict"], chosen_dt=rep["chosen_dt"])
    elif a.stage == "main":
        dt = stage_main(cfg, split, out, a.workers, a.smoke)
        extra = dict(dt=dt)
    else:
        stage_select(cfg, out, a.smoke)
        extra = {}
    extra.update(split=split, smoke=a.smoke, runtime_s=round(time.time() - t0, 1))
    manifest(out, a.stage, a.config, extra)


if __name__ == "__main__":
    main()
