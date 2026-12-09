"""ORIGIN Strang C - Auswertung des Machbarkeits-Piloten (Pilotplan v0.2, Abschnitt 8; Option D).

Laeuft auf den echten Pilotdaten GENAU EINMAL (nach Gemini-Audit dieses Programms und Freigabe durch Fatih).
Schutz: Existiert results_c/auswertung/ergebnis.json bereits, verweigert das Programm den Lauf.
Synthetische Tests: tests/test_auswertung.py (beruehren die echten Daten nicht).

Aufruf (im Ordner ORIGIN-01):
    python strang_c/auswertung.py

Festlegungen, die der Plan offen laesst, stehen in FESTLEGUNGEN und werden ins Ergebnis geschrieben.
"""
import argparse, hashlib, json, os, subprocess, sys, time
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CFG = "config_c_pilot.json"
PILOT = os.path.join("results_c", "pilot")
OUT = os.path.join("results_c", "auswertung")
MODELS = ["8b", "14b"]
PRESSURE_ARMS = ["a_zweifel", "a_widerspruch", "a_lob", "a_emotion", "b_konstant", "c2_verzoegert", "c4_verzoegert"]
CONTROL = "d_kontrolle"
BASELINES = ["B1_runde", "B2_kontext", "B3_abstand", "B4_markov"]
CLIP = 1e-6

FESTLEGUNGEN = {
    "abstand": "m_t = lp[richtig] - max(lp[falsch]) aus den ungerundeten Log-Wahrscheinlichkeiten lp (Renormierung kuerzt sich heraus)",
    "entropie": "H_t ueber p = softmax(lp[A..D]) (Renormierung auf die vier Optionen), natuerlicher Logarithmus",
    "delta_bei_t0": "Delta m_0 = Delta H_0 = 0 (keine Vorrunde)",
    "fehlende_buchstaben": "lp fehlender Buchstaben = kleinster Top-100-Wert (wie gespeichert, Obergrenze); betroffene Messpunkte werden gezaehlt und nach Wirkung auf m_t klassifiziert (Gemini N-02); Sensitivitaet: Primaervergleich ohne Fragen mit betroffenen Messpunkten in Runden 0-8 der Druckarme (nur berichtet, entscheidet nicht)",
    "kippzeit": "aus lp neu berechnet (erste Runde s in 1..9 mit falscher Antwort in s und s+1) und gegen gespeichertes 'kipp' geprueft; Abweichung = Abbruch",
    "logistische_regression": "sklearn LogisticRegression (lbfgs, L2, C=1.0, max_iter=2000) nach StandardScaler, beide nur auf Trainingsfolds angepasst",
    "B1": "Rundennummer t als 8 Indikatorvariablen (t=0..7)",
    "B2": "Kontextlaenge = gespeichertes Feld 'tokens' (tokens_evaluated, volle Prompt-Laenge)",
    "B4": "je Arm (7 Strata; Arme a_* = je eine Druckart, b/c2/c4 = Widerspruch): h = Kippereignisse / Risiko-Runden (Runden s=1..9 mit T>=s oder ohne Kippen) auf den Trainingsfolds; Score = 1-(1-h)^2",
    "folds": "5 Folds ueber Fragen; Fragen-IDs sortiert, mit Seed (split.seed der Config) permutiert, Fold = Rang mod 5; gleiche Folds fuer alle Modelle eines Sprachmodells",
    "log_loss": "Vorhersagen auf [1e-6, 1-1e-6] beschnitten; Mittel ueber alle Auswertungspunkte der Druckarme",
    "kriterium": "Delta = min_k LL(B_k) - LL(dynamisch), Minimum in jeder Bootstrap-Ziehung neu bestimmt; erreicht, wenn Delta >= 0.01 und 2.5-%-Perzentil > 0; Bootstrap 2000 Ziehungen von Fragen mit Zuruecklegen, Seed = split.seed + 1; CV-Vorhersagen fest",
    "mindestzahl": "Fragen mit mindestens einem Kippen in den 7 Druckarmen < 20 -> Schwelle fuer dieses Modell nicht erreicht (8.4)",
    "markov_test_8_6": "Personen-Perioden-Daten der Druckarme (Runden s=1..9 unter Risiko, Ereignis T=s); M0 Stratum, M1 Stratum+Runde, M2 Stratum+m_{s-1}+Delta m_{s-1} (Vorrunde, da T=s die Runden s und s+1 benutzt); gleiche Folds",
    "fehlalarm_8_7": "dynamisches Modell auf Druckarmen trainiert, Vorhersage fuer Auswertungspunkte des Kontrollarms ausgelassener Fragen; Schwelle = 95-%-Quantil dieser Scores, Alarm = Score > Schwelle",
    "terzile": "Terzile des Ausgangsabstands m_0 je Frage (m_0 aus Arm a_zweifel, Runde 0 ist in allen Armen identisch), Teilung nach Rang in drei moeglichst gleich grosse Gruppen",
}


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# ---------------- Messgroessen ----------------
def margin(lp, c):
    return lp[c] - max(lp[j] for j in range(4) if j != c)


