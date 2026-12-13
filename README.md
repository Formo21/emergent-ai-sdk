# Emergent AI Core SDK (`v7.0.0`)

> **Author:** Gabriel Oscar Casco (`omegavirtualmachine@gmail.com`)  
> *Independent Researcher, Formosa, Argentina*

Zero neural networks · Zero PyTorch/ONNX · Zero GPU · Zero internet required · Pure Rust + C99 ABI

---

## Overview

**Emergent AI Core** is a lightweight, engine-agnostic adaptive AI SDK that learns and adapts online in real time (`~8.7 µs/decision+observe` via C-ABI ctypes, `0` backpropagation/SGD). It ships in **Free LITE** mode out of the box and unlocks **PRO / STUDIO / OEM** capabilities completely **offline** (`< 2 ms`) via signed RFC 8032 **Ed25519** license keys (`GFIT-LIC-V1-...`).

### Editions
| Feature | Free LITE (Default) | PRO / STUDIO / OEM |
| :--- | :---: | :---: |
| **Concurrent Agents** | Up to `5` | **Unlimited** |
| **Observation Channels** | Up to `6` | **Up to `256`** |
| **Discrete Actions** | Up to `8` | **Unlimited** |
| **6-DOF Continuous Control & SINDy ODE** | Limited | **Full** |
| **Layer 5 Exact Solvers (CDCL SAT, Bitmask CSP, Alpha-Beta PVS)** | — | **Full** |
| **Offline Activation (`gfit_license_activate`)** | Built-in | **Ed25519 Signed Key** |

---

## Repository Structure

```text
emergent-ai-sdk/
├── bin/
│   └── emergent_ai_gfit.dll              # Windows x64 native binary (Ed25519 licensed)
├── sdk_universal/
│   ├── c_cpp/emergent_ai_gfit.h          # Pure C99 ABI header
│   ├── python/emergent_ai_sdk.py         # Python SDK (+ pyproject.toml)
│   ├── wasm/emergent_ai_wasm.js          # WebAssembly ES6 wrapper + demo_browser.html
│   ├── unreal/                           # Unreal Engine 5 ActorComponent (C++ / BP)
│   ├── godot/                            # Godot 4 GDExtension C++ header
│   ├── embedded_robotics/                # Pure C99 zero-alloc MCU controller
│   └── README_MULTIPLATFORM.md
├── unity/EmergentAICore/                 # Unity Package Manager (UPM) + C# wrappers + Samples
├── billing/paddle_webhook_server.py      # Paddle Billing v2 checkout & Ed25519 key webhook
├── CHANGELOG.md
└── LICENSE
```

---

## Quick Start

### Python
```bash
cd sdk_universal/python
pip install .
python emergent_ai_sdk.py
```

### WebAssembly (Browser)
```bash
python -m http.server 8080 --directory sdk_universal/wasm
# Open http://localhost:8080/demo_browser.html
```

### Offline PRO Activation (Zero Internet)
```c
// C99 ABI
int rc = gfit_license_activate("GFIT-LIC-V1-..."); // returns 1 on success
```

---

## Commercial Licensing via Paddle Billing

The `billing/paddle_webhook_server.py` reference server integrates **Paddle Billing v2** (`POST /api/v1/billing/create-checkout` and `POST /api/v1/billing/paddle-webhook` with HMAC-SHA256 `Paddle-Signature` verification) to automatically issue signed Ed25519 `GFIT-LIC-V1-...` keys upon `transaction.completed`.
