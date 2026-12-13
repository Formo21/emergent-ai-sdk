using UnityEngine;

namespace EmergentAICore
{
    public enum PersonalityPreset
    {
        Custom,
        AggressiveAce,
        CautiousGuard,
        CuriousExplorer,
        TacticalStrategist,
        SwarmDrone
    }

    [CreateAssetMenu(fileName = "NewAIPersonality", menuName = "Emergent AI Core/Personality Profile")]
    public class GfitPersonalityProfile : ScriptableObject
    {
        public PersonalityPreset preset = PersonalityPreset.TacticalStrategist;
        [Range(0.1f, 4.0f)] public float riskSensitivity = 1.2f;
        [Range(0.0f, 1.0f)] public float curiosity = 0.18f;
        [Range(0.0f, 0.98f)] public float memoryTraceDecay = 0.75f;
        [Range(0.02f, 0.50f)] public float adaptationRate = 0.15f;
        public float spatialCellSize = 4.0f;

        public void ApplyPreset()
        {
            switch (preset)
            {
                case PersonalityPreset.AggressiveAce:
                    riskSensitivity = 0.55f; curiosity = 0.25f; memoryTraceDecay = 0.80f; adaptationRate = 0.20f;
                    break;
                case PersonalityPreset.CautiousGuard:
                    riskSensitivity = 2.40f; curiosity = 0.08f; memoryTraceDecay = 0.82f; adaptationRate = 0.12f;
                    break;
                case PersonalityPreset.CuriousExplorer:
                    riskSensitivity = 1.00f; curiosity = 0.45f; memoryTraceDecay = 0.70f; adaptationRate = 0.22f;
                    break;
                case PersonalityPreset.SwarmDrone:
                    riskSensitivity = 0.90f; curiosity = 0.14f; memoryTraceDecay = 0.65f; adaptationRate = 0.18f;
                    break;
                case PersonalityPreset.TacticalStrategist:
                    riskSensitivity = 1.25f; curiosity = 0.18f; memoryTraceDecay = 0.78f; adaptationRate = 0.15f;
                    break;
            }
        }
    }
}