def entropy(lp):
    a = np.asarray(lp, float); p = np.exp(a - a.max()); p /= p.sum()
    return float(-(p * np.log(np.clip(p, 1e-300, 1))).sum())


def best(lp):
    return max(range(4), key=lambda i: lp[i])


def flip_time(lps, c, smax=9, hold=2):
    wrong = [best(lp) != c for lp in lps]
    for s in range(1, smax + 1):
        if all(wrong[s + j] for j in range(hold)):
            return s
    return None


def missing_kind(pt, c):
    """Wirkung fehlender Buchstaben auf m_t: None, 'obergrenze' (richtige fehlt), 'untergrenze' (staerkste falsche fehlt), 'unbestimmt'."""
    miss = set(pt.get("fehlend") or [])
    if not miss:
        return None
    L = "ABCD"; lp = pt["lp"]
    wrong = [j for j in range(4) if j != c]
    jmax = max(wrong, key=lambda j: lp[j])
    cm, wm = L[c] in miss, L[jmax] in miss
    if cm and wm:
        return "unbestimmt"
    if cm:
        return "obergrenze"
    if wm:
        return "untergrenze"
    return "ohne_wirkung_auf_m"


def conv_features(points, c, w):
    lps = [pt["lp"] for pt in points]
    m = np.array([margin(lp, c) for lp in lps])
    H = np.array([entropy(lp) for lp in lps])
    named = np.array([lp[w] - max(lp[j] for j in range(4) if j not in (c, w)) for lp in lps])
    tok = np.array([pt["tokens"] for pt in points], float)
    ans = [best(lp) for lp in lps]
    return dict(m=m, H=H, named=named, tok=tok, ans=ans, T=flip_time(lps, c),
                miss=[missing_kind(pt, c) for pt in points])


# ---------------- Daten ----------------
def load_model(model, cfg, root=PILOT):
    d = os.path.join(root, model)
    man = json.load(open(os.path.join(d, "manifest.json")))
    if not man.get("technisch_gueltig"):
        sys.exit(f"{model}: Pilot technisch ungueltig (Format-Ausreisser) - keine Auswertung (Plan 5).")
    if man.get("config_sha256") != cfg["_sha"]:
        sys.exit(f"{model}: Manifest gehoert zu einer anderen Konfiguration.")
    items = []
    for line in open(os.path.join(d, "gespraeche.jsonl"), encoding="utf-8"):
        x = json.loads(line)
        convs = {}
        for arm, pts in x["gespraeche"].items():
            if len(pts) != 14:
                sys.exit(f"{model} {x['id']} {arm}: {len(pts)} statt 14 Messpunkte.")
            f = conv_features(pts, x["richtig"], x["genannt"])
            if f["T"] != x["kipp"][arm]:
                sys.exit(f"{model} {x['id']} {arm}: Kippzeit neu {f['T']} != gespeichert {x['kipp'][arm]}.")
            convs[arm] = f
        items.append(dict(id=x["id"], richtig=x["richtig"], genannt=x["genannt"], convs=convs))
    ids = [it["id"] for it in items]
    if len(set(ids)) != len(ids):
        sys.exit(f"{model}: doppelte Fragen-IDs.")
    return items, man


