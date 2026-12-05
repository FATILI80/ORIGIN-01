"""Pruefung von Option D (Gemini V2-05) mit denselben synthetischen Verlaeufen wie sim_power.py:
kreuzvalidierte Log-Loss-Verbesserung des dynamischen Modells gegenueber der besten Baseline (B1 Runde, B3 Abstand, B4 Markov).
Kriterium (Gemini-Vorschlag): dLL >= 0.01 Nats pro Auswertungspunkt und untere 95%-Bootstrap-Grenze > 0."""
import numpy as np, json, sys
from strang_c.sim_power import simulate, cv_pred

def ll(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))

def evaluate(a, rng, nboot=200):
    g, t, m, dm, H, dH, y = a[:,0], a[:,1], a[:,2], a[:,3], a[:,4], a[:,5], a[:,6]
    base = {"runde": cv_pred(np.eye(8)[t.astype(int)], y, g, rng), "abstand": cv_pred(m[:,None], y, g, rng),
            "markov": np.full(len(y), y.mean())}
    pdyn = cv_pred(np.c_[m, dm, H, dH], y, g, rng)
    Lb = {k: ll(y, v) for k, v in base.items()}; Ld = ll(y, pdyn)
    ug = np.unique(g); idx = {u: np.where(g == u)[0] for u in ug}
    def d(sel): return min(Lb[k][sel].mean() for k in Lb) - Ld[sel].mean()
    d0 = d(np.arange(len(y)))
    bs = [d(np.concatenate([idx[u] for u in rng.choice(ug, len(ug))])) for _ in range(nboot)]
    return d0, float(np.percentile(bs, 2.5)), float(Lb["abstand"].mean())

rng = np.random.default_rng(20261206)
out = []
for lab, mu in [("~20%", 4.6), ("~40%", 3.5)]:
    for sigma, sd_b in [(0.35, 0.0), (0.35, 0.3), (0.35, 0.6), (0.05, 1.0)]:
        true = evaluate(simulate(rng, 1500, mu, sd_b, sigma=sigma), rng, nboot=1)
        res = [evaluate(simulate(rng, 200, mu, sd_b, sigma=sigma), rng) for _ in range(12)]
        p = float(np.mean([(r[0] >= 0.01 and r[1] > 0) for r in res]))
        p_any = float(np.mean([r[1] > 0 for r in res]))
        row = dict(kipprate=lab, sigma=sigma, sd_b=sd_b, dLL_wahr=round(true[0], 4), LL_B3=round(true[2], 4),
                   dLL_median=round(float(np.median([r[0] for r in res])), 4),
                   P_dLL_ge_0_01_und_lo_gt_0=p, P_nur_lo_gt_0=p_any)
        out.append(row); print(row, flush=True)
json.dump(out, open("docs/sim/sim_logloss.json", "w"), indent=1)
