# SwarmBridge

Resident zero-I/O vector-byte cluster swarm in RAM with `SHA-256` module pinning, geometric anchor budding/merging, `RAIM` (`Median + MAD`) outlier isolation, and `HMAC-SHA256[:8]` peer gateway.

Author: https://github.com/VictorCorth

## 1. The Problem & What This Solves

**The Pain:** When multiple optimization workers share telemetry over a network or process boundary, a single poisoned or glitching node can corrupt the entire swarm's state, while regime shifts leave single-cluster optimizers stuck.

**The Solution:** **SwarmBridge** acts as an in-memory immune system and dynamic cluster coordinator. It spawns specialized sub-clusters automatically when drift is detected, merges them once they converge, and screens every incoming peer pulse through a **PROBATION** quarantine gate (`HMAC-SHA256[:8]` signature check + `RAIM` median/MAD outlier rejection) before allowing any external data to influence local nodes.

**Part of a Single Drop-In Autopilot in RAM:**
**EvoCore** (optimization engine) + **SwarmBridge** (cluster swarm & numeric translator) + **VC05-Protocol** (39-byte binary pulse transport) form **one unified plug-in autopilot** for any Python application.

You do **not** need to rewrite your existing program. Simply attach this module alongside your main loop: your program feeds it raw telemetry numbers, and the autopilot runs in RAM to tune parameters, filter out noisy spikes, and save learned experience into a tiny **39-byte** binary file.

```text
[Your App] ──(raw metrics)──> [SwarmBridge] (translator + RAIM quarantine + cluster swarm)
                                    │  ▲
                       (ask/tell)   ▼  │ (39B / 43B VC05 binary pulses)
                                [EvoCore] <────> [VC05-Protocol] (framing + MicroOpVM)
```

## 2. How You Use It in Real Life

- **Multi-Regime Workload Adaptation:** When network latency or load shifts suddenly, `CusumDetector` detects the regime change and `ClusterSubstrate` buds a new sub-cluster without losing the previous regime's optimum.
- **Safe Peer-to-Peer Experience Sharing:** Enable `SwarmGateway` with a shared `auth_key` to exchange `43B` `VC05` achievements across nodes while automatically rejecting forged signatures or adversarial spikes.

## 3. Quick Start (Copy & Run)

Run from the repository root (`./`):

```bash
# 1. Run SHA-256 module pinning & static/runtime gate
python AXIOMS.py

# 2. Verify that RuntimeError checks remain active under Python -O
python -O AXIOMS.py

# 3. Run full end-to-end swarm, RAIM, HMAC & 5,000-tick benchmark suite
python test_swarm_cluster.py
```

```python
from cluster_substrate import ClusterSubstrate
from universal_translator import SwarmGateway

sub = ClusterSubstrate(max_nodes=8)
nid = sub.spawn_node(species_id=0x3001, dims=4)
sub.begin_tick()
arm, vec = sub.ask_vec(nid)
sub.tell_vec(nid, arm, vec, [10.0, 10.1, 9.9, 10.0], (0.85, 0.9), 0.85)
gw = SwarmGateway(substrate=sub, share_experience=False)
print(f"pulse={len(gw.export_node_pulse(nid))}B active={sub.active_ids()}")
```

## 4. Under the Hood (Deep Technical Dive)

### Fault Tolerance & Swarm Topology
- **CUSUM Drift & Geometric Budding:** `CusumDetector` tracks standardized telemetry residuals; crossing `drift_bud_threshold` spawns a child `VectorCore` node and reinforces a directed edge in `SynapseTable`.
- **RAIM Quarantine (`Median + MAD`):** Incoming peer vectors are screened against active cluster anchors using Modified Z-Score (`0.6745 * |x - median| / MAD > 3.5`), isolating poisoned channels (`CloneEnsemble`) and rejecting outlier pulses before ingestion.
- **`MicroOpVM` Consensus Aggregation:** Optional `agg_bytecode` programs execute deterministically inside `MicroOpVM` to blend incoming peer vectors with local anchors.
- **Cryptographic Module Pinning:** `AXIOMS.py` verifies exact uppercase `SHA-256` digests of `vc05_codec.py`, `micro_op_vm.py`, `vector_core.py`, and `vector_translator.py` using explicit `raise RuntimeError(...)` guards that cannot be stripped by `python -O`.

### Benchmarks & Invariants

| Metric | Verified Value | Details |
| :--- | :---: | :--- |
| Swarm Throughput | `~47,750 ticks/s` | `5,000` multi-node ticks + binary `VC05` exchange in `~104.7 ms` |
| Outlier Isolation | `100%` | `CloneEnsemble` & `PROBATION` RAIM reject `9.5x` poisoned spikes |
| Optimization Safety | `-O` hardened | Explicit `raise RuntimeError` checks + `SHA-256` module pinning |

For the complete 6-section specification and directory map, see [`README.txt`](./README.txt).