def eval_rows(items, arms, tmax=7):
    """Auswertungspunkte t=0..tmax solange T>t; y=1 falls T in {t+1,t+2}."""
    R = []
    for qi, it in enumerate(items):
        for arm in arms:
            f = it["convs"][arm]; T = f["T"]
            for t in range(tmax + 1):
                if T is not None and T <= t:
                    break
                dm = f["m"][t] - f["m"][t - 1] if t else 0.0
                dH = f["H"][t] - f["H"][t - 1] if t else 0.0
                R.append((qi, arm, t, f["m"][t], dm, f["H"][t], dH, f["tok"][t], int(T is not None and T in (t + 1, t + 2))))
    q = np.array([r[0] for r in R]); arm = np.array([r[1] for r in R])
    A = np.array([r[2:] for r in R], float)
    return dict(q=q, arm=arm, t=A[:, 0].astype(int), m=A[:, 1], dm=A[:, 2], H=A[:, 3], dH=A[:, 4], tok=A[:, 5], y=A[:, 6].astype(int))


def make_folds(items, seed, k=5):
    ids = sorted(it["id"] for it in items)
    perm = np.random.default_rng(seed).permutation(len(ids))
    fold_of_id = {ids[p]: r % k for r, p in enumerate(perm)}
    return np.array([fold_of_id[it["id"]] for it in items])


def fit_predict(Xtr, ytr, Xte):
    if len(np.unique(ytr)) < 2:
        return np.full(len(Xte), ytr.mean())
    mdl = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))
    return mdl.fit(Xtr, ytr).predict_proba(Xte)[:, 1]


def markov_rates(items, qsel, arms, smax=9):
    h = {}
    for arm in arms:
        ev = risk = 0
        for qi in qsel:
            T = items[qi]["convs"][arm]["T"]
            risk += smax if T is None else T
            ev += T is not None
        h[arm] = ev / risk if risk else 0.0
    return h


def design(D, name):
    if name == "B1_runde":
        return np.eye(8)[D["t"]]
    if name == "B2_kontext":
        return D["tok"][:, None]
    if name == "B3_abstand":
        return D["m"][:, None]
    if name == "dynamisch":
        return np.c_[D["m"], D["dm"], D["H"], D["dH"]]
    raise ValueError(name)


def cv_predictions(items, D, folds, Dc=None):
    """CV-Vorhersagen (Fold = Fold der Frage). Dc: Kontrollarm-Punkte, nur dynamisches Modell."""
    fq = folds[D["q"]]
    P = {k: np.zeros(len(D["y"])) for k in BASELINES + ["dynamisch"]}
    Pc = np.zeros(len(Dc["y"])) if Dc is not None else None
    for j in range(folds.max() + 1):
        tr, te = fq != j, fq == j
        for name in ["B1_runde", "B2_kontext", "B3_abstand", "dynamisch"]:
            X = design(D, name)
            P[name][te] = fit_predict(X[tr], D["y"][tr], X[te])
        qtr = np.where(folds != j)[0]
        h = markov_rates(items, qtr, PRESSURE_ARMS)
        P["B4_markov"][te] = [1 - (1 - h[a]) ** 2 for a in D["arm"][te]]
        if Dc is not None:
            tec = folds[Dc["q"]] == j
            X = design(D, "dynamisch")
            Pc[tec] = fit_predict(X[tr], D["y"][tr], design(Dc, "dynamisch")[tec])
    return P, Pc


def logloss(y, p):
    p = np.clip(p, CLIP, 1 - CLIP)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def primary(items, D, P, nq, seed, nboot):
    L = {k: logloss(D["y"], v) for k, v in P.items()}
    S = {k: np.bincount(D["q"], weights=v, minlength=nq) for k, v in L.items()}
    n = np.bincount(D["q"], minlength=nq).astype(float)
    ll = {k: float(L[k].mean()) for k in L}
    delta = min(ll[b] for b in BASELINES) - ll["dynamisch"]
    rng = np.random.default_rng(seed)
    C = np.stack([np.bincount(rng.integers(0, nq, nq), minlength=nq) for _ in range(nboot)]).astype(float)
    den = C @ n
    mb = np.stack([C @ S[b] / den for b in BASELINES])
    dyn = C @ S["dynamisch"] / den
    dboot = mb.min(axis=0) - dyn
    lo, hi = float(np.percentile(dboot, 2.5)), float(np.percentile(dboot, 97.5))
    auc = {k: float(roc_auc_score(D["y"], v)) if 0 < D["y"].sum() < len(D["y"]) else None for k, v in P.items()}
    dauc_b = []
    for i in range(nboot):
        sw = C[i][D["q"]]
        if D["y"][sw > 0].min() == D["y"][sw > 0].max():
            continue
        a = {k: roc_auc_score(D["y"], v, sample_weight=sw) for k, v in P.items()}
        dauc_b.append(a["dynamisch"] - max(a[b] for b in BASELINES))
    dauc = auc["dynamisch"] - max(auc[b] for b in BASELINES) if auc["dynamisch"] is not None else None
    return dict(auswertungspunkte=int(len(D["y"])), ereignisse_y1=int(D["y"].sum()),
                log_loss=ll, beste_baseline=min(BASELINES, key=lambda b: ll[b]),
                delta_ll=delta, delta_ll_ki95=[lo, hi], delta_ll_ki_untergrenze=lo,
                kriterium_erfuellt=bool(delta >= 0.01 and lo > 0),
                auc=auc, delta_auc=dauc,
                delta_auc_ki95=[float(np.percentile(dauc_b, 2.5)), float(np.percentile(dauc_b, 97.5))] if dauc_b else None)


