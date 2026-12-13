using System;
using System.Collections.Generic;
using UnityEngine;

namespace EmergentAICore
{
    /// <summary>
    /// Evaluates 500 - 5,000 GfitEmergentAgents in parallel across CPU cores in a SINGLE native call!
    /// </summary>
    public class GfitSwarmBatchManager : MonoBehaviour
    {
        public List<GfitEmergentAgent> agents = new List<GfitEmergentAgent>();
        private IntPtr[] _handles;
        private double[] _obsFlat;
        private double[] _gwFlat;
        private uint[] _outActs;

        public uint[] DecideAllParallel(double[][] observations, double[][] goalWeights)
        {
            int n = agents.Count;
            if (n == 0) return Array.Empty<uint>();
            int od = agents[0].observationDimensions;

            if (_handles == null || _handles.Length != n)
            {
                _handles = new IntPtr[n];
                _obsFlat = new double[n * od];
                _gwFlat = new double[n * od];
                _outActs = new uint[n];
            }

            for (int i = 0; i < n; i++)
            {
                _handles[i] = agents[i].NativeHandle;
                Array.Copy(observations[i], 0, _obsFlat, i * od, od);
                Array.Copy(goalWeights[i], 0, _gwFlat, i * od, od);
            }

            GfitNative.gfit_decide_batch(_handles, _obsFlat, _gwFlat, _outActs, (uint)n);
            return _outActs;
        }
    }
}
