"""ORIGIN-01 · Stufe P2 · Laufskript, Teil 2: Kalibrierung, Surrogate, Auswertung (Spezifikation P2 v1.0)

Stufen:
  calibrate   (nur Dev)        Wahl von W, theta (Lueckentoleranz 1 und 0), B5-Modell, je Verfahren,
                               Regime-Gruppe und H_warn. Varianten nodetrend/kappa05 uebernehmen W aus 'main'.
  surrogates  (val | test)     IAAFT-Surrogate je Fenster fuer B2, B3, B4a, B4b bei den gewaehlten W (Variante main).
  evaluate    (val | test)     Metriken, Bootstrap, Holm, Entscheidungen H-ZP1a/H-ZP1b.
                               Test darf genau EINMAL ausgewertet werden (Sperrdatei).

Beispiele:
  python p2_eval_run.py calibrate --variant main
  python p2_eval_run.py surrogates --split test
  python p2_eval_run.py evaluate --split val
  python p2_eval_run.py calibrate --smoke && python p2_eval_run.py surrogates --smoke && python p2_eval_run.py evaluate --smoke

Festlegungen, die die Spezifikation offen laesst (im Audit zu pruefen), sind mit [IMPL] markiert.
"""
import argparse
import csv
import glob
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

import p1_run as P1
import p2_eval as E
import p2_run as R
import p2_sim as S2
import p2_surr as SU

HERE = os.path.dirname(os.path.abspath(__file__))
GROUPS = ["G-D", "G-M", "G-R", "G-S"]
TEST_GROUPS = ["G-D", "G-M", "G-R"]
METHODS = ["B0", "B1a", "B1b", "B2", "B3", "B3b_skew", "B3b_kurt", "B4a", "B4b", "NF", "B5"]
W_FREE = {"B0", "B1a"}                      # ohne Fenster
# Spalten in F (p2_ind.IND_NAMES) und Vorzeichen (config scores.signs)
COLUMN = {"B1b": 0, "B2": 1, "B3": 2, "B3b_skew": 3, "B3b_kurt": 4, "B4a": 5, "B4b": 6, "NF": 7}
SIGN_KEY = {"B1b": "variance", "B2": "ac1", "B3": "ais_gauss", "B3b_skew": "skewness",
            "B3b_kurt": "kurtosis", "B4a": "sampen", "B4b": "ais_ksg", "NF": "neg_m_hat"}
B5_COLS = [1, 5, 6]                          # ac1, sampen, ais_ksg
SURR_METHODS = ["B2", "B3", "B4a", "B4b"]
SURR_STAGE_ID = 3                            # [IMPL] Seed-Stufe fuer IAAFT
B0_STAGE_ID = 4                              # [IMPL] Seed-Stufe fuer die Zufalls-Baseline
BOOT_STAGE_ID = 5                            # [IMPL] Seed-Stufe fuer den Bootstrap
N_BINS = 2000                                # [IMPL] Quantil-Bins fuer den Bootstrap (Punktschaetzer exakt)


# ----------------------------------------------------------------- Konfiguration
def load(args):
    cfg1, cfg2 = R.load_configs(args.config_p1, args.config_p2)
    check_constants(cfg2)
    return cfg1, cfg2


def check_constants(cfg2):
    """Audit-Hinweis Gemini: Literale in p2_run gegen config_p2 pruefen."""
    errs = []
    for s in ("dev", "val", "test"):
        c = cfg2["splits"][s]
        if c["stage"] != R.MAIN_STAGE_ID or c["split"] != R.SPLIT_IDS[s]:
            errs.append(f"Seed-Schluessel fuer {s} weicht von config_p2 ab")
    ob = cfg2["observation"]
    if R.VARIANTS["main"] != (ob["kappa_main"], True) or R.VARIANTS["kappa05"][0] != ob["kappa_sensitivity"]:
        errs.append("kappa in p2_run.VARIANTS weicht von config_p2 ab")
    sig = cfg2["scores"]["signs"]
    expected = {"variance": 1, "ac1": 1, "ais_gauss": 1, "ais_ksg": 1, "neg_m_hat": 1,
                "kurtosis": 1, "sampen": -1, "skewness": -1}
    if sig != expected:
        errs.append("Vorzeichen in config_p2 weichen von der Implementierung ab")
    if errs:
        sys.exit("Start verweigert:\n  " + "\n  ".join(errs))


