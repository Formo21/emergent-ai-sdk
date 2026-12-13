# Emergent AI Core v6.5 — Unity Native SDK

> **Author:** Gabriel Oscar Casco (`omegavirtualmachine@gmail.com`) — Independent Researcher, Formosa, Argentina

## Overview
**Emergent AI Core v6.5** is a lightweight (~347 KB), zero-dependency native Rust adaptive AI plugin for Unity (2D, 3D & 6-DOF) that learns directly on the CPU in microseconds (~1.42 µs/agent) — **zero Python, zero PyTorch, zero GPU, zero pre-training**.

## 5-Minute Quickstart
1. Import `Assets/EmergentAICore/` into your Unity project (Unity 2021.3 LTS / 2022.3 LTS / Unity 6).
2. Verify `Assets/EmergentAICore/Plugins/x86_64/emergent_ai_gfit.dll` is enabled for **Windows x86_64** in the Unity Inspector.
3. Attach `GfitEmergentAgent` to any GameObject (NPC, Enemy, Vehicle, Drone, or Spaceship) and configure `observationDimensions` (`1..256`), `rolloutHorizon` (`1..128`), `macroHorizon`, and optional `channelSchema`.
4. Optional: Paste an offline Ed25519 license key (`GFIT-LIC-V1-...`) in `offlineLicenseKey` if using the `licensed` binary build (zero internet required).
5. Open **Window > Emergent AI Core > Telemetry Monitor** during Play Mode to watch live World-Model convergence (`RMSE`), active contexts (`/1024`), explored 3D cells, and Champion consolidation.

## Core v6.0 API Summary
- **Declarative Schema & Auto-Norm:** `DefineChannel(idx, role, min, max)`, `GetChannelRelevance(outScores)`, Welford z-score & Causal Channel Filtering up to **256 sensors**.
- **Discrete & Long-Horizon Beam Search:** `DecideDiscrete(obs, goalWeights)`, `ObserveDiscrete(deltaObs)`, `Reinforce(rewardDelta)`, `EndEpisode(score)`, `rolloutHorizon` (`1..20`), `beamWidth` (`1..8`).
- **Continuous 6-DOF, Hybrid & Geodesic 2-DOF:** `DecideContinuous(...)`, `SpatialDecideContinuous2D(...)`, `DecideHybrid(...)`, `ObserveContinuous(...)`.
- **Multi-Core Swarm Batch:** `GfitSwarmBatchManager.DecideAllParallel(...)` (`~688,000` decisions/sec across CPU cores).
- **3D Spatial Memory & Key/Door Backtracking:** `RecordPosition3D(pos)`, `RegisterPoi3D(...)`, `SetInventoryMask(mask)`, `QueryNavigation3D(pos, out navMode)`.
- **Native Sensor Pack:** `EncodeLidar360Heading(...)`, `EncodeRgbEgoVision(...)`, `EncodeImuLocal(...)`.
- **Offline Ed25519 Licensing:** `ActivateLicense(key)`, `DeactivateLicense()`, `GetLicenseStatus(...)`, `GetHostHwid()`.
- **Squad Sync & Persistence:** `MergeAllyKnowledge(ally, blendAlpha)`, `SaveBrain()`, `LoadBrain()` (`.gmem` v6).
