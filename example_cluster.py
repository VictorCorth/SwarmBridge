# -*- coding: utf-8 -*-
"""Cluster demo: two nodes sharing consensus pulses in one namespace + cross-namespace alert."""

import pathlib
import shutil
import tempfile

from evo_core import SwarmConfig
from swarm_bridge import SwarmBridge


def main() -> None:
    bus_dir = pathlib.Path(tempfile.mkdtemp(prefix="swarm_cluster_demo_"))
    try:
        cfg = SwarmConfig(collapse_win_threshold=20)
        specs = {"batch_size": list((16, 32, 64)), "timeout_s": (0.5, 5.0)}
        worker_a = SwarmBridge("ingest_pool", specs, bus_dir=bus_dir, config=cfg)
        worker_b = SwarmBridge("ingest_pool", specs, bus_dir=bus_dir, config=cfg)
        storage_guard = SwarmBridge("storage_pool", {"flush_ms": list((50, 100, 250))}, bus_dir=bus_dir)

        for step in range(16):
            with worker_a.lease() as lease:
                if step < 2:
                    lease.report(score=0.0, ok=False, latency_ms=10.0)
                else:
                    lease.report(score=0.95, ok=True, latency_ms=10.0)

        worker_a.sync_bus()
        imported = worker_b.sync_bus()

        worker_a.emit_signal("high_ingest_rate", severity="warn")
        alerts = storage_guard.read_signals(target_namespace="ingest_pool")

        print(f"CLUSTER_DEMO_OK: imported_pulses={imported} alerts={len(alerts)} topic={alerts[0]['topic']}")
    finally:
        shutil.rmtree(bus_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