def group_of(cfg2, r, sigma):
    if r == 0.0:
        return "G-S"
    for g in ("G-D", "G-M", "G-R"):
        for rr, ss in cfg2["regime_groups"][g]:
            if abs(rr - r) < 1e-15 and abs(ss - sigma) < 1e-15:
                return g
    raise ValueError(f"Zelle (r={r}, sigma={sigma}) keiner Gruppe zugeordnet")


def seed(cfg1, stage, split, *rest):
    return np.random.SeedSequence(entropy=cfg1["master_seed"],
                                  spawn_key=(stage, R.SPLIT_IDS[split]) + tuple(rest))


# ----------------------------------------------------------------- Daten laden
def feature_files(out, split, variant):
    files = sorted(glob.glob(os.path.join(out, split, variant, "cfg_*.npz")))
    if not files:
        sys.exit(f"Keine Merkmalsdateien in {os.path.join(out, split, variant)}")
    keys = {str(np.load(f)["run_key"]) for f in files}
    if len(keys) != 1:
        sys.exit("Merkmalsdateien stammen aus verschiedenen Laeufen (run_key uneinheitlich)")
    return files


def load_group(files, cfg2, group, W_list, surr_dir=None):
    """Alle Konfigurationen einer Gruppe zusammenfuehren. Pfade global durchnummeriert."""
    P = dict(status=[], T_tip=[], T_cand=[], T_end=[], cfg=[], cfg_idx=[], M0=[], r=[], sigma=[],
             dT_obs=[], rep=[])
    pts = dict(ppt=[], T=[], eval_i=[])
    F = {W: [] for W in W_list}
    REF = {W: [] for W in W_list}
    SF = {W: [] for W in W_list} if surr_dir else None
    n_paths = 0
    local = 0
    meta_all = []
    for f in files:
        d = np.load(f)
        meta = json.loads(str(d["meta"]))
        if group_of(cfg2, meta["r"], meta["sigma"]) != group:
            continue
        missing = [W for W in W_list if f"F_W{W}" not in d.files]
        if missing:
            sys.exit(f"{f}: Merkmale fuer W={missing} fehlen")
        npth = int(meta["n_paths"])
        P["status"].append(d["status"].astype(np.int8))
        for k in ("T_tip", "T_cand"):
            P[k].append(d[k])
        P["T_end"].append(np.full(npth, meta["T_end"]))
        P["cfg"].append(np.full(npth, local, dtype=np.int64))
        P["cfg_idx"].append(np.full(npth, meta["cfg_idx"], dtype=np.int64))
        for k in ("M0", "r", "sigma", "dT_obs"):
            P[k].append(np.full(npth, meta[k]))
        P["rep"].append(d["reps"].astype(np.int64))
        pts["ppt"].append(d["path_idx"].astype(np.int64) + n_paths)
        pts["eval_i"].append(d["eval_i"].astype(np.int64))
        pts["T"].append(d["eval_i"] * meta["dT_obs"])
        for W in W_list:
            F[W].append(d[f"F_W{W}"])
            REF[W].append(d[f"ref_W{W}"])
        if surr_dir:
            sp = os.path.join(surr_dir, os.path.basename(f))
            if not os.path.exists(sp):
                sys.exit(f"Surrogatdatei fehlt: {sp}")
            sd = np.load(sp)
            if not np.array_equal(sd["eval_i"], d["eval_i"]):
                sys.exit(f"{sp}: Auswertungspunkte passen nicht zu den Merkmalen")
            for W in W_list:
                key = f"SF_W{W}"
                SF[W].append(sd[key] if key in sd.files else
                             np.full_like(d[f"F_W{W}"], np.nan))
        meta_all.append(meta)
        n_paths += npth
        local += 1
    if n_paths == 0:
        return None
    D = {k: np.concatenate(v) for k, v in P.items()}
    D.update({k: np.concatenate(v) for k, v in pts.items()})
    D["F"] = {W: np.concatenate(v).astype(np.float64) for W, v in F.items()}
    D["REF"] = {W: np.concatenate(v).astype(np.float64) for W, v in REF.items()}
    if surr_dir:
        D["SF"] = {W: np.concatenate(v).astype(np.float64) for W, v in SF.items()}
    D["n_paths"] = n_paths
    D["metas"] = meta_all
    with np.errstate(divide="ignore", invalid="ignore"):
        D["Delta"] = np.where(D["r"] > 0, D["T_tip"] - D["M0"] / np.where(D["r"] > 0, D["r"], 1), np.nan)
    return D


