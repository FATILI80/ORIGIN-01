"""ORIGIN-01 · Stufe P1 · Label-Kernel (Spezifikation v0.3.3)

Nur Ereignislabels. KEINE Indikatoren (kein AC(1), SampEn, AIS, Varianz).

Modell:  dX = (M(T) - X^2) dT + sigma dW,   M(T) = M0 - r*T  (T >= 0),  M = M0 im Burn-in
Schema:  Euler-Maruyama auf feinem Gitter dt (= Delta_T_int)
         x_{k+1} = x_k + (M(T_k) - x_k^2) dt + dW_k,   dW_k wird von aussen geliefert

Zeitkonvention: Index k <-> T_k = k*dt (Hauptphase, k = 0 ist T = 0 nach dem Burn-in).

Pro Pfad werden K Label-Kandidaten (X_escape_i, n_hold_i) gleichzeitig ausgewertet
(gepaart: identische Rauschrealisierung fuer alle Kandidaten).

E1-Main (v0.3.3, je Kandidat i):
  - Kandidat: erster Index k > 0 mit X_k < X_escape_i (strikt)
  - Bestaetigung: X_j < X_escape_i fuer alle j in [cand, cand + n_hold]  -> tip = cand, confirm = cand + n_hold
  - Rueckkehr X_j >= X_escape_i vor Bestaetigung verwirft den Kandidaten (n_rejected += 1)
  - Z3: X_floor ist zu jedem Zeitpunkt absorbierend. Absorption waehrend eines laufenden
        Kandidaten bestaetigt ihn: tip = cand, confirm = absorb, absorbed_before_hold = 1
  - Flag_Return_After_Confirm: X_j >= X_escape_i fuer ein j in (confirm, min(end, absorb)]
Diagnostik E1-Diag-Separatrix: erster Index mit M(T_k) > 0 und X_k < -sqrt(M(T_k)).
"""
import numpy as np
from numba import njit

# Zustandsfelder pro Kandidat (int64-Matrix, Spalten):
C_CAND = 0       # laufender Kandidat (Index) oder -1
C_TIP = 1        # bestaetigter T_tip-Index oder -1
C_CONF = 2       # T_confirm-Index oder -1
C_NREJ = 3       # Anzahl verworfener Kandidaten
C_RET = 4        # Flag_Return_After_Confirm (0/1)
C_ABH = 5        # Z3_absorbed_before_hold (0/1)
N_COLS = 6


def new_state(k_candidates):
    st = np.zeros((k_candidates, N_COLS), dtype=np.int64)
    st[:, C_CAND] = -1
    st[:, C_TIP] = -1
    st[:, C_CONF] = -1
    return st


@njit(cache=True)
def burnin_chunk(x, dW, dt, M0, x_floor, drift_on):
    """Burn-in bei konstantem M0. Gibt (x, min_x, absorbed) zurueck.
    absorbed = 1, falls X_floor erreicht oder nicht-finit (Instanz wird dann vollstaendig verworfen)."""
    min_x = x
    for j in range(dW.shape[0]):
        drift = (M0 - x * x) * dt if drift_on else 0.0
        x = x + drift + dW[j]
        if not np.isfinite(x) or x <= x_floor:
            return x, -np.inf, 1
        if x < min_x:
            min_x = x
    return x, min_x, 0


@njit(cache=True)
def _update_candidates(k, xv, x_esc, n_hold, st, active):
    for i in range(x_esc.shape[0]):
        if active[i] == 0:
            continue
        if st[i, C_TIP] == -1:
            if st[i, C_CAND] == -1:
                if xv < x_esc[i]:
                    st[i, C_CAND] = k
            else:
                if xv >= x_esc[i]:
                    st[i, C_NREJ] += 1
                    st[i, C_CAND] = -1
                elif k - st[i, C_CAND] >= n_hold[i]:
                    st[i, C_TIP] = st[i, C_CAND]
                    st[i, C_CONF] = k
        else:
            if k > st[i, C_CONF] and xv >= x_esc[i]:
                st[i, C_RET] = 1


@njit(cache=True)
def _absorb_candidates(k, x_esc, st, active):
    for i in range(x_esc.shape[0]):
        if active[i] == 0:
            continue
        if st[i, C_TIP] == -1:
            if st[i, C_CAND] == -1:
                # Sprung von >= X_escape direkt auf <= X_floor innerhalb eines Schritts
                st[i, C_CAND] = k
            st[i, C_TIP] = st[i, C_CAND]
            st[i, C_CONF] = k
            st[i, C_ABH] = 1


@njit(cache=True)
def main_chunk(x, k, n_end, dW, dt, M0, r, x_floor, drift_on,
               x_esc, n_hold, st, active, diag):
    """Integriert ab Index k bis maximal n_end bzw. bis dW verbraucht ist.
    diag[0] = absorb-Index (-1), diag[1] = Separatrix-Index (-1).
    Rueckgabe: (x, k, finished) mit finished = 1 bei Absorption oder k == n_end."""
    j = 0
    while j < dW.shape[0] and k < n_end:
        Mk = M0 - r * (k * dt)
        drift = (Mk - x * x) * dt if drift_on else 0.0
        x = x + drift + dW[j]
        j += 1
        k += 1
        if not np.isfinite(x) or x <= x_floor:
            diag[0] = k
            if diag[1] == -1:
                Mn = M0 - r * (k * dt)
                # Audit A1: Separatrix-Durchgang auch hier explizit pruefen (nicht-finit = Divergenz nach -inf)
                if Mn > 0.0 and ((not np.isfinite(x)) or x < -np.sqrt(Mn)):
                    diag[1] = k
            _absorb_candidates(k, x_esc, st, active)
            return x, k, 1
        if diag[1] == -1:
            Mn = M0 - r * (k * dt)
            if Mn > 0.0 and x < -np.sqrt(Mn):
                diag[1] = k
        _update_candidates(k, x, x_esc, n_hold, st, active)
    return x, k, 1 if k >= n_end else 0
