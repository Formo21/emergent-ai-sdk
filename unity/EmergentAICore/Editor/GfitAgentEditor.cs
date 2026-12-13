#if UNITY_EDITOR
using UnityEditor;
using UnityEngine;

namespace EmergentAICore.Editor
{
    [CustomEditor(typeof(GfitEmergentAgent))]
    public class GfitAgentEditor : UnityEditor.Editor
    {
        private static string TierName(uint tier) => tier switch
        {
            1 => "PRO",
            2 => "STUDIO",
            3 => "OEM",
            _ => "LITE"
        };

        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            var agent = (GfitEmergentAgent)target;

            EditorGUILayout.Space(8);
            EditorGUILayout.LabelField("Emergent AI Core v6.5 — Live Runtime Telemetry", EditorStyles.boldLabel);

            if (Application.isPlaying && agent.IsInitialized)
            {
                var m = agent.GetMetrics();
                GfitEmergentAgent.GetLicenseStatus(out uint tier, out _, out uint maxAg);
                uint ctxUsed = agent.GetContextsUsed();
                string capStr = maxAg == 0 ? "Unlimited" : maxAg.ToString();

                EditorGUILayout.HelpBox(
                    $"Core v{GfitEmergentAgent.GetCoreVersion()} | Tier: {TierName(tier)} (Max Agents: {capStr}) | Contexts: {ctxUsed}/1024\n" +
                    $"World-Model RMSE: {m.emaRmse:F4} | 6-DOF RMSE: {m.contRmse:F4}\n" +
                    $"Observations: {m.totalObservations} (6-DOF: {m.continuousObservations}) | Best Score: {m.bestEpisodeScore:F1}\n" +
                    $"3D Cells Explored: {m.visitedCells} | Active POIs: {m.activePois} | Last Action: #{m.lastAction}",
                    MessageType.Info);

                EditorGUILayout.BeginHorizontal();
                if (GUILayout.Button("Apply Config")) { agent.ApplyConfiguration(); agent.ApplyChannelSchema(); }
                if (GUILayout.Button("Save Brain (.gmem)")) agent.SaveBrain();
                if (GUILayout.Button("Load Brain")) agent.LoadBrain();
                if (GUILayout.Button("Reset Tabula Rasa")) agent.InitializeBrain();
                EditorGUILayout.EndHorizontal();
                Repaint();
            }
            else
            {
                EditorGUILayout.HelpBox("Enter Play Mode to view live v6.5 adaptation metrics, Beam/Macro-Horizon contexts, license status, and save/load learned brains.", MessageType.None);
            }
        }
    }
}
#endif
