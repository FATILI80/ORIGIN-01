"""ORIGIN-01 · Stufe P2 · Laufskript, Teil 1: Merkmalserzeugung (Spezifikation P2 v1.0)

Stufe 'features': erzeugt je Konfiguration die Beobachtungsreihen, Labels und
Indikatorwerte an den Auswertungspunkten und speichert sie als .npz.
Die Stufen 'calibrate' (Dev) und 'evaluate' (Validation/Test) folgen in Teil 2.

Aufruf (Beispiele):
  python p2_run.py features --split dev --variant main --workers 10
  python p2_run.py features --smoke                     (Funktionstest, keine Evidenz)

Varianten: main      kappa = 0.2, lineare Trendbereinigung (Primaerauswertung)
           nodetrend kappa = 0.2, ohne Trendbereinigung   (Sensitivitaet)
           kappa05   kappa = 0.5, lineare Trendbereinigung (Sensitivitaet)

Wiederaufnahme: Bereits fertige Konfigurationen (gleiche Code- und Config-Hashes) werden
uebersprungen. Ein abgebrochener Lauf kann einfach neu gestartet werden.
"""
import argparse
import csv
import hashlib
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

import p1_run as P1
import p2_ind as I
import p2_sim as S2

HERE = os.path.dirname(os.path.abspath(__file__))
SPLIT_IDS = {"dev": 0, "val": 1, "test": 2, "smoke": 9}
MAIN_STAGE_ID = 2                      # wie P1-Hauptlauf (Spezifikation V2)
VARIANTS = {"main": (0.2, True), "nodetrend": (0.2, False), "kappa05": (0.5, True)}
STATUS_CODE = {"Z2": 0, "EVENT": 1, "Z1": 2, "DISCARD_BURNIN": 3}
SMOKE = dict(M0=[1.0], r=[0.0, 0.01], sigma=[0.05, 0.3], n_rep=4, T_stationary=200.0,
             note="Nur Funktionstest, eigener Seed-Raum (split=smoke). KEINE Evidenz.")
CODE_FILES = ["p1_kernel.py", "p1_sim.py", "p1_run.py", "p2_sim.py", "p2_ind.py", "p2_run.py"]


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path, normalize_eol=False):
    b = open(path, "rb").read()
    if normalize_eol:
        b = b.replace(b"\r\n", b"\n")
    return sha256_bytes(b)


def load_configs(p1_path, p2_path):
    cfg1 = json.load(open(p1_path, encoding="utf-8"))
    cfg2 = json.load(open(p2_path, encoding="utf-8"))
    errors = []
    for name, c in (("config_p1", cfg1), ("config_p2", cfg2)):
        if c.get("status") != "FROZEN" or not c.get("frozen_by") or not c.get("frozen_at"):
            errors.append(f"{name} ist nicht eingefroren (status/frozen_by/frozen_at)")
    spec = os.path.join(os.path.dirname(os.path.abspath(p2_path)), cfg2["spec_file"])
    if not os.path.exists(spec):
        errors.append(f"Spezifikation fehlt: {spec}")
    elif sha256_file(spec, normalize_eol=True) != cfg2["spec_sha256"]:
        errors.append("Spezifikation weicht vom eingefrorenen Hash ab (spec_sha256)")
    ref = cfg2["p1_reference"]
    if cfg1["master_seed"] != ref["master_seed"]:
        errors.append("master_seed in config_p1 und config_p2 verschieden")
    if cfg1["X_floor"] != ref["X_floor"]:
        errors.append("X_floor in config_p1 und config_p2 verschieden")
    if errors:
        sys.exit("Start verweigert:\n  " + "\n  ".join(errors))
    return cfg1, cfg2


def check_p1_selection(results_dir, cfg2):
    """Die P2-Ereignisdefinition muss die in P1 gewaehlte sein."""
    path = os.path.join(results_dir, "selection_report.json")
    if not os.path.exists(path):
        sys.exit(f"P1-Auswahlbericht fehlt: {path}")
    rep = json.load(open(path, encoding="utf-8"))
    ch = rep.get("chosen") or {}
    ref = cfg2["p1_reference"]
    ok = ((rep.get("acceptance") or {}).get("P1_abgenommen") is True
          and ch.get("X_escape") == ref["X_escape"]
          and ch.get("dT_hold") == ref["dT_hold"])
    if not ok:
        sys.exit("P1-Auswahl passt nicht zu config_p2 (X_escape/dT_hold) oder P1 nicht abgenommen")


def grid_and_reps(cfg1, cfg2, split, smoke):
    if smoke:
        g = SMOKE
        return list(P1.product(g["M0"], g["r"], g["sigma"])), g["n_rep"], g["T_stationary"]
    g = cfg1["generator_grid"]
    n_rep = cfg2["splits"][split]["n_rep"]
    return list(P1.product(g["M0"], g["r"], g["sigma"])), n_rep, cfg1["T_end_rule"]["T_stationary"]


