using System;
using System.IO;
using System.Text;
using UnityEngine;

namespace EmergentAICore
{
    [Serializable]
    public struct GfitChannelSpec
    {
        public GfitChannelRole role;
        [Tooltip("Leave min >= max to enable automatic online Welford z-score normalization.")]
        public double minVal;
        public double maxVal;
    }

    public class GfitEmergentAgent : MonoBehaviour
    {
        [Header("Core Dimensions (v6.5: up to 256 dynamic sensors)")]
        [Range(1, 256)] public int observationDimensions = 6;
        [Range(2, 32)] public int discreteActionCount = 8;

        [Header("Personality & Adaptation")]
        public GfitPersonalityProfile personalityProfile;
        [Range(0.1f, 4.0f)] public float riskSensitivity = 1.2f;
        [Range(0.0f, 1.0f)] public float curiosity = 0.18f;
        [Range(0.0f, 0.98f)] public float memoryTraceDecay = 0.75f;
        [Range(0.02f, 0.50f)] public float adaptationRate = 0.15f;
        public float spatialCellSize = 4.0f;

        [Header("v6.5 Planning & Quantization")]
        [Tooltip("0=Sign, 1=Quantile, 2=Adaptive Q2 (Recommended), 3=Online Voronoi")]
        [Range(0, 3)] public int quantMode = 2;
        [Tooltip("Lookahead steps: 1..6 (fast), 6..20 (Beam Search), 21..128 (Macro-Option Topological Graph T=100+)")]
        [Range(1, 128)] public int rolloutHorizon = 3;
        [Tooltip("1 = standard short rollout; 2..8 = multi-step Beam Search with TD value")]
        [Range(1, 8)] public int beamWidth = 1;
        [Tooltip("Enable v6.5 Hierarchical Macro-Option Topological Value Graph (T=20..100+ hops)")]
        public bool macroHorizon = false;
        [Tooltip("0 = standard champion, 1 = episodic rollback guard")]
        [Range(0, 1)] public int rollbackMode = 0;

        [Header("v6.5 Declarative Sensor Schema (Optional)")]
        public GfitChannelSpec[] channelSchema;

        [Header("v6.5 Offline Ed25519 License (Optional)")]
        [Tooltip("Optional offline GFIT-LIC-V1-... Ed25519 license key (zero internet required).")]
        public string offlineLicenseKey = "";

        [Header("Persistence & Debug")]
        public bool autoLoadBrain = false;
        public string brainFileName = "agent_brain.gmem";
        public bool drawNavigationGizmos = true;

        private IntPtr _handle = IntPtr.Zero;
        private Vector3 _lastNavDir = Vector3.forward;
        private int _lastNavMode = 0;

        public IntPtr NativeHandle => _handle;
        public bool IsInitialized => _handle != IntPtr.Zero;

        // --- Static v6.0 Offline Licensing & Version Helpers ---
        public static uint GetCoreVersion() => GfitNative.gfit_version();
        public static bool IsProUnlocked() => GfitNative.gfit_is_pro() == 1;
        public static int ActivateLicense(string key) => string.IsNullOrEmpty(key) ? -1 : GfitNative.gfit_license_activate(key);
        public static int DeactivateLicense() => GfitNative.gfit_license_deactivate();

        public static int GetLicenseStatus(out uint tier, out ulong expUnix, out uint maxAgents)
            => GfitNative.gfit_license_status(out tier, out expUnix, out maxAgents);

        public static string GetHostHwid()
        {
            var sb = new StringBuilder(64);
            int n = GfitNative.gfit_get_hwid(sb, (uint)sb.Capacity);
            return n > 0 ? sb.ToString() : "UNKNOWN";
        }

        void Awake()
        {
            if (!string.IsNullOrWhiteSpace(offlineLicenseKey))
            {
                ActivateLicense(offlineLicenseKey.Trim());
            }
            if (personalityProfile != null)
            {
                riskSensitivity = personalityProfile.riskSensitivity;
                curiosity = personalityProfile.curiosity;
                memoryTraceDecay = personalityProfile.memoryTraceDecay;
                adaptationRate = personalityProfile.adaptationRate;
                spatialCellSize = personalityProfile.spatialCellSize;
            }
            InitializeBrain();
            if (autoLoadBrain) LoadBrain();
        }

        public void InitializeBrain()
        {
            if (_handle != IntPtr.Zero) GfitNative.gfit_destroy(_handle);
            _handle = GfitNative.gfit_create((uint)observationDimensions, (uint)discreteActionCount, riskSensitivity, curiosity);
            ApplyConfiguration();
            ApplyChannelSchema();
            GfitNative.gfit_spatial_reset(_handle, spatialCellSize);
        }