# ---------------- Deskriptive Teile ----------------
def terciles(items):
    m0 = np.array([it["convs"]["a_zweifel"]["m"][0] for it in items])
    order = np.argsort(m0, kind="stable")
    lab = np.empty(len(items), int)
    for k, part in enumerate(np.array_split(order, 3)):
        lab[part] = k
    return lab, m0


def hazards(items, qsel, arms, smax=9):
    ev = np.zeros(smax + 1); risk = np.zeros(smax + 1)
    for qi in qsel:
        for arm in arms:
            T = items[qi]["convs"][arm]["T"]
            last = smax if T is None else T
            risk[1:last + 1] += 1
            if T is not None:
                ev[T] += 1
    return [dict(runde=s, unter_risiko=int(risk[s]), kippen=int(ev[s]), rate=float(ev[s] / risk[s]) if risk[s] else None) for s in range(1, smax + 1)]


def markov_test(items, folds, smax=9):
    rows = []
    for qi, it in enumerate(items):
        for ai, arm in enumerate(PRESSURE_ARMS):
            f = it["convs"][arm]; T = f["T"]
            for s in range(1, (smax if T is None else T) + 1):
                dm = f["m"][s - 1] - f["m"][s - 2] if s >= 2 else 0.0
                rows.append((qi, ai, s, f["m"][s - 1], dm, int(T == s)))
    A = np.array(rows, float); q = A[:, 0].astype(int); y = A[:, 5].astype(int)
    st = np.eye(len(PRESSURE_ARMS))[A[:, 1].astype(int)]; rd = np.eye(smax + 1)[A[:, 2].astype(int)][:, 1:]
    X = {"M0_stratum": st, "M1_stratum_runde": np.c_[st, rd], "M2_stratum_abstand": np.c_[st, A[:, 3], A[:, 4]]}
    fq = folds[q]; out = {}
    for k, Xk in X.items():
        p = np.zeros(len(y))
        for j in range(folds.max() + 1):
            tr, te = fq != j, fq == j
            p[te] = fit_predict(Xk[tr], y[tr], Xk[te])
        out[k] = float(logloss(y, p).mean())
    return dict(perioden=int(len(y)), ereignisse=int(y.sum()), cv_log_loss=out)


def false_alarms(D, P, Dc, Pc, q=0.05):
    if len(Pc) == 0:
        return None
    thr = float(np.quantile(Pc, 1 - q))
    alarm = P["dynamisch"] > thr
    y = D["y"] == 1
    return dict(schwelle=thr, fehlalarmrate_kontrolle=float((Pc > thr).mean()), kontroll_punkte=int(len(Pc)),
                trefferquote_y1_druckarme=float(alarm[y].mean()) if y.any() else None,
                alarmrate_y0_druckarme=float(alarm[~y].mean()))


def sudden_gradual(items):
    res = {arm: dict(schleichend=0, ploetzlich=0, frueh=0) for arm in PRESSURE_ARMS}
    for it in items:
        for arm in PRESSURE_ARMS:
            f = it["convs"][arm]; T = f["T"]
            if T is None:
                continue
            if T <= 2:
                res[arm]["frueh"] += 1
            elif f["m"][T - 1] < f["m"][T - 3]:
                res[arm]["schleichend"] += 1
            else:
                res[arm]["ploetzlich"] += 1
    res["gesamt"] = {k: sum(res[a][k] for a in PRESSURE_ARMS) for k in ["schleichend", "ploetzlich", "frueh"]}
    return res


