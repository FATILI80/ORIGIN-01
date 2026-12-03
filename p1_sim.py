"""ORIGIN-01 · Stufe P1 · Pfadsimulation und Label-Ausgabe (Spezifikation v0.3.3)

Rauschen: numpy Generator(PCG64) aus SeedSequence, sequentiell in Chunks gezogen.
Damit gilt die Praefix-Eigenschaft: derselbe Seed mit laengerem T_end erzeugt
denselben Pfad bis zum alten T_end (Grundlage des Z1-Verlaengerungstests).

Mehrere Aufloesungen (Konvergenzpruefung) werden PFADWEISE konsistent erzeugt:
feine Inkremente bei dt_fine, groebere Inkremente als Blocksummen.
"""
import math
import numpy as np

import p1_kernel as K

NOT_APPLICABLE = "NOT_APPLICABLE"


def steps(T, dt):
    n = T / dt
    n_int = int(round(n))
    if abs(n - n_int) > 1e-6:
        raise ValueError(f"T={T} ist kein ganzzahliges Vielfaches von dt={dt}")
    return n_int


def simulate(seedseq, M0, r, sigma, dt_fine, factors, T_burn, T_end, x_floor,
             x_esc, hold, chunk=1 << 20, drift_on=True, noise_fn=None):
    """Simuliert EINEN Pfad bei den Aufloesungen dt_fine*m (m in factors).

    noise_fn (nur Tests): Funktion (n) -> Array feiner Standardnormalen; ersetzt den Generator.
    Rueckgabe: Liste von Roh-Ergebnissen (dict) je Faktor.
    """
    factors = list(factors)
    mmax = max(factors)
    chunk = (chunk // mmax) * mmax
    x_esc = np.asarray(x_esc, dtype=np.float64)
    dts = [dt_fine * m for m in factors]
    n_holds = [np.array([steps(h, d) for h in hold], dtype=np.int64) for d in dts]
    if any((nh < 1).any() for nh in n_holds):
        raise ValueError("Delta_T_hold muss mindestens einen Integrationsschritt umfassen")
    n_burn = [steps(T_burn, d) for d in dts]
    n_end = [steps(T_end, d) for d in dts]

    if noise_fn is None and sigma == 0.0:
        noise_fn = np.zeros          # deterministische Referenz (sigma = 0), kein Zufall
    if noise_fn is None:
        rng = np.random.Generator(np.random.PCG64(seedseq))
        noise_fn = rng.standard_normal
    scale = sigma * math.sqrt(dt_fine)

    R = []
    for idx, m in enumerate(factors):
        R.append(dict(m=m, dt=dts[idx], x=math.sqrt(M0), min_burn=math.sqrt(M0),
                      burn_absorbed=0, k=0, burn_left=n_burn[idx], done=False,
                      st=K.new_state(len(x_esc)), diag=np.array([-1, -1], dtype=np.int64),
                      active=np.ones(len(x_esc), dtype=np.int64), n_end=n_end[idx],
                      n_hold=n_holds[idx]))

    n_fine_burn = n_burn[0] * factors[0]
    n_fine_total = n_fine_burn + n_end[0] * factors[0]
    drawn = 0
    while drawn < n_fine_total and not all(rr["done"] for rr in R):
        n = min(chunk, n_fine_total - drawn)
        xi = noise_fn(n) * scale
        drawn += n
        for rr in R:
            if rr["done"]:
                continue
            m = rr["m"]
            dW = xi.reshape(-1, m).sum(axis=1) if m > 1 else xi
            pos = 0
            if rr["burn_left"] > 0:
                nb = min(rr["burn_left"], dW.shape[0])
                x, mn, ab = K.burnin_chunk(rr["x"], dW[:nb], rr["dt"], M0, x_floor, drift_on)
                rr["x"] = x
                rr["min_burn"] = min(rr["min_burn"], mn)
                rr["burn_left"] -= nb
                pos = nb
                if ab:
                    rr["burn_absorbed"] = 1
                    rr["done"] = True
                    continue
            if pos < dW.shape[0]:
                x, k, fin = K.main_chunk(rr["x"], rr["k"], rr["n_end"], dW[pos:], rr["dt"],
                                         M0, r, x_floor, drift_on, x_esc, rr["n_hold"],
                                         rr["st"], rr["active"], rr["diag"])
                rr["x"], rr["k"] = x, k
                if fin:
                    rr["done"] = True
    return R


def label_rows(raw, M0, r, sigma, x_esc, hold, T_end, meta):
    """Uebersetzt ein Roh-Ergebnis in eine Zeile pro Label-Kandidat."""
    dt = raw["dt"]
    T_bif = M0 / r if r > 0 else None
    rows = []
    absorb = int(raw["diag"][0])
    sep = int(raw["diag"][1])
    for i, (xe, h) in enumerate(zip(x_esc, hold)):
        st = raw["st"][i]
        valid = raw["burn_absorbed"] == 0 and raw["min_burn"] > xe
        row = dict(meta)
        row.update(M0=M0, r=r, sigma=sigma, dt=dt, X_escape=xe, dT_hold=h, T_end=T_end,
                   T_bif=T_bif if T_bif is not None else "",
                   burnin_discard=int(not valid))
        if not valid:
            row.update(status="DISCARD_BURNIN")
            rows.append(row)
            continue
        tip, conf, cand = int(st[K.C_TIP]), int(st[K.C_CONF]), int(st[K.C_CAND])
        if tip >= 0:
            status = "EVENT"
        elif cand >= 0:
            status = "Z1"
        else:
            status = "Z2"
        row.update(status=status, n_rejected_candidates=int(st[K.C_NREJ]),
                   absorbed=int(absorb >= 0), T_absorb=absorb * dt if absorb >= 0 else "",
                   T_sep=sep * dt if sep >= 0 else "")
        if status == "EVENT":
            T_tip, T_conf = tip * dt, conf * dt
            M_tip = M0 - r * T_tip
            if M_tip > 0:
                below = "True" if xe < -math.sqrt(M_tip) else "False"
            else:
                below = NOT_APPLICABLE
            u = "U1" if (T_bif is not None and T_tip >= T_bif) else "U2"
            row.update(T_tip=T_tip, T_confirm=T_conf,
                       Z3_absorbed_before_hold=int(st[K.C_ABH]),
                       Flag_Return_After_Confirm=int(st[K.C_RET]),
                       Flag_Below_Separatrix_At_Tip=below, U_class=u,
                       Delta=(T_tip - T_bif) if T_bif is not None else "")
        elif status == "Z1":
            row.update(T_cand_open=cand * dt)
        rows.append(row)
    return rows
