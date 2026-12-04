"""Tests fuer ORIGIN-01 P2, Teil 1 (Beobachtungsreihen, Indikatoren, Merkmalsstufe)."""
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

import p1_sim as S          # noqa: E402
import p2_ind as I          # noqa: E402
import p2_run as R          # noqa: E402
import p2_sim as S2         # noqa: E402

DT = 0.001


def ss(k):
    return np.random.SeedSequence(entropy=20261124, spawn_key=(7, 7, 7, k))


class TestReproduction(unittest.TestCase):
    """P2-Pfade muessen bitgenau den P1-Pfaden entsprechen (gleicher Kernel, gleicher Seed)."""

    CASES = [(1.0, 0.01, 0.05, 2.0, 120.0), (0.5, 0.01, 0.3, 1.0, 80.0),
             (2.0, 0.0, 0.3, 3.0, 50.0), (1.0, 0.01, 0.0, 2.0, 120.0)]

    def test_labels_and_final_state_match_p1(self):
        for i, (M0, r, sg, Tb, Te) in enumerate(self.CASES):
            raw1 = S.simulate(ss(i), M0, r, sg, DT, [1], Tb, Te, -10.0, [-1.5, -0.5], [0.1, 0.2])[0]
            row1 = S.label_rows(raw1, M0, r, sg, [-1.5, -0.5], [0.1, 0.2], Te, {})[0]
            obs, row2, raw2 = S2.observe(ss(i), M0, r, sg, DT, Tb, Te, -10.0, 100)
            for key in ("status", "T_tip", "T_confirm", "T_absorb", "T_sep", "U_class"):
                self.assertEqual(row1.get(key), row2.get(key), (i, key))
            self.assertEqual(raw1["k"], raw2["k"])
            self.assertTrue(raw1["x"] == raw2["x"] or (not math.isfinite(raw1["x"])
                                                       and not math.isfinite(raw2["x"])))

    def test_chunk_size_does_not_change_observations(self):
        a, _, _ = S2.observe(ss(11), 1.0, 0.01, 0.1, DT, 2.0, 60.0, -10.0, 100)
        b, _, _ = S2.observe(ss(11), 1.0, 0.01, 0.1, DT, 2.0, 60.0, -10.0, 100, chunk=777)
        np.testing.assert_array_equal(a, b)

    def test_observation_count_and_first_point(self):
        obs, row, raw = S2.observe(ss(12), 1.0, 0.0, 0.05, DT, 2.0, 10.0, -10.0, 100)
        self.assertEqual(len(obs), 10000 // 100 + 1)
        # erster Punkt = Zustand nach dem Burn-in: gleiche Rauschfolge, nur Burn-in
        rng = np.random.Generator(np.random.PCG64(ss(12)))
        dW = rng.standard_normal(2000) * 0.05 * math.sqrt(DT)
        import p1_kernel as K
        x, _, _ = K.burnin_chunk(1.0, dW, DT, 1.0, -10.0, True)
        self.assertEqual(obs[0], x)

    def test_deterministic_stationary_path_is_constant(self):
        obs, row, _ = S2.observe(None, 2.0, 0.0, 0.0, DT, 1.0, 5.0, -10.0, 71)
        np.testing.assert_allclose(obs, math.sqrt(2.0), rtol=0, atol=1e-12)
        self.assertEqual(row["status"], "Z2")

    def _kicked(self, kick_index, n_obs=100, Tb=1.0, Te=5.0):
        n_burn = int(round(Tb / DT))

        def noise(n, _state={"pos": 0}):
            z = np.zeros(n)
            j = n_burn + kick_index - _state["pos"]
            if 0 <= j < n:
                z[j] = -1e6
            _state["pos"] += n
            return z
        return S2.observe(None, 1.0, 0.0, 1.0, DT, Tb, Te, -10.0, n_obs, noise_fn=noise)

    def test_absorption_exactly_on_observation_point(self):
        obs, row, raw = self._kicked(199)          # Schritt 199 -> k = 200 = 2 * n_obs
        self.assertEqual(raw["k"], 200)
        self.assertEqual(len(obs), 3)              # k = 0, 100, 200 (V1: k <= k_absorb)
        self.assertLess(obs[-1], -10.0)
        self.assertEqual(row["status"], "EVENT")

    def test_absorption_between_observation_points(self):
        obs, row, raw = self._kicked(198)          # Absorption bei k = 199
        self.assertEqual(raw["k"], 199)
        self.assertEqual(len(obs), 2)              # kein Punkt nach der Absorption, keine Extrapolation


class TestIndicators(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(3)

    def test_sampen_matches_antropy(self):
        try:
            import antropy
        except ImportError:
            self.skipTest("antropy nicht installiert")
        for n in (100, 200, 400):
            r = I.residuals(self.rng.standard_normal(n).cumsum() * 0.1 + self.rng.standard_normal(n), False)
            a = antropy.sample_entropy(r, order=2, tolerance=0.2 * np.std(r))
            self.assertAlmostEqual(I.sampen(r, 2, 0.2 * np.std(r)), a, places=10)

    def test_sampen_undefined_without_matches(self):
        self.assertTrue(math.isnan(I.sampen(np.arange(50.0), 2, 1e-9)))

    def test_ksg_close_to_gaussian_truth(self):
        for rho in (0.0, 0.6, 0.9):
            est = []
            for _ in range(5):
                a = self.rng.standard_normal(1000)
                b = rho * a + math.sqrt(1 - rho ** 2) * self.rng.standard_normal(1000)
                est.append(I.ksg_mi(a, b, 4))
            self.assertAlmostEqual(np.mean(est), -0.5 * math.log(1 - rho ** 2), delta=0.03)

    def test_digamma(self):
        self.assertAlmostEqual(I.digamma_int(1), -0.5772156649015329, places=12)
        self.assertAlmostEqual(I.digamma_int(5), 1.5061176684318003, places=12)

    def test_ac1_and_gauss_ais_on_ar1(self):
        phi, n = 0.7, 20000
        x = np.zeros(n)
        for t in range(1, n):
            x[t] = phi * x[t - 1] + self.rng.standard_normal()
        out = np.empty(I.N_IND)
        I.window_stats(x[:400], True, 0.1, out)    # nur Plausibilitaet der Formel
        self.assertAlmostEqual(out[2], -0.5 * math.log(1 - out[1] ** 2), places=12)
        r = I.residuals(x, True)
        out2 = np.empty(I.N_IND)
        I.window_stats(x, True, 0.1, out2)
        self.assertAlmostEqual(out2[1], phi, delta=0.02)
        self.assertAlmostEqual(out2[0], np.var(r, ddof=1), places=10)

    def test_detrend_removes_linear_trend(self):
        noise = self.rng.standard_normal(300)
        a, b = np.empty(I.N_IND), np.empty(I.N_IND)
        I.window_stats(noise, True, 0.1, a)
        I.window_stats(noise + 5.0 + 0.3 * np.arange(300), True, 0.1, b)
        np.testing.assert_allclose(a[:7], b[:7], rtol=1e-9, atol=1e-9)

    def test_m_hat_exact_on_noise_free_normal_form(self):
        m, d = 0.7, 0.1
        x = np.empty(200)
        x[0] = 1.3
        for i in range(199):
            x[i + 1] = x[i] + (m - x[i] ** 2) * d
        out = np.empty(I.N_IND)
        I.window_stats(x, True, d, out)
        self.assertAlmostEqual(out[7], m, places=10)

    def test_constant_window_undefined(self):
        out = np.empty(I.N_IND)
        I.window_stats(np.full(100, 2.0), True, 0.1, out)
        self.assertTrue(np.isnan(out[:7]).all())

    def test_nonfinite_window_all_nan(self):
        x = self.rng.standard_normal(100)
        x[50] = -np.inf
        out = np.empty(I.N_IND)
        I.window_stats(x, True, 0.1, out)
        self.assertTrue(np.isnan(out).all())

    def test_causality_and_grid(self):
        obs = self.rng.standard_normal(1000)
        F, ref = I.series_features(obs, 200, 20, 100, True, 0.1)
        self.assertEqual(F.shape[0], (999 - 100) // 20 + 1)
        self.assertTrue(np.isnan(F[:5]).all())           # i = 100..180 < W - 1 = 199
        self.assertFalse(np.isnan(F[5]).any())           # i = 200
        obs2 = obs.copy()
        obs2[501:] = 99.0                                 # Zukunft veraendern
        F2, _ = I.series_features(obs2, 200, 20, 100, True, 0.1)
        j = (500 - 100) // 20                             # Auswertungspunkt i = 500
        np.testing.assert_array_equal(F[:j + 1], F2[:j + 1])
        out = np.empty(I.N_IND)
        I.window_stats(obs[0:200], True, 0.1, out)
        np.testing.assert_array_equal(ref, out)


class TestSeedsAndGrid(unittest.TestCase):
    def test_split_keys_disjoint_from_p1(self):
        """V2: Validation/Test-Schluessel duerfen keinen P1-Schluessel treffen."""
        p1 = {(1, 0), (2, 0), (1, 9), (2, 9)}            # (Stufe, Split) in P1
        p2 = {(R.MAIN_STAGE_ID, R.SPLIT_IDS[s]) for s in ("val", "test")}
        self.assertFalse(p1 & p2)
        self.assertEqual((R.MAIN_STAGE_ID, R.SPLIT_IDS["dev"]), (2, 0))
        self.assertEqual(len(set(R.SPLIT_IDS.values())), len(R.SPLIT_IDS))

    def test_n_obs_and_i_start(self):
        cfg2 = json.load(open(os.path.join(ROOT, "config_p2.json"), encoding="utf-8"))
        self.assertEqual([R.n_obs_for(cfg2, m, 0.2) for m in (0.5, 1.0, 2.0)], [141, 100, 71])
        self.assertEqual([R.n_obs_for(cfg2, m, 0.5) for m in (0.5, 1.0, 2.0)], [354, 250, 177])
        self.assertEqual(R.i_start_for(cfg2), 100)


class TestFeatureStage(unittest.TestCase):
    """Ende-zu-Ende im Smoke-Modus mit temporaeren Kopien der Configs."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        for f in ("config_p1.json", "config_p2.json"):
            shutil.copy(os.path.join(ROOT, f), self.tmp)
        cfg2 = json.load(open(os.path.join(ROOT, "config_p2.json"), encoding="utf-8"))
        self.spec_rel = cfg2["spec_file"]
        os.makedirs(os.path.join(self.tmp, "docs"))
        shutil.copy(os.path.join(ROOT, self.spec_rel), os.path.join(self.tmp, "docs"))
        self.out = os.path.join(self.tmp, "out")
        # Tests laufen unabhaengig vom Freeze-Status der Repo-Config auf einer eingefrorenen Kopie
        self.edit_cfg2(status="FROZEN", frozen_by="Test", frozen_at="test")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_stage(self, *extra):
        cmd = [sys.executable, os.path.join(ROOT, "p2_run.py"), "features", "--smoke",
               "--workers", "2", "--W", "100", "200",
               "--config_p1", os.path.join(self.tmp, "config_p1.json"),
               "--config_p2", os.path.join(self.tmp, "config_p2.json"),
               "--p1_results", os.path.join(ROOT, "results"), "--out", self.out] + list(extra)
        return subprocess.run(cmd, capture_output=True, text=True)

    def edit_cfg2(self, **kw):
        p = os.path.join(self.tmp, "config_p2.json")
        c = json.load(open(p, encoding="utf-8"))
        c.update(kw)
        json.dump(c, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    def test_smoke_run_writes_consistent_files_and_resumes(self):
        p = self.run_stage()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        d = np.load(os.path.join(self.out, "smoke", "main", "cfg_03.npz"))
        meta = json.loads(str(d["meta"]))
        self.assertEqual((meta["M0"], meta["r"], meta["sigma"]), (1.0, 0.01, 0.3))
        self.assertEqual(d["reps"].tolist(), [0, 1, 2, 3])
        n = d["eval_i"].shape[0]
        self.assertEqual(d["F_W100"].shape, (n, I.N_IND))
        self.assertEqual(d["ref_W200"].shape, (4, I.N_IND))
        self.assertTrue((d["eval_i"] % 20 == 0).all())
        # Auswertungspunkte nie nach dem letzten Beobachtungspunkt des Pfades
        self.assertTrue((d["eval_i"] < d["n_obs_points"][d["path_idx"]]).all())
        p2 = self.run_stage()
        self.assertIn("0 Konfigurationen offen", p2.stdout)

    def test_unfrozen_config_refused(self):
        self.edit_cfg2(status="PROPOSAL_NOT_FROZEN")
        p = self.run_stage()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("nicht eingefroren", p.stdout + p.stderr)

    def test_spec_change_refused(self):
        spec = os.path.join(self.tmp, self.spec_rel)
        open(spec, "a", encoding="utf-8").write("\nNachtraegliche Aenderung\n")
        p = self.run_stage()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("Spezifikation weicht", p.stdout + p.stderr)

    def test_crlf_spec_accepted(self):
        spec = os.path.join(self.tmp, self.spec_rel)
        b = open(spec, "rb").read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        open(spec, "wb").write(b)
        p = self.run_stage()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_foreign_W_refused(self):
        p = self.run_stage("--W", "150")
        self.assertNotEqual(p.returncode, 0)


if __name__ == "__main__":
    unittest.main()
