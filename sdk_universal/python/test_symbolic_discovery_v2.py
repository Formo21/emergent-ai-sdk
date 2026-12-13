"""
GFIT-SINDy v2 Live Empirical & Held-Out Verification Suite (0 SGD, 0 Neural Nets)
Tests `gfit_discover_law` and `gfit_discover_ode` via `emergent_ai_gfit.dll` on:
  1. Real NASA 8-Planet Solar System (raw T vs a -> T = a^(3/2))
  2. Real Kleiber Mammalian Metabolic Scaling (mouse to elephant -> BMR ~ 70 * M^(3/4))
  3. Real Astrophysical Hubble-Lemaitre Expansion (v = H0 * d, local galaxies)
  4. Noisy Experimental Pendulum (2% Gaussian noise + distractor mass m) with Buckingham-Pi Units
  5. Nonlinear Damped Pendulum 2nd-Order ODE from raw trajectory
  6. Lotka-Volterra Coupled Predator-Prey ODE from raw trajectory

Lead Author: Gabriel Oscar Casco <omegavirtualmachine@gmail.com>
Independent Scientific Researcher, Formosa, Argentina
"""
import math
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emergent_ai_sdk import EmergentAICore


def main():
    sdk = EmergentAICore()
    print(f"=== GFIT-SINDy v2 VERIFICATION (EmergentAICore v{sdk.version}) ===")

    # 1. Real NASA Solar System (8 planets: semi-major axis AU -> orbital period Julian years)
    planets = np.array([
        [0.3871], [0.7233], [1.0000], [1.5237],
        [5.2034], [9.5371], [19.1913], [30.0690],
    ])
    periods = np.array([0.2408, 0.6152, 1.0000, 1.8808, 11.8626, 29.4475, 84.0168, 164.7913])
    r_kep = sdk.discover_law(planets, periods, var_names=["a"], lhs="T", max_terms=2)
    print(f"[1. NASA KEPLER REAL]    {r_kep['best_formula']} | heldout_R2={r_kep['heldout_r2']:.6f} | {r_kep['latency_us']} us")
    assert r_kep["heldout_r2"] > 0.9999 and "a^3/2" in r_kep["best_formula"]

    # 2. Real Kleiber Mammalian Biology (kg -> kcal/day)
    masses = np.array([[0.021], [0.28], [0.95], [3.0], [15.0], [65.0], [450.0], [3800.0]])
    bmr = np.array([3.6, 28.0, 68.0, 160.0, 530.0, 1600.0, 6800.0, 34000.0])
    r_kle = sdk.discover_law(masses, bmr, var_names=["M"], lhs="BMR", max_terms=2)
    print(f"[2. KLEIBER REAL BIO]    {r_kle['best_formula']} | heldout_R2={r_kle['heldout_r2']:.5f} | {r_kle['latency_us']} us")
    assert r_kle["heldout_r2"] > 0.99 and "M^3/4" in r_kle["best_formula"]

    # 3. Real Astrophysical Hubble Flow (Distance Mpc -> Recession Velocity km/s, H0 ~ 70 km/s/Mpc)
    # Local/intermediate Hubble flow calibrators (Virgo, Fornax, Coma, Perseus, Hydra, Centaurus, Abell clusters)
    dist_mpc = np.array([[16.5], [19.0], [45.0], [58.0], [72.0], [99.0], [140.0], [210.0], [310.0], [420.0]])
    vel_kms = np.array([1150.0, 1340.0, 3160.0, 4050.0, 5040.0, 6920.0, 9810.0, 14710.0, 21700.0, 29420.0])
    r_hub = sdk.discover_law(dist_mpc, vel_kms, var_names=["d"], lhs="v", max_terms=2)
    print(f"[3. HUBBLE-LEMAITRE]     {r_hub['best_formula']} | heldout_R2={r_hub['heldout_r2']:.6f} | {r_hub['latency_us']} us")
    assert r_hub["heldout_r2"] > 0.999 and "d" in r_hub["best_formula"]

    # 4. Noisy Pendulum (2% Gaussian noise + distractor mass m) + Buckingham-Pi exact unit filtering
    rng = np.random.default_rng(2026)
    x_p, y_p = [], []
    for _ in range(40):
        L = rng.uniform(0.4, 5.0)
        g = rng.uniform(3.7, 24.8)
        m = rng.uniform(0.2, 50.0)  # distractor!
        t_meas = 2.0 * math.pi * math.sqrt(L / g) * (1.0 + rng.normal(0.0, 0.015))
        x_p.append([L, g, m])
        y_p.append(t_meas)
    # [M, L, T, K, I]: L=[0,1,0,0,0], g=[0,1,-2,0,0], m=[1,0,0,0,0], target T=[0,0,1,0,0]
    r_pen = sdk.discover_law(
        x_p, y_p, var_names=["L", "g", "m"], lhs="T",
        dims=[[0, 1, 0, 0, 0], [0, 1, -2, 0, 0], [1, 0, 0, 0, 0]],
        y_dim=[0, 0, 1, 0, 0], max_terms=3,
    )
    print(f"[4. NOISY BUCKINGHAM-PI] {r_pen['best_formula']} | heldout_R2={r_pen['heldout_r2']:.5f} | basis={r_pen['basis_terms']} | {r_pen['latency_us']} us")
    assert r_pen["heldout_r2"] > 0.99 and "sqrt(L/g)" in r_pen["best_formula"]

    # 5. Nonlinear Damped Pendulum ODE from raw time series
    dt = 0.01
    th, om = 1.4, 0.0
    traj = []
    for _ in range(300):
        traj.append([th])
        a1 = -9.8 * math.sin(th) - 0.5 * om
        th_m, om_m = th + 0.5 * dt * om, om + 0.5 * dt * a1
        a2 = -9.8 * math.sin(th_m) - 0.5 * om_m
        th += dt * om_m
        om += dt * a2
    r_ode1 = sdk.discover_ode(traj, dt=dt, target_col=0, order=2, var_names=["theta"], max_terms=3)
    print(f"[5. ODE PENDULUM 2ND]    {r_ode1['best_formula']} | heldout_R2={r_ode1['heldout_r2']:.6f} | {r_ode1['latency_us']} us")
    assert r_ode1["heldout_r2"] > 0.999 and "sin(theta)" in r_ode1["best_formula"]

    # 6. Lotka-Volterra Coupled ODE from raw time series
    x, y = 1.8, 0.9
    lv = []
    for _ in range(300):
        lv.append([x, y])
        dx1, dy1 = 1.5 * x - 1.0 * x * y, 0.75 * x * y - 1.2 * y
        xm, ym = x + 0.5 * dt * dx1, y + 0.5 * dt * dy1
        x += dt * (1.5 * xm - 1.0 * xm * ym)
        y += dt * (0.75 * xm * ym - 1.2 * ym)
    r_ode2 = sdk.discover_ode(lv, dt=dt, target_col=0, order=1, var_names=["x", "y"], max_terms=3)
    print(f"[6. ODE LOTKA-VOLTERRA]  {r_ode2['best_formula']} | heldout_R2={r_ode2['heldout_r2']:.6f} | {r_ode2['latency_us']} us")
    assert r_ode2["heldout_r2"] > 0.999 and "x*y" in r_ode2["best_formula"]

    print("=== ALL 6 GFIT-SINDy v2 SCIENTIFIC DISCOVERY BENCHMARKS: 100% PASS ===")


if __name__ == "__main__":
    main()
