// Emergent AI Core v6.5.0 — Complete Native C-ABI Interop Layer for Unity (2D, 3D & 6-DOF)
// Supports: up to 256 dynamic sensors, Declarative Sensor Schema, Online Welford Auto-Norm,
// Long-Horizon Beam Search (T=1..20) + Acyclic Macro-Horizon Graph (T=20..128),
// Affine 2nd-Order RLS + Layer 3 <-> Layer 2 Geodesic 2-DOF Bridge,
// Native Sensor Pack (LiDAR 360 + Corridor RGB Vision + IMU), and Offline Ed25519 Licensing.
// Lead Author: Gabriel Oscar Casco <omegavirtualmachine@gmail.com>
// Independent Scientific Researcher, Formosa, Argentina

using System;
using System.Runtime.InteropServices;
using System.Text;

namespace EmergentAICore
{
    [StructLayout(LayoutKind.Sequential)]
    public struct GfitMetrics
    {
        public double emaRmse;
        public double contRmse;
        public double bestEpisodeScore;
        public ulong totalObservations;
        public ulong continuousObservations;
        public uint visitedCells;
        public uint activePois;
        public uint lastAction;
    }

    public enum GfitChannelRole : uint
    {
        Raw = 0,
        CostMinimize = 1,          // gw > 0; auto-Welford if min >= max
        ClearanceMaximize = 2,     // gw < 0 + Coulomb survival barrier
        ProgressMaximize = 3,      // gw < 0 without Coulomb barrier
        AngleRad = 4,              // automatic +-pi wrap
        ContextOnly = 5,           // state context only (gw = 0)
        GearSign = 6               // strict 0.0 boundary for forward/reverse continuous ctx
    }

    public static class GfitFlags
    {
        public const uint AngularRad = 1u;
        public const uint AutoScale = 2u;
        public const uint WelfordNorm = 4u;
        public const uint NoCoulomb = 8u;
        public const uint GearZero = 16u;
    }

    public static class GfitNative
    {
        private const string LIB = "emergent_ai_gfit";

        // --- Version & Offline Asymmetric Ed25519 Licensing ---
        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern uint gfit_version();

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_is_pro();

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_license_activate([MarshalAs(UnmanagedType.LPUTF8Str)] string keyUtf8);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_license_deactivate();

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_license_status(out uint outTier, out ulong outExpUnix, out uint outMaxAgents);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_get_hwid(StringBuilder outBuf, uint bufLen);

        // --- Lifecycle, Schema & Hyperparameters ---
        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern IntPtr gfit_create(uint obsDim, uint actCount, double riskKappa, double exploreTau);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_configure(
            IntPtr handle, double riskKappa, double exploreTau, double lambdaTrace, double lrMin, double cellSize);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_set_obs_bounds(IntPtr handle, double[] minArr, double[] maxArr, uint dim);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_set_channel_flags(IntPtr handle, uint[] flagsArr, uint dim);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_define_channel(IntPtr handle, uint idx, uint role, double minVal, double maxVal);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_channel_relevance(IntPtr handle, double[] outScores, uint dim);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_set_robust_gate(IntPtr handle, double huberDelta);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_set_quant_mode(IntPtr handle, uint mode);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_set_rollout_horizon(IntPtr handle, uint horizon);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_set_beam_width(IntPtr handle, uint width);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_set_macro_horizon(IntPtr handle, uint enabled);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern uint gfit_macro_graph_edges(IntPtr handle);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_set_rollback_mode(IntPtr handle, uint mode);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_set_action_mask(IntPtr handle, ulong validMask);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_set_seed(IntPtr handle, ulong seed);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_get_metrics(IntPtr handle, out GfitMetrics outMetrics);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_last_error(IntPtr handle);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_last_context_id(IntPtr handle);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern uint gfit_contexts_used(IntPtr handle);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_squad_merge(IntPtr dstHandle, IntPtr srcHandle, double blendAlpha);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_destroy(IntPtr handle);

        // --- Layer 1: Discrete Control & Long-Horizon Beam Search ---
        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern uint gfit_decide(IntPtr handle, double[] obs, double[] goalWeights);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern double gfit_observe(IntPtr handle, double[] deltaObs);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_reinforce(IntPtr handle, double rewardDelta);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_episode_end(IntPtr handle, double episodeScore);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern double gfit_rmse(IntPtr handle);

