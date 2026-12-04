"""ORIGIN-01 · Stufe P2 · Auswertungsfunktionen (Spezifikation P2 v1.0, Abschnitte 3-6)

Reine Funktionen ohne Datei-Ein/Ausgabe. Konventionen:
- Punkte = Auswertungspunkte (i = i_start + j*stride), pfadweise zusammenhaengend, zeitlich aufsteigend.
- Label je Punkt: 1 positiv, 0 negativ, -1 ausgeschlossen (Abschnitt 5).
- Scores: hoeher = staerkere Warnung. Undefiniert oder Fenster nicht voll -> -inf (niedrigster Rang).
- Warnung: score > theta (strikt).
"""
import math
import numpy as np

NEG_INF = -np.inf


# ----------------------------------------------------------------- Labels und Exposition
def point_labels(T, pidx, status, T_tip, T_cand, T_end, H, dT_min, dT_hold):
    """Labels je Punkt (Abschnitt 5) und Fehlalarm-Exposition je Pfad (Abschnitt 4 / V6).
    status-Code: 0 Z2, 1 EVENT, 2 Z1, 3 DISCARD. T_end: Array je Pfad."""
    st = status[pidx]
    tt = T_tip[pidx]
    tc = T_cand[pidx]
    te = T_end[pidx]
    lab = np.full(T.shape[0], -1, dtype=np.int8)
    ev = st == 1
    lab[ev & (T < tt - H)] = 0
    lab[ev & (T >= tt - H) & (T <= tt - dT_min)] = 1
    lab[(st == 0) & (T <= te - (H + dT_hold))] = 0
    lab[(st == 2) & (T < tc - H)] = 0
    expo = np.zeros(status.shape[0])
    e = status == 1
    expo[e] = np.maximum(0.0, T_tip[e] - H)
    z1 = status == 2
    expo[z1] = np.maximum(0.0, T_cand[z1] - H)
    z2 = status == 0
    expo[z2] = np.maximum(0.0, T_end[z2] - (H + dT_hold))
    return lab, expo


def not_evaluable(status, T_tip, dT_min, first_full_T):
    """Ereignis nicht bewertbar: T_tip - dT_min liegt vor dem ersten vollstaendigen Fenster (Abschnitt 7)."""
    return (status == 1) & (T_tip - dT_min < first_full_T)


# ----------------------------------------------------------------- Gewichte (Abschnitt 5, P2-A6)
def class_weights(lab, ppt, cfg_of_path, mult=None):
    """Gewichte je Punkt: je Klasse Gesamtgewicht 1; jede Konfiguration mit mindestens einem Pfad
    mit Punkten der Klasse 1/C_k; verteilt auf diese Pfade (mit Vielfachheit mult) und innerhalb
    eines Pfades gleichmaessig auf dessen Punkte der Klasse. Ausgeschlossene Punkte: Gewicht 0."""
    n_paths = cfg_of_path.shape[0]
    m = np.ones(n_paths) if mult is None else mult.astype(np.float64)
    w = np.zeros(lab.shape[0])
    for k in (0, 1):
        sel = lab == k
        cnt = np.bincount(ppt[sel], minlength=n_paths)
        has = (cnt > 0) & (m > 0)
        n_cfg = int(cfg_of_path.max()) + 1 if n_paths else 0
        P_c = np.bincount(cfg_of_path, weights=m * has, minlength=n_cfg)
        C = int((P_c > 0).sum())
        if C == 0:
            continue
        pw = np.zeros(n_paths)
        pw[has] = m[has] / (C * P_c[cfg_of_path[has]])
        idx = ppt[sel]
        w[sel] = pw[idx] / np.maximum(cnt[idx], 1)
    return w


# ----------------------------------------------------------------- AUC / AP (exakt)
def _grouped(scores, wp, wn):
    u, inv = np.unique(scores, return_inverse=True)
    P = np.bincount(inv, weights=wp, minlength=u.shape[0])
    N = np.bincount(inv, weights=wn, minlength=u.shape[0])
    return u, P, N


def auc_weighted(scores, lab, w):
    """Gewichtete ROC-AUC mit Bindungen = 1/2. lab in {0,1}, w Gewichte."""
    pos = lab == 1
    neg = lab == 0
    s = scores[pos | neg]
    wp = np.where(pos, w, 0.0)[pos | neg]
    wn = np.where(neg, w, 0.0)[pos | neg]
    if wp.sum() <= 0 or wn.sum() <= 0:
        return np.nan
    _, P, N = _grouped(s, wp, wn)
    below = np.cumsum(N) - N
    return float((P * (below + 0.5 * N)).sum() / (P.sum() * N.sum()))


