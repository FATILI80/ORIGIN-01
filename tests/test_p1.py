"""Unit-Tests fuer den P1-Label-Generator (stdlib unittest).

Aufruf:  python -m unittest discover -s tests -v   (im Paketordner)
"""
import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import p1_sim as S  # noqa: E402

DT = 0.01
SIGMA = 1.0
SCALE = SIGMA * math.sqrt(DT)


class ScriptedNoise:
    """Liefert vorgegebene Inkremente (als Standardnormalen skaliert) in beliebigen Chunks."""

    def __init__(self, increments):
        self.z = np.asarray(increments, dtype=np.float64) / SCALE
        self.p = 0

    def __call__(self, n):
        out = np.zeros(n)
        take = max(0, min(n, self.z.shape[0] - self.p))
        out[:take] = self.z[self.p:self.p + take]
        self.p += take
        return out


def scripted(main_path, burn_path=None, x0=1.0, x_esc=(-0.5,), hold=(0.05,),
             x_floor=-10.0, T_end=None, M0=1.0):
    """Driftfreier Pfad: X folgt exakt den vorgegebenen Werten.
    burn_path / main_path: X-Werte NACH jedem Schritt (Burn-in bzw. Hauptphase)."""
    burn_path = list(burn_path) if burn_path is not None else [x0] * 10
    main_path = list(main_path)
    seq = [x0] + burn_path + main_path
    inc = np.diff(seq)
    T_burn = len(burn_path) * DT
    if T_end is None:
        T_end = len(main_path) * DT
    raw = S.simulate(None, M0, 0.0, SIGMA, DT, [1], T_burn, T_end, x_floor,
                     list(x_esc), list(hold), drift_on=False, noise_fn=ScriptedNoise(inc))[0]
    return S.label_rows(raw, M0, 0.0, SIGMA, list(x_esc), list(hold), T_end, {})


