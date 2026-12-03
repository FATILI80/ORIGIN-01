"""ORIGIN-01 · Stufe P2 · Beobachtungsreihen (Spezifikation P2 v1.0, Vorbedingung V1)

Erzeugt fuer einen Pfad die Beobachtungsreihe x(T = i * dT_obs), i = 0, 1, ...
und das Ereignislabel des eingefrorenen Kandidaten (X_escape = -1.5, dT_hold = 0.1).

Reproduktion: Es wird der UNVERAENDERTE P1-Kernel (p1_kernel.burnin_chunk, main_chunk)
mit derselben Rauschquelle in derselben Reihenfolge verwendet. Der Hauptlauf wird nur
in Stuecke von n_obs Integrationsschritten geteilt, um den Zustand an den
Beobachtungspunkten abzulesen. Der Kernel ist eine sequentielle Schleife; die Teilung
aendert daher kein Ergebnis (geprueft in tests/test_p2.py gegen p1_sim.simulate).

Beobachtungspunkte: k = m * n_obs mit k <= min(k_end, k_absorb) (V1).
Burn-in zaehlt nicht als Vorgeschichte (E-V1).
"""
import math
import numpy as np

import p1_kernel as K
import p1_sim as S


def observe(seedseq, M0, r, sigma, dt, T_burn, T_end, x_floor, n_obs,
            x_esc=-1.5, hold=0.1, chunk=1 << 20, noise_fn=None):
    """Simuliert einen Pfad und liefert (obs, label_row, raw).

    obs: float64-Array der Beobachtungen ab T = 0 (Index 0 = Zustand nach dem Burn-in).
    label_row: Label-Zeile wie in P1 (p1_sim.label_rows) fuer den einen Kandidaten.
    """
    if n_obs < 1:
        raise ValueError("n_obs muss >= 1 sein")
    xe = np.array([x_esc], dtype=np.float64)
    n_hold = np.array([S.steps(hold, dt)], dtype=np.int64)
    n_burn = S.steps(T_burn, dt)
    n_end = S.steps(T_end, dt)

    if noise_fn is None and sigma == 0.0:
        noise_fn = np.zeros
    if noise_fn is None:
        rng = np.random.Generator(np.random.PCG64(seedseq))
        noise_fn = rng.standard_normal
    scale = sigma * math.sqrt(dt)

    x = math.sqrt(M0)
    min_burn = x
    burn_left = n_burn
    burn_absorbed = 0
    k = 0
    st = K.new_state(1)
    active = np.ones(1, dtype=np.int64)
    diag = np.array([-1, -1], dtype=np.int64)
    obs = []
    started = False
    done = False
    n_total = n_burn + n_end
    drawn = 0
    while drawn < n_total and not done:
        n = min(chunk, n_total - drawn)
        dW = noise_fn(n) * scale
        drawn += n
        pos = 0
        if burn_left > 0:
            nb = min(burn_left, n)
            x, mn, ab = K.burnin_chunk(x, dW[:nb], dt, M0, x_floor, True)
            min_burn = min(min_burn, mn)
            burn_left -= nb
            pos = nb
            if ab:
                burn_absorbed = 1
                done = True
                break
        if burn_left == 0 and not started:
            obs.append(x)               # T = 0
            started = True
        while pos < n and not done:
            nxt = (k // n_obs + 1) * n_obs          # naechster Beobachtungsindex
            take = min(nxt - k, n - pos)
            x, k, fin = K.main_chunk(x, k, n_end, dW[pos:pos + take], dt, M0, r, x_floor,
                                     True, xe, n_hold, st, active, diag)
            pos += take
            if k % n_obs == 0 and k == nxt:
                obs.append(x)
            if fin:
                done = True
    raw = dict(m=1, dt=dt, x=x, min_burn=min_burn, burn_absorbed=burn_absorbed, k=k,
               st=st, diag=diag)
    row = S.label_rows(raw, M0, r, sigma, [x_esc], [hold], T_end, {})[0]
    return np.asarray(obs, dtype=np.float64), row, raw