def ap_weighted(scores, lab, w):
    """Gewichtete PR-AUC (Average Precision). Klassenverhaeltnis = natuerliche Praevalenz:
    Positive auf Gesamtgewicht n_pos, Negative auf n_neg skaliert (Abschnitt 5)."""
    pos = lab == 1
    neg = lab == 0
    n_pos, n_neg = int(pos.sum()), int(neg.sum())
    if n_pos == 0 or n_neg == 0:
        return np.nan, np.nan
    wp = np.where(pos, w, 0.0)
    wn = np.where(neg, w, 0.0)
    wp = wp / wp.sum() * n_pos
    wn = wn / wn.sum() * n_neg
    m = pos | neg
    u, P, N = _grouped(scores[m], wp[m], wn[m])
    P, N = P[::-1], N[::-1]                     # absteigende Schwellen
    tp = np.cumsum(P)
    fp = np.cumsum(N)
    prec = tp / np.maximum(tp + fp, 1e-300)
    ap = float((P / tp[-1] * prec).sum())
    return ap, n_pos / (n_pos + n_neg)


# ----------------------------------------------------------------- Bootstrap (gepaart, ueber Pfade)
def draw_multiplicities(cfg_of_path, B, rng):
    """Vielfachheiten (B x n_paths): Ziehen mit Zuruecklegen innerhalb jeder Konfiguration."""
    n = cfg_of_path.shape[0]
    M = np.zeros((B, n), dtype=np.float32)
    for c in np.unique(cfg_of_path):
        idx = np.flatnonzero(cfg_of_path == c)
        M[:, idx] = rng.multinomial(idx.shape[0], np.full(idx.shape[0], 1.0 / idx.shape[0]), size=B)
    return M


def boot_class_path_weights(lab, ppt, cfg_of_path, M):
    """Pfadgewichte je Bootstrap-Replikat und Klasse (B x n_paths), gemaess class_weights."""
    n_paths = cfg_of_path.shape[0]
    n_cfg = int(cfg_of_path.max()) + 1
    onehot = np.zeros((n_paths, n_cfg), dtype=np.float32)
    onehot[np.arange(n_paths), cfg_of_path] = 1.0
    out = {}
    for k in (0, 1):
        has = np.bincount(ppt[lab == k], minlength=n_paths) > 0
        Mh = M * has[None, :]
        P_c = Mh @ onehot                                   # B x n_cfg
        C = (P_c > 0).sum(axis=1).astype(np.float64)        # B
        denom = C[:, None] * P_c[:, cfg_of_path]            # B x n_paths
        with np.errstate(divide="ignore", invalid="ignore"):
            out[k] = np.where(Mh > 0, Mh / denom, 0.0).astype(np.float32)
    return out


def path_histograms(scores, lab, ppt, n_paths, n_bins=2000):
    """Je Pfad und Klasse: Histogramm der Scores ueber gemeinsame Quantil-Bins, mit
    pfadinternen Gewichten (Summe 1 je Pfad und Klasse). Bin 0 = -inf."""
    m = lab >= 0
    s = scores[m]
    fin = np.isfinite(s)
    edges = np.unique(np.quantile(s[fin], np.linspace(0, 1, n_bins))) if fin.any() else np.zeros(1)
    b = np.zeros(s.shape[0], dtype=np.int64)
    b[fin] = 1 + np.searchsorted(edges, s[fin], side="left")
    nb = edges.shape[0] + 2
    H = {}
    for k in (0, 1):
        sel = lab[m] == k
        p = ppt[m][sel]
        cnt = np.bincount(p, minlength=n_paths).astype(np.float64)
        wt = 1.0 / cnt[p]
        H[k] = np.bincount(p * nb + b[sel], weights=wt,
                           minlength=n_paths * nb).reshape(n_paths, nb).astype(np.float32)
    return H


def auc_from_hist(Pagg, Nagg):
    """AUC aus aggregierten Histogrammen (Zeilen = Replikate). Bindungen innerhalb eines Bins = 1/2."""
    below = np.cumsum(Nagg, axis=1) - Nagg
    num = (Pagg * (below + 0.5 * Nagg)).sum(axis=1)
    return num / (Pagg.sum(axis=1) * Nagg.sum(axis=1))


def boot_auc(scores, lab, ppt, PW, n_bins=2000):
    """AUC je Bootstrap-Replikat (Laenge B) fuer einen Score; PW aus boot_class_path_weights."""
    n_paths = PW[0].shape[1]
    H = path_histograms(scores, lab, ppt, n_paths, n_bins)
    return auc_from_hist(PW[1] @ H[1], PW[0] @ H[0])