# ----------------------------------------------------------------- Scores (Abschnitt 3)
def scores_for(method, D, W, cfg2, i_start, model=None, b0_rng=None, ref_mode=False, surrogate=False):
    n = D["T"].shape[0]
    if method == "B1a":
        return D["T"].copy()
    if method == "B0":
        return b0_rng.random(n)
    F = D["SF"][W] if surrogate else D["F"][W]
    full = D["eval_i"] >= W - 1
    if method == "B5":
        s = E.logreg_score(F[:, B5_COLS], model)
    elif method == "B1b":
        ref = D["REF"][W][D["ppt"], 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            s = np.log(F[:, 0] / ref)
    else:
        c = COLUMN[method]
        sign = cfg2["scores"]["signs"][SIGN_KEY[method]]
        x = F[:, c]
        if ref_mode:
            x = x - D["REF"][W][D["ppt"], c]
        if method == "NF":
            x = -x                                   # Score-Groesse ist -m_hat (config: neg_m_hat)
        s = sign * x
    s = np.where(full & np.isfinite(s), s, E.NEG_INF)
    return s


def first_full_T(D, method, W, i_start):
    """Zeit des ersten vollstaendigen Fensters je Pfad (fuer 'nicht bewertbar')."""
    if method in W_FREE:
        return i_start * D["dT_obs"]
    return (W - 1) * D["dT_obs"]


def b5_train(D, W, lab, w, C):
    tr = lab >= 0
    X = D["F"][W][tr][:, B5_COLS]
    full = D["eval_i"][tr] >= W - 1
    X = np.where(full[:, None], X, np.nan)                 # nicht volle Fenster nicht trainieren
    return E.fit_logreg(X, lab[tr], w[tr], C=C)


def labels(D, cfg2, H):
    d = cfg2["decisions"]
    return E.point_labels(D["T"], D["ppt"], D["status"], D["T_tip"], D["T_cand"], D["T_end"],
                          H, d["D3_dT_min"], cfg2["p1_reference"]["dT_hold"])


# ----------------------------------------------------------------- Stufe calibrate
def stage_calibrate(args):
    cfg1, cfg2 = load(args)
    split = "smoke" if args.smoke else "dev"
    d = cfg2["decisions"]
    q = d["D4_fpr_q"]
    C = cfg2["baselines"]["B5"]["C"]
    i_start = R.i_start_for(cfg2)
    W_all = d["D1_W_candidates"]
    fixed_W = None
    if args.variant != "main":
        mp = os.path.join(args.out, f"calibration_{split}_main.json")
        if not os.path.exists(mp):
            sys.exit("Zuerst 'calibrate --variant main' ausfuehren (W wird uebernommen).")
        fixed_W = json.load(open(mp, encoding="utf-8"))["groups"]
    files = feature_files(args.out, split, args.variant)
    result = dict(stage="calibrate", split=split, variant=args.variant, fpr_q=q,
                  rule_W="[IMPL] maximale gewichtete ROC-AUC auf Dev; bei Gleichstand kleineres W",
                  rule_theta="v1.1: kleinstes theta mit gewichteter Fehlalarmquote auf negativen Punkten <= q (exakt)",
                  groups={})
    for g in GROUPS:
        D = load_group(files, cfg2, g, W_all)
        if D is None:
            print(f"{g}: keine Konfigurationen - uebersprungen")
            continue
        result["groups"][g] = {}
        for H in d["D2_H_warn"]:
            lab, expo = labels(D, cfg2, H)
            w = E.class_weights(lab, D["ppt"], D["cfg"])
            hkey = str(H)
            res = {}
            b0_rng = np.random.Generator(np.random.PCG64(seed(cfg1, B0_STAGE_ID, split, GROUPS.index(g), int(H))))
            b0_scores = b0_rng.random(D["T"].shape[0])
            for m in METHODS:
                entry = {}
                cand = [None] if m in W_FREE else W_all
                if fixed_W is not None and m not in W_FREE:
                    cand = [fixed_W[g][hkey][m]["W"]]
                best = None
                for W in cand:
                    model = b5_train(D, W, lab, w, C) if m == "B5" else None
                    s = b0_scores if m == "B0" else scores_for(m, D, W, cfg2, i_start, model)
                    auc = E.auc_weighted(s, lab, w)
                    entry.setdefault("dev_auc_by_W", {})[str(W)] = auc
                    if best is None or (np.isfinite(auc) and (not np.isfinite(best[1]) or auc > best[1])):
                        best = (W, auc, s, model)
                W, auc, s, model = best
                entry.update(W=W, dev_auc=auc)
                if m == "B5":
                    entry["model"] = model            # None = nicht trainierbar (wird berichtet)
                th, fpr = E.calibrate_theta_fpr(s, lab, w, q)
                hit, _ = E.hits(s, D["T"], D["ppt"], lab, D["T_tip"], D["n_paths"], th)
                ev = D["status"] == 1
                entry.update(theta=th, dev_fpr=fpr,
                             dev_hit_rate=float(hit[ev].mean()) if ev.any() else None)
                for gap in (1, 0):
                    cnt = E.fa_count(s, D["ppt"], lab, th, gap)
                    entry[f"dev_fa_episodes_gap{gap}"] = cnt
                    entry[f"dev_fa_rate_gap{gap}"] = cnt / expo.sum() if expo.sum() > 0 else None
                res[m] = entry
                print(f"{g} H={H} {m}: W={W} AUC={auc:.4f} theta={th:.4g} FPR={fpr:.3f}")
            result["groups"][g][hkey] = res
    path = os.path.join(args.out, f"calibration_{split}_{args.variant}.json")
    json.dump(result, open(path, "w", encoding="utf-8"), indent=2, default=_json_default)
    print(f"Kalibrierung: {path}")


def _json_default(o):
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    raise TypeError(type(o))


# ----------------------------------------------------------------- Stufe surrogates
def _surr_task(t):
    (gi, rep, M0, r, sg, dt, Tb, Te, x_floor, n_obs, entropy, key, Ws, stride, i_start,
     detrend, x_esc, hold, surr_key, max_iter) = t
    ss = np.random.SeedSequence(entropy=entropy, spawn_key=key)
    obs, row, raw = S2.observe(ss, M0, r, sg, dt, Tb, Te, x_floor, n_obs, x_esc, hold)
    dt_obs = n_obs * dt
    n = obs.shape[0]
    n_eval = (n - 1 - i_start) // stride + 1 if n > i_start else 0
    ends_all = i_start + stride * np.arange(n_eval, dtype=np.int64)
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(entropy=entropy, spawn_key=surr_key)))
    out, iters = {}, {}
    for W in Ws:
        SF = np.full((n_eval, 8), np.nan, dtype=np.float32)
        sel = ends_all >= W - 1
        if sel.any():
            wins = SU.residual_windows(obs, ends_all[sel], W, detrend)
            S, it = E.iaaft(wins, rng, max_iter)
            SF[sel] = SU.batch_stats(S, dt_obs).astype(np.float32)
            iters[W] = it
        out[W] = SF
    return gi, rep, ends_all.astype(np.int32), out, iters


