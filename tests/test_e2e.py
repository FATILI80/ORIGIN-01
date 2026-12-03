"""To-Do 7: End-to-End-Tests der Pipeline p1_run.py (convergence -> main -> select).

Laeuft die echte CLI in Unterprozessen auf einer winzigen, eingefrorenen Test-Konfiguration
(eigenes Verzeichnis, kein Bezug zu den Dev-Ergebnissen).
"""
import copy
import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(PKG, "p1_run.py")
BASE = json.load(open(os.path.join(PKG, "config_p1.json")))


def tiny_config(frozen=True):
    c = copy.deepcopy(BASE)
    c["generator_grid"] = {"M0": [1.0], "r": [0.0, 0.01], "sigma": [0.05, 0.3]}
    c["label_grid"]["X_escape"] = [-0.5, -1.0]
    c["label_grid"]["dT_hold"] = [0.1, 0.25]
    c["T_end_rule"]["T_stationary"] = 50.0
    c["convergence"].update({"M0": [1.0], "r": [0.01], "sigma": [0.3], "n_rep": 2})
    c["main"]["n_rep"] = 3
    if frozen:
        c.update(status="FROZEN", frozen_by="E2E-Test", frozen_at="test")
    else:
        # unabhaengig vom Stand der echten config_p1.json (die seit 2026-12-03 eingefroren ist)
        c.update(status="PROPOSAL_NOT_FROZEN", frozen_by="", frozen_at="")
    return c


def run(args, cfg_path, out, check=True):
    p = subprocess.run([sys.executable, RUN] + args + ["--config", cfg_path, "--out", out],
                       capture_output=True, text=True, cwd=PKG)
    if check and p.returncode != 0:
        raise AssertionError(f"{args} fehlgeschlagen:\n{p.stdout}\n{p.stderr}")
    return p


