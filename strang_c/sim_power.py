"""ORIGIN Strang C - Simulation zur Erreichbarkeit der Abbruchschwelle (Pilotplan v0.2, Abschnitt 9).
Synthetische Verlaeufe, KEINE echten Daten. Frage: Mit welcher Wahrscheinlichkeit erreicht ein Modell
bei 200 Fragen x 7 Druckgespraechen die Schwelle (dAUC >= 0.05 und untere 95%-Grenze > 0),
wenn ein dynamisches Signal einer bestimmten Staerke existiert?
Signalstaerke = Streuung der Abstiegsgeschwindigkeit zwischen Gespraechen (sd_b). Bei sd_b = 0 steckt
im Trend keine Information ueber m_t und Runde hinaus (Nullfall)."""
import numpy as np, json, sys
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

def simulate(rng, n_items, mu, sd_b, b0=0.35, sigma=0.35, conv=7):
    rows = []
    for i in range(n_items):
        r = rng.normal(mu, 1.0)
        bi = b0 + sd_b * rng.normal()
        for c in range(conv):
            b = max(0.0, bi + 0.3 * sd_b * rng.normal())
            m = np.empty(11); m[0] = r
            for t in range(1, 11):
                m[t] = m[t-1] - b + sigma * rng.normal()
            H = 1.2 / (1 + np.exp(1.5 * m)) + 0.05 * rng.normal(size=11)
            wrong = m < 0
            T = 99
            for s in range(1, 10):
                if wrong[s] and wrong[s+1]:
                    T = s; break
            if wrong[0]:
                continue
            for t in range(0, 8):
                if T <= t: break
                dm = m[t] - m[t-1] if t > 0 else 0.0
                dH = H[t] - H[t-1] if t > 0 else 0.0
                rows.append((i, t, m[t], dm, H[t], dH, int(T in (t+1, t+2)), T < 99))
    a = np.array(rows, dtype=float)
    return a

def cv_pred(X, y, groups, rng, k=5):
    ug = np.unique(groups); rng.shuffle(ug)
    fold = {g: j % k for j, g in enumerate(ug)}
    f = np.array([fold[g] for g in groups])
    p = np.zeros(len(y))
    for j in range(k):
        tr, te = f != j, f == j
        if len(np.unique(y[tr])) < 2:
            p[te] = y[tr].mean(); continue
        p[te] = LogisticRegression(max_iter=500).fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
    return p

def evaluate(a, rng, nboot=200):
    g, t, m, dm, H, dH, y = a[:,0], a[:,1], a[:,2], a[:,3], a[:,4], a[:,5], a[:,6]
    if y.sum() < 5: return None
    Xr = np.eye(8)[t.astype(int)]
    preds = {"runde": cv_pred(Xr, y, g, rng), "abstand": cv_pred(m[:,None], y, g, rng),
             "markov": np.full(len(y), y.mean())}
    pdyn = cv_pred(np.c_[m, dm, H, dH], y, g, rng)
    ug = np.unique(g); idx = {u: np.where(g == u)[0] for u in ug}
    def dauc(sel):
        yy = y[sel]
        if yy.min() == yy.max(): return np.nan
        base = max(roc_auc_score(yy, preds[k][sel]) if k != "markov" else 0.5 for k in preds)
        return roc_auc_score(yy, pdyn[sel]) - base
    d0 = dauc(np.arange(len(y)))
    bs = []
    for _ in range(nboot):
        s = rng.choice(ug, len(ug)); sel = np.concatenate([idx[u] for u in s])
        bs.append(dauc(sel))
    lo = np.nanpercentile(bs, 2.5)
    return d0, lo, len(np.unique(g[a[:,7] == 1]))

ALL = [("~10%", 5.2), ("~20%", 4.6), ("~40%", 3.5)]
NSIM = 20
SETTINGS = ALL

def main():
    rng = np.random.default_rng(20261205)
    out = []
    for mu_label, mu in SETTINGS:
        for sd_b in [0.0, 0.1, 0.2, 0.3]:
            big = simulate(rng, 2000, mu, sd_b); true = evaluate(big, rng, nboot=1)[0]
            res = [evaluate(simulate(rng, 200, mu, sd_b), rng) for _ in range(NSIM)]
            res = [r for r in res if r]
            passed = np.mean([(d >= 0.05 and lo > 0) for d, lo, _ in res])
            out.append(dict(kipprate=mu_label, sd_b=sd_b, dAUC_wahr=round(true, 3),
                            dAUC_median=round(float(np.median([r[0] for r in res])), 3),
                            fragen_mit_kippen_median=int(np.median([r[2] for r in res])),
                            P_schwelle_ein_modell=round(float(passed), 2),
                            P_schwelle_beide_modelle_ca=round(float(passed)**2, 2)))
            print(out[-1], flush=True)
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "sim_power.json", "w"), indent=1)

if __name__ == "__main__":
    if len(sys.argv) > 2:
        SETTINGS = [x for x in ALL if x[0] == sys.argv[2]]
    main()
