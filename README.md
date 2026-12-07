# SwarmBridge v1.0.0 (`swarm_bridge`)

**SwarmBridge** is a thread-safe, namespace-isolated cluster adapter that wraps the pure Sans-I/O [EvoCore](https://github.com) evolutionary kernel into an ergonomic context-manager API (`with bridge.lease()`), complete with discrete/continuous parameter mapping, file-bus consensus synchronization (`sync_bus`), and cross-namespace operational signaling (`emit_signal` / `read_signals`). Designed for distributed multi-worker systems and [ZeroForge](https://github.com) agent swarms.

## Key Capabilities

- **Thread-Safe Lease Context Manager (`with bridge.lease()`):** Wraps `EvoCore.ask() -> tell()` behind a `threading.RLock`, measures wall-clock latency automatically, guarantees single-use reporting via `step.report(score, ok=...)`, and auto-aborts (`ok=False`) if an exception escapes or `report()` is omitted.
- **Declarative Parameter Mapping (`param_specs`):** Automatically projects normalized `[0.0, 1.0]` EvoCore coordinates into discrete choice lists (`["fast", "safe", "deep"]`) or continuous `(low, high)` numeric ranges.
- **Namespace-Isolated Consensus Bus (`sync_bus`):** Exports and imports `consensus_pulse` packets across independent worker nodes sharing the same `namespace` while strictly ignoring foreign namespaces and corrupted JSON files.
- **Cross-Namespace Operational Signals (`emit_signal` / `read_signals`):** Allows specialized subsystems (e.g. `net_io` and `db_pool`) to broadcast structured severity alerts without merging their evolutionary parameter spaces.

## Repository Files

| File | Description |
| :--- | :--- |
| `./swarm_bridge.py` | Thread-safe `SwarmBridge` & `LeaseStep` adapter (`<= 180` code lines). |
| `./evo_core.py` | Bundled Sans-I/O `EvoCore v3.1.0` kernel (`PURE_AST == True`). |
| `./test_swarm_bridge.py` | 7 unit, concurrency, namespace-isolation, and trademark purity tests. |
| `./example_cluster.py` | Multi-node cluster demo (`sync_bus` + cross-namespace alert). |
| `./README.md` | GitHub overview and API guide. |
| `./README.txt` | 6-point technical passport. |
| `./LICENSE` | MIT License (2026, VictorCorth). |

## Quick Start

Requires **Python 3.11+** (zero third-party runtime dependencies).

- **Run unit & concurrency tests:** `python test_swarm_bridge.py`
- **Run cluster demo:** `python example_cluster.py`

## License

Released under the [MIT License](./LICENSE) (Copyright (c) 2026 VictorCorth).