def boot_summary(point, reps, alpha=0.05, min_finite=0.99):
    """Punktschaetzer, Perzentil-Intervall und einseitiger Bootstrap-p-Wert (H0: Differenz <= 0).
    Nicht auswertbar, wenn der Punktschaetzer nicht endlich ist oder weniger als min_finite der
    Replikate endlich sind; dann p = 1 (nie signifikant)."""
    reps = np.asarray(reps, dtype=np.float64)
    fin = np.isfinite(reps)
    ok = bool(np.isfinite(point) and fin.mean() >= min_finite)
    if not ok:
        return dict(point=float(point), ci_lo=float("nan"), ci_hi=float("nan"), p_one_sided=1.0,
                    auswertbar=False, n_finite_reps=int(fin.sum()))
    r = reps[fin]
    lo, hi = np.quantile(r, [alpha / 2, 1 - alpha / 2])
    p = (1 + np.sum(r <= 0)) / (r.shape[0] + 1)
    return dict(point=float(point), ci_lo=float(lo), ci_hi=float(hi), p_one_sided=float(p),
                auswertbar=True, n_finite_reps=int(fin.sum()))


def holm(pvals, alpha):
    """Holm-Bonferroni. Rueckgabe: Liste bool (verworfen) in Eingabereihenfolge, und adjustierte p."""
    p = np.asarray(pvals, dtype=np.float64)
    m = p.shape[0]
    order = np.argsort(p, kind="stable")
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p[i])
        adj[i] = min(1.0, running)
    return (adj <= alpha).tolist(), adj.tolist()


# ----------------------------------------------------------------- Episoden und Schwelle (Abschnitt 4)
def prev_max(scores, ppt, gap):
    """Fuer jeden Punkt: Maximum der Scores der 1 + gap vorangehenden Punkte desselben Pfades."""
    n = scores.shape[0]
    m = np.full(n, NEG_INF)
    for lag in range(1, gap + 2):
        if n > lag:
            same = ppt[lag:] == ppt[:-lag]
            cand = np.where(same, scores[:-lag], NEG_INF)
            m[lag:] = np.maximum(m[lag:], cand)
    return m


def episode_starts(scores, ppt, theta, gap):
    """Bool je Punkt: hier beginnt eine Warnepisode (Lueckentoleranz gap Auswertungsschritte)."""
    return (scores > theta) & (prev_max(scores, ppt, gap) <= theta)


def calibrate_theta(scores, ppt, lab, expo_total, alpha_per_time, gap):
    """Kleinstes theta mit Fehlalarmrate <= alpha (exakt ueber alle Sprungstellen).
    Fehlalarm = Episodenbeginn auf einem negativ gelabelten Punkt (Exposition = negative Region).
    Ein Beginn an Punkt j liegt genau fuer theta in [m_j, s_j) vor (m_j = prev_max)."""
    m = prev_max(scores, ppt, gap)
    sel = (lab == 0) & (scores > m)
    lo = np.sort(m[sel])
    hi = np.sort(scores[sel])
    cands = np.unique(np.concatenate([lo, hi, [NEG_INF]]))
    count = np.searchsorted(lo, cands, side="right") - np.searchsorted(hi, cands, side="right")
    rate = count / expo_total if expo_total > 0 else np.where(count > 0, np.inf, 0.0)
    ok = np.flatnonzero(rate <= alpha_per_time)
    i = int(ok[0])
    return float(cands[i]), float(rate[i]), int(count[i])


def weighted_fpr(scores, lab, w, theta):
    """Gewichtete Fehlalarmquote: Anteil des Negativ-Gewichts mit score > theta."""
    neg = lab == 0
    tot = w[neg].sum()
    return float(w[neg & (scores > theta)].sum() / tot) if tot > 0 else float("nan")


def calibrate_theta_fpr(scores, lab, w, q):
    """v1.1 (D4): kleinstes theta mit gewichteter Fehlalarmquote auf negativen Punkten <= q (exakt).
    Die Quote ist monoton fallend in theta; Kandidaten sind -inf und alle negativen Scores."""
    neg = lab == 0
    s = scores[neg]
    wn = w[neg]
    tot = wn.sum()
    if tot <= 0:
        return E_NAN_THETA, float("nan")
    u, inv = np.unique(s, return_inverse=True)
    wu = np.bincount(inv, weights=wn, minlength=u.shape[0])
    above = (wu[::-1].cumsum()[::-1] - wu) / tot      # Gewicht mit score > u_k
    cands = np.concatenate([[NEG_INF], u])
    fpr = np.concatenate([[wu.sum() / tot - (wu[0] / tot if u[0] == NEG_INF else 0.0)], above])
    ok = np.flatnonzero(fpr <= q + 1e-12)
    i = int(ok[0])
    return float(cands[i]), float(fpr[i])


