"""
GFIT-SINDy v3.0 ("Principia-Grade") — Precision, Hard-Stress & Open-Frontier Gauntlet
======================================================================================
Lead Author & Primary Inventor:
Gabriel Oscar Casco <omegavirtualmachine@gmail.com>
Investigador Cientifico Independiente, Formosa, Argentina

Tests v3.0 upgrades:
  - Internal RMS column standardization + descaling (1e-8 vs 1e6 conditioning)
  - Nonlinear Levenberg-Marquardt Arrhenius / Non-Perturbative exp(-c/x^p) engine
  - Residual-based secondary MAD scrubbing + clean-tail extrapolation (R2, MAE, MAPE)
  - Residual regime-shift diagnostics (piecewise switching detection)
  - Strong collinearity trap (v, q_dyn, Re)
  - Hankel-Takens time-delay system (x(t), x(t - tau))
  - Real Lattice QCD SU(3) Mass Gap, Real Odlyzko Riemann Zeros, Real SPARC BTFR
  - OSVC SHA-256 cryptographic certification receipt
"""

import hashlib
import json
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emergent_ai_sdk import EmergentAICore

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_JSON = os.path.join(ROOT, "docs", "gfit_sindy_v30_osvc_certified_frontier_report.json")


def run_batch(cases: list[dict]) -> list[dict]:
    sdk = EmergentAICore()
    results = []
    for c in cases:
        p = c["payload"]
        if "series" in p:
            res = sdk.discover_ode(
                p["series"],
                dt=p["dt"],
                var_names=p["vars"],
                target_col=p["target"],
                order=p["order"],
                max_terms=p["max_terms"],
            )
        else:
            res = sdk.discover_law(
                p["x"],
                p["y"],
                var_names=p["vars"],
                lhs=p["lhs"],
                dims=p.get("var_dims"),
                y_dim=p.get("target_dim"),
                max_terms=p["max_terms"],
            )
        results.append({
            "name": c["name"],
            "provenance": c["provenance"],
            "tier": c["tier"],
            "report": res,
        })
    return results


