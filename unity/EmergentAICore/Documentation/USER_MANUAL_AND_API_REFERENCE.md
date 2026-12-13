# Emergent AI Core v6.5 — User Manual & C# API Reference

> **Publisher / Author:** Gabriel Oscar Casco (`omegavirtualmachine@gmail.com`)  
> *Independent Researcher, Formosa, Argentina*

---

## 1. Welcome to Emergent AI Core v6.5
**Emergent AI Core v6.5** is a native, engine-agnostic, zero-training adaptive AI runtime (Unity 2D/3D/6-DOF, Unreal Engine 5, Godot 4, C/C++, Python, WebAssembly `.wasm`, and bare-metal `#![no_std]` MCUs). Unlike static Behavior Trees or heavy Python/GPU reinforcement learning frameworks, Emergent AI Core runs directly on the CPU in **~1.42 µs/agent** (~706,000 decisions/sec on multi-core batching), learning your game's mechanics, controls, and spatial layout live during gameplay.

### What's New in v6.5
- **256 Dynamic Sensors + 1,024 Contexts:** Dynamically heap-allocated per-channel state (`1..256` sensors) with automatic online Welford z-score normalization and **Causal Channel Filtering** (automatically ignores 99% pure-noise distractor channels!).
- **Declarative Sensor Schema (`GfitChannelSpec` / `DefineChannel`):** Declare sensor roles (`CostMinimize`, `ClearanceMaximize`, `ProgressMaximize`, `AngleRad`, `ContextOnly`, `GearSign`) directly in the Unity Inspector without manual bitmasks.
- **Long-Horizon Beam Search (`T=1..20, beam=1..8`) + Hierarchical Macro-Option Topological Graph (`T=20..128`):** Plans multi-step delayed-reward maneuvers across temporary local barriers with gradient-free TD values and exact Bellman topological graph propagation (`macroHorizon` / `gfit_set_macro_horizon`).
- **Affine 2nd-Order RLS Jacobian (`delta_x = b_ctx + J_ctx * u`) + Layer 3 ↔ Layer 2 Bridge (`SpatialDecideContinuous2D`):** Separates autonomous physical drift (gravity, wind, inertia) from actuator gain — recovers from live 2-DOF axis inversion + 50% motor damage in ~11 steps and swings up underactuated pendulums with 0% hardcoded torque.
- **Native Zero-Alloc Sensor Pack:** Built-in heading-rotated 360° LiDAR + velocity (`EncodeLidar360Heading`), ego-aligned RGB corridor vision (`EncodeRgbEgoVision`), and body-frame IMU (`EncodeImuLocal`).
- **Offline Asymmetric Ed25519 Licensing:** Built-in zero-internet cryptographic license activation/deactivation (`ActivateLicense`, `DeactivateLicense`, `GetHostHwid`) supporting `LITE`, `PRO`, `STUDIO`, and `OEM` tiers (`GFIT-LIC-V1-...`).
- **Cross-Session `.gmem` v6 Persistence:** Backward-compatible v5/v6 binary serialization preserving all 256 channels, Welford stats, TD values, and Beam Search settings in `< 1 ms`.

---

## 2. Installation & Platform Setup
1. Import `EmergentAICore` via the Unity Package Manager into your project (Unity `2021.3 LTS`, `2022.3 LTS`, or `Unity 6`).
2. Select `Assets/EmergentAICore/Plugins/x86_64/emergent_ai_gfit.dll` in the Project window and verify:
   - **Select platforms for plugin:** `Windows` (`x86_64`) enabled.
3. Optional: If using the `licensed` distribution DLL, paste your `GFIT-LIC-V1-...` offline license key into `GfitEmergentAgent.offlineLicenseKey` or call `GfitEmergentAgent.ActivateLicense(key)` once at startup (zero internet required).
4. Open **Window > Emergent AI Core > Telemetry Monitor** to inspect live adaptation metrics, active contexts, Beam Search settings, and license tier during Play Mode.

---

## 3. Core Components

### `GfitEmergentAgent` (`Runtime/GfitEmergentAgent.cs`)
Attach to any `GameObject` (NPC, Enemy, Companion, Vehicle, Drone, or Spaceship).

| Inspector Property | Description |
| :--- | :--- |
| `observationDimensions` | Number of numeric sensor inputs (`1..256` in Pro/Studio/OEM, `1..6` in Lite). |
| `discreteActionCount` | Number of discrete actions (`2..32` in Pro, `2..8` in Lite). |
| `personalityProfile` | Optional `GfitPersonalityProfile` ScriptableObject preset. |
| `riskSensitivity` | Higher values create cautious/defensive behavior; lower values create aggressive risk-takers. |
| `curiosity` | Controls early exploration drive before settling into optimal exploitation. |
| `memoryTraceDecay` | Multi-step credit assignment decay (`0.0..0.98`, recommended `0.75`). |
| `quantMode` | State discretization mode: `0`=Sign, `1`=Quantile, `2`=Adaptive Q2 *(Recommended)*, `3`=Online Voronoi. |
| `rolloutHorizon` | Planning lookahead steps (`1..128`; default `3`, `8..20` Beam Search, `21..128` auto-enables Macro-Option Graph). |
| `beamWidth` | Beam width (`1`=fast short rollout, `2..8`=long-horizon Beam Search + TD value). |
| `macroHorizon` | Enables v6.5 Hierarchical Macro-Option Topological Bellman Graph (`T=20..100+` hops, Pro tier). |
| `rollbackMode` | `0`=standard champion, `1`=episodic rollback guard. |
| `channelSchema` | Optional array of `GfitChannelSpec` defining each sensor's semantic role & bounds. |
| `offlineLicenseKey` | Optional offline Ed25519 key (`GFIT-LIC-V1-...`) activated automatically in `Awake()`. |
| `spatialCellSize` | Voxel/grid size (in Unity meters) for 3D spatial exploration. |
| `autoLoadBrain` | Automatically loads `brainFileName` from `Application.persistentDataPath` on `Awake()`. |