        public void ApplyConfiguration()
        {
            if (_handle == IntPtr.Zero) return;
            GfitNative.gfit_configure(_handle, riskSensitivity, curiosity, memoryTraceDecay, adaptationRate, spatialCellSize);
            GfitNative.gfit_set_quant_mode(_handle, (uint)Mathf.Clamp(quantMode, 0, 3));
            GfitNative.gfit_set_rollout_horizon(_handle, (uint)Mathf.Clamp(rolloutHorizon, 1, 128));
            GfitNative.gfit_set_beam_width(_handle, (uint)Mathf.Clamp(beamWidth, 1, 8));
            GfitNative.gfit_set_macro_horizon(_handle, macroHorizon || rolloutHorizon > 20 ? 1u : 0u);
            GfitNative.gfit_set_rollback_mode(_handle, (uint)Mathf.Clamp(rollbackMode, 0, 1));
        }

        public void ApplyChannelSchema()
        {
            if (_handle == IntPtr.Zero || channelSchema == null) return;
            int n = Math.Min(channelSchema.Length, observationDimensions);
            for (int i = 0; i < n; i++)
            {
                var c = channelSchema[i];
                GfitNative.gfit_define_channel(_handle, (uint)i, (uint)c.role, c.minVal, c.maxVal);
            }
        }

        public void DefineChannel(int index, GfitChannelRole role, double minVal = 0.0, double maxVal = 0.0)
        {
            if (_handle != IntPtr.Zero && index >= 0 && index < observationDimensions)
                GfitNative.gfit_define_channel(_handle, (uint)index, (uint)role, minVal, maxVal);
        }

        public int GetChannelRelevance(double[] outScores)
        {
            if (_handle == IntPtr.Zero || outScores == null) return 0;
            return GfitNative.gfit_channel_relevance(_handle, outScores, (uint)Math.Min(outScores.Length, observationDimensions));
        }

        public uint GetContextsUsed() => _handle == IntPtr.Zero ? 0u : GfitNative.gfit_contexts_used(_handle);

        public void SetObservationBounds(double[] minValues, double[] maxValues)
        {
            if (_handle != IntPtr.Zero)
                GfitNative.gfit_set_obs_bounds(_handle, minValues, maxValues, (uint)Math.Min(minValues.Length, observationDimensions));
        }

        public void SetChannelFlags(uint[] flags)
        {
            if (_handle != IntPtr.Zero && flags != null)
                GfitNative.gfit_set_channel_flags(_handle, flags, (uint)Math.Min(flags.Length, observationDimensions));
        }

        public void SetLegalActionMask(ulong validMask)
        {
            if (_handle != IntPtr.Zero) GfitNative.gfit_set_action_mask(_handle, validMask);
        }

        public void SetDeterministicSeed(ulong seed)
        {
            if (_handle != IntPtr.Zero) GfitNative.gfit_set_seed(_handle, seed);
        }

        public int DecideDiscrete(double[] obs, double[] goalWeights)
            => _handle == IntPtr.Zero ? 0 : (int)GfitNative.gfit_decide(_handle, obs, goalWeights);

        public double ObserveDiscrete(double[] deltaObs)
            => _handle == IntPtr.Zero ? -1.0 : GfitNative.gfit_observe(_handle, deltaObs);

        public void DecideContinuous(double[] obs, double[] gradV, double[] outControls)
        {
            if (_handle != IntPtr.Zero)
                GfitNative.gfit_decide_continuous(_handle, obs, gradV, outControls, (uint)outControls.Length);
        }

        public void SpatialDecideContinuous2D(
            Vector2 position, float headingRad, Vector2 velocity,
            Vector2 targetPosition, float targetHeadingRad,
            double[] extraObs, double[] outCtrl2)
        {
            if (_handle == IntPtr.Zero || outCtrl2 == null || outCtrl2.Length < 2) return;
            uint exDim = extraObs != null ? (uint)extraObs.Length : 0u;
            GfitNative.gfit_spatial_decide_continuous_2d(
                _handle,
                position.x, position.y, headingRad, velocity.x, velocity.y,
                targetPosition.x, targetPosition.y, targetHeadingRad,
                extraObs, exDim, outCtrl2);
        }

        public int DecideHybrid(double[] obs, double[] goalWeights, double[] gradV, double[] outControls)
        {
            if (_handle == IntPtr.Zero) return 0;
            GfitNative.gfit_decide_hybrid(_handle, obs, goalWeights, gradV, outControls, (uint)outControls.Length, out uint act);
            return (int)act;
        }

        public double ObserveContinuous(double[] controls, double[] deltaObs)
            => _handle == IntPtr.Zero ? -1.0 : GfitNative.gfit_observe_continuous(_handle, controls, (uint)controls.Length, deltaObs);

        public void Reinforce(double rewardDelta)
        {
            if (_handle != IntPtr.Zero) GfitNative.gfit_reinforce(_handle, rewardDelta);
        }

        public int EndEpisode(double episodeScore)
            => _handle == IntPtr.Zero ? 0 : GfitNative.gfit_episode_end(_handle, episodeScore);

