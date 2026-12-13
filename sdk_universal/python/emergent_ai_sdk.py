"""
Emergent AI Core v6.5.0 — Engine-Agnostic High-Level Python SDK
===============================================================
Declarative Sensor Schema, Long-Horizon Beam Search (T=1..20) + Acyclic Macro-Horizon (T=20..128),
Affine 2nd-Order RLS 6-DOF Control, Layer 3 <-> Layer 2 Geodesic Bridge, Native Sensor Pack & Offline Ed25519 Licensing.

Lead Author: Gabriel Oscar Casco <omegavirtualmachine@gmail.com>
Independent Scientific Researcher, Formosa, Argentina
"""
import ctypes
import json
import os
from dataclasses import dataclass
from typing import List, Optional, Tuple
import numpy as np

c_void_p = ctypes.c_void_p
c_double_p = ctypes.POINTER(ctypes.c_double)
c_uint32_p = ctypes.POINTER(ctypes.c_uint32)
c_uint8_p = ctypes.POINTER(ctypes.c_uint8)

ROLE_RAW = 0
ROLE_COST = 1          # Minimize (gw > 0); auto-Welford if min >= max
ROLE_CLEARANCE = 2     # Maximize + Coulomb barrier (gw < 0)
ROLE_PROGRESS = 3      # Maximize without Coulomb barrier
ROLE_ANGLE_RAD = 4     # Wrap +-pi
ROLE_CONTEXT_ONLY = 5  # State context only (gw = 0)
ROLE_GEAR_SIGN = 6     # Strict 0.0 boundary for forward/reverse continuous ctx


@dataclass
class ChannelSpec:
    name: str
    role: int = ROLE_COST
    weight: float = 0.0
    min_val: float = 0.0
    max_val: float = 0.0  # min >= max -> automatic Welford z-score normalization


class GfitMetrics(ctypes.Structure):
    _fields_ = [
        ("ema_rmse", ctypes.c_double),
        ("cont_rmse", ctypes.c_double),
        ("best_ep_score", ctypes.c_double),
        ("total_obs", ctypes.c_uint64),
        ("cont_obs", ctypes.c_uint64),
        ("visited_cells", ctypes.c_uint32),
        ("active_pois", ctypes.c_uint32),
        ("last_action", ctypes.c_uint32),
    ]