class TestStateMachine(unittest.TestCase):
    # hold = 0.05 -> n_hold = 5: Bestaetigung braucht X < X_escape an Indizes cand..cand+5 (6 Punkte)

    def test_rejected_candidate(self):
        path = [1.0] * 5 + [-0.6] * 3 + [1.0] * 10
        row = scripted(path)[0]
        self.assertEqual(row["status"], "Z2")
        self.assertEqual(row["n_rejected_candidates"], 1)

    def test_event_and_timestamps(self):
        path = [1.0] * 5 + [-0.6] * 6 + [-0.6] * 10
        row = scripted(path)[0]
        self.assertEqual(row["status"], "EVENT")
        self.assertAlmostEqual(row["T_tip"], 6 * DT)          # erster Index unter X_escape = 6
        self.assertAlmostEqual(row["T_confirm"], 11 * DT)     # 6 + n_hold
        self.assertEqual(row["Flag_Return_After_Confirm"], 0)
        self.assertEqual(row["Z3_absorbed_before_hold"], 0)

    def test_closed_interval_boundary(self):
        # nur 5 Punkte unter X_escape (cand..cand+4), Rueckkehr genau bei cand+5 -> verworfen
        path = [1.0] * 5 + [-0.6] * 5 + [1.0] * 10
        row = scripted(path)[0]
        self.assertEqual(row["status"], "Z2")
        self.assertEqual(row["n_rejected_candidates"], 1)

    def test_strict_inequality(self):
        path = [1.0] * 5 + [-0.5] * 20   # X == X_escape ist KEIN Kandidat
        row = scripted(path)[0]
        self.assertEqual(row["status"], "Z2")
        self.assertEqual(row["n_rejected_candidates"], 0)

    def test_return_after_confirm(self):
        path = [1.0] * 5 + [-0.6] * 6 + [1.0] * 3 + [-0.6] * 5
        row = scripted(path)[0]
        self.assertEqual(row["status"], "EVENT")
        self.assertEqual(row["Flag_Return_After_Confirm"], 1)

    def test_z3_absorbed_before_hold(self):
        path = [1.0] * 5 + [-0.6] * 2 + [-20.0]
        row = scripted(path, T_end=1.0)[0]
        self.assertEqual(row["status"], "EVENT")
        self.assertEqual(row["Z3_absorbed_before_hold"], 1)
        self.assertAlmostEqual(row["T_tip"], 6 * DT)
        self.assertAlmostEqual(row["T_confirm"], 8 * DT)
        self.assertAlmostEqual(row["T_absorb"], 8 * DT)
        self.assertEqual(row["Flag_Return_After_Confirm"], 0)

    def test_direct_jump_to_floor(self):
        path = [1.0] * 5 + [-20.0]
        row = scripted(path, T_end=1.0)[0]
        self.assertEqual(row["status"], "EVENT")
        self.assertAlmostEqual(row["T_tip"], 6 * DT)
        self.assertAlmostEqual(row["T_confirm"], 6 * DT)

    def test_z1_near_end(self):
        path = [1.0] * 10 + [-0.6] * 3    # Kandidat bei Index 11, T_end bei Index 13 < 11+5
        row = scripted(path)[0]
        self.assertEqual(row["status"], "Z1")
        self.assertAlmostEqual(row["T_cand_open"], 11 * DT)

    def test_burnin_discard_per_candidate(self):
        burn = [1.0] * 4 + [-0.6] + [1.0] * 5
        rows = scripted([1.0] * 10, burn_path=burn, x_esc=(-0.5, -1.0), hold=(0.05, 0.05))
        self.assertEqual(rows[0]["status"], "DISCARD_BURNIN")
        self.assertEqual(rows[1]["status"], "Z2")

    def test_burnin_absorb_discards_all(self):
        burn = [1.0] * 4 + [-20.0] + [1.0] * 5
        rows = scripted([1.0] * 10, burn_path=burn, x_esc=(-0.5, -1.0), hold=(0.05, 0.05))
        self.assertTrue(all(r["status"] == "DISCARD_BURNIN" for r in rows))

    # --- Die beiden folgenden Tests stammen aus Geminis Code-Audit (v0.3.3, Abschnitt 3.2) ---

    def test_u1_postbifurcation_not_applicable_flag(self):
        """U1, Delta >= 0 und Flag_Below_Separatrix_At_Tip == NOT_APPLICABLE (M(T_tip) <= 0)."""
        M0, r = 0.5, 1.0
        path = [0.2] * 54 + [-0.6] * 6 + [-2.0] * 10
        seq = [math.sqrt(M0)] + [math.sqrt(M0)] * 10 + path
        inc = np.diff(seq)
        raw = S.simulate(None, M0, r, SIGMA, DT, [1], 10 * DT, len(path) * DT,
                         -10.0, [-0.5], [0.05], drift_on=False, noise_fn=ScriptedNoise(inc))[0]
        row = S.label_rows(raw, M0, r, SIGMA, [-0.5], [0.05], len(path) * DT, {})[0]
        self.assertEqual(row["status"], "EVENT")
        self.assertEqual(row["U_class"], "U1")
        self.assertAlmostEqual(row["T_bif"], 0.5)
        self.assertAlmostEqual(row["T_tip"], 0.55)
        self.assertAlmostEqual(row["Delta"], 0.05)
        self.assertEqual(row["Flag_Below_Separatrix_At_Tip"], S.NOT_APPLICABLE)

    def test_z3_absorption_at_exact_t_end_and_no_return_after_confirm(self):
        """Absorption exakt bei k == n_end: EVENT (Z3), nicht Z1; kein Return-Flag."""
        path = [1.0] * 10 + [-0.6] * 2 + [-15.0]
        row = scripted(path, T_end=13 * DT)[0]
        self.assertEqual(row["status"], "EVENT")
        self.assertEqual(row["Z3_absorbed_before_hold"], 1)
        self.assertEqual(row["absorbed"], 1)
        self.assertAlmostEqual(row["T_tip"], 11 * DT)
        self.assertAlmostEqual(row["T_confirm"], 13 * DT)
        self.assertAlmostEqual(row["T_absorb"], 13 * DT)
        self.assertEqual(row["Flag_Return_After_Confirm"], 0)

    # --- Ende der Gemini-Tests ---

    def test_separatrix_diag_direct_jump_to_floor(self):
        """Audit A1 (Hinweis Gemini v0.3.4_r2): Direktsprung von oberhalb der Separatrix
        auf X <= X_floor in einem Schritt setzt T_sep auf den Absorptionszeitpunkt."""
        path = [1.0] * 5 + [-20.0]                    # M = 1 -> X_u = -1, Floor -10
        row = scripted(path, T_end=1.0)[0]
        self.assertAlmostEqual(row["T_sep"], 6 * DT)
        self.assertAlmostEqual(row["T_absorb"], 6 * DT)

    def test_separatrix_diag(self):
        path = [1.0] * 5 + [-0.9] * 2 + [-1.1] * 10   # M = 1 -> X_u = -1
        row = scripted(path)[0]
        self.assertAlmostEqual(row["T_sep"], 8 * DT)


