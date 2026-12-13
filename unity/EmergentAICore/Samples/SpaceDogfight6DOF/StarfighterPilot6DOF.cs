using UnityEngine;

namespace EmergentAICore.Samples
{
    /// <summary>
    /// 3D Space Dogfight (6-DOF Hybrid Continuous + Discrete Weapons) Demo.
    /// Zero hardcoded flight curves: learns Pitch, Yaw, Throttle & Weapon Firing live from scratch!
    /// </summary>
    [RequireComponent(typeof(GfitEmergentAgent))]
    public class StarfighterPilot6DOF : MonoBehaviour
    {
        public Transform enemyTarget;
        public float turnSpeed = 90f;
        public float thrustSpeed = 25f;

        private GfitEmergentAgent _agent;
        private double[] _prevObs;
        private readonly double[] _controls = new double[3]; // [yaw, pitch, throttle]
        private readonly double[] _goalWeights = { 18.0, 18.0, 10.0, -5.0 };

        void Start()
        {
            _agent = GetComponent<GfitEmergentAgent>();
            _agent.observationDimensions = 4;
            _agent.discreteActionCount = 3; // 0=Hold, 1=FireLaser, 2=Boost
            _agent.InitializeBrain();
        }

        void FixedUpdate()
        {
            if (enemyTarget == null) return;

            Vector3 localDir = transform.InverseTransformDirection((enemyTarget.position - transform.position).normalized);
            float dist = Vector3.Distance(transform.position, enemyTarget.position);

            double yawErr = Mathf.Atan2(localDir.x, localDir.z);
            double pitchErr = -Mathf.Atan2(localDir.y, localDir.z);
            double distErr = (dist - 35.0) / 100.0;
            double[] obs = { yawErr, pitchErr, distErr, 1.0 };

            if (_prevObs != null)
            {
                double[] delta = new double[4];
                for (int i = 0; i < 4; i++) delta[i] = obs[i] - _prevObs[i];
                _agent.ObserveContinuous(_controls, delta);
                _agent.ObserveDiscrete(delta);
            }

            double[] gradV = { yawErr * 3.0, pitchErr * 3.0, distErr * 2.5, 0.0 };
            int weaponAct = _agent.DecideHybrid(obs, _goalWeights, gradV, _controls);

            transform.Rotate((float)_controls[1] * turnSpeed * Time.fixedDeltaTime,
                             (float)_controls[0] * turnSpeed * Time.fixedDeltaTime, 0f, Space.Self);
            float spd = thrustSpeed * (0.6f + 0.4f * Mathf.Clamp01((float)_controls[2] * 0.5f + 0.5f));
            if (weaponAct == 2) spd *= 1.35f;
            transform.position += transform.forward * (spd * Time.fixedDeltaTime);
            _agent.RecordPosition3D(transform.position);

            _prevObs = obs;
        }
    }
}