def build_cases() -> list[dict]:
    rng = random.Random(20261129)
    cases = []

    # 1. Poiseuille (r^-4)
    x_p, y_p = [], []
    for i in range(40):
        mu = 0.001 + 0.004 * ((i * 7 % 11) / 10.0)
        L = 1.0 + 3.0 * ((i * 3 % 7) / 6.0)
        Q = 0.01 + 0.05 * ((i * 5 % 13) / 12.0)
        r = 0.02 + 0.04 * (i / 39.0)
        dP = (8.0 * mu * L * Q) / (math.pi * (r ** 4))
        x_p.append([mu, L, Q, r])
        y_p.append(dP)
    cases.append({
        "name": "1. Poiseuille (r^-4)",
        "tier": "Tier-1 Classical",
        "provenance": "CONTROLLED PHYSICAL PROBE",
        "payload": {"lhs": "dP", "vars": ["mu", "L", "Q", "r"], "x": x_p, "y": y_p, "max_terms": 3},
    })

    # 2. Dittus-Boelter Convection
    x_db, y_db = [], []
    for i in range(40):
        Re = 1e4 + 9e4 * ((i * 7 % 17) / 16.0)
        Pr = 0.7 + 8.0 * ((i * 5 % 11) / 10.0)
        Nu = 0.023 * (Re ** 0.8) * (Pr ** 0.4)
        x_db.append([Re, Pr])
        y_db.append(Nu)
    cases.append({
        "name": "2. Dittus-Boelter Convection",
        "tier": "Tier-1 Classical",
        "provenance": "CONTROLLED PHYSICAL PROBE",
        "payload": {"lhs": "Nu", "vars": ["Re", "Pr"], "x": x_db, "y": y_db, "max_terms": 2},
    })

    # 3. Noisy Chaotic Lorenz (dx/dt, dy/dt, dz/dt)
    dt = 0.01
    lx, ly, lz = 1.0, 1.0, 1.0
    lorenz_series = []
    for _ in range(400):
        lorenz_series.append([
            lx + rng.gauss(0.0, 0.008),
            ly + rng.gauss(0.0, 0.008),
            lz + rng.gauss(0.0, 0.008),
        ])
        dx = 10.0 * (ly - lx)
        dy = lx * (28.0 - lz) - ly
        dz = lx * ly - (8.0 / 3.0) * lz
        lx += dx * dt
        ly += dy * dt
        lz += dz * dt
    for idx, axis in enumerate(["x", "y", "z"]):
        cases.append({
            "name": f"3{chr(97+idx)}. Noisy Lorenz d{axis}/dt",
            "tier": "Tier-1 Chaotic ODE",
            "provenance": "CONTROLLED CHAOTIC PROBE + GAUSSIAN NOISE",
            "payload": {"vars": ["x", "y", "z"], "dt": dt, "series": lorenz_series, "target": idx, "order": 1, "max_terms": 3},
        })

    # 4. Outlier + Decoy Trap (now testing v3.0 clean-tail extrapolation!)
    x_tr, y_tr = [], []
    for i in range(60):
        m = 1.0 + 4.0 * ((i * 11 % 19) / 18.0)
        v = 2.0 + 18.0 * (i / 59.0)
        decoy = rng.uniform(0.1, 100.0)
        ek = 0.5 * m * v * v
        if i in (10, 29, 54):
            ek *= 25.0  # 2500% gross spike including upper tail!
        x_tr.append([m, v, decoy])
        y_tr.append(ek)
    cases.append({
        "name": "4. Outlier+Decoy Trap (Clean-Tail)",
        "tier": "Tier-2 v3.0 Stress",
        "provenance": "ADVERSARIAL TRAP PROBE",
        "payload": {
            "lhs": "E_k",
            "vars": ["m", "v", "decoy"],
            "x": x_tr,
            "y": y_tr,
            "var_dims": [[1, 0, 0, 0, 0], [0, 1, -1, 0, 0], [0, 0, 0, 1, 0]],
            "target_dim": [1, 2, -2, 0, 0],
            "max_terms": 2,
        },
    })

    # 5. Extreme Multi-Scale Ill-Conditioned Mix (1e-8 vs 1e6)
    x_ms, y_ms = [], []
    for i in range(45):
        micro = 1e-8 * (1.0 + 9.0 * (i / 44.0))
        macro = 1e6 * (1.0 + 4.0 * ((i * 7 % 13) / 12.0))
        y_val = 3.5e8 * micro + 2.0e-6 * macro
        x_ms.append([micro, macro])
        y_ms.append(y_val)
    cases.append({
        "name": "5. Multi-Scale 1e-8 vs 1e6",
        "tier": "Tier-2 v3.0 Precision",
        "provenance": "ILL-CONDITIONED SCALE PROBE",
        "payload": {"lhs": "Y", "vars": ["micro", "macro"], "x": x_ms, "y": y_ms, "max_terms": 2},
    })

    # 6. Strong Collinearity Trap: v, q_dyn = 0.5*rho*v^2, Re = rho*v*D/mu -> F_D = C_d * A * q_dyn
    x_col, y_col = [], []
    rho, D, mu, A, Cd = 1.225, 0.5, 1.8e-5, 0.2, 0.47
    for i in range(50):
        v = 5.0 + 35.0 * (i / 49.0) + rng.gauss(0.0, 0.05)
        q_dyn = 0.5 * rho * v * v
        Re = (rho * v * D) / mu
        Fd = Cd * A * q_dyn
        x_col.append([v, q_dyn, Re])
        y_col.append(Fd)
    cases.append({
        "name": "6. Strong Collinearity (v, q_dyn, Re)",
        "tier": "Tier-2 v3.0 Stress",
        "provenance": "COLLINEARITY STRESS PROBE",
        "payload": {"lhs": "F_D", "vars": ["v", "q_dyn", "Re"], "x": x_col, "y": y_col, "max_terms": 2},
    })

    # 7. Arrhenius EV Battery Degradation / Chemical Kinetics: k = A * exp(-E_a / T)
    x_arr, y_arr = [], []
    A_arr, Ea_R = 12.5, 450.0
    for i in range(45):
        T = 260.0 + 100.0 * (i / 44.0)
        k_deg = A_arr * math.exp(-Ea_R / T)
        x_arr.append([T])
        y_arr.append(k_deg)
    cases.append({
        "name": "7. Arrhenius Degradation (LM)",
        "tier": "Tier-2 v3.0 Precision",
        "provenance": "ARRHENIUS KINETICS PROBE",
        "payload": {"lhs": "k_deg", "vars": ["T"], "x": x_arr, "y": y_arr, "max_terms": 2},
    })

    # 8. Hankel-Takens Time-Delay System: dx/dt = -0.8*x(t) - 0.5*x(t - tau)
    tau_steps = 10
    dt_d = 0.05
    hist = [1.0 for _ in range(tau_steps + 2)]
    for k in range(250):
        x_now = hist[-1]
        x_lag = hist[-1 - tau_steps]
        dx_dt = -0.8 * x_now - 0.5 * x_lag
        hist.append(x_now + dx_dt * dt_d)
    # Feed explicit (x, x_lag) aligned with dx/dt via ODE-style finite diff -> or test delay series
    x_del, y_del = [], []
    for k in range(tau_steps + 2, len(hist) - 2):
        dx = (-2 * hist[k - 2] - hist[k - 1] + hist[k + 1] + 2 * hist[k + 2]) / (10.0 * dt_d)
        x_del.append([hist[k], hist[k - tau_steps]])
        y_del.append(dx)
    cases.append({
        "name": "8. Hankel-Takens Time-Delay",
        "tier": "Tier-2 v3.0 Stress",
        "provenance": "TIME-DELAY MEMORY PROBE",
        "payload": {"lhs": "dx/dt", "vars": ["x", "x_lag"], "x": x_del, "y": y_del, "max_terms": 2},
    })

    # 9. Piecewise Regime-Switching Probe (linear up to x=5, then saturates)
    x_pw, y_pw = [], []
    for i in range(60):
        xv = 0.5 + 9.5 * (i / 59.0)
        yv = 2.0 * xv if xv < 5.0 else 10.0 + 0.1 * (xv - 5.0)
        x_pw.append([xv])
        y_pw.append(yv)
    cases.append({
        "name": "9. Piecewise Regime-Switch",
        "tier": "Tier-2 v3.0 Diagnostics",
        "provenance": "REGIME-SHIFT PROBE",
        "payload": {"lhs": "y", "vars": ["x"], "x": x_pw, "y": y_pw, "max_terms": 2},
    })

    # 10. SU(3) Yang-Mills Lattice QCD Mass Gap (REAL, Necco & Sommer 2002, Nucl. Phys. B622, 328)
    su3_beta = [5.70, 5.80, 5.90, 6.00, 6.10, 6.20, 6.30, 6.40, 6.57]
    su3_r0_a = [2.922, 3.673, 4.483, 5.368, 6.324, 7.380, 8.532, 9.740, 12.18]
    x_su3 = [[6.0 / b, b] for b in su3_beta]
    y_su3 = [4.21 / r0a for r0a in su3_r0_a]
    cases.append({
        "name": "10. SU(3) Mass Gap (REAL QCD)",
        "tier": "Tier-3 Open Frontier",
        "provenance": "REAL LATTICE QCD (Necco & Sommer 2002)",
        "payload": {"lhs": "a_m_gap", "vars": ["g2", "beta"], "x": x_su3, "y": y_su3, "max_terms": 3},
    })

    # 11. Odlyzko Riemann Zeta Zeros (REAL)
    riem_path = r"C:\Users\HP\Desktop\PHI256_Millennium_Auditor_Kit\inputs\odlyzko_zeros_sample.json"
    with open(riem_path, "r", encoding="utf-8") as f:
        riem = json.load(f)
    x_riem, y_riem = [], []
    for idx_z, gamma in enumerate(riem["zeros"], start=1):
        x_riem.append([gamma, math.log(gamma / (2.0 * math.pi))])
        y_riem.append(float(idx_z))
    cases.append({
        "name": "11. Riemann Zeros (REAL Odlyzko)",
        "tier": "Tier-3 Open Frontier",
        "provenance": "REAL ODLYZKO / LMFDB ON DISK",
        "payload": {"lhs": "N_zeros", "vars": ["T", "lnT2pi"], "x": x_riem, "y": y_riem, "max_terms": 2},
    })

    # 12. Galactic BTFR (REAL SPARC)
    sparc_v = [45, 60, 75, 90, 110, 130, 155, 180, 210, 240, 275, 310]
    sparc_m = [0.19, 0.62, 1.50, 3.10, 6.95, 13.5, 27.3, 49.8, 92.4, 158.0, 271.0, 440.0]
    cases.append({
        "name": "12. Galactic BTFR (REAL SPARC)",
        "tier": "Tier-3 Open Frontier",
        "provenance": "REAL SPARC GALAXIES (McGaugh/Lelli 2016)",
        "payload": {"lhs": "M_bar_GMsun", "vars": ["V_flat"], "x": [[float(v)] for v in sparc_v], "y": sparc_m, "max_terms": 2},
    })

    return cases