E_NAN_THETA = float("inf")


def fa_count(scores, ppt, lab, theta, gap):
    return int((episode_starts(scores, ppt, theta, gap) & (lab == 0)).sum())


def hits(scores, T, ppt, lab, T_tip, n_paths, theta):
    """Je Pfad: Treffer (mindestens ein positiver Punkt mit Warnung) und Vorwarnzeit."""
    warn = (lab == 1) & (scores > theta)
    hit = np.zeros(n_paths, dtype=bool)
    lead = np.full(n_paths, np.nan)
    if warn.any():
        p = ppt[warn]
        hit[p] = True
        first = np.full(n_paths, np.inf)
        np.minimum.at(first, p, T[warn])
        lead[hit] = T_tip[hit] - first[hit]
    return hit, lead


# ----------------------------------------------------------------- Logistische Regression (B5)
def fit_logreg(X, y, w, C=1.0, max_iter=100, tol=1e-10):
    """L2-regularisierte logistische Regression (Newton). Ziel: 0.5*|beta|^2 + C * sum w_i * logloss_i,
    Achsenabschnitt nicht bestraft (wie scikit-learn, lbfgs). Gewichte vorher auf Mittelwert 1 skaliert.
    Merkmale mit Mittelwert/SD der Trainingszeilen standardisiert. Rueckgabe: dict."""
    ok = np.isfinite(X).all(axis=1)
    X, y, w = X[ok], y[ok].astype(np.float64), w[ok].astype(np.float64)
    if X.shape[0] == 0 or y.min() == y.max() or w.sum() <= 0:
        return None                                   # nicht trainierbar (eine Klasse oder leer)
    w = w * (w.shape[0] / w.sum())
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd[sd == 0] = 1.0
    Z = np.column_stack([np.ones(X.shape[0]), (X - mu) / sd])
    beta = np.zeros(Z.shape[1])
    reg = np.ones(Z.shape[1])
    reg[0] = 0.0
    for it in range(max_iter):
        eta = Z @ beta
        p = 1.0 / (1.0 + np.exp(-eta))
        g = C * (Z.T @ (w * (p - y))) + reg * beta
        Hm = C * (Z.T * (w * p * (1 - p))) @ Z + np.diag(reg)
        step = np.linalg.solve(Hm, g)
        beta -= step
        if np.max(np.abs(step)) < tol:
            break
    return dict(mu=mu.tolist(), sd=sd.tolist(), beta=beta.tolist(), n_train=int(X.shape[0]),
                iterations=it + 1)


def logreg_score(X, model):
    if model is None:
        return np.full(X.shape[0], NEG_INF)
    Z = (X - np.asarray(model["mu"])) / np.asarray(model["sd"])
    b = np.asarray(model["beta"])
    s = b[0] + Z @ b[1:]
    return np.where(np.isfinite(X).all(axis=1), s, NEG_INF)


# ----------------------------------------------------------------- IAAFT (Abschnitt 6)
def iaaft(X, rng, max_iter=100):
    """IAAFT-Surrogate je Zeile von X (Schreiber & Schmitz 1996). Erhaelt die Randverteilung exakt
    (Rangordnung als letzter Schritt) und das Amplitudenspektrum naeherungsweise.
    Abbruch, wenn sich die Rangfolge keiner Zeile mehr aendert, sonst nach max_iter Iterationen.
    Rueckgabe: (Surrogate, Iterationen)."""
    n, W = X.shape
    vals = np.sort(X, axis=1)
    amp = np.abs(np.fft.rfft(X, axis=1))
    perm = rng.permuted(np.tile(np.arange(W), (n, 1)), axis=1)
    S = np.take_along_axis(X, perm, axis=1)
    prev = None
    it = 0
    for it in range(1, max_iter + 1):
        F = np.fft.rfft(S, axis=1)
        mag = np.abs(F)
        phase = np.where(mag > 0, F / np.where(mag > 0, mag, 1.0), 1.0)
        S = np.fft.irfft(amp * phase, n=W, axis=1)
        rank = np.argsort(np.argsort(S, axis=1, kind="stable"), axis=1, kind="stable")
        S = np.take_along_axis(vals, rank, axis=1)
        if prev is not None and np.array_equal(rank, prev):
            break
        prev = rank
    return S, it
