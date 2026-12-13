/**
 * Emergent AI Core v6.5.0 — Zero-Dependency WebAssembly (WASM) ES6 Wrapper
 * Runs natively in any modern Web Browser (Chrome, Firefox, Edge, Safari) or Node.js.
 * Lead Author: Gabriel Oscar Casco <omegavirtualmachine@gmail.com>
 * Independent Researcher, Formosa, Argentina
 */

export const Role = Object.freeze({
  RAW: 0,
  COST_MINIMIZE: 1,
  CLEARANCE_MAXIMIZE: 2,
  PROGRESS_MAXIMIZE: 3,
  ANGLE_RAD: 4,
  CONTEXT_ONLY: 5,
  GEAR_SIGN: 6,
});

export class EmergentAIWasm {
  constructor(instance) {
    this.exports = instance.exports;
    this.mem = this.exports.memory;
    this.encoder = new TextEncoder();
    this.decoder = new TextDecoder();
    if (typeof this.exports.gfit_license_set_clock_unix === "function") {
      this.exports.gfit_license_set_clock_unix(BigInt(Math.floor(Date.now() / 1000)));
    }
  }

  static async load(wasmUrl = "./emergent_ai_gfit.wasm") {
    const res = await fetch(wasmUrl);
    const bytes = await res.arrayBuffer();
    const { instance } = await WebAssembly.instantiate(bytes, {});
    return new EmergentAIWasm(instance);
  }

  get version() {
    return this.exports.gfit_version();
  }

  _writeF64(arr) {
    const bytes = arr.length * 8;
    const ptr = this.exports.gfit_alloc(bytes);
    new Float64Array(this.mem.buffer, ptr, arr.length).set(arr);
    return { ptr, bytes };
  }

  _writeCStr(str) {
    const encoded = this.encoder.encode(str + "\0");
    const ptr = this.exports.gfit_alloc(encoded.length);
    new Uint8Array(this.mem.buffer, ptr, encoded.length).set(encoded);
    return { ptr, bytes: encoded.length };
  }

  activateLicense(keyStr) {
    if (typeof this.exports.gfit_license_set_clock_unix === "function") {
      this.exports.gfit_license_set_clock_unix(BigInt(Math.floor(Date.now() / 1000)));
    }
    const s = this._writeCStr(keyStr);
    const rc = this.exports.gfit_license_activate(s.ptr);
    this.exports.gfit_free(s.ptr, s.bytes);
    return rc;
  }

  deactivateLicense() {
    return this.exports.gfit_license_deactivate();
  }

  licenseStatus() {
    const pTier = this.exports.gfit_alloc(4);
    const pExp = this.exports.gfit_alloc(8);
    const pMax = this.exports.gfit_alloc(4);
    this.exports.gfit_license_status(pTier, pExp, pMax);
    const dv = new DataView(this.mem.buffer);
    const tier = dv.getUint32(pTier, true);
    const expUnix = Number(dv.getBigUint64(pExp, true));
    const maxAgents = dv.getUint32(pMax, true);
    this.exports.gfit_free(pTier, 4);
    this.exports.gfit_free(pExp, 8);
    this.exports.gfit_free(pMax, 4);
    return { tier, expUnix, maxAgents };
  }

  createAgent(obsDim, actCount, riskKappa = 1.2, exploreTau = 0.16) {
    const handle = this.exports.gfit_create(obsDim, actCount, riskKappa, exploreTau);
    return new WasmEmergentAgent(this, handle, obsDim, actCount);
  }
}

export class WasmEmergentAgent {
  constructor(core, handle, obsDim, actCount) {
    this.core = core;
    this.h = handle;
    this.obsDim = obsDim;
    this.actCount = actCount;
  }

  configure({ quantMode = 2, rolloutHorizon = 3, beamWidth = 1, seed = null } = {}) {
    this.core.exports.gfit_set_quant_mode(this.h, quantMode);
    this.core.exports.gfit_set_rollout_horizon(this.h, rolloutHorizon);
    this.core.exports.gfit_set_beam_width(this.h, beamWidth);
    if (seed !== null) this.core.exports.gfit_set_seed(this.h, BigInt(seed));
  }

  defineChannel(idx, role, minVal = 0.0, maxVal = 0.0) {
    this.core.exports.gfit_define_channel(this.h, idx, role, minVal, maxVal);
  }

  decide(obs, goalWeights) {
    const o = this.core._writeF64(obs);
    const g = this.core._writeF64(goalWeights);
    const act = this.core.exports.gfit_decide(this.h, o.ptr, g.ptr);
    this.core.exports.gfit_free(o.ptr, o.bytes);
    this.core.exports.gfit_free(g.ptr, g.bytes);
    return act;
  }

  observe(deltaObs) {
    const d = this.core._writeF64(deltaObs);
    const rmse = this.core.exports.gfit_observe(this.h, d.ptr);
    this.core.exports.gfit_free(d.ptr, d.bytes);
    return rmse;
  }

  decideContinuous(obs, gradV, ctrlDim) {
    const o = this.core._writeF64(obs);
    const g = this.core._writeF64(gradV);
    const outBytes = ctrlDim * 8;
    const outPtr = this.core.exports.gfit_alloc(outBytes);
    this.core.exports.gfit_decide_continuous(this.h, o.ptr, g.ptr, outPtr, ctrlDim);
    const res = Array.from(new Float64Array(this.core.mem.buffer, outPtr, ctrlDim));
    this.core.exports.gfit_free(o.ptr, o.bytes);
    this.core.exports.gfit_free(g.ptr, g.bytes);
    this.core.exports.gfit_free(outPtr, outBytes);
    return res;
  }

  observeContinuous(ctrl, deltaObs) {
    const c = this.core._writeF64(ctrl);
    const d = this.core._writeF64(deltaObs);
    const rmse = this.core.exports.gfit_observe_continuous(this.h, c.ptr, ctrl.length, d.ptr);
    this.core.exports.gfit_free(c.ptr, c.bytes);
    this.core.exports.gfit_free(d.ptr, d.bytes);
    return rmse;
  }

  reinforce(rewardDelta) {
    this.core.exports.gfit_reinforce(this.h, rewardDelta);
  }

  contextsUsed() {
    return this.core.exports.gfit_contexts_used(this.h);
  }

  destroy() {
    if (this.h) {
      this.core.exports.gfit_destroy(this.h);
      this.h = 0;
    }
  }
}