def stage_surrogates(args):
    cfg1, cfg2 = load(args)
    split = "smoke" if args.smoke else args.split
    cal_split = "smoke" if args.smoke else "dev"
    cp = os.path.join(args.out, f"calibration_{cal_split}_main.json")
    if not os.path.exists(cp):
        sys.exit("Zuerst 'calibrate --variant main' ausfuehren.")
    cal = json.load(open(cp, encoding="utf-8"))["groups"]
    conv = json.load(open(os.path.join(args.p1_results, "convergence_report.json"), encoding="utf-8"))
    dt = conv["chosen_dt"]
    kappa, detrend = R.VARIANTS["main"]
    stride, i_start = cfg2["decisions"]["D7_stride"], R.i_start_for(cfg2)
    ref = cfg2["p1_reference"]
    xe_all, ho_all = P1.label_candidates(cfg1)
    grid, n_rep, T_stat = R.grid_and_reps(cfg1, cfg2, "val" if args.smoke else split, args.smoke)
    max_iter = cfg2["surrogates"]["max_iter"]
    sdir = os.path.join(args.out, split, "surrogates")
    os.makedirs(sdir, exist_ok=True)
    tasks, need = [], {}
    for gi, (M0, r, sg) in enumerate(grid):
        g = group_of(cfg2, r, sg)
        if g not in TEST_GROUPS or g not in cal:
            continue
        Ws = sorted({cal[g][h][m]["W"] for h in cal[g] for m in SURR_METHODS})
        need[gi] = Ws
        n_obs = R.n_obs_for(cfg2, M0, kappa)
        Tb = P1.T_burn(cfg1, M0)
        Te = P1.T_end(cfg1, M0, r, max(ho_all), T_stat)
        for rep in range(n_rep):
            key = (R.MAIN_STAGE_ID, R.SPLIT_IDS[split], gi, rep)
            skey = (SURR_STAGE_ID, R.SPLIT_IDS[split], gi, rep)
            tasks.append((gi, rep, M0, r, sg, dt, Tb, Te, cfg1["X_floor"], n_obs, cfg1["master_seed"],
                          key, Ws, stride, i_start, detrend, ref["X_escape"], ref["dT_hold"], skey, max_iter))
    print(f"Surrogate: split={split}, {len(need)} Konfigurationen, {len(tasks)} Pfade")
    buf = {gi: [] for gi in need}
    t0 = time.time()
    with Pool(args.workers) as pool:
        for k, (gi, rep, ends, out, iters) in enumerate(pool.imap_unordered(_surr_task, tasks), 1):
            buf[gi].append((rep, ends, out, iters))
            if len(buf[gi]) == n_rep:
                items = sorted(buf.pop(gi), key=lambda t: t[0])
                arr = {f"SF_W{W}": np.concatenate([t[2][W] for t in items]) for W in need[gi]}
                it_max = max((v for t in items for v in t[3].values()), default=0)
                np.savez(os.path.join(sdir, f"cfg_{gi:02d}.npz"),
                         eval_i=np.concatenate([t[1] for t in items]),
                         iaaft_max_iterations_used=np.array(it_max), **arr)
                print(f"  cfg {gi:02d} fertig (max. IAAFT-Iterationen {it_max})")
            if k % 200 == 0:
                print(f"  {k}/{len(tasks)} Pfade, {(time.time() - t0) / 60:.1f} min")


