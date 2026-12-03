"""ORIGIN-01 · Stufe P2 · Indikatoren im Fenster (Spezifikation P2 v1.0, Abschnitt 2)

Alle Funktionen arbeiten auf EINEM Fenster aus W Beobachtungen (nur Vergangenheit).
Undefinierte Werte werden als NaN zurueckgegeben; die Auswertung setzt NaN auf den
niedrigsten Rang (Spezifikation Abschnitt 2, "Undefinierte Werte allgemein").

Indikator-Spalten (Reihenfolge fest, siehe IND_NAMES):
  0 var      Stichprobenvarianz der Residuen (ddof = 1)                       B1b
  1 ac1      Lag-1-Korrelation der Residuen (Pearson ueber Paare (r_t, r_t+1)) B2
  2 ais_g    AIS Gauss-Proxy -0.5*ln(1 - ac1^2)                              B3
  3 skew     Schiefe der Residuen (Momentenschaetzer)                         B3b
  4 kurt     Exzess-Kurtosis der Residuen (Momentenschaetzer)                 B3b
  5 sampen   Sample Entropy, m = 2, r = 0.2 * SD (ddof = 0)                   B4a
             Richman & Moorman (2000): N - m Vorlagen fuer beide Laengen, Chebyshev-Abstand <= r,
             Selbstvergleiche ausgeschlossen; SampEn = -ln(A/B); undefiniert bei A = 0 oder B = 0.
  6 ais_ksg  AIS als I(r_t ; r_t+1), k_history = 1, tau = 1, KSG-Schaetzer 1
             (Kraskov, Stoegbauer, Grassberger 2004, Gl. 8), 4 Nachbarn, Maximumsnorm, in nats.
  7 m_hat    Normalform-Fit auf den ROHEN Fensterwerten: kleinste Quadrate fuer
             y_n = (x_{n+1} - x_n)/dT_obs + x_n^2 = m  ->  m_hat = mittel(y_n). Score = -m_hat.

Trendbereinigung: lineare Ausgleichsgerade ueber den Fensterindex (detrend = True),
sonst nur Mittelwertabzug (Sensitivitaet "ohne Trendbereinigung").
"""
import math
import numpy as np
from numba import njit

IND_NAMES = ("var", "ac1", "ais_g", "skew", "kurt", "sampen", "ais_ksg", "m_hat")
N_IND = len(IND_NAMES)
SAMPEN_M = 2
SAMPEN_R = 0.2
KSG_K = 4
EULER_GAMMA = 0.5772156649015329


@njit(cache=True)
def digamma_int(n):
    """psi(n) fuer ganzzahliges n >= 1: -gamma + sum_{j=1}^{n-1} 1/j."""
    s = -EULER_GAMMA
    for j in range(1, n):
        s += 1.0 / j
    return s


@njit(cache=True)
def residuals(xw, detrend):
    n = xw.shape[0]
    res = np.empty(n)
    if detrend:
        tm = (n - 1) / 2.0
        xm = 0.0
        for i in range(n):
            xm += xw[i]
        xm /= n
        sxy = 0.0
        sxx = 0.0
        for i in range(n):
            sxy += (i - tm) * (xw[i] - xm)
            sxx += (i - tm) * (i - tm)
        b = sxy / sxx
        for i in range(n):
            res[i] = xw[i] - xm - b * (i - tm)
    else:
        xm = 0.0
        for i in range(n):
            xm += xw[i]
        xm /= n
        for i in range(n):
            res[i] = xw[i] - xm
    return res


@njit(cache=True)
def sampen(r, m, tol):
    n = r.shape[0]
    nt = n - m
    if nt < 2 or not (tol > 0.0):
        return np.nan
    B = 0
    A = 0
    for i in range(nt - 1):
        for j in range(i + 1, nt):
            match = True
            for k in range(m):
                if abs(r[i + k] - r[j + k]) > tol:
                    match = False
                    break
            if match:
                B += 1
                if abs(r[i + m] - r[j + m]) <= tol:
                    A += 1
    if A == 0 or B == 0:
        return np.nan
    return -math.log(A / B)


