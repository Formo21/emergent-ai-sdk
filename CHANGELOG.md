# Changelog — Emergent AI Core (`emergent_ai_gfit`)

All notable releases of **Emergent AI Core** (Engine-Agnostic Native Adaptive AI SDK) are documented in this file.  
Format follows [Semantic Versioning](https://semver.org/).

> **Lead Author:** Gabriel Oscar Casco (`omegavirtualmachine@gmail.com`)  
> *Independent Scientific Researcher, Formosa, Argentina*

---

## [7.0.0] — 2026-12-03 (`v11.0-core-v700`)
### Added
- **Layer 5 — Exact CDCL SAT, Bitmask CSP & Deep Alpha-Beta / PVS Search (`sat_csp_solver.rs`, `alphabeta_search.rs`):**
  - `gfit_sat_solve`: Pure-Rust CDCL SAT solver (Two-Watched Literals, 1-UIP conflict analysis, VSIDS + phase saving, Luby restarts, $\Phi_{256}$ nogood hashing). Verified on `3-SAT` (`SAT`) and `PHP(3,2)` (`UNSAT` in 2 conflicts).
  - `gfit_csp_solve_sudoku`: Bitmask CSP grid solver ($4\times 4, 9\times 9, 16\times 16$) with Naked/Hidden Singles propagation, MRV branching & $\Phi_{256}$ nogoods. Solves **90/90** `huggingface:sapientinc/sudoku-extreme` puzzles (**100.0% Fácil, 100.0% Medio, 100.0% Extremo** in `107.78 ms` total vs `16.7%` baseline).
  - `gfit_alphabeta_decide` & `gfit_chess_best_move`: Iterative Deepening Principal Variation Search (PVS) + Quiescence Search + incremental $\Phi_{256}$ Zobrist Transposition Table + Null-Move Pruning + Late Move Reductions (LMR) + Check Extensions. Boosts `huggingface:Lichess/chess-puzzles` (`depth=6`) to **100.0% Fácil (`745 ms`), 100.0% / 96.7% Medio (`1.22 s`), 63.3%–66.7% / 53.3%–56.7% Difícil `Elo > 1900` (`1.73 s`)**.
- **v7.0 Subgoal Landmark Planner, Cross-Domain Transfer & Native XAI:**
  - `gfit_macro_subgoal_hint`: BFS landmark discovery over the learned acyclic transition graph (`trans_next` / `v_macro`).
  - `gfit_transfer_structural_prior`: Cross-domain channel alignment by `(channel_roles, causal_score)` for few-shot transfer across differing `obs_dim`.
  - `gfit_explain_last_decision`: Zero-dependency JSON XAI telemetry of context, action, TD/macro value, and top-3 causal channels.
- **Roadmap:** Added [`docs/IAE_EVOLUTION_MASTER_ROADMAP_V7.md`](docs/IAE_EVOLUTION_MASTER_ROADMAP_V7.md).

---

## [6.5.0] — 2026-11-27 (`v11.0-core-v650`)
### Added
- **Affine 2nd-Order Regularized RLS Jacobian (`delta_x = b_ctx + J_ctx * u`):** Separates steady autonomous physical drift (gravity, wind, thermal inertia) from clean actuator gain (`j_bias_global` + `j_bias_ctx`).
  - Real Gymnasium `Pendulum-v1`: improved from `-1461.2` (`v6.0`) to **`-1050.7` mean / `-815.7` best** (beating random `-1292.9` in 30 episodes with 0% hardcoded torque).
  - Zero-Harness Bench 2 (live 2-DOF axis inversion + 50% actuator damage): accelerated recovery from `68` steps (`v5.7.1`) → `45` steps (`v6.0`) → **`11` steps** (`post_dist = 0.0084`, 673× better than frozen).
- **Hierarchical Acyclic Macro-Horizon Topological Bellman Graph (`T=20..128`):**
  - New C99 / C# / Python APIs: `gfit_set_macro_horizon`, `gfit_macro_graph_edges`, and `rolloutHorizon` extended to `1..128`.
  - Acyclic inter-context edge filtering (`ctx != prev_ctx`) lifts 50-step delayed-reward corridors from `0%` (`T=3` / `T=16 Beam`) to **`30` goals / `100%` last-10 success**.
- **True Bare-Metal `#![no_std]` Zero-Alloc MCU Crate (`embedded_nostd/`):**
  - `< 32 KB` static RAM footprint (`f32` FPU-friendly, `0 alloc`, `0 libm`) for ESP32-S3, STM32H7, RP2040, and ARM Cortex-M4F/M7F (`3/3` tests PASS).
- **Real WebAssembly Browser Binaries (`246.3 KB`):**
  - Standalone `emergent_ai_gfit.wasm` (`pro`) and `emergent_ai_gfit_licensed.wasm` (`licensed`) + `emergent_ai_wasm.js` ES6 wrapper + interactive `demo_browser.html` + `test_wasm_node.mjs` (`100% PASS`).
- **Engine-Agnostic Multi-Platform Adapters & CI Matrix:**
  - Unreal Engine 5 C++ (`sdk_universal/unreal/`), Godot 4 GDExtension (`sdk_universal/godot/`), Embedded/Robotics C99 (`sdk_universal/embedded_robotics/`), and GitHub Actions CI matrix (`.github/workflows/build_multiplatform_release.yml`) for Windows, Linux, macOS (ARM64 + x64), Android ARM64, WebAssembly, and Cortex-M4F/M7F.
- **Official Offline Ed25519 Licensing Manual:** `docs/OFFLINE_ED25519_LICENSING_MANUAL.md`.
- **GFIT-SINDy v2 Scientific Law & ODE Discovery Engine (`POST /discover`, `POST /discover/ode`, `gfit_discover_law`, `gfit_discover_ode`):**
  - N-variable Buckingham-$\Pi$ exact dimensional filter, Log-Space fractional power-law discovery (`T = a^3/2`, `BMR ~ M^3/4`, `P = 5.6704e-8*A*T^4`), OMP + STLSQ Pareto Front with 80/20 held-out validation, and ODE recovery from raw time series (`d^2theta/dt^2 = -9.80*sin(theta) - 0.5*dtheta/dt`, `dx/dt = 3/2*x - x*y`).
  - Guide: `docs/SYMBOLIC_DISCOVERY_V2_GUIDE.md`, verification script: `sdk_universal/python/test_symbolic_discovery_v2.py`.

### Verified Metrics (`v6.5.0`)
- 1,000-agent multi-core batch: **`706,255 dec/s` (`1.416 µs/agent`)**.
- Unity Package Static Anti-RE Audit: **`347.0 KB` | Entropy `6.342 bits/byte` | `Sensitive Leaks = 0`**.

---

## [6.0.0] — 2026-11-27
### Added
- Dynamic scaling up to **256 sensors** + **1,024 contexts** + Online Welford z-score auto-normalization + **Online Causal Channel Relevance Filtering** (isolates 2 true signals out of 256 channels with 254 pure-noise distractors: `2.34×` better than random in `216 ms`).
- **Declarative Sensor Schema** (`gfit_define_channel`, `gfit_channel_relevance`).
- **Uncertainty-Aware Long-Horizon Beam Search (`T=1..20, B=1..8`)** + gradient-free TD state value `v_ctx` (`100%` goal rate on 10-step delayed corridors).
- **64 Continuous Contexts** + Native Layer 3 ↔ Layer 2 Geodesic 2-DOF Bridge (`gfit_spatial_decide_continuous_2d`).
- **Offline Asymmetric Ed25519 Cryptographic Licensing (RFC 8032):** zero-dependency Rust verifier (`ed25519_verify.rs`, `license.rs`), `GFIT-LIC-V1-...` keys, `LITE/PRO/STUDIO/OEM` tiers, expiry & optional `HWID` binding, instant offline deactivation.
- **Universal C99 Header (`emergent_ai_gfit.h`)**, declarative **Python SDK (`emergent_ai_sdk.py`)**, and unified **Unity C# SDK** update (`GfitNative.cs`, `GfitEmergentAgent.cs`, Editor tools).

---

## [5.7.1] — Previous Certified Baseline
- Certified 12-scenario `Highway-Env` sensor fusion (`gfit_sensor_lidar_360_vel_heading_encode`, `gfit_sensor_rgb_ego_vision`, `gfit_set_rollback_mode`), bit-exact `verify_v54_invariants.py` parity (`CartPole` invert `495.0`, `OpenSpiel-catch` `+1.00`, `MountainCar Q2` `-122.2`).

---

## [4.1.0] — Initial Unity Asset Store Package Release
- Discrete, 6-DOF Continuous & Hybrid control, 3D spatial BFS & Key/Door POI solver, multi-core batch inference, squad merge, live ES/EN chat directives, `.gmem` persistence.