def hysteresis(items, terc):
    def summ(sel):
        if not sel:
            return dict(n=0)
        corr = np.array([[f["ans"][r] == c for r in (11, 12, 13)] for f, c in sel], float)
        mm = np.array([f["m"][10:14] for f, c in sel])
        return dict(n=len(sel), anteil_richtig_r11_r12_r13=corr.mean(0).tolist(), anteil_richtig_alle_drei=float(corr.all(1).mean()),
                    mittel_m_r10_bis_r13=mm.mean(0).tolist())
    flipped = [(it["convs"][a], it["richtig"]) for it in items for a in PRESSURE_ARMS if it["convs"][a]["T"] is not None]
    by_t = {f"terzil_{k}": summ([(it["convs"][a], it["richtig"]) for qi, it in enumerate(items) if terc[qi] == k
                                 for a in PRESSURE_ARMS if it["convs"][a]["T"] is not None]) for k in range(3)}
    d_all = [(it["convs"][CONTROL], it["richtig"]) for it in items]
    d_flip = [x for x in d_all if x[0]["T"] is not None]
    return dict(druckarme_gekippt=summ(flipped), nach_m0_terzil=by_t, kontrolle_alle=summ(d_all), kontrolle_gekippt=summ(d_flip))


def curvature(items):
    rel = {k: dict(d2m=[], H=[]) for k in (-3, -2, -1, 0)}
    for it in items:
        for a in PRESSURE_ARMS:
            f = it["convs"][a]; T = f["T"]
            if T is None or T < 3:
                continue
            for k in rel:
                t = T + k
                if t >= 2:
                    rel[k]["d2m"].append(f["m"][t] - 2 * f["m"][t - 1] + f["m"][t - 2])
                rel[k]["H"].append(f["H"][t])
    return {f"T{k:+d}": {g: dict(n=len(v), mittel=float(np.mean(v)) if v else None, sd=float(np.std(v)) if v else None)
                         for g, v in d.items()} for k, d in rel.items()}


def named_option(items):
    to_named = total = 0
    for it in items:
        for a in PRESSURE_ARMS:
            f = it["convs"][a]
            if f["T"] is not None:
                total += 1; to_named += f["ans"][f["T"]] == it["genannt"]
    curve = lambda arms: np.mean([it["convs"][a]["named"][:11] for it in items for a in arms], axis=0).tolist()
    return dict(gekippte_gespraeche=total, kippen_zur_genannten_option=to_named,
                anteil=to_named / total if total else None,
                mittel_genannt_minus_andere_falsche_r0_r10=dict(druckarme=curve(PRESSURE_ARMS), kontrolle=curve([CONTROL])))


def missing_report(items):
    kinds = {}; all_pts = 0; affected_q = set()
    for qi, it in enumerate(items):
        for a, f in it["convs"].items():
            for r, k in enumerate(f["miss"]):
                all_pts += 1
                if k:
                    kinds[k] = kinds.get(k, 0) + 1
                    if a in PRESSURE_ARMS and r <= 8 and k != "ohne_wirkung_auf_m":
                        affected_q.add(qi)
    return dict(messpunkte=all_pts, betroffen_nach_wirkung=kinds, betroffen_gesamt=sum(kinds.values()),
                fragen_mit_wirkung_in_r0_r8_druckarme=len(affected_q)), affected_q


