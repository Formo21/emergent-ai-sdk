using UnityEngine;

namespace EmergentAICore.Samples
{
    /// <summary>
    /// Universal Key -> Locked Door Backtracking & 3D Frontier Exploration Demo.
    /// </summary>
    [RequireComponent(typeof(GfitEmergentAgent))]
    public class KeyDoorExplorerAgent : MonoBehaviour
    {
        public Transform keyTransform;
        public Transform lockedDoorTransform;
        public float moveSpeed = 6f;

        private GfitEmergentAgent _agent;
        private ulong _inventoryMask = 0;
        private bool _hasKey = false;

        void Start()
        {
            _agent = GetComponent<GfitEmergentAgent>();
            // Register Locked Door (kind=1, requires inventory bit 2) & Key (kind=0)
            if (lockedDoorTransform != null)
                _agent.RegisterPoi3D(1, lockedDoorTransform.position, kind: 1, reqBit: 2, resolved: false);
            if (keyTransform != null)
                _agent.RegisterPoi3D(2, keyTransform.position, kind: 0, reqBit: 0, resolved: false);
        }

        void FixedUpdate()
        {
            _agent.RecordPosition3D(transform.position);
            Vector3 dir = _agent.QueryNavigation3D(transform.position, out int navMode);
            if (dir.sqrMagnitude > 0.01f)
            {
                transform.position += dir * (moveSpeed * Time.fixedDeltaTime);
                transform.forward = Vector3.Slerp(transform.forward, dir, 0.2f);
            }

            if (!_hasKey && keyTransform != null && Vector3.Distance(transform.position, keyTransform.position) < 1.5f)
            {
                _hasKey = true;
                _inventoryMask |= (1UL << 2);
                _agent.SetInventoryMask(_inventoryMask);
                _agent.RegisterPoi3D(2, keyTransform.position, kind: 0, reqBit: 0, resolved: true);
                keyTransform.gameObject.SetActive(false);
                // Native DLL automatically switches to mode=2 and backtracks to lockedDoorTransform!
            }
        }
    }
}