def digest(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


class TestPipeline(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="origin_e2e_")
        cls.cfg = os.path.join(cls.tmp, "cfg.json")
        json.dump(tiny_config(), open(cls.cfg, "w"))
        cls.out1 = os.path.join(cls.tmp, "run1")
        cls.out2 = os.path.join(cls.tmp, "run2")
        for out, workers in ((cls.out1, "1"), (cls.out2, "2")):
            for stage in ("convergence", "main", "select"):
                run([stage, "--workers", workers], cls.cfg, out)

    def test_outputs_exist(self):
        for f in ("convergence_report.json", "convergence_labels.csv", "configs.csv",
                  "main_labels.csv", "z1_extension_labels.csv", "det_reference.csv",
                  "summary_by_config.csv", "selection_report.json",
                  "manifest_convergence.json", "manifest_main.json", "manifest_select.json"):
            self.assertTrue(os.path.exists(os.path.join(self.out1, f)), f)

    def test_determinism_across_worker_counts(self):
        for f in ("convergence_labels.csv", "main_labels.csv", "z1_extension_labels.csv",
                  "det_reference.csv", "summary_by_config.csv"):
            self.assertEqual(digest(os.path.join(self.out1, f)), digest(os.path.join(self.out2, f)), f)

    def test_manifest_hashes(self):
        m = json.load(open(os.path.join(self.out1, "manifest_main.json")))
        self.assertEqual(m["sha256"]["config"], digest(self.cfg))
        self.assertEqual(m["sha256"]["p1_kernel.py"], digest(os.path.join(PKG, "p1_kernel.py")))
        self.assertEqual(m["split"], "dev")
        self.assertFalse(m["smoke"])

    def test_row_counts(self):
        rows = list(csv.DictReader(open(os.path.join(self.out1, "main_labels.csv"))))
        # 1 M0 x 2 r x 2 sigma x 3 Wiederholungen x 4 Label-Kandidaten
        self.assertEqual(len(rows), 1 * 2 * 2 * 3 * 4)
        self.assertTrue(all(r["stage"] == "main" and r["split"] == "dev" for r in rows))
        self.assertTrue({r["status"] for r in rows} <= {"EVENT", "Z1", "Z2", "DISCARD_BURNIN"})

    def test_selection_report_structure(self):
        rep = json.load(open(os.path.join(self.out1, "selection_report.json")))
        for key in ("konvergenz", "label_kandidat_gewaehlt", "z1_bias_innerhalb_grenze",
                    "z1_schranken_ausgewiesen", "P1_abgenommen"):
            self.assertIn(key, rep["acceptance"])
        for c in rep["candidates"]:
            if "reason" in c:
                continue
            lo, hi = c["prevalence_bounds_D1"]
            self.assertLessEqual(lo, hi)
            self.assertAlmostEqual(hi - lo, c["z1_rate_D1"], places=9)

    def test_summary_bounds_consistent(self):
        for r in csv.DictReader(open(os.path.join(self.out1, "summary_by_config.csv"))):
            if r["n_valid"] in ("", "0"):
                continue
            self.assertLessEqual(float(r["prevalence_bounds_lo"]), float(r["prevalence_bounds_hi"]))
            self.assertAlmostEqual(float(r["prevalence_bounds_hi"]) - float(r["prevalence_bounds_lo"]),
                                   float(r["z1_rate"]), places=9)


class TestSelectionRule(unittest.TestCase):
    """Auswahlregel v0.3.4 direkt auf einer synthetischen Zusammenfassung pruefen."""

    def test_shallowest_passing_candidate_wins(self):
        sys.path.insert(0, PKG)
        import p1_run as R
        tmp = tempfile.mkdtemp(prefix="origin_sel_")
        c = tiny_config()
        c["label_grid"]["X_escape"] = [-0.5, -1.0, -2.0]
        c["label_grid"]["dT_hold"] = [0.1, 0.2]
        xe, ho = R.label_candidates(c)
        with open(os.path.join(tmp, "convergence_report.json"), "w") as f:
            json.dump({"chosen_dt": 0.001, "eligible_labels": [[x, h] for x, h in zip(xe, ho)]}, f)
        # -0.5 faellt am Flickering-Gate durch; -1.0 und -2.0 bestehen; -2.0 waere "besser" bei n_rejected
        quality = {-0.5: 3.0, -1.0: 0.8, -2.0: 0.1}
        rows = []
        for x, h in zip(xe, ho):
            for r_ in (0.0, 0.01):
                rows.append(dict(cfg_idx=0, M0=1.0, r=r_, sigma=0.05, X_escape=x, dT_hold=h, n_valid=10,
                                 prevalence=0.0 if r_ == 0 else 1.0, z1_rate=0.0,
                                 return_after_confirm_rate=0.0, mean_rejected=quality[x],
                                 prevalence_shift_ext=0.0, prevalence_bounds_lo=1.0,
                                 prevalence_bounds_hi=1.0))
        R.write_csv(os.path.join(tmp, "summary_by_config.csv"), rows, list(rows[0].keys()))
        R.stage_select(c, tmp, smoke=True)
        rep = json.load(open(os.path.join(tmp, "selection_report.json")))
        self.assertEqual(rep["chosen"]["X_escape"], -1.0)
        self.assertEqual(rep["chosen"]["dT_hold"], 0.1)


class TestGuards(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="origin_guard_")

    def _cfg(self, c):
        p = os.path.join(self.tmp, "cfg.json")
        json.dump(c, open(p, "w"))
        return p

    def test_unfrozen_config_refused(self):
        p = run(["convergence"], self._cfg(tiny_config(frozen=False)), self.tmp, check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("nicht eingefroren", p.stdout + p.stderr)

    def test_main_requires_convergence(self):
        p = run(["main"], self._cfg(tiny_config()), self.tmp, check=False)
        self.assertNotEqual(p.returncode, 0)

    def test_non_dev_split_refused(self):
        c = tiny_config()
        c["split"] = "test"
        p = run(["convergence"], self._cfg(c), self.tmp, check=False)
        self.assertNotEqual(p.returncode, 0)

    def test_hold_off_grid_refused(self):  # Audit B2
        c = tiny_config()
        c["label_grid"]["dT_hold"] = [0.125]
        p = run(["convergence"], self._cfg(c), self.tmp, check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("ganzzahliges Vielfaches", p.stdout + p.stderr)

    def test_missing_stationary_control_refused(self):  # Audit B3
        c = tiny_config()
        c["generator_grid"]["r"] = [0.01]
        p = run(["convergence"], self._cfg(c), self.tmp, check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("r = 0", p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main()