class EmergentAICore:
    """High-level engine-agnostic wrapper around `emergent_ai_gfit.dll/.so/.dylib` v6.5.0."""

    def __init__(self, lib_path: Optional[str] = None, license_key: Optional[str] = None):
        if lib_path is None:
            base = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "bin"))
            for name in ("emergent_ai_gfit.dll", "libemergent_ai_gfit.so", "libemergent_ai_gfit.dylib"):
                cand = os.path.join(base, name)
                if os.path.exists(cand):
                    lib_path = cand
                    break
        if not lib_path or not os.path.exists(lib_path):
            raise FileNotFoundError(f"Emergent AI native library not found: {lib_path}")

        self.lib_path = lib_path
        self.lib = ctypes.CDLL(lib_path)
        self._bind()
        if license_key:
            rc = self.activate_license(license_key)
            if rc <= 0:
                raise RuntimeError(f"Offline Ed25519 license activation failed (code={rc})")

    def _bind(self):
        L = self.lib
        L.gfit_version.restype = ctypes.c_uint32
        L.gfit_is_pro.restype = ctypes.c_int32
        L.gfit_license_activate.argtypes = [ctypes.c_char_p]
        L.gfit_license_activate.restype = ctypes.c_int32
        L.gfit_license_deactivate.restype = ctypes.c_int32
        L.gfit_license_status.argtypes = [c_uint32_p, ctypes.POINTER(ctypes.c_uint64), c_uint32_p]
        L.gfit_license_status.restype = ctypes.c_int32
        L.gfit_get_hwid.argtypes = [ctypes.c_char_p, ctypes.c_uint32]
        L.gfit_get_hwid.restype = ctypes.c_int32

        L.gfit_create.argtypes = [ctypes.c_uint32, ctypes.c_uint32, ctypes.c_double, ctypes.c_double]
        L.gfit_create.restype = c_void_p
        L.gfit_destroy.argtypes = [c_void_p]
        L.gfit_define_channel.argtypes = [c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_double, ctypes.c_double]
        L.gfit_channel_relevance.argtypes = [c_void_p, c_double_p, ctypes.c_uint32]
        L.gfit_channel_relevance.restype = ctypes.c_int32
        L.gfit_set_quant_mode.argtypes = [c_void_p, ctypes.c_uint32]
        L.gfit_set_rollout_horizon.argtypes = [c_void_p, ctypes.c_uint32]
        L.gfit_set_beam_width.argtypes = [c_void_p, ctypes.c_uint32]
        L.gfit_set_macro_horizon.argtypes = [c_void_p, ctypes.c_uint32]
        L.gfit_macro_graph_edges.argtypes = [c_void_p]
        L.gfit_macro_graph_edges.restype = ctypes.c_uint32
        L.gfit_set_rollback_mode.argtypes = [c_void_p, ctypes.c_uint32]
        L.gfit_set_action_mask.argtypes = [c_void_p, ctypes.c_uint64]
        L.gfit_set_seed.argtypes = [c_void_p, ctypes.c_uint64]
        L.gfit_decide.argtypes = [c_void_p, c_double_p, c_double_p]
        L.gfit_decide.restype = ctypes.c_uint32
        L.gfit_observe.argtypes = [c_void_p, c_double_p]
        L.gfit_observe.restype = ctypes.c_double
        L.gfit_reinforce.argtypes = [c_void_p, ctypes.c_double]
        L.gfit_episode_end.argtypes = [c_void_p, ctypes.c_double]
        L.gfit_episode_end.restype = ctypes.c_int32
        L.gfit_get_metrics.argtypes = [c_void_p, ctypes.POINTER(GfitMetrics)]
        L.gfit_contexts_used.argtypes = [c_void_p]
        L.gfit_contexts_used.restype = ctypes.c_uint32
        if hasattr(L, "gfit_discover_law"):
            L.gfit_discover_law.argtypes = [
                c_double_p, c_double_p, ctypes.c_uint32, ctypes.c_uint32,
                ctypes.c_char_p, ctypes.c_char_p, ctypes.POINTER(ctypes.c_int8), ctypes.POINTER(ctypes.c_int8),
                ctypes.c_uint32, ctypes.c_char_p, ctypes.c_uint32,
            ]
            L.gfit_discover_law.restype = ctypes.c_int32
        if hasattr(L, "gfit_discover_ode"):
            L.gfit_discover_ode.argtypes = [
                c_double_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_double,
                ctypes.c_uint32, ctypes.c_uint32, ctypes.c_char_p,
                ctypes.c_uint32, ctypes.c_char_p, ctypes.c_uint32,
            ]
            L.gfit_discover_ode.restype = ctypes.c_int32

    @property
    def version(self) -> int:
        return int(self.lib.gfit_version())

    def activate_license(self, key: str) -> int:
        return int(self.lib.gfit_license_activate(key.encode("utf-8")))

    def deactivate_license(self) -> int:
        return int(self.lib.gfit_license_deactivate())

    def license_status(self) -> Tuple[int, int, int]:
        t, exp, ma = ctypes.c_uint32(), ctypes.c_uint64(), ctypes.c_uint32()
        self.lib.gfit_license_status(ctypes.byref(t), ctypes.byref(exp), ctypes.byref(ma))
        return int(t.value), int(exp.value), int(ma.value)

    def hwid(self) -> str:
        buf = ctypes.create_string_buffer(32)
        self.lib.gfit_get_hwid(buf, 32)
        return buf.value.decode("ascii")

    def discover_law(
        self,
        x_matrix,
        y_vec,
        var_names: Optional[List[str]] = None,
        lhs: str = "y",
        dims: Optional[List[List[int]]] = None,
        y_dim: Optional[List[int]] = None,
        max_terms: int = 3,
    ) -> dict:
        """GFIT-SINDy v2: Discover exact scientific formulas (Buckingham-Pi + Log-Space + OMP/STLSQ + Held-Out Pareto)."""
        x_arr = np.ascontiguousarray(x_matrix, dtype=np.float64)
        if x_arr.ndim == 1:
            x_arr = x_arr.reshape(-1, 1)
        y_arr = np.ascontiguousarray(y_vec, dtype=np.float64)
        m, nv = x_arr.shape
        names_b = (",".join(var_names)).encode("utf-8") if var_names else None
        lhs_b = lhs.encode("utf-8")
        dims_ptr = None
        if dims is not None:
            d_arr = np.ascontiguousarray(dims, dtype=np.int8)
            dims_ptr = d_arr.ctypes.data_as(ctypes.POINTER(ctypes.c_int8))
        yd_ptr = None
        if y_dim is not None:
            yd_arr = np.ascontiguousarray(y_dim, dtype=np.int8)
            yd_ptr = yd_arr.ctypes.data_as(ctypes.POINTER(ctypes.c_int8))
        out = ctypes.create_string_buffer(16384)
        n = self.lib.gfit_discover_law(
            x_arr.ctypes.data_as(c_double_p), y_arr.ctypes.data_as(c_double_p),
            m, nv, names_b, lhs_b, dims_ptr, yd_ptr, max_terms, out, 16384,
        )
        if n <= 0:
            raise RuntimeError("gfit_discover_law failed")
        return json.loads(out.value.decode("utf-8"))

    def discover_ode(
        self,
        series,
        dt: float,
        target_col: int = 0,
        order: int = 1,
        var_names: Optional[List[str]] = None,
        max_terms: int = 3,
    ) -> dict:
        """GFIT-SINDy v2: Discover governing ODEs (order 1 or 2) directly from raw time-series observations."""
        s_arr = np.ascontiguousarray(series, dtype=np.float64)
        if s_arr.ndim == 1:
            s_arr = s_arr.reshape(-1, 1)
        m, nv = s_arr.shape
        names_b = (",".join(var_names)).encode("utf-8") if var_names else None
        out = ctypes.create_string_buffer(16384)
        n = self.lib.gfit_discover_ode(
            s_arr.ctypes.data_as(c_double_p), m, nv, float(dt),
            target_col, order, names_b, max_terms, out, 16384,
        )
        if n <= 0:
            raise RuntimeError("gfit_discover_ode failed")
        return json.loads(out.value.decode("utf-8"))

    def create_agent(
        self,
        schema: List[ChannelSpec],
        action_count: int,
        risk_kappa: float = 1.2,
        explore_tau: float = 0.18,
        quant_mode: int = 2,
        horizon: int = 3,
        beam_width: int = 1,
        rollback_mode: int = 0,
        seed: int = 42,
    ) -> "EmergentAgent":
        return EmergentAgent(
            self, schema, action_count, risk_kappa, explore_tau,
            quant_mode, horizon, beam_width, rollback_mode, seed
        )


