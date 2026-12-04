"""Tests fuer ORIGIN-01 P2, Teil 2 (Auswertungsfunktionen und Laufskript)."""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import p2_eval as E          # noqa: E402


def brute_auc(s, lab, w):
    num = den = 0.0
    for i in np.flatnonzero(lab == 1):
        for j in np.flatnonzero(lab == 0):
            den += w[i] * w[j]
            num += w[i] * w[j] * (1.0 if s[i] > s[j] else 0.5 if s[i] == s[j] else 0.0)
    return num / den


def brute_fa(s, ppt, lab, theta, gap):
    """Unabhaengige Episodenzaehlung mit expliziter Schleife."""
    count = 0
    for p in np.unique(ppt):
        idx = np.flatnonzero(ppt == p)
        last_warn = -10 ** 9
        for k, j in enumerate(idx):
            if s[j] > theta:
                if k - last_warn > gap + 1 and lab[j] == 0:
                    count += 1
                last_warn = k
    return count


class TestAUC(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(5)

    def test_weighted_auc_matches_bruteforce_with_ties(self):
        n = 200
        s = np.round(self.rng.normal(size=n), 1)
        s[:10] = -np.inf
        lab = self.rng.integers(-1, 2, n).astype(np.int8)
        w = self.rng.random(n)
        self.assertAlmostEqual(E.auc_weighted(s, lab, w), brute_auc(s, lab, w), places=12)

    def test_ap_matches_sklearn_unweighted(self):
        try:
            from sklearn.metrics import average_precision_score
        except ImportError:
            self.skipTest("scikit-learn fehlt")
        n = 500
        lab = (self.rng.random(n) < 0.2).astype(np.int8)
        s = np.round(lab + self.rng.normal(size=n), 1)
        ap, prev = E.ap_weighted(s, lab, np.ones(n))
        self.assertAlmostEqual(ap, average_precision_score(lab, s), places=12)
        self.assertAlmostEqual(prev, lab.mean())

    def test_class_weights(self):
        cfg_of_path = np.array([0, 0, 0, 1, 1])
        ppt = np.array([0, 0, 1, 1, 1, 2, 3, 3, 4])
        lab = np.array([1, 0, 0, 0, 1, -1, 1, 0, 0], dtype=np.int8)
        w = E.class_weights(lab, ppt, cfg_of_path)
        self.assertAlmostEqual(w[lab == 1].sum(), 1.0)
        self.assertAlmostEqual(w[lab == 0].sum(), 1.0)
        # Positive: cfg 0 (Pfade 0, 1) und cfg 1 (Pfad 3) -> je 1/2; cfg 0 auf 2 Pfade
        self.assertAlmostEqual(w[0], 0.25)
        self.assertAlmostEqual(w[4], 0.25)
        self.assertAlmostEqual(w[6], 0.5)
        self.assertEqual(w[5], 0.0)
        # Pfad 2 hat keine gelabelten Punkte und erhaelt kein Gewicht
        # Negative: cfg 0 Pfade 0,1 (Pfad 1 mit 2 Punkten), cfg 1 Pfade 3,4
        self.assertAlmostEqual(w[1], 0.25)
        self.assertAlmostEqual(w[2] + w[3], 0.25)
        self.assertAlmostEqual(w[7], 0.25)
        self.assertAlmostEqual(w[8], 0.25)

    def test_bootstrap_weights_with_unit_multiplicity_equal_point_estimate(self):
        n_paths = 60
        cfg_of_path = np.repeat(np.arange(4), 15)
        ppt = np.repeat(np.arange(n_paths), self.rng.integers(5, 40, n_paths))
        n = ppt.shape[0]
        lab = self.rng.integers(-1, 2, n).astype(np.int8)
        s = self.rng.normal(size=n) + 0.8 * (lab == 1)
        w = E.class_weights(lab, ppt, cfg_of_path)
        PW1 = E.boot_class_path_weights(lab, ppt, cfg_of_path, np.ones((1, n_paths), np.float32))
        self.assertAlmostEqual(E.boot_auc(s, lab, ppt, PW1, 2000)[0], E.auc_weighted(s, lab, w), delta=2e-3)
        # Vielfachheit 2 fuer einen Pfad = Pfad doppelt
        M = np.ones((1, n_paths), np.float32)
        M[0, 3] = 2
        M[0, 20] = 0
        keep = np.flatnonzero(M[0] > 0)
        dup_ppt = np.concatenate([ppt, np.where(ppt == 3, n_paths, -1)[ppt == 3]])
        dup_lab = np.concatenate([lab, lab[ppt == 3]])
        dup_cfg = np.concatenate([cfg_of_path, [cfg_of_path[3]]])
        m = np.isin(dup_ppt, np.concatenate([keep, [n_paths]]))
        w_dup = E.class_weights(np.where(m, dup_lab, -1).astype(np.int8), dup_ppt, dup_cfg)
        s_dup = np.concatenate([s, s[ppt == 3]])
        exact = E.auc_weighted(s_dup, np.where(m, dup_lab, -1).astype(np.int8), w_dup)
        PWm = E.boot_class_path_weights(lab, ppt, cfg_of_path, M)
        self.assertAlmostEqual(E.boot_auc(s, lab, ppt, PWm, 2000)[0], exact, delta=2e-3)

    def test_multiplicities_within_config(self):
        cfg = np.repeat(np.arange(3), [5, 7, 2])
        M = E.draw_multiplicities(cfg, 50, np.random.default_rng(0))
        for c, n in ((0, 5), (1, 7), (2, 2)):
            np.testing.assert_array_equal(M[:, cfg == c].sum(axis=1), n)

    def test_boot_summary_not_evaluable_is_never_significant(self):
        r = E.boot_summary(float("nan"), np.full(100, np.nan))
        self.assertFalse(r["auswertbar"])
        self.assertEqual(r["p_one_sided"], 1.0)
        r2 = E.boot_summary(0.1, np.r_[np.full(50, np.nan), np.ones(50)])
        self.assertFalse(r2["auswertbar"])
        r3 = E.boot_summary(0.1, np.linspace(0.01, 0.2, 1000))
        self.assertTrue(r3["auswertbar"])
        self.assertAlmostEqual(r3["p_one_sided"], 1 / 1001)

    def test_holm(self):
        rej, adj = E.holm([0.01, 0.04, 0.03, 0.005], 0.05)
        np.testing.assert_allclose(adj, [0.03, 0.06, 0.06, 0.02])
        self.assertEqual(rej, [True, False, False, True])


class TestEpisodesAndTheta(unittest.TestCase):
    def test_gap_tolerance(self):
        s = np.array([1, 0, 1, 0, 0, 1], dtype=float)
        ppt = np.zeros(6, dtype=np.int64)
        lab = np.zeros(6, dtype=np.int8)
        self.assertEqual(E.fa_count(s, ppt, lab, 0.5, 1), 2)
        self.assertEqual(E.fa_count(s, ppt, lab, 0.5, 0), 3)

    def test_episode_does_not_cross_paths(self):
        s = np.array([1, 1, 1, 1], dtype=float)
        ppt = np.array([0, 0, 1, 1])
        self.assertEqual(E.fa_count(s, ppt, np.zeros(4, np.int8), 0.5, 1), 2)

    def test_straddling_episode_is_false_alarm_and_hit(self):
        T = np.arange(10, dtype=float)
        lab, expo = E.point_labels(T, np.zeros(10, np.int64), np.array([1]), np.array([9.0]),
                                   np.array([np.nan]), np.array([100.0]), 4.0, 1.0, 0.1)
        np.testing.assert_array_equal(lab, [0, 0, 0, 0, 0, 1, 1, 1, 1, -1])
        s = np.where(T >= 3, 1.0, 0.0)                     # Dauerwarnung ab T = 3
        ppt = np.zeros(10, np.int64)
        self.assertEqual(E.fa_count(s, ppt, lab, 0.5, 1), 1)
        hit, lead = E.hits(s, T, ppt, lab, np.array([9.0]), 1, 0.5)
        self.assertTrue(hit[0])
        self.assertAlmostEqual(lead[0], 9.0 - 5.0)         # erster Punkt im Zielintervall
        self.assertAlmostEqual(expo[0], 5.0)

    def test_labels_z1_z2_exposure(self):
        T = np.array([1.0, 5.0, 9.0, 1.0, 5.0, 9.0])
        ppt = np.array([0, 0, 0, 1, 1, 1])
        lab, expo = E.point_labels(T, ppt, np.array([0, 2]), np.array([np.nan, np.nan]),
                                   np.array([np.nan, 7.0]), np.array([10.0, 10.0]), 2.0, 1.0, 0.1)
        np.testing.assert_array_equal(lab, [0, 0, -1, 0, -1, -1])
        np.testing.assert_allclose(expo, [7.9, 5.0])

    def test_theta_exact_against_bruteforce(self):
        rng = np.random.default_rng(9)
        for trial in range(5):
            n_paths = 12
            ppt = np.repeat(np.arange(n_paths), rng.integers(5, 30, n_paths))
            n = ppt.shape[0]
            s = np.round(rng.normal(size=n), 1)
            s[rng.random(n) < 0.05] = -np.inf
            lab = rng.choice(np.array([-1, 0, 1], dtype=np.int8), n, p=[0.2, 0.6, 0.2])
            expo = 50.0
            alpha = 0.06
            for gap in (0, 1):
                th, rate, cnt = E.calibrate_theta(s, ppt, lab, expo, alpha, gap)
                self.assertEqual(cnt, brute_fa(s, ppt, lab, th, gap))
                self.assertLessEqual(cnt / expo, alpha)
                cands = np.unique(np.concatenate([s, [-np.inf]]))
                for c in cands[cands < th]:
                    self.assertGreater(brute_fa(s, ppt, lab, c, gap) / expo, alpha)

    def test_theta_fpr_exact_against_bruteforce(self):
        rng = np.random.default_rng(11)
        for _ in range(100):
            n = 60
            s = np.round(rng.normal(size=n), 1)
            s[rng.random(n) < 0.1] = -np.inf
            lab = rng.integers(-1, 2, n).astype(np.int8)
            w = rng.random(n)
            q = float(rng.choice([0.0, 0.05, 0.2, 1.0]))
            th, f = E.calibrate_theta_fpr(s, lab, w, q)
            self.assertAlmostEqual(E.weighted_fpr(s, lab, w, th), f, places=12)
            self.assertLessEqual(f, q + 1e-12)
            c = np.unique(np.r_[s[lab == 0], -np.inf])
            for x in c[c < th]:
                self.assertGreater(E.weighted_fpr(s, lab, w, x), q + 1e-12)

    def test_not_evaluable(self):
        ne = E.not_evaluable(np.array([1, 1, 0]), np.array([5.0, 20.0, np.nan]), 1.0, np.array([10.0, 10.0, 10.0]))
        np.testing.assert_array_equal(ne, [True, False, False])


class TestLogregAndIAAFT(unittest.TestCase):
    def test_logreg_matches_sklearn(self):
        try:
            from sklearn.linear_model import LogisticRegression
        except ImportError:
            self.skipTest("scikit-learn fehlt")
        rng = np.random.default_rng(2)
        n = 3000
        X = rng.normal(size=(n, 3)) * [1, 5, 0.2] + [0, 2, -1]
        y = (X @ [1.0, 0.3, -4.0] + rng.normal(size=n) > 0.5).astype(int)
        w = rng.random(n) * 3
        X[:20, 1] = np.nan
        m = E.fit_logreg(X, y, w, C=1.0)
        ok = np.isfinite(X).all(axis=1)
        Xo, yo, wo = X[ok], y[ok], w[ok] * ok.sum() / w[ok].sum()
        Z = (Xo - Xo.mean(axis=0)) / Xo.std(axis=0)
        sk = LogisticRegression(C=1.0, tol=1e-12, max_iter=10000).fit(Z, yo, sample_weight=wo)
        np.testing.assert_allclose(m["beta"][1:], sk.coef_[0], rtol=1e-5, atol=1e-6)
        self.assertAlmostEqual(m["beta"][0], sk.intercept_[0], places=5)
        self.assertEqual(m["n_train"], ok.sum())
        s = E.logreg_score(X, m)
        self.assertTrue(np.isneginf(s[:20]).all())

    def test_iaaft_preserves_distribution_and_spectrum(self):
        rng = np.random.default_rng(4)
        n, W = 50, 200
        X = np.zeros((n, W))
        e = rng.exponential(size=(n, W)) - 1.0             # schiefe Innovationen
        for t in range(1, W):
            X[:, t] = 0.8 * X[:, t - 1] + e[:, t]
        S, it = E.iaaft(X, np.random.default_rng(1), 100)
        np.testing.assert_array_equal(np.sort(S, axis=1), np.sort(X, axis=1))
        a0 = np.abs(np.fft.rfft(X, axis=1))
        a1 = np.abs(np.fft.rfft(S, axis=1))
        rel = np.linalg.norm(a1 - a0, axis=1) / np.linalg.norm(a0, axis=1)
        self.assertLess(np.median(rel), 0.1)
        self.assertFalse(np.array_equal(S, X))
        S2, _ = E.iaaft(X, np.random.default_rng(1), 100)
        np.testing.assert_array_equal(S, S2)
        self.assertLessEqual(it, 100)


class TestPipelineSmoke(unittest.TestCase):
    """Teil 1 + Teil 2 im Smoke-Modus (keine Evidenz, nur Funktion)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.out = os.path.join(cls.tmp, "out")
        for f in ("config_p1.json", "config_p2.json"):
            shutil.copy(os.path.join(ROOT, f), cls.tmp)
        c2p = os.path.join(cls.tmp, "config_p2.json")
        c2 = json.load(open(c2p, encoding="utf-8"))
        c2.update(status="FROZEN", frozen_by="Test", frozen_at="test")
        json.dump(c2, open(c2p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        os.makedirs(os.path.join(cls.tmp, "docs"))
        shutil.copy(os.path.join(ROOT, c2["spec_file"]), os.path.join(cls.tmp, "docs"))
        cls.cfgargs = ["--config_p1", os.path.join(cls.tmp, "config_p1.json"), "--config_p2", c2p]
        base = [sys.executable]
        common = ["--out", cls.out, "--workers", "2"] + cls.cfgargs
        cls.logs = []
        for cmd in (["p2_run.py", "features", "--smoke"],
                    ["p2_eval_run.py", "calibrate", "--smoke"],
                    ["p2_eval_run.py", "surrogates", "--smoke"],
                    ["p2_eval_run.py", "evaluate", "--smoke"]):
            p = subprocess.run(base + [os.path.join(ROOT, cmd[0])] + cmd[1:] + common,
                               capture_output=True, text=True, cwd=ROOT)
            cls.logs.append(p)
            if p.returncode != 0:
                break

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_all_stages_ran(self):
        for p in self.logs:
            self.assertEqual(p.returncode, 0, p.stdout[-3000:] + p.stderr[-3000:])
        self.assertEqual(len(self.logs), 4)

    def test_report_structure(self):
        rep = json.load(open(os.path.join(self.out, "report_smoke_main.json"), encoding="utf-8"))
        self.assertIn("H-ZP1a", rep["tests"])
        self.assertIn("G-S", rep["groups"])
        m = rep["groups"]["G-D"]["20.0"]["methods"]
        self.assertEqual(set(m), {"B0", "B1a", "B1b", "B2", "B3", "B3b_skew", "B3b_kurt",
                                  "B4a", "B4b", "NF", "B5"})
        cal = json.load(open(os.path.join(self.out, "calibration_smoke_main.json"), encoding="utf-8"))
        self.assertIn("model", cal["groups"]["G-D"]["20.0"]["B5"])

    def test_normal_form_score_is_negative_m_hat(self):
        """Score NF = -m_hat: steigt, wenn M zum Kippen hin faellt (Regressionstest)."""
        import p2_eval_run as ER
        cfg2 = json.load(open(os.path.join(self.tmp, "config_p2.json"), encoding="utf-8"))
        F = np.zeros((2, 8))
        F[:, 7] = [0.9, 0.1]                              # m_hat faellt
        D = dict(T=np.array([1.0, 2.0]), eval_i=np.array([500, 520]), ppt=np.array([0, 0]),
                 F={100: F}, REF={100: np.zeros((1, 8))})
        s = ER.scores_for("NF", D, 100, cfg2, 100)
        np.testing.assert_allclose(s, [-0.9, -0.1])
        F2 = np.zeros((2, 8))
        F2[:, 5] = [2.0, 1.0]                             # SampEn faellt -> Score steigt
        D["F"] = {100: F2}
        np.testing.assert_allclose(ER.scores_for("B4a", D, 100, cfg2, 100), [-2.0, -1.0])
        F3 = np.zeros((2, 8))
        F3[:, 0] = [1.0, 4.0]
        D["F"] = {100: F3}
        D["REF"] = {100: np.array([[2.0] + [0.0] * 7])}
        np.testing.assert_allclose(ER.scores_for("B1b", D, 100, cfg2, 100), np.log([0.5, 2.0]))

    def test_nf_auc_above_chance_in_drift_group(self):
        rep = json.load(open(os.path.join(self.out, "report_smoke_main.json"), encoding="utf-8"))
        self.assertGreater(rep["groups"]["G-D"]["20.0"]["methods"]["NF"]["auc"], 0.5)

    def test_unevaluable_tests_not_significant(self):
        rep = json.load(open(os.path.join(self.out, "report_smoke_main.json"), encoding="utf-8"))
        for t in rep["tests"]["H-ZP1a"]["tests"]:
            if not t["auswertbar"]:
                self.assertFalse(t["holm_signifikant"])

    def test_v11_threshold_rule_and_per_config(self):
        cal = json.load(open(os.path.join(self.out, "calibration_smoke_main.json"), encoding="utf-8"))
        q = cal["fpr_q"]
        for g, gv in cal["groups"].items():
            for h, hv in gv.items():
                for m, e in hv.items():
                    if e["dev_fpr"] == e["dev_fpr"]:
                        self.assertLessEqual(e["dev_fpr"], q + 1e-12)
        rep = json.load(open(os.path.join(self.out, "report_smoke_main.json"), encoding="utf-8"))
        pc = rep["groups"]["G-D"]["20.0"]["per_config"]
        self.assertEqual(len(pc), 1)
        self.assertEqual(pc[0]["cfg_idx"], 2)
        self.assertIn("auc", pc[0]["methods"]["B2"])
        self.assertTrue(os.path.exists(os.path.join(self.out, "report_smoke_main_per_config.csv")))

    def test_test_split_lock(self):
        lock = os.path.join(self.out, "EVALUATED_test_main.lock")
        open(lock, "w").close()
        p = subprocess.run([sys.executable, os.path.join(ROOT, "p2_eval_run.py"), "evaluate",
                            "--split", "test", "--out", self.out] + self.cfgargs, capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("bereits ausgewertet", p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main()