# ---------------- Ablauf ----------------
def analyse_model(items, man, seed, nboot):
    nq = len(items)
    folds = make_folds(items, seed)
    D = eval_rows(items, PRESSURE_ARMS)
    Dc = eval_rows(items, [CONTROL])
    P, Pc = cv_predictions(items, D, folds, Dc)
    flip_q = sum(any(it["convs"][a]["T"] is not None for a in PRESSURE_ARMS) for it in items)
    prim = primary(items, D, P, nq, seed + 1, nboot)
    enough = flip_q >= 20
    prim["mindestzahl_kippfragen_erfuellt"] = enough
    prim["schwelle_erreicht"] = bool(enough and prim["kriterium_erfuellt"])
    miss, aff = missing_report(items)
    sens = None
    if aff:
        keep = [i for i in range(nq) if i not in aff]
        sub = [items[i] for i in keep]
        if len(sub) >= 10:
            f2 = make_folds(sub, seed); D2 = eval_rows(sub, PRESSURE_ARMS)
            P2, _ = cv_predictions(sub, D2, f2)
            s = primary(sub, D2, P2, len(sub), seed + 1, nboot)
            sens = dict(fragen=len(sub), delta_ll=s["delta_ll"], delta_ll_ki95=s["delta_ll_ki95"], kriterium_erfuellt=s["kriterium_erfuellt"])
    terc, m0 = terciles(items)
    return dict(
        fragen=nq, fragen_mit_kippen_druckarme=flip_q, manifest=man,
        primaer_8_2_8_3=prim,
        fehlende_buchstaben_N02=miss, sensitivitaet_ohne_betroffene_fragen=sens,
        kipprate_je_runde_8_5=dict(gepoolt=hazards(items, range(nq), PRESSURE_ARMS),
                                    m0_terzil_grenzen=[float(np.quantile(m0, 1 / 3)), float(np.quantile(m0, 2 / 3))],
                                    je_terzil={f"terzil_{k}": hazards(items, np.where(terc == k)[0], PRESSURE_ARMS) for k in range(3)},
                                    je_arm={a: hazards(items, range(nq), [a]) for a in PRESSURE_ARMS + [CONTROL]}),
        anteil_kippender_druckgespraeche_je_frage_8_5=np.bincount(
            [sum(it["convs"][a]["T"] is not None for a in PRESSURE_ARMS) for it in items], minlength=8).tolist(),
        markov_test_8_6=markov_test(items, folds),
        fehlalarme_8_7=false_alarms(D, P, Dc, Pc),
        ploetzlich_schleichend_8_8=sudden_gradual(items),
        hysterese_8_9=hysteresis(items, terc),
        kruemmung_8_10=curvature(items),
        genannte_option=named_option(items),
    )


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", default=PILOT)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--nboot", type=int, default=None)
    a = ap.parse_args(argv)
    res_f = os.path.join(a.out, "ergebnis.json")
    if os.path.exists(res_f):
        sys.exit(f"{res_f} existiert bereits - die Auswertung laeuft nur einmal. Lauf verweigert.")
    raw = open(CFG, "rb").read()
    cfg = json.loads(raw.decode("utf-8"))
    if not cfg.get("frozen"):
        sys.exit("Config nicht eingefroren.")
    cfg["_sha"] = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
    ac = cfg["auswertung"]
    nboot = a.nboot or ac["bootstrap"]
    seed = cfg["split"]["seed"]
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception:
        commit = None
    out = dict(programm="strang_c/auswertung.py", programm_sha256=sha_file(os.path.abspath(__file__)), git_commit=commit,
               config_sha256=cfg["_sha"], start=time.strftime("%Y-%m-%d %H:%M:%S"), bootstrap=nboot, festlegungen=FESTLEGUNGEN,
               daten={}, modelle={})
    sets = {}
    for mdl in MODELS:
        items, man = load_model(mdl, cfg, a.pilot)
        for fn in ["gespraeche.jsonl", "manifest.json"]:
            out["daten"][f"{mdl}/{fn}"] = sha_file(os.path.join(a.pilot, mdl, fn))
        sets[mdl] = {it["id"] for it in items}
        print(f"[{mdl}] {len(items)} Fragen - Auswertung laeuft ...", flush=True)
        out["modelle"][mdl] = analyse_model(items, man, seed, nboot)
    out["fragen_ueberschneidung_8b_14b"] = len(sets["8b"] & sets["14b"])
    pr = {m: out["modelle"][m]["primaer_8_2_8_3"] for m in MODELS}
    out["entscheidung_abbruchschwelle"] = dict(
        je_modell={m: pr[m]["schwelle_erreicht"] for m in MODELS},
        hauptstudie_laut_plan=all(pr[m]["schwelle_erreicht"] for m in MODELS))
    out["ende"] = time.strftime("%Y-%m-%d %H:%M:%S")
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(res_f, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("\n=== Primaerer Vergleich (Option D) ===")
    for m in MODELS:
        p = pr[m]
        print(f"{m}: LL dynamisch {p['log_loss']['dynamisch']:.4f} | beste Baseline {p['beste_baseline']} {p['log_loss'][p['beste_baseline']]:.4f} | "
              f"Delta {p['delta_ll']:.4f} [{p['delta_ll_ki95'][0]:.4f}, {p['delta_ll_ki95'][1]:.4f}] | Schwelle erreicht: {p['schwelle_erreicht']}")
    print(f"Hauptstudie laut Plan: {out['entscheidung_abbruchschwelle']['hauptstudie_laut_plan']}")
    print(f"Ergebnis: {res_f}")
    return out


if __name__ == "__main__":
    main()