        // --- Layer 2: Continuous 6-DOF, Hybrid & Geodesic 2-DOF Control ---
        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_decide_continuous(
            IntPtr handle, double[] obs, double[] gradV, double[] outControls, uint ctrlDim);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_decide_hybrid(
            IntPtr handle, double[] obs, double[] goalWeights, double[] gradV,
            double[] outControls, uint ctrlDim, out uint outAct);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern double gfit_observe_continuous(
            IntPtr handle, double[] controls, uint ctrlDim, double[] deltaObs);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_spatial_decide_continuous_2d(
            IntPtr handle,
            double x, double y, double headingRad, double vx, double vy,
            double targetX, double targetY, double targetHeading,
            double[] obsExtra, uint extraDim, double[] outCtrl2);

        // --- Layer 4: Multi-Core Parallel Batch Inference ---
        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_decide_batch(
            IntPtr[] handles, double[] obsFlat, double[] gwFlat, uint[] outActs, uint count);

        // --- Layer 3: 3D Spatial Memory & Key/Door POI Dependency Solver ---
        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_spatial_reset(IntPtr handle, double cellSize);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern uint gfit_spatial_visit_3d(
            IntPtr handle, double x, double y, double z, double bx, double by, double bz, int hasBlock);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_set_inventory_mask(IntPtr handle, ulong inventoryMask);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_register_poi_3d(
            IntPtr handle, uint id, double x, double y, double z, uint kind, uint reqBit, int resolved);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_spatial_query_3d(
            IntPtr handle, double x, double y, double z, out double outDx, out double outDy, out double outDz);

        // --- Persistent Cross-Session Brain (.gmem) ---
        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_save_memory(IntPtr handle, [MarshalAs(UnmanagedType.LPUTF8Str)] string path);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_load_memory(IntPtr handle, [MarshalAs(UnmanagedType.LPUTF8Str)] string path);

        // --- Live Natural-Language Lore, Faction & Chat Directive Compiler ---
        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern uint gfit_inject_directive(
            IntPtr handle, [MarshalAs(UnmanagedType.LPUTF8Str)] string utf8Text,
            out uint outFaction, out ulong outHostileMask, out double outRiskKappa);

        // --- Native Zero-Alloc Sensor Pack ---
        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_sensor_lidar_encode(double[] rays, uint nRays, double[] out4);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_sensor_lidar_360_encode(double[] rays, uint nRays, double[] out4);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_sensor_lidar_360_vel_encode(double[] rays, double[] vels, uint nRays, double[] out6);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_sensor_lidar_360_vel_heading_encode(
            double[] rays, double[] vels, uint nRays, double headingRad, double[] out6);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_sensor_rgb_track(
            byte[] rgb, byte[] prevRgb, uint width, uint height,
            byte targetR, byte targetG, byte targetB, byte tol, int useMotion, double[] out4);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_sensor_rgb_ego_vision(
            byte[] rgb, byte[] prevRgb, uint width, uint height,
            double egoCxNorm, double egoCyNorm, double headingRad, double[] out10);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern void gfit_sensor_imu_local(
            double dx, double dy, double headingRad, double vx, double vy, double[] out4);

        // --- GFIT-SINDy v2: Autonomous Scientific Law & ODE Discovery (0 SGD) ---
        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_discover_law(
            double[] xFlat, double[] y, uint nSamples, uint nVars,
            [MarshalAs(UnmanagedType.LPUTF8Str)] string varNamesCsv,
            [MarshalAs(UnmanagedType.LPUTF8Str)] string lhsUtf8,
            sbyte[] dimsFlat, sbyte[] yDim5, uint maxTerms, StringBuilder outJson, uint outLen);

        [DllImport(LIB, CallingConvention = CallingConvention.Cdecl)]
        public static extern int gfit_discover_ode(
            double[] seriesFlat, uint nSamples, uint nVars, double dt,
            uint targetCol, uint order,
            [MarshalAs(UnmanagedType.LPUTF8Str)] string varNamesCsv,
            uint maxTerms, StringBuilder outJson, uint outLen);
    }
}