class EmergentAgent:
    """Zero-error declarative agent handle enforcing exact `gw` sign contracts automatically."""

    def __init__(
        self,
        core: EmergentAICore,
        schema: List[ChannelSpec],
        action_count: int,
        risk_kappa: float,
        explore_tau: float,
        quant_mode: int,
        horizon: int,
        beam_width: int,
        rollback_mode: int,
        seed: int,
    ):
        self.core = core
        self.schema = schema
        self.obs_dim = len(schema)
        self.handle = core.lib.gfit_create(self.obs_dim, action_count, risk_kappa, explore_tau)
        if not self.handle:
            raise RuntimeError("gfit_create returned NULL (check active license agent limit)")
        core.lib.gfit_set_quant_mode(self.handle, quant_mode)
        core.lib.gfit_set_rollout_horizon(self.handle, horizon)
        core.lib.gfit_set_beam_width(self.handle, beam_width)
        core.lib.gfit_set_rollback_mode(self.handle, rollback_mode)
        core.lib.gfit_set_seed(self.handle, seed)

        self.gw = np.zeros(self.obs_dim, dtype=np.float64)
        for i, ch in enumerate(schema):
            core.lib.gfit_define_channel(self.handle, i, ch.role, ch.min_val, ch.max_val)
            # Automatically enforce sign contract based on role so users never invert Coulomb!
            w = abs(float(ch.weight))
            if ch.role == ROLE_COST:
                self.gw[i] = +w
            elif ch.role in (ROLE_CLEARANCE, ROLE_PROGRESS):
                self.gw[i] = -w
            elif ch.role == ROLE_CONTEXT_ONLY:
                self.gw[i] = 0.0
            else:
                self.gw[i] = float(ch.weight)
        self._prev_obs: Optional[np.ndarray] = None

    def step_decide(self, obs: np.ndarray, action_mask: Optional[int] = None) -> int:
        vec = np.ascontiguousarray(obs, dtype=np.float64)
        if action_mask is not None:
            self.core.lib.gfit_set_action_mask(self.handle, int(action_mask))
        if self._prev_obs is not None:
            delta = np.ascontiguousarray(vec - self._prev_obs, dtype=np.float64)
            self.core.lib.gfit_observe(self.handle, delta.ctypes.data_as(c_double_p))
        act = int(self.core.lib.gfit_decide(self.handle, vec.ctypes.data_as(c_double_p), self.gw.ctypes.data_as(c_double_p)))
        self._prev_obs = vec
        return act

    def reinforce(self, reward_delta: float):
        self.core.lib.gfit_reinforce(self.handle, float(reward_delta))

    def episode_end(self, episode_score: float) -> int:
        self._prev_obs = None
        return int(self.core.lib.gfit_episode_end(self.handle, float(episode_score)))

    def channel_relevance(self) -> np.ndarray:
        out = np.zeros(self.obs_dim, dtype=np.float64)
        self.core.lib.gfit_channel_relevance(self.handle, out.ctypes.data_as(c_double_p), self.obs_dim)
        return out

    def close(self):
        if self.handle:
            self.core.lib.gfit_destroy(self.handle)
            self.handle = None

    def __del__(self):
        self.close()


if __name__ == "__main__":
    sdk = EmergentAICore()
    print(f"EmergentAICore v{sdk.version} | HWID={sdk.hwid()} | license={sdk.license_status()}")
    ag = sdk.create_agent(
        [
            ChannelSpec("front_risk", ROLE_COST, weight=14.0),
            ChannelSpec("left_clear", ROLE_CLEARANCE, weight=8.0, min_val=0.0, max_val=1.0),
            ChannelSpec("speed", ROLE_PROGRESS, weight=5.0, min_val=0.0, max_val=1.0),
        ],
        action_count=5,
        horizon=6,
        beam_width=3,
    )
    a = ag.step_decide(np.array([0.2, 0.9, 0.7]))
    ag.reinforce(1.0)
    print(f"Declarative SDK smoke test PASS: act={a}, gw={ag.gw.tolist()}, relevance={ag.channel_relevance().round(3).tolist()}")
    ag.close()
