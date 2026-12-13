# Emergent AI Core v6.5.0 — Universal Engine-Agnostic SDK

> **Lead Author:** Gabriel Oscar Casco (`omegavirtualmachine@gmail.com`)  
> *Independent Scientific Researcher — Formosa, Provincia de Formosa, Argentina*

Zero neural networks · Zero PyTorch/ONNX · Zero GPU · Zero internet required · `~1.45 µs/agent`

---

## Included Multi-Platform Adapters & Binaries

| Target / Engine | Files Ready in This Repo | Binary / Build Command |
| :--- | :--- | :--- |
| **Pure C / C++99 ABI** | `c_cpp/emergent_ai_gfit.h` (49 symbols) | `bin/emergent_ai_gfit.dll` (`.lib`), `bin/emergent_ai_gfit_licensed.dll` |
| **Web Browser (WebAssembly)** | `wasm/emergent_ai_gfit.wasm` (~243 KB), `wasm/emergent_ai_gfit_licensed.wasm`, `wasm/emergent_ai_wasm.js`, `wasm/demo_browser.html` | `cargo build --release --target wasm32-unknown-unknown` |
| **Unity (2D / 3D / 6-DOF)** | `../unity_asset_store_package/Assets/EmergentAICore/` (`GfitNative.cs`, `GfitEmergentAgent.cs`, Editor tools, Docs) | `Plugins/x86_64/emergent_ai_gfit.dll` |
| **Unreal Engine 5 (C++ / BP)** | `unreal/EmergentAICoreComponent.h`, `unreal/EmergentAICoreComponent.cpp` | Link `emergent_ai_gfit.h` + `.dll/.so/.dylib` |
| **Godot 4 (GDExtension C++)** | `godot/emergent_ai_godot.hpp` | Link `emergent_ai_gfit.h` + `.dll/.so/.dylib` |
| **Python (Simulation / ROS 2 / AI)** | `python/emergent_ai_sdk.py` (Declarative `AgentSchema` + `EmergentAgent`) | Loads `.dll/.so/.dylib` automatically via `ctypes` |
| **Embedded / Drones / Domotics** | `embedded_robotics/iae_embedded_controller.c` (Zero-alloc pure C99 loop) | Cross-compile `aarch64-unknown-linux-gnu` / `armv7` / `no_std` |

---

## Commercial Protection Modes (Offline Ed25519 — Zero Internet)

1. **Store / Dev Build (Unlocked):** `cargo build --release --features pro`
   - Used for store-managed packages (Unity Asset Store, Fab) and internal benchmarks.
2. **Commercial Licensed Binary (Offline Ed25519 Gated):** `cargo build --release --no-default-features --features licensed`
   - Boots in **Free LITE** mode (`5` agents, `6` sensors, `8` actions).
   - Unlocks **PRO / STUDIO / OEM** completely **offline** (`< 4 ms`) via `gfit_license_activate("GFIT-LIC-V1-...")` (verified with RFC 8032 Ed25519 public key masked inside the binary; private signing key never ships).
   - Supports perpetual (`exp_unix=0`) or expiring (`--days N`) keys, and portable (`ANY`) or hardware-locked (`HWID`) keys.
   - Instant re-lock to LITE via `gfit_license_deactivate()`.

---

## Quick Run Commands

```powershell
# 1. Test live WebAssembly browser demo (open http://localhost:8080/demo_browser.html)
python -m http.server 8080 --directory sdk_universal/wasm

# 2. Test declarative Python Universal SDK
python sdk_universal/python/emergent_ai_sdk.py

# 3. Issue a signed offline Ed25519 license key (PRIVATE inventor machine only!)
python tools/private_license_keygen.py issue --tier PRO --days 365 --hwid ANY --id PRO-2026-0001
```