# ----------------------------------------------------------------- Stufe evaluate
def config_mean_rate(flag, member, cfg_of_path, mult=None):
    """Mittelwert der Konfigurationsraten (jede Konfiguration gleich gewichtet). mult: B x n_paths."""
    n_cfg = int(cfg_of_path.max()) + 1
    oh = np.zeros((cfg_of_path.shape[0], n_cfg))
    oh[np.arange(cfg_of_path.shape[0]), cfg_of_path] = 1
    if mult is None:
        num = (flag & member) @ oh
        den = member @ oh
        ok = den > 0
        return float(np.mean(num[ok] / den[ok])) if ok.any() else float("nan")
    num = (mult * (flag & member)) @ oh
    den = (mult * member) @ oh
    with np.errstate(invalid="ignore", divide="ignore"):
        rate = num / den
    return np.nanmean(rate, axis=1)


def stage_evaluate(args):
    cfg1, cfg2 = load(args)
    split = "smoke" if args.smoke else args.split
    cal_split = "smoke" if args.smoke else "dev"
    lock = os.path.join(args.out, f"EVALUATED_{split}_{args.variant}.lock")
    if split == "test" and os.path.exists(lock):
        sys.exit(f"Test wurde bereits ausgewertet ({lock}). Eine zweite Auswertung ist nicht erlaubt.")
    cp = os.path.join(args.out, f"calibration_{cal_split}_{args.variant}.json")
    if not os.path.exists(cp):
        sys.exit(f"Kalibrierung fehlt: {cp}")
    cal = json.load(open(cp, encoding="utf-8"))["groups"]
    d = cfg2["decisions"]
    q = d["D4_fpr_q"]
    dAUC = d["D5_dAUC_min"]
    i_start = R.i_start_for(cfg2)
    B = cfg2["metrics"]["bootstrap"]["n"]
    files = feature_files(args.out, split, args.variant)
    sdir = os.path.join(args.out, split, "surrogates")
    use_surr = args.variant == "main" and os.path.isdir(sdir) and bool(glob.glob(os.path.join(sdir, "*.npz")))
    if args.variant == "main" and not use_surr:
        print("WARNUNG: keine Surrogate gefunden - H-ZP1b Teil (b) kann nicht entschieden werden.")
    deltas = cfg2["delta_classes"]
    report = dict(stage="evaluate", split=split, variant=args.variant, calibration=cp,
                  fpr_q=q, dAUC_min=dAUC, bootstrap_n=B, n_bins_bootstrap=N_BINS,
                  groups={}, tests={})
    tests_a, tests_b_a, tests_b_b = [], [], []
    rows, cfg_rows = [], []
    for gi_g, g in enumerate(GROUPS):
        if g not in cal:
            continue
        Ws = sorted({cal[g][h][m]["W"] for h in cal[g] for m in METHODS if m not in W_FREE})
        D = load_group(files, cfg2, g, Ws, surr_dir=sdir if (use_surr and g in TEST_GROUPS) else None)
        if D is None:
            continue
        report["groups"][g] = {}
        ev = D["status"] == 1
        for H in d["D2_H_warn"]:
            hkey = str(H)
            cg = cal[g][hkey]
            lab, expo = labels(D, cfg2, H)
            w = E.class_weights(lab, D["ppt"], D["cfg"])
            w1 = np.where(lab >= 0, 1.0, 0.0)
            b0_rng = np.random.Generator(np.random.PCG64(seed(cfg1, B0_STAGE_ID, split, gi_g, int(H))))
            b0_scores = b0_rng.random(D["T"].shape[0])
            boot_rng = np.random.Generator(np.random.PCG64(seed(cfg1, BOOT_STAGE_ID, split, gi_g, int(H))))
            M = E.draw_multiplicities(D["cfg"], B, boot_rng)
            PW = E.boot_class_path_weights(lab, D["ppt"], D["cfg"], M)
            PW1 = E.boot_class_path_weights(lab, D["ppt"], D["cfg"], np.ones((1, D["n_paths"]), np.float32))
            g_res = dict(n_paths=int(D["n_paths"]), n_events=int(ev.sum()),
                         n_pos_points=int((lab == 1).sum()), n_neg_points=int((lab == 0).sum()),
                         exposure_total=float(expo.sum()), methods={})
            reps, S, HITS = {}, {}, {}
            for m in METHODS:
                c = cg[m]
                W = c["W"]
                s = b0_scores if m == "B0" else scores_for(m, D, W, cfg2, i_start, c.get("model"))
                S[m] = s
                auc = E.auc_weighted(s, lab, w)
                ap, prev = E.ap_weighted(s, lab, w)
                res = dict(W=W, auc=auc, auc_unweighted=E.auc_weighted(s, lab, w1), pr_auc=ap,
                           pr_reference_prevalence=prev)
                if m not in ("B0", "B3b_skew", "B3b_kurt"):
                    reps[m] = E.boot_auc(s, lab, D["ppt"], PW, N_BINS)
                    res["auc_ci95"] = [float(x) for x in np.nanquantile(reps[m], [0.025, 0.975])]
                    res["auc_binned_point"] = float(E.boot_auc(s, lab, D["ppt"], PW1, N_BINS)[0])
                # Treffer / Fehlalarme bei Budget-Paritaet (theta aus Dev)
                ne = E.not_evaluable(D["status"], D["T_tip"], d["D3_dT_min"], first_full_T(D, m, W, i_start))
                th = c["theta"]
                hit, lead = E.hits(s, D["T"], D["ppt"], lab, D["T_tip"], D["n_paths"], th)
                op = dict(theta=th, hit_rate=config_mean_rate(hit, ev, D["cfg"]),
                          fpr=E.weighted_fpr(s, lab, w, th),
                          lead_time_median=float(np.nanmedian(lead[hit])) if hit.any() else None)
                hb = config_mean_rate(hit, ev, D["cfg"], M)
                op["hit_rate_ci95"] = [float(x) for x in np.nanquantile(hb, [0.025, 0.975])] if ev.any() else None
                op["hit_rate_ohne_nicht_bewertbare"] = config_mean_rate(hit, ev & ~ne, D["cfg"])
                op["hit_rate_by_delta_class"] = delta_class_rates(hit, ev, D["Delta"], deltas)
                for gap in (1, 0):
                    fa = E.fa_count(s, D["ppt"], lab, th, gap)
                    op[f"fa_episodes_gap{gap}"] = fa
                    op[f"fa_rate_gap{gap}"] = fa / expo.sum() if expo.sum() > 0 else None
                res["at_q"] = op
                HITS[m] = hit
                res["n_nicht_bewertbar"] = int(ne.sum())
                # Sensitivitaet ohne nicht bewertbare Ereignisse (AUC)
                keep = ~ne[D["ppt"]]
                lab_k = np.where(keep, lab, -1).astype(np.int8)
                res["auc_ohne_nicht_bewertbare"] = E.auc_weighted(
                    s, lab_k, E.class_weights(lab_k, D["ppt"], D["cfg"]))
                if m in COLUMN and m != "B1b":
                    sr = scores_for(m, D, W, cfg2, i_start, ref_mode=True)
                    res["auc_mit_referenz"] = E.auc_weighted(sr, lab, w)
                g_res["methods"][m] = res
                rows.append(dict(group=g, H_warn=H, method=m, W=W, auc=auc, pr_auc=ap,
                                 hit_rate=op["hit_rate"], fpr=op["fpr"], fa_rate_gap1=op["fa_rate_gap1"],
                                 lead_time_median=op["lead_time_median"]))
            g_res["per_config"] = per_config_metrics(D, lab, S, HITS, cg, cfg_rows, g, H)
            if g in TEST_GROUPS:
                # H-ZP1a: B5 gegen beste von B1a, B1b, B2 (Maximum je Replikat)
                base = ["B1a", "B1b", "B2"]
                pt = g_res["methods"]["B5"]["auc"] - max(g_res["methods"][b]["auc"] for b in base)
                rp = reps["B5"] - np.max(np.vstack([reps[b] for b in base]), axis=0)
                tests_a.append(dict(group=g, H_warn=H, **E.boot_summary(pt, rp)))
                # H-ZP1b (a) Original und (b) Surrogatkontrolle
                surr_reps, surr_auc = {}, {}
                if "SF" in D:
                    for m in SURR_METHODS:
                        ss_ = scores_for(m, D, cg[m]["W"], cfg2, i_start, surrogate=True)
                        surr_auc[m] = E.auc_weighted(ss_, lab, w)
                        surr_reps[m] = E.boot_auc(ss_, lab, D["ppt"], PW, N_BINS)
                    g_res["surrogate_auc"] = surr_auc
                for x in ("B4a", "B4b"):
                    pa = g_res["methods"][x]["auc"] - max(g_res["methods"]["B2"]["auc"], g_res["methods"]["B3"]["auc"])
                    ra = reps[x] - np.maximum(reps["B2"], reps["B3"])
                    tests_b_a.append(dict(group=g, H_warn=H, indicator=x, **E.boot_summary(pa, ra)))
                    if surr_auc:
                        ps = surr_auc[x] - max(surr_auc["B2"], surr_auc["B3"])
                        rs = surr_reps[x] - np.maximum(surr_reps["B2"], surr_reps["B3"])
                        tests_b_b.append(dict(group=g, H_warn=H, indicator=x, delta_surrogate=ps,
                                              **E.boot_summary(pa - ps, ra - rs)))
            report["groups"][g][hkey] = g_res
            print(f"{g} H={H}: fertig")
    # Holm (einseitig): verworfen, wenn adjustiertes p <= 0.025 (entspricht unterer 95-%-Grenze > 0)
    alpha_holm = 0.025                                                    # [IMPL]
    for fam, name in ((tests_a, "H-ZP1a"), (tests_b_a, "H-ZP1b_a"), (tests_b_b, "H-ZP1b_b")):
        if fam:
            rej, adj = E.holm([t["p_one_sided"] if t["auswertbar"] else 1.0 for t in fam], alpha_holm)
            for t, rj, pa in zip(fam, rej, adj):
                t.update(p_holm=pa, holm_signifikant=rj,
                         bestanden=bool(t["auswertbar"] and rj and t["point"] >= dAUC))
        expected = None if args.smoke else (cfg2["tests"]["H-ZP1a"]["family_size"] if name == "H-ZP1a"
                                            else cfg2["tests"]["H-ZP1b"]["family_size"])
        report["tests"][name] = dict(family_size=len(fam), family_size_config=expected,
                                     familie_vollstaendig=(expected is None or len(fam) == expected),
                                     tests=fam)
    report["tests"]["H-ZP1a_gestuetzt"] = any(t["bestanden"] for t in tests_a) if tests_a else None
    if tests_b_b:
        supp = []
        for ta in tests_b_a:
            tb = [t for t in tests_b_b if (t["group"], t["H_warn"], t["indicator"]) ==
                  (ta["group"], ta["H_warn"], ta["indicator"])]
            supp.append(dict(group=ta["group"], H_warn=ta["H_warn"], indicator=ta["indicator"],
                             gestuetzt=bool(ta["bestanden"] and tb and tb[0]["bestanden"])))
        report["tests"]["H-ZP1b_je_Test"] = supp
        report["tests"]["H-ZP1b_gestuetzt"] = any(s_["gestuetzt"] for s_ in supp)
    else:
        report["tests"]["H-ZP1b_gestuetzt"] = None
    report["K2_hinweis"] = ("Szenarien mit subkritischer Drift (K2) sind ausgeschlossen; die Fehlalarmrate "
                            "wird ohne Systeme geschaetzt, die sich der Bifurkation naehern, ohne sie zu "
                            "ueberschreiten. Dort kann sie hoeher liegen.")
    report["theta_hinweis"] = ("theta ist je Regime-Gruppe kalibriert; ein realer Beobachter kennt die Gruppe "
                               "nicht. Der Vorteil gilt fuer alle Verfahren gleich.")
    base = os.path.join(args.out, f"report_{split}_{args.variant}")
    json.dump(report, open(base + ".json", "w", encoding="utf-8"), indent=2, default=_json_default)
    with open(base + "_table.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)
    with open(base + "_per_config.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(cfg_rows[0].keys()))
        wr.writeheader()
        wr.writerows(cfg_rows)
    if split == "test":
        open(lock, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    print(f"Bericht: {base}.json")
    print(f"H-ZP1a gestuetzt: {report['tests']['H-ZP1a_gestuetzt']}   "
          f"H-ZP1b gestuetzt: {report['tests']['H-ZP1b_gestuetzt']}")


def per_config_metrics(D, lab, S, HITS, cg, cfg_rows, g, H):
    """v1.1: beschreibende Metriken je Konfiguration (Pfade gleich gewichtet innerhalb der Konfiguration)."""
    out = []
    for c in range(int(D["cfg"].max()) + 1):
        pm = D["cfg"] == c
        pts = pm[D["ppt"]]
        lab_c = np.where(pts, lab, -1).astype(np.int8)
        w_c = E.class_weights(lab_c, D["ppt"], D["cfg"])
        ev_c = pm & (D["status"] == 1)
        p0 = np.flatnonzero(pm)[0]
        entry = dict(cfg_idx=int(D["cfg_idx"][p0]), M0=float(D["M0"][p0]), r=float(D["r"][p0]),
                     sigma=float(D["sigma"][p0]), n_paths=int(pm.sum()), n_events=int(ev_c.sum()),
                     n_pos_points=int((lab_c == 1).sum()), n_neg_points=int((lab_c == 0).sum()), methods={})
        for m, s in S.items():
            auc = E.auc_weighted(s, lab_c, w_c)
            ap, _ = E.ap_weighted(s, lab_c, w_c)
            hr = float(HITS[m][ev_c].mean()) if ev_c.any() else None
            fpr = E.weighted_fpr(s, lab_c, w_c, cg[m]["theta"])
            entry["methods"][m] = dict(auc=auc, pr_auc=ap, hit_rate=hr, fpr=fpr)
            cfg_rows.append(dict(group=g, H_warn=H, cfg_idx=entry["cfg_idx"], M0=entry["M0"], r=entry["r"],
                                 sigma=entry["sigma"], n_events=entry["n_events"], method=m, auc=auc,
                                 pr_auc=ap, hit_rate=hr, fpr=fpr))
        out.append(entry)
    return out


def delta_class_rates(hit, ev, Delta, classes):
    out = []
    for lo, hi in classes:
        lo_ = -np.inf if lo is None else lo
        hi_ = np.inf if hi is None else hi
        m = ev & np.isfinite(Delta) & (Delta > lo_) & (Delta <= hi_)
        out.append(dict(klasse=[lo, hi], n=int(m.sum()),
                        hit_rate=float(hit[m].mean()) if m.any() else None))
    return out


def main():
    ap = argparse.ArgumentParser(description="ORIGIN-01 P2 Teil 2")
    ap.add_argument("stage", choices=["calibrate", "surrogates", "evaluate"])
    ap.add_argument("--split", choices=["val", "test"], default="val")
    ap.add_argument("--variant", choices=list(R.VARIANTS), default="main")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--config_p1", default=os.path.join(HERE, "config_p1.json"))
    ap.add_argument("--config_p2", default=os.path.join(HERE, "config_p2.json"))
    ap.add_argument("--p1_results", default=os.path.join(HERE, "results"))
    ap.add_argument("--out", default=os.path.join(HERE, "results_p2"))
    args = ap.parse_args()
    {"calibrate": stage_calibrate, "surrogates": stage_surrogates, "evaluate": stage_evaluate}[args.stage](args)


if __name__ == "__main__":
    main()
