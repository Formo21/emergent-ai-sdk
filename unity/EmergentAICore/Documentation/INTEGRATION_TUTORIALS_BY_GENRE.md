# Emergent AI Core v6.5.0 — Integration Tutorials by Game Genre

> **Author:** Gabriel Oscar Casco (`omegavirtualmachine@gmail.com`) — Independent Researcher, Formosa, Argentina

---

## Tutorial 1: Tactical FPS Bot (5 Minutes)
1. Attach `GfitEmergentAgent` (`observationDimensions = 6`, `discreteActionCount = 5`, `quantMode = 2`).
2. Map actions: `0 = Idle`, `1 = TurnLeft`, `2 = TurnRight`, `3 = MoveForward`, `4 = Shoot`.
3. Feed sensors each `FixedUpdate`:
   ```csharp
   double[] obs = { Mathf.Abs(aimAngle), aimAngle, hp / 100.0, ammo / 30.0, frontDist / 20.0, enemyVisible ? 1.0 : 0.0 };
   double[] goals = { 25.0, 0.0, -15.0, -3.0, -6.0, 0.0 };

   // Disable Shoot (bit 4) automatically when out of ammo!
   ulong mask = ammo > 0 ? ulong.MaxValue : (ulong.MaxValue & ~(1UL << 4));
   agent.SetLegalActionMask(mask);

   int act = agent.DecideDiscrete(obs, goals);
   ExecuteAction(act);
   ```
4. On the next tick, pass `deltaObs` to `agent.ObserveDiscrete(deltaObs)`. Call `agent.Reinforce(+50)` on enemy kill and `agent.EndEpisode(score)` on respawn.

---

## Tutorial 2: 3D Space Dogfight / Flight AI (6-DOF Hybrid + Affine RLS)
See ready-to-use script: `Samples/SpaceDogfight6DOF/StarfighterPilot6DOF.cs`.
- Feed `[yawError, pitchError, distanceError, speedNorm]` and `gradV = [yawErr*3, pitchErr*3, distErr*2.5, 0]`.
- Call `agent.DecideHybrid(obs, goalWeights, gradV, controls)` to get smooth continuous `[yaw, pitch, throttle]` **and** discrete `[Hold, FireLaser, Boost]` simultaneously.
- Even if your game adds gravity/wind drift or reverses flight controls mid-match (EMP storm or damaged thrusters), the `v6.5` Affine 2nd-Order RLS Jacobian automatically separates drift from actuator gain and recovers in ~11 steps!

---

## Tutorial 3: Metroidvania / Dungeon Key-Door Explorer
See ready-to-use script: `Samples/KeyDoorExplorer/KeyDoorExplorerAgent.cs`.
- Register locked doors with `agent.RegisterPoi3D(doorId, doorPos, kind: 1, reqBit: keyBit)` and keys with `kind: 0`.
- Call `agent.RecordPosition3D(transform.position, hitWallPos)` every frame.
- Call `Vector3 dir = agent.QueryNavigation3D(transform.position, out int mode)` to steer your character or NavMeshAgent.
- When the agent picks up the key, call `agent.SetInventoryMask(invMask | (1UL << keyBit))` — the AI immediately switches to `mode = 2` and backtracks straight to the locked door (even across multiple 3D floors!).

---

## Tutorial 4: 1,000+ Agent RTS / MMO Swarm at 60 FPS + Social Merge
1. Add `GfitSwarmBatchManager` to a scene controller GameObject.
2. Register all active `GfitEmergentAgent` units in `batchManager.agents`.
3. Call `uint[] actions = batchManager.DecideAllParallel(allObs, allGoals)` once per tick (`~1.42 µs/agent` = `~1.4 ms` for 1,000 units!).
4. Share a scout's learned hazard knowledge with the entire squad instantly via `ally.MergeAllyKnowledge(scout, 0.35)`.

---

## Tutorial 5: Live Chat & Lore-Driven Companion NPC
Connect your game's chat input field or quest script directly to:
```csharp
public void OnPlayerChatMessage(string message)
{
    uint mode = agent.InjectDirective(message, out uint faction, out ulong hostileMask);
    // Example: "You are blue faction. Red is enemy. Attack aggressively!"
    // -> Updates agent personality (aggressive), faction=1, hostileMask=Red, mode=1 in < 65 us!
    currentHostileFactions = hostileMask;
    currentMissionMode = mode;
}
```

---

## Tutorial 6 (New in v6.5): 256 Raw Sensors, Long-Horizon Macro Planning & Offline Licensing
1. **Plug raw unscaled game telemetry (up to 256 sensors):**
   ```csharp
   // Leave min >= max to enable automatic online Welford z-score normalization & Causal Noise Filtering!
   agent.DefineChannel(0, GfitChannelRole.CostMinimize, 0.0, 0.0);
   agent.DefineChannel(1, GfitChannelRole.ClearanceMaximize, 0.0, 1.0);
   agent.DefineChannel(2, GfitChannelRole.ProgressMaximize, 0.0, 0.0);
   ```
2. **Enable Long-Horizon Planning (`T=1..128`):**
   - Set `rolloutHorizon = 10..20` and `beamWidth = 4..6` in the Inspector for multi-step delayed tactical maneuvers.
   - Check `macroHorizon = true` (or set `rolloutHorizon = 100`) to activate the `v6.5` Acyclic Macro-Horizon Topological Bellman Graph (`T=20..128`).
3. **Optional Offline Ed25519 Licensing (Direct Multi-Platform Licensed Build):**
   ```csharp
   int tier = GfitEmergentAgent.ActivateLicense("GFIT-LIC-V1-..."); // 0 internet calls (< 1 ms)
   ```
