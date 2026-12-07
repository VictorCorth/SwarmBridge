================================================================================
SWARM_BRIDGE_V1_0_0 — TECHNICAL PASSPORT
Status: OPEN RELEASE PACKAGE (No personal data)
================================================================================

1. PURPOSE OF THIS VERSION
--------------------------------------------------------------------------------
swarm_bridge v1.0.0 is a thread-safe, namespace-isolated cluster facade over the
pure Sans-I/O EvoCore v3.1.0 kernel (https://github.com).
It provides context-managed parameter leases (with bridge.lease()), discrete
and continuous parameter mapping, file-bus consensus synchronization (sync_bus),
and cross-namespace signaling (emit_signal / read_signals).

2. DIRECTORY MAP (./)
--------------------------------------------------------------------------------
- ./swarm_bridge.py      : thread-safe SwarmBridge & LeaseStep facade.
- ./evo_core.py          : pure Sans-I/O EvoCore v3.1.0 kernel (PURE_AST == True).
- ./test_swarm_bridge.py : 7 unit, concurrency, and repository purity tests.
- ./example_cluster.py   : two-node sync_bus & cross-namespace signal demo.
- ./README.md            : GitHub documentation in English.
- ./README.txt           : this 6-point technical passport.
- ./LICENSE              : MIT License (2026, VictorCorth).
- ./.gitattributes       : line-ending normalization (* text=auto).
- ./.gitignore           : ignores __pycache__/, *.pyc, *.zip.

3. ARCHITECTURE & CONTROL FLOW
--------------------------------------------------------------------------------
1) Initialize SwarmBridge(namespace, param_specs, bus_dir=...).
2) Acquire mapped parameters via `with bridge.lease() as step:` and report
   results via `step.report(score, ok=...)`.
3) Synchronize consensus pulses within the same namespace via `bridge.sync_bus()`
   and broadcast cross-subsystem events via `emit_signal()` / `read_signals()`.

4. KEY INVARIANTS & CONSTRAINTS
--------------------------------------------------------------------------------
- ./evo_core.py maintains strict Sans-I/O purity (PURE_AST == True).
- sync_bus() only ingests pulses matching the bridge's own namespace and safely
  skips malformed JSON files.
- All files are encoded strictly in UTF-8 without BOM.

5. RUN & VERIFICATION INSTRUCTIONS
--------------------------------------------------------------------------------
  cd ./swarm_bridge_v1_github
  python test_swarm_bridge.py
  python example_cluster.py

6. CURRENT STATUS
--------------------------------------------------------------------------------
- All 7 tests in test_swarm_bridge.py and example_cluster.py pass.
- Repository verified clean of UTF-8 BOM, caches, and third-party trademarks.
- Packaged externally into ../swarm_bridge_v1_github.zip for GitHub publication.
================================================================================