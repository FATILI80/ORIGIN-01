"""ORIGIN-01 · Stufe P2 · Fensterweise Residuen und Indikatoren fuer IAAFT-Surrogate (Abschnitt 6)

Je Auswertungspunkt mit vollem Fenster: Residuen des Fensters (gleiche Trendbereinigung wie in der
Hauptauswertung) -> IAAFT-Surrogat (p2_eval.iaaft) -> Indikatoren mit p2_ind.window_stats.
Auf dem Surrogat wird NICHT erneut trendbereinigt (detrend = False, nur Mittelwertabzug; der
Mittelwert der Residuen ist 0), damit die von IAAFT exakt erhaltene Randverteilung unveraendert bleibt.
Spalte m_hat ist auf Surrogaten ohne Bedeutung und wird nicht ausgewertet.
"""
import numpy as np
from numba import njit

import p2_ind as I


@njit(cache=True)
def residual_windows(obs, ends, W, detrend):
    """Residuen der Fenster obs[e-W+1 : e+1] fuer alle e in ends (alle e >= W-1)."""
    out = np.empty((ends.shape[0], W))
    for j in range(ends.shape[0]):
        e = ends[j]
        out[j, :] = I.residuals(obs[e - W + 1:e + 1], detrend)
    return out


@njit(cache=True)
def batch_stats(wins, dt_obs):
    out = np.full((wins.shape[0], I.N_IND), np.nan)
    tmp = np.empty(I.N_IND)
    for j in range(wins.shape[0]):
        I.window_stats(wins[j], False, dt_obs, tmp)
        for q in range(I.N_IND):
            out[j, q] = tmp[q]
    return out
