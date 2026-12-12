========================================
SWARMBRIDGE v3.2.2-VECTOR - TECHNICAL PASSPORT
Status: OPEN RELEASE PACKAGE (No personal data)
========================================

IN PLAIN ENGLISH (What this does in 20 seconds)
Think of SwarmBridge as an immune system and radio network for a team of cooperating worker nodes in RAM. Workers share compact binary status pulses, split into specialized sub-teams when conditions shift, and merge back together once they agree on a solution. Before any outside data is trusted, it passes through a strict quarantine checkpoint that verifies cryptographic signatures and filters out poisoned outliers using median statistics. Everything happens in memory with zero disk clutter and verified SHA-256 module integrity.

1. PURPOSE OF THIS VERSION
Resident zero-I/O vector-byte cluster swarm in RAM with SHA-256 shared-module pinning, geometric anchor budding/merging, MicroOpVM consensus aggregation, PROBATION + RAIM (Median + MAD) quarantine, and HMAC-SHA256[:8] peer gateway.
Author & Ecosystem: https://github.com/VictorCorth

2. DIRECTORY MAP (./)
- cluster_substrate.py    : PURE_AST == True RAM cluster topology (geometric budding/merging, TTL melting, SynapseTable).
- swarm_engine.py         : PURE_AST == True AutonomousSwarm, CloneEnsemble, RaimAggregator (Median+MAD), CusumDetector.
- universal_translator.py : BinaryExperienceVault (39B/43B checkpoints) & SwarmGateway (HMAC + PROBATION + UI toggle).
- vector_core.py / vector_translator.py / vc05_codec.py / micro_op_vm.py : SHA-256 pinned vector-byte core modules.
- slot_router.py / test_swarm_cluster.py / AXIOMS.py : Loopback router, E2E suite, python -O safe gate.
- LICENSE / .gitignore / .gitattributes : MIT License (VictorCorth), clean repo ignores, * text=auto.

3. ARCHITECTURE & CONTROL FLOW
1) ClusterSubstrate spawns VectorCore nodes (1 <= dims <= 16) and tracks telemetry drift via CusumDetector.
2) Drift triggers geometric budding; converged nodes merge; SynapseTable weights guide vector interpolation.
3) Incoming peer frames pass PROBATION: HMAC-SHA256[:8] verification + RAIM Median/MAD outlier rejection.

4. KEY INVARIANTS & CONSTRAINTS
- SHA-256 pinned shared modules; PURE_AST == True & Zero-I/O in substrate/engine; python -O safe RuntimeError checks.

5. RUN & VERIFICATION INSTRUCTIONS
python AXIOMS.py && python -O AXIOMS.py && python test_swarm_cluster.py

6. CURRENT STATUS
- AXIOMS.py & python -O AXIOMS.py: PASSED (score=10.0) | Speed: 5,000 ticks in ~104.7 ms (~47,750 ticks/s).