def n_obs_for(cfg2, M0, kappa):
    dt_int = cfg2["p1_reference"]["dt_int"]
    n = int(round(kappa * P1.tau_return(M0) / dt_int))
    if n < 1:
        raise ValueError("n_obs < 1")
    return n


def i_start_for(cfg2):
    s = cfg2["decisions"]["D7_stride"]
    w_min = min(cfg2["decisions"]["D1_W_candidates"])
    return int(math.ceil((w_min - 1) / s) * s)


def _task(t):
    (cfg_idx, rep, M0, r, sigma, dt, Tb, Te, x_floor, n_obs, entropy, key, W_list,
     stride, i_start, detrend, x_esc, hold) = t
    ss = np.random.SeedSequence(entropy=entropy, spawn_key=key)
    obs, row, raw = S2.observe(ss, M0, r, sigma, dt, Tb, Te, x_floor, n_obs, x_esc, hold)
    dt_obs = n_obs * dt
    feats = {}
    for W in W_list:
        F, ref = I.series_features(obs, W, stride, i_start, detrend, dt_obs)
        feats[W] = (F.astype(np.float32), ref.astype(np.float32))
    return cfg_idx, rep, row, len(obs), feats


def _f(v):
    return float(v) if v not in ("", None) else np.nan


def load_p1_labels(results_dir, x_esc, hold):
    """Optionaler Abgleich mit den P1-Labels (main_labels.csv, falls lokal vorhanden)."""
    path = os.path.join(results_dir, "main_labels.csv")
    if not os.path.exists(path):
        return None
    lab = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if float(row["X_escape"]) == x_esc and float(row["dT_hold"]) == hold:
                lab[(int(row["cfg_idx"]), int(row["rep"]))] = (row["status"], _f(row.get("T_tip")))
    return lab


def stage_features(args):
    cfg1, cfg2 = load_configs(args.config_p1, args.config_p2)
    split = "smoke" if args.smoke else args.split
    check_p1_selection(args.p1_results, cfg2)
    conv = json.load(open(os.path.join(args.p1_results, "convergence_report.json"), encoding="utf-8"))
    dt = conv["chosen_dt"]
    if dt != cfg2["p1_reference"]["dt_int"]:
        sys.exit(f"dt aus P1-Konvergenz ({dt}) passt nicht zu config_p2 ({cfg2['p1_reference']['dt_int']})")
    kappa, detrend = VARIANTS[args.variant]
    W_all = cfg2["decisions"]["D1_W_candidates"]
    W_list = sorted(args.W) if args.W else W_all
    if any(W not in W_all for W in W_list):
        sys.exit(f"W muss aus {W_all} stammen")
    stride = cfg2["decisions"]["D7_stride"]
    i_start = i_start_for(cfg2)
    ref = cfg2["p1_reference"]
    x_esc, hold = ref["X_escape"], ref["dT_hold"]
    xe_all, ho_all = P1.label_candidates(cfg1)
    max_hold = max(ho_all)                       # T_end wie im P1-Hauptlauf
    grid, n_rep, T_stat = grid_and_reps(cfg1, cfg2, split, args.smoke)
    out = os.path.join(args.out, split, args.variant)
    os.makedirs(out, exist_ok=True)
    code_hash = {f: sha256_file(os.path.join(HERE, f)) for f in CODE_FILES}
    run_key = sha256_bytes(json.dumps(dict(code=code_hash,
                                           cfg2=sha256_file(args.config_p2, True),
                                           cfg1=sha256_file(args.config_p1, True),
                                           W=W_list, split=split, variant=args.variant),
                                      sort_keys=True).encode())
    p1lab = load_p1_labels(args.p1_results, x_esc, hold) if split == "dev" else None
    tasks, todo = [], []
    for gi, (M0, r, sg) in enumerate(grid):
        path = os.path.join(out, f"cfg_{gi:02d}.npz")
        if os.path.exists(path):
            try:
                if str(np.load(path, allow_pickle=False)["run_key"]) == run_key:
                    continue
            except Exception:
                pass
        n_obs = n_obs_for(cfg2, M0, kappa)
        Tb = P1.T_burn(cfg1, M0)
        Te = P1.T_end(cfg1, M0, r, max_hold, T_stat)
        todo.append((gi, M0, r, sg, n_obs, Tb, Te, path, dt))
        for rep in range(n_rep):
            key = (MAIN_STAGE_ID, SPLIT_IDS[split], gi, rep)
            tasks.append((gi, rep, M0, r, sg, dt, Tb, Te, cfg1["X_floor"], n_obs,
                          cfg1["master_seed"], key, W_list, stride, i_start, detrend,
                          x_esc, hold))
    print(f"P2 features: split={split}, Variante={args.variant}, W={W_list}, "
          f"{len(todo)} Konfigurationen offen, {len(tasks)} Pfade")
    if not tasks:
        return
    info = {t[0]: t[1:] for t in todo}
    buf = {gi: [] for gi in info}
    t0 = time.time()
    done = 0
    mism = 0
    with Pool(args.workers) as pool:
        for gi, rep, row, n_pts, feats in pool.imap_unordered(_task, tasks, chunksize=1):
            buf[gi].append((rep, row, n_pts, feats))
            done += 1
            if p1lab is not None and (gi, rep) in p1lab:
                st, tt = p1lab[(gi, rep)]
                tt2 = _f(row.get("T_tip"))
                if st != row["status"] or not ((math.isnan(tt) and math.isnan(tt2)) or abs(tt - tt2) < 1e-9):
                    mism += 1
                    print(f"  ABWEICHUNG zu P1: cfg={gi} rep={rep} P1=({st},{tt}) P2=({row['status']},{tt2})")
            if len(buf[gi]) == n_rep:
                save_config(gi, info[gi], buf.pop(gi), W_list, run_key, split, args.variant,
                            kappa, detrend, stride, i_start, code_hash)
            if done % 200 == 0 or done == len(tasks):
                el = time.time() - t0
                print(f"  {done}/{len(tasks)} Pfade, {el/60:.1f} min")
    if mism:
        sys.exit(f"{mism} Pfade weichen von den P1-Labels ab - Ergebnisse NICHT verwenden.")
    write_manifest(args, split, run_key, code_hash, p1lab is not None)