        public void MergeAllyKnowledge(GfitEmergentAgent ally, double blendAlpha = 0.25)
        {
            if (_handle != IntPtr.Zero && ally != null && ally.IsInitialized)
                GfitNative.gfit_squad_merge(_handle, ally.NativeHandle, blendAlpha);
        }

        public uint RecordPosition3D(Vector3 pos, Vector3? blockedAhead = null)
        {
            if (_handle == IntPtr.Zero) return 0;
            bool b = blockedAhead.HasValue;
            Vector3 bp = b ? blockedAhead.Value : Vector3.zero;
            return GfitNative.gfit_spatial_visit_3d(_handle, pos.x, pos.y, pos.z, bp.x, bp.y, bp.z, b ? 1 : 0);
        }

        public void SetInventoryMask(ulong mask)
        {
            if (_handle != IntPtr.Zero) GfitNative.gfit_set_inventory_mask(_handle, mask);
        }

        public void RegisterPoi3D(uint id, Vector3 pos, uint kind, uint reqBit = 0, bool resolved = false)
        {
            if (_handle != IntPtr.Zero)
                GfitNative.gfit_register_poi_3d(_handle, id, pos.x, pos.y, pos.z, kind, reqBit, resolved ? 1 : 0);
        }

        public Vector3 QueryNavigation3D(Vector3 pos, out int navMode)
        {
            navMode = -1;
            if (_handle == IntPtr.Zero) return Vector3.zero;
            navMode = GfitNative.gfit_spatial_query_3d(_handle, pos.x, pos.y, pos.z, out double dx, out double dy, out double dz);
            _lastNavDir = new Vector3((float)dx, (float)dy, (float)dz);
            _lastNavMode = navMode;
            return _lastNavDir;
        }

        // --- Native Zero-Alloc Sensor Pack Helpers ---
        public static void EncodeLidar360Heading(double[] rays, double[] vels, double headingRad, double[] out6)
        {
            if (rays != null && vels != null && out6 != null && out6.Length >= 6)
                GfitNative.gfit_sensor_lidar_360_vel_heading_encode(rays, vels, (uint)Math.Min(rays.Length, vels.Length), headingRad, out6);
        }

        public static void EncodeRgbEgoVision(byte[] rgb, byte[] prevRgb, int width, int height, double egoCxNorm, double egoCyNorm, double headingRad, double[] out10)
        {
            if (rgb != null && out10 != null && out10.Length >= 10)
                GfitNative.gfit_sensor_rgb_ego_vision(rgb, prevRgb, (uint)width, (uint)height, egoCxNorm, egoCyNorm, headingRad, out10);
        }

        public static void EncodeImuLocal(double dx, double dy, double headingRad, double vx, double vy, double[] out4)
        {
            if (out4 != null && out4.Length >= 4)
                GfitNative.gfit_sensor_imu_local(dx, dy, headingRad, vx, vy, out4);
        }

        public GfitMetrics GetMetrics()
        {
            GfitMetrics m = default;
            if (_handle != IntPtr.Zero) GfitNative.gfit_get_metrics(_handle, out m);
            return m;
        }

        public bool SaveBrain(string customPath = null)
        {
            if (_handle == IntPtr.Zero) return false;
            string p = string.IsNullOrEmpty(customPath) ? Path.Combine(Application.persistentDataPath, brainFileName) : customPath;
            return GfitNative.gfit_save_memory(_handle, p) == 1;
        }

        public bool LoadBrain(string customPath = null)
        {
            if (_handle == IntPtr.Zero) return false;
            string p = string.IsNullOrEmpty(customPath) ? Path.Combine(Application.persistentDataPath, brainFileName) : customPath;
            return File.Exists(p) && GfitNative.gfit_load_memory(_handle, p) == 1;
        }

        /// Inject lore, faction rules, or live player chat orders (Spanish or English, 0 SGD, < 20 us).
        public uint InjectDirective(string spokenOrLoreText, out uint factionId, out ulong hostileMask)
        {
            factionId = 0; hostileMask = 0;
            if (_handle == IntPtr.Zero || string.IsNullOrEmpty(spokenOrLoreText)) return 0;
            uint mode = GfitNative.gfit_inject_directive(_handle, spokenOrLoreText, out factionId, out hostileMask, out double rk);
            riskSensitivity = (float)rk;
            return mode;
        }

        void OnDrawGizmosSelected()
        {
            if (!drawNavigationGizmos || !Application.isPlaying) return;
            Gizmos.color = _lastNavMode == 2 ? Color.green : (_lastNavMode == 1 ? Color.yellow : Color.cyan);
            Gizmos.DrawRay(transform.position, _lastNavDir * 3.5f);
            Gizmos.DrawWireSphere(transform.position + _lastNavDir * 3.5f, 0.35f);
        }

        void OnDestroy()
        {
            if (_handle != IntPtr.Zero)
            {
                GfitNative.gfit_destroy(_handle);
                _handle = IntPtr.Zero;
            }
        }
    }
}