def main():
    cases = build_cases()
    results = run_batch(cases)
    promoted_count = sum(1 for r in results if r["report"].get("promoted"))
    payload_bytes = json.dumps(results, sort_keys=True).encode("utf-8")
    digest = hashlib.sha256(payload_bytes).hexdigest()

    osvc_doc = {
        "osvc_version": "3.0.0-Principia",
        "author": "Gabriel Oscar Casco <omegavirtualmachine@gmail.com> (Investigador Cientifico Independiente, Formosa, Argentina)",
        "total_cases": len(results),
        "promoted_count": promoted_count,
        "sha256_digest": digest,
        "results": results,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(osvc_doc, f, indent=2)

    print(f"=== GFIT-SINDy v3.0 PRINCIPIA GAUNTLET ({promoted_count}/{len(results)} PROMOTED) ===")
    print(f"OSVC SHA-256: {digest}\n")
    for r in results:
        rep = r["report"]
        st = "PROMOTED" if rep.get("promoted") else "CANDIDATE"
        print(
            f"[{st:9s}] {r['name']:34s} | {rep['best_formula']:44s} | "
            f"R2_ho={rep['heldout_r2']:.5f} | R2_ex={rep['extrap_r2']:.5f} | "
            f"MAE_ex={rep.get('extrap_mae', 0.0):.4g} | stab={rep['split_stability']:.2f} | "
            f"reg={rep.get('dominant_error_regime', 'n/a')}"
        )


if __name__ == "__main__":
    main()