@njit(cache=True)
def ksg_mi(a, b, k):
    """KSG-Schaetzer 1 fuer I(a; b), Maximumsnorm. a, b gleich lang."""
    n = a.shape[0]
    if n <= k + 1:
        return np.nan
    knn = np.empty(k)
    s = 0.0
    for i in range(n):
        for q in range(k):
            knn[q] = np.inf
        for j in range(n):
            if j == i:
                continue
            d = max(abs(a[i] - a[j]), abs(b[i] - b[j]))
            if d < knn[k - 1]:
                q = k - 1
                while q > 0 and knn[q - 1] > d:
                    knn[q] = knn[q - 1]
                    q -= 1
                knn[q] = d
        eps = knn[k - 1]
        if not (eps > 0.0):
            return np.nan
        nx = 0
        ny = 0
        for j in range(n):
            if j == i:
                continue
            if abs(a[i] - a[j]) < eps:
                nx += 1
            if abs(b[i] - b[j]) < eps:
                ny += 1
        s += digamma_int(nx + 1) + digamma_int(ny + 1)
    return digamma_int(k) + digamma_int(n) - s / n


@njit(cache=True)
def window_stats(xw, detrend, dt_obs, out):
    """Schreibt die N_IND Indikatoren des Fensters xw nach out."""
    n = xw.shape[0]
    for q in range(out.shape[0]):
        out[q] = np.nan
    for i in range(n):
        if not np.isfinite(xw[i]):
            return
    r = residuals(xw, detrend)
    s2 = 0.0
    s3 = 0.0
    s4 = 0.0
    for i in range(n):
        s2 += r[i] * r[i]
        s3 += r[i] * r[i] * r[i]
        s4 += r[i] * r[i] * r[i] * r[i]
    m2 = s2 / n
    var = s2 / (n - 1)
    if var > 0.0:
        out[0] = var
        out[3] = (s3 / n) / m2 ** 1.5
        out[4] = (s4 / n) / (m2 * m2) - 3.0
        # AC(1): Pearson-Korrelation der Paare (r_t, r_{t+1})
        ma = 0.0
        mb = 0.0
        for i in range(n - 1):
            ma += r[i]
            mb += r[i + 1]
        ma /= (n - 1)
        mb /= (n - 1)
        sab = 0.0
        saa = 0.0
        sbb = 0.0
        for i in range(n - 1):
            sab += (r[i] - ma) * (r[i + 1] - mb)
            saa += (r[i] - ma) ** 2
            sbb += (r[i + 1] - mb) ** 2
        if saa > 0.0 and sbb > 0.0:
            rho = sab / math.sqrt(saa * sbb)
            out[1] = rho
            if abs(rho) < 1.0:
                out[2] = -0.5 * math.log(1.0 - rho * rho)
        out[5] = sampen(r, SAMPEN_M, SAMPEN_R * math.sqrt(m2))
        out[6] = ksg_mi(r[:n - 1], r[1:], KSG_K)
    # Normalform-Fit auf Rohdaten
    sy = 0.0
    for i in range(n - 1):
        sy += (xw[i + 1] - xw[i]) / dt_obs + xw[i] * xw[i]
    out[7] = sy / (n - 1)


@njit(cache=True)
def series_features(obs, W, stride, i_start, detrend, dt_obs):
    """Indikatoren an den Auswertungspunkten i = i_start, i_start + stride, ... (i >= W - 1).
    Rueckgabe: (F, ref) mit F[j, :] fuer den j-ten Auswertungspunkt (NaN, wenn i < W - 1)
    und ref = Indikatoren im ersten vollstaendigen Fenster (i = W - 1)."""
    n = obs.shape[0]
    n_eval = 0
    if n > i_start:
        n_eval = (n - 1 - i_start) // stride + 1
    F = np.full((n_eval, N_IND), np.nan)
    ref = np.full(N_IND, np.nan)
    out = np.empty(N_IND)
    for j in range(n_eval):
        i = i_start + j * stride
        if i >= W - 1:
            window_stats(obs[i - W + 1:i + 1], detrend, dt_obs, out)
            for q in range(N_IND):
                F[j, q] = out[q]
    if n >= W:
        window_stats(obs[0:W], detrend, dt_obs, out)
        for q in range(N_IND):
            ref[q] = out[q]
    return F, ref
