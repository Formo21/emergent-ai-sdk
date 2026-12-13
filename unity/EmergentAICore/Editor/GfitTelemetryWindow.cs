#if UNITY_EDITOR
using UnityEditor;
using UnityEngine;

namespace EmergentAICore.Editor
{
    public class GfitTelemetryWindow : EditorWindow
    {
        private Vector2 _scroll;

        [MenuItem("Window/Emergent AI Core/Telemetry Monitor")]
        public static void ShowWindow()
        {
            GetWindow<GfitTelemetryWindow>("Emergent AI Telemetry");
        }

        void OnGUI()
        {
            GUILayout.Label("Emergent AI Core v6.5 — Live Multi-Agent Telemetry", EditorStyles.boldLabel);
            if (!Application.isPlaying)
            {
                EditorGUILayout.HelpBox("Start Play Mode to inspect all active GfitEmergentAgent instances in real time.", MessageType.Info);
                return;
            }

            GfitEmergentAgent.GetLicenseStatus(out uint tier, out _, out uint maxAg);
            string tierStr = tier switch { 1 => "PRO", 2 => "STUDIO", 3 => "OEM", _ => "LITE" };
            var agents = FindObjectsByType<GfitEmergentAgent>(FindObjectsSortMode.None);
            EditorGUILayout.LabelField($"Core v{GfitEmergentAgent.GetCoreVersion()} | Tier: {tierStr} | HWID: {GfitEmergentAgent.GetHostHwid()} | Active Agents: {agents.Length}" + (maxAg > 0 ? $"/{maxAg}" : ""));
            EditorGUILayout.Space(4);

            _scroll = EditorGUILayout.BeginScrollView(_scroll);
            foreach (var a in agents)
            {
                if (!a.IsInitialized) continue;
                var m = a.GetMetrics();
                EditorGUILayout.BeginVertical("box");
                EditorGUILayout.LabelField($"{a.gameObject.name}  [Act #{m.lastAction} | Ctx {a.GetContextsUsed()}/1024 | T={a.rolloutHorizon}, B={a.beamWidth}]", EditorStyles.boldLabel);
                EditorGUILayout.LabelField($"RMSE: {m.emaRmse:F4} | 6-DOF RMSE: {m.contRmse:F4} | Obs: {m.totalObservations} | 3D Cells: {m.visitedCells} | Best: {m.bestEpisodeScore:F1}");
                EditorGUILayout.EndVertical();
            }
            EditorGUILayout.EndScrollView();
            Repaint();
        }
    }
}
#endif
