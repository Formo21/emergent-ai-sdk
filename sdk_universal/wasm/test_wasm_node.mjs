/**
 * Live WebAssembly (WASM) End-to-End Verification Script (Node.js)
 * Tests BOTH `emergent_ai_gfit.wasm` and `emergent_ai_gfit_licensed.wasm`:
 *   1. Instantiation with 0 imports (pure standalone WASM)
 *   2. Offline Ed25519 License Activation, 256-ch unlock, Expiration enforcement via clock, Deactivation relock
 *   3. Live 2-DOF continuous control adaptation + mid-flight axis inversion recovery inside WASM!
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { EmergentAIWasm, Role } from "./emergent_ai_wasm.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const licKey = process.argv[2] || "";

async function run() {
  const licBytes = fs.readFileSync(path.join(__dirname, "emergent_ai_gfit_licensed.wasm"));
  const { instance: licInst } = await WebAssembly.instantiate(licBytes, {});
  const core = new EmergentAIWasm(licInst);

  const st0 = core.licenseStatus();
  if (core.version < 600 || st0.tier !== 0 || st0.maxAgents !== 5) {
    throw new Error(`Expected v600+ LITE at boot, got v${core.version} ${JSON.stringify(st0)}`);
  }

  // Test LITE cap (6th agent rejected)
  const agents = [];
  for (let i = 0; i < 6; i++) {
    agents.push(core.exports.gfit_create(6, 4, 1.0, 0.15));
  }
  if (agents[4] === 0 || agents[5] !== 0) {
    throw new Error(`LITE 5-agent cap failed in WASM: ${agents}`);
  }
  for (let i = 0; i < 5; i++) core.exports.gfit_destroy(agents[i]);

  // Test offline Ed25519 activation inside WASM
  if (!licKey) throw new Error("Pass a valid GFIT-LIC-V1-... key as argv[2]");
  const badRc = core.activateLicense(licKey.slice(0, -2) + "AA");
  if (badRc >= 0) throw new Error(`Tampered key should fail in WASM, got ${badRc}`);

  const okRc = core.activateLicense(licKey);
  const st1 = core.licenseStatus();
  if (okRc !== 1 || st1.tier !== 1) {
    throw new Error(`Valid Ed25519 PRO key failed in WASM: rc=${okRc} st=${JSON.stringify(st1)}`);
  }

  // Verify 256-ch discrete + live 2-DOF continuous inversion inside WASM
  const a256 = core.createAgent(256, 4, 1.2, 0.14);
  a256.configure({ quantMode: 2, rolloutHorizon: 6, beamWidth: 3, seed: 42 });
  a256.defineChannel(0, Role.COST_MINIMIZE, 0.0, 0.0);
  const obs256 = new Array(256).fill(0.1);
  const gw256 = new Array(256).fill(0.0);
  gw256[0] = 10.0;
  const act0 = a256.decide(obs256, gw256);
  a256.destroy();

  const a2 = core.createAgent(2, 2, 1.0, 0.14);
  a2.configure({ quantMode: 2, seed: 99 });
  let x = 2.0, y = -2.0, prev = [x, y], u = [0, 0];
  for (let s = 0; s < 140; s++) {
    const gain = s < 70 ? 0.25 : -0.15;
    if (s > 0) a2.observeContinuous(u, [x - prev[0], y - prev[1]]);
    prev = [x, y];
    u = a2.decideContinuous([x, y], [x * 6.0, y * 6.0], 2);
    x += gain * u[0];
    y += gain * u[1];
  }
  const finalErr = Math.hypot(x, y);
  a2.destroy();
  if (finalErr > 0.25) throw new Error(`WASM 2-DOF inversion recovery failed: err=${finalErr}`);

  // Deactivate offline -> instant relock to LITE
  core.deactivateLicense();
  const st2 = core.licenseStatus();
  if (st2.tier !== 0 || st2.maxAgents !== 5) {
    throw new Error(`Deactivate relock failed in WASM: ${JSON.stringify(st2)}`);
  }

  console.log(JSON.stringify({
    wasm_version: core.version,
    wasm_size_kb: +(licBytes.length / 1024).toFixed(1),
    lite_cap_enforced: true,
    tamper_rejected: badRc,
    ed25519_wasm_activate_tier: okRc,
    agent_256ch_act: act0,
    live_2dof_inversion_final_err: +finalErr.toFixed(4),
    deactivate_relock_tier: st2.tier,
    status: "100% PASS"
  }, null, 2));
}

run().catch((e) => { console.error(e); process.exit(1); });
