# -*- coding: utf-8 -*-
"""Offline unit and concurrency test suite for SwarmBridge v1.0.0."""

import ast
from concurrent.futures import ThreadPoolExecutor
import json
import pathlib
import shutil
import tempfile

from evo_core import SwarmConfig
from swarm_bridge import SwarmBridge

ROOT = pathlib.Path(__file__).resolve().parent


def test_01_utf8_and_pure_evo_core() -> None:
    for fn in ("swarm_bridge.py", "evo_core.py", "test_swarm_bridge.py", "example_cluster.py"):
        raw = (ROOT / fn).read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM in {fn}"
    tree = ast.parse((ROOT / "evo_core.py").read_text(encoding="utf-8"))
    forbidden = {"os", "sys", "socket", "subprocess", "pathlib", "random", "time", "threading", "json"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert not any(a.name.split(".")[0] in forbidden for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            assert node.module.split(".")[0] not in forbidden


def test_02_param_mapping_lists_and_ranges() -> None:
    br = SwarmBridge("ns_map", {"mode": ["fast", "safe", "deep"], "lr": (0.1, 0.5), "steps": [2, 10]})
    m0 = br._map_params({"mode": 0.0, "lr": 0.0, "steps": 0.0})
    m1 = br._map_params({"mode": 1.0, "lr": 1.0, "steps": 1.0})
    assert m0 == {"mode": "fast", "lr": 0.1, "steps": 2}
    assert m1 == {"mode": "deep", "lr": 0.5, "steps": 10}


def test_03_lease_lifecycle_and_auto_abort() -> None:
    br = SwarmBridge("ns_lease", {"x": (0.0, 1.0)})
    with br.lease() as step:
        assert 0.0 <= step.params["x"] <= 1.0
        assert step.report(0.9, ok=True, latency_ms=10.0) is True
        assert step.report(0.5, ok=True, latency_ms=10.0) is False
    with br.lease() as unrep:
        pass
    assert unrep.reported is True


def test_04_multithreaded_lease_safety() -> None:
    br = SwarmBridge("ns_mt", {"a": (0.0, 1.0), "b": ["x", "y", "z"]})

    def worker(i: int) -> bool:
        with br.lease() as step:
            val = step.params["a"]
            return step.report(1.0 - abs(val - 0.5), ok=(i % 5 != 0))

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(worker, range(60)))
    assert all(results)


def test_05_sync_bus_namespace_isolation_and_corrupt_json() -> None:
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="sb_bus_"))
    try:
        cfg = SwarmConfig(collapse_win_threshold=20)
        na = SwarmBridge("cluster_alpha", {"x": (0.0, 1.0)}, bus_dir=tmp, config=cfg)
        nb = SwarmBridge("cluster_alpha", {"x": (0.0, 1.0)}, bus_dir=tmp, config=cfg)
        other = SwarmBridge("cluster_beta", {"x": (0.0, 1.0)}, bus_dir=tmp, config=cfg)

        for node, hi in ((na, 0.95), (other, 0.99)):
            for step in range(16):
                with node.lease() as st:
                    if step < 2:
                        st.report(0.0, ok=False, latency_ms=10.0)
                    else:
                        st.report(hi, ok=True, latency_ms=10.0)
            assert node.core.champion.trials >= 3

        (tmp / "pulse_cluster_alpha_corrupt.json").write_text("{broken_json", encoding="utf-8")
        assert na.sync_bus() == 0
        assert other.sync_bus() == 0
        assert nb.sync_bus() >= 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_06_cross_namespace_signals() -> None:
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="sb_sig_"))
    try:
        net_node = SwarmBridge("net_io", {"x": (0.0, 1.0)}, bus_dir=tmp)
        db_node = SwarmBridge("db_pool", {"x": (0.0, 1.0)}, bus_dir=tmp)
        assert net_node.emit_signal("upstream_timeout", severity="warn") is True
        all_sigs = db_node.read_signals()
        assert len(all_sigs) == 1 and all_sigs[0]["namespace"] == "net_io" and all_sigs[0]["topic"] == "upstream_timeout"
        assert db_node.read_signals(target_namespace="db_pool") == []
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_07_no_banned_lore_or_trademarks() -> None:
    banned = tuple("".join(p) for p in [
        ("ge", "th"), ("rea", "per"), ("qua", "rian"), ("omni-", "tool"), ("mass ", "effect"),
    ])
    for fp in sorted(ROOT.rglob("*")):
        if fp.is_file() and ".git" not in fp.parts and "__pycache__" not in fp.parts:
            if fp.suffix.lower() in {".py", ".txt", ".md", ".json"}:
                low = fp.read_text(encoding="utf-8", errors="ignore").lower()
                for term in banned:
                    assert term not in low, f"Banned term {term!r} found in {fp.name}"


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for fn in fns:
        fn()
        print(f"[OK ] {fn.__name__}")
    print(f"SWARM_BRIDGE_TESTS: {len(fns)}/{len(fns)} ALL OK")