def save_config(gi, inf, items, W_list, run_key, split, variant, kappa, detrend, stride,
                i_start, code_hash):
    M0, r, sg, n_obs, Tb, Te, path, dt = inf
    items.sort(key=lambda t: t[0])
    dt_obs = n_obs * dt
    n_p = len(items)
    reps = np.array([t[0] for t in items], dtype=np.int32)
    status = np.array([STATUS_CODE[t[1]["status"]] for t in items], dtype=np.int8)
    def col(k):
        return np.array([_f(t[1].get(k)) for t in items], dtype=np.float64)
    n_pts = np.array([t[2] for t in items], dtype=np.int64)
    arrays = dict(reps=reps, status=status, T_tip=col("T_tip"), T_cand=col("T_cand_open"),
                  T_absorb=col("T_absorb"), T_sep=col("T_sep"), n_obs_points=n_pts)
    path_idx, eval_i = [], []
    for p, t in enumerate(items):
        n_eval = t[3][W_list[0]][0].shape[0]
        path_idx.append(np.full(n_eval, p, dtype=np.int32))
        eval_i.append(i_start + stride * np.arange(n_eval, dtype=np.int32))
    arrays["path_idx"] = np.concatenate(path_idx) if path_idx else np.zeros(0, np.int32)
    arrays["eval_i"] = np.concatenate(eval_i) if eval_i else np.zeros(0, np.int32)
    for W in W_list:
        arrays[f"F_W{W}"] = (np.concatenate([t[3][W][0] for t in items])
                             if items else np.zeros((0, I.N_IND), np.float32))
        arrays[f"ref_W{W}"] = np.stack([t[3][W][1] for t in items])
    meta = dict(cfg_idx=gi, M0=M0, r=r, sigma=sg, n_obs=n_obs, dT_obs=dt_obs, T_burn=Tb,
                T_end=Te, split=split, variant=variant, kappa=kappa, detrend=detrend,
                stride=stride, i_start=i_start, W=W_list, ind_names=list(I.IND_NAMES),
                status_code=STATUS_CODE, n_paths=n_p)
    np.savez(path, run_key=np.array(run_key), meta=np.array(json.dumps(meta)), **arrays)
    print(f"  gespeichert: cfg {gi:02d} (M0={M0}, r={r}, sigma={sg}), "
          f"{arrays['eval_i'].shape[0]} Auswertungspunkte")


def write_manifest(args, split, run_key, code_hash, p1_checked):
    m = dict(stage="features", split=split, variant=args.variant, run_key=run_key,
             code_sha256=code_hash,
             config_p1_sha256=sha256_file(args.config_p1),
             config_p2_sha256=sha256_file(args.config_p2),
             config_p2_sha256_lf=sha256_file(args.config_p2, True),
             p1_label_check=("main_labels.csv abgeglichen, keine Abweichung" if p1_checked
                             else "main_labels.csv nicht vorhanden - kein Abgleich"),
             finished=time.strftime("%Y-%m-%d %H:%M:%S"))
    path = os.path.join(args.out, f"manifest_features_{split}_{args.variant}.json")
    json.dump(m, open(path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"Manifest: {path}")


def main():
    ap = argparse.ArgumentParser(description="ORIGIN-01 P2")
    ap.add_argument("stage", choices=["features"])
    ap.add_argument("--split", choices=["dev", "val", "test"], default="dev")
    ap.add_argument("--variant", choices=list(VARIANTS), default="main")
    ap.add_argument("--W", type=int, nargs="*")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--config_p1", default=os.path.join(HERE, "config_p1.json"))
    ap.add_argument("--config_p2", default=os.path.join(HERE, "config_p2.json"))
    ap.add_argument("--p1_results", default=os.path.join(HERE, "results"))
    ap.add_argument("--out", default=os.path.join(HERE, "results_p2"))
    args = ap.parse_args()
    if args.stage == "features":
        stage_features(args)


if __name__ == "__main__":
    main()