---

## 4. Complete C# Public API Reference

### Lifecycle, Schema & Offline Licensing
- `void InitializeBrain()` — Creates or resets the native brain to *tabula rasa* and applies config & schema.
- `void ApplyConfiguration()` — Applies live Inspector changes (`riskSensitivity`, `quantMode`, `rolloutHorizon`, `beamWidth`, `rollbackMode`).
- `void DefineChannel(int index, GfitChannelRole role, double minVal = 0, double maxVal = 0)` — Declares channel semantics; leave `minVal >= maxVal` to activate online Welford z-score auto-normalization.
- `int GetChannelRelevance(double[] outScores)` — Exports discovered online causal relevance per sensor channel.
- `void SetObservationBounds(double[] minValues, double[] maxValues)` — Sets explicit static normalization bounds.
- `void SetLegalActionMask(ulong validMask)` — Bit `i = 1` allows action `i`; disables unavailable actions.
- `void SetDeterministicSeed(ulong seed)` — Enables reproducible behavior for replays and QA.
- `static int ActivateLicense(string key)` / `DeactivateLicense()` / `GetHostHwid()` — Offline Ed25519 license management (`0` internet calls).

### Discrete Control & Long-Horizon Planning
- `int DecideDiscrete(double[] obs, double[] goalWeights)` — Returns optimal action index. Use **positive** `goalWeights[d]` to minimize `obs[d]` and **negative** `goalWeights[d]` to maximize `obs[d]`.
- `double ObserveDiscrete(double[] deltaObs)` — Feeds `(obs_after - obs_before)` to update the world model; returns RMSE.
- `void Reinforce(double rewardDelta)` — Updates credit assignment, TD value `v_ctx`, and contextual safety decay.
- `int EndEpisode(double episodeScore)` — Consolidates best-performing episode memory (`1`=champion, `-1`=rollback, `0`=normal).

### Continuous 6-DOF, Hybrid & Geodesic 2-DOF Control *(Pro)*
- `void DecideContinuous(double[] obs, double[] gradV, double[] outControls)` — Outputs continuous controls in `[-1.0, +1.0]` (up to 12 axes, 64 contexts, regularized RLS Jacobian).
- `void SpatialDecideContinuous2D(Vector2 pos, float hdg, Vector2 vel, Vector2 targetPos, float targetHdg, double[] extraObs, double[] outCtrl2)` — Native Layer 3 ↔ Layer 2 non-holonomic 2-DOF pose controller.
- `int DecideHybrid(double[] obs, double[] goalWeights, double[] gradV, double[] outControls)` — Simultaneous continuous + discrete control.
- `double ObserveContinuous(double[] controls, double[] deltaObs)` — Online continuous physics identification.

### Native Sensor Pack, 3D Spatial Memory & Persistence *(Pro)*
- `EncodeLidar360Heading(rays, vels, headingRad, out6)` / `EncodeRgbEgoVision(...)` / `EncodeImuLocal(...)`
- `RecordPosition3D(pos, blockedAhead)` / `SetInventoryMask(mask)` / `RegisterPoi3D(...)` / `QueryNavigation3D(pos, out navMode)`
- `InjectDirective(text, out factionId, out hostileMask)` — Live Spanish/English lore & chat directives (`< 70 µs`).
- `MergeAllyKnowledge(ally, blendAlpha)` — Instant squad knowledge & spatial map sharing (`0% → 100%` transfer).
- `SaveBrain(path)` / `LoadBrain(path)` — v6 `.gmem` persistence (`< 1 ms`).

---

## 5. Edition Comparison (Offline Ed25519 Tiers)
| Feature | Free Lite | Pro Edition | Studio / OEM |
| :--- | :---: | :---: | :---: |
| Max Concurrent Agents | 5 | **Unlimited (2,000+ tested)** | **Unlimited + Multi-Platform** |
| Max Dynamic Sensors / Contexts | 6 / 1,024 | **256 / 1,024** | **256 / 1,024** |
| Declarative Schema + Welford Auto-Norm | ✅ | ✅ | ✅ |
| Long-Horizon Beam Search (`T=1..20`) | ✅ | ✅ | ✅ |
| 6-DOF Continuous, Hybrid & Geodesic 2-DOF | — | ✅ | ✅ |
| 3D Spatial Graph & Key/Door Backtracking | — | ✅ | ✅ |
| Multi-Core Batch (`~688k dec/s`) & Squad Merge | — | ✅ | ✅ |
| Native Sensor Pack (LiDAR + RGB + IMU) | — | ✅ | ✅ |
| Offline Ed25519 Licensing (Zero Internet) | Built-in | Portable or HWID Key | Studio / HWID / OEM |
