# Changelog — Emergent AI Core (Unity Package)

## [6.5.0] — 2026-11-27
- **New:** Affine 2nd-Order RLS Jacobian (`delta_x = b_ctx + J_ctx * u`) separating physical drift (gravity/wind/inertia) from actuator gain — recovers from live 2-DOF axis inversion + 50% damage in `11` steps.
- **New:** Acyclic Macro-Horizon Topological Bellman Graph (`macroHorizon`, `rolloutHorizon` up to `128`, `gfit_set_macro_horizon`, `gfit_macro_graph_edges`) for `T=20..128` delayed-reward planning.
- **New:** Dynamic scaling up to **256 sensors** + **1,024 contexts**, Online Welford z-score auto-normalization, and Causal Channel Noise Filtering (`GfitChannelSpec` / `DefineChannel` / `GetChannelRelevance`).
- **New:** Long-Horizon Beam Search (`T=1..20`, `beamWidth = 1..8`) + gradient-free TD state value.
- **New:** Native Layer 3 ↔ Layer 2 Geodesic 2-DOF Controller (`SpatialDecideContinuous2D`) and Zero-Alloc Sensor Pack (`EncodeLidar360Heading`, `EncodeRgbEgoVision`, `EncodeImuLocal`).
- **New:** Offline Asymmetric Ed25519 Licensing (`ActivateLicense`, `DeactivateLicense`, `GetHostHwid`, `GFIT-LIC-V1-...`, zero internet required).
- **Improved:** Multi-core swarm batch throughput (`~706,000 decisions/sec`, `1.42 µs/agent`) and `.gmem` v6 persistence (backward compatible with v5).
- **Updated:** Unity Editor Inspector (`GfitAgentEditor`), Telemetry Monitor (`GfitTelemetryWindow`), User Manual, and 6-Genre Integration Tutorials synced to `v6.5.0`.

## [4.1.0] — Initial Release
- Native Rust core (`emergent_ai_gfit.dll`), 2D/3D/6-DOF discrete & hybrid control, 3D Key-Door spatial navigation, multi-core batch manager, squad memory merge, and live ES/EN chat directives.