class TestNumerics(unittest.TestCase):

    def sim(self, seed, chunk=1 << 20, T_end=60.0, factors=(1,), dt=1e-3, r=2e-2, sigma=0.1,
            noise_fn=None):
        ss = np.random.SeedSequence(seed)
        return S.simulate(ss, 1.0, r, sigma, dt, list(factors), 5.0, T_end, -10.0,
                          [-0.5, -1.0], [0.1, 0.25], chunk=chunk, noise_fn=noise_fn)

    def test_chunk_invariance(self):
        a = self.sim(7, chunk=997)[0]
        b = self.sim(7)[0]
        np.testing.assert_array_equal(a["st"], b["st"])
        np.testing.assert_array_equal(a["diag"], b["diag"])

    def test_determinism(self):
        a, b = self.sim(11)[0], self.sim(11)[0]
        np.testing.assert_array_equal(a["st"], b["st"])

    def test_prefix_property(self):
        short = self.sim(3, T_end=60.0)[0]
        long_ = self.sim(3, T_end=120.0)[0]
        self.assertTrue((short["st"][:, 1] >= 0).any(), "Test braucht ein Ereignis vor T_end")
        for i in range(2):
            if short["st"][i, 1] >= 0:
                self.assertEqual(short["st"][i, 1], long_["st"][i, 1])
                self.assertEqual(short["st"][i, 2], long_["st"][i, 2])

    def test_multiresolution_consistency(self):
        # Aufloesung 10*dt aus Blocksummen == eigenstaendiger Lauf mit aggregiertem Rauschen
        dt = 1e-3
        both = self.sim(5, factors=(1, 10), dt=dt)
        coarse_from_pair = both[1]
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(5)))

        def agg(n):
            return rng.standard_normal(n * 10).reshape(-1, 10).sum(axis=1) / math.sqrt(10)

        solo = self.sim(5, factors=(1,), dt=dt * 10, noise_fn=agg)[0]
        np.testing.assert_array_equal(coarse_from_pair["st"], solo["st"])

    def test_deterministic_against_ode(self):
        from scipy.integrate import solve_ivp
        M0, r, xe = 1.0, 1e-2, -0.5

        def f(t, x):
            return [M0 - r * t - x[0] ** 2]

        def ev(t, x):
            return x[0] - xe
        ev.terminal = True
        sol = solve_ivp(f, (0, 400), [1.0], events=ev, rtol=1e-11, atol=1e-12, method="DOP853")
        t_ref = sol.t_events[0][0]
        errs = []
        for dt in (1e-2, 1e-3):
            raw = S.simulate(None, M0, r, 0.0, dt, [1], 1.0, 400.0, -10.0, [xe], [0.1])[0]
            errs.append(abs(raw["st"][0, 1] * dt - t_ref))
        self.assertLess(errs[1], 0.05)
        self.assertLess(errs[1], errs[0])

    def test_stationary_no_noise(self):
        raw = S.simulate(None, 1.0, 0.0, 0.0, 1e-2, [1], 1.0, 100.0, -10.0, [-0.5], [0.1])[0]
        row = S.label_rows(raw, 1.0, 0.0, 0.0, [-0.5], [0.1], 100.0, {})[0]
        self.assertEqual(row["status"], "Z2")
        self.assertEqual(row["n_rejected_candidates"], 0)


if __name__ == "__main__":
    unittest.main()
