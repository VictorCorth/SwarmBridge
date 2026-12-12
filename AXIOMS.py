"""AXIOMS.py - Hardened SHA-256 Pinning & Runtime Gate for SwarmCluster v3.2.2-Vector (python -O safe)."""

import ast
import hashlib
import json
from pathlib import Path
import sys

PINNED_SHA256 = {
    "vc05_codec.py": "5C52D841284B83C06C0A8E4CDEC61B4C44512345DAA2F2EECF7085DA70513C9A",
    "micro_op_vm.py": "ABB0EF49EEE1E5F500E1983FFF8A8648E72D072891A1C74BE126960963C659CA",
    "vector_core.py": "0D806010001A96DC294D2DBB17D3E83F3365D6662EC6DA698636158DDAF2FBDC",
    "vector_translator.py": "CF6B9C6769C89948D95E824EE5A7B78ACB65DA0D0D74845327CDC2F368F78E9C",
}

PURE_FILES = ("vector_core.py", "vc05_codec.py", "micro_op_vm.py", "swarm_engine.py", "cluster_substrate.py")
ALL_FILES = PURE_FILES + ("vector_translator.py", "universal_translator.py", "slot_router.py", "test_swarm_cluster.py")
FORBIDDEN_IMPORTS = {"os", "sys", "io", "pathlib", "socket", "subprocess", "shutil", "random", "time", "datetime", "json", "pickle", "sqlite3", "urllib", "http", "threading", "multiprocessing", "asyncio"}
FORBIDDEN_CALLS = {"open", "exec", "eval", "compile", "__import__", "input", "print"}

def check_static(root: Path) -> None:
    for mod_name, expected_sha in PINNED_SHA256.items():
        p = root / mod_name
        if not p.is_file():
            raise RuntimeError(f"Missing pinned module: {mod_name}")
        actual = hashlib.sha256(p.read_bytes()).hexdigest().upper()
        if actual != expected_sha:
            raise RuntimeError(f"SHA-256 mismatch for {mod_name}: {actual} != {expected_sha}")

    for doc_name in ("README.md", "README.txt"):
        dp = root / doc_name
        if not dp.is_file():
            raise RuntimeError(f"Missing {doc_name}")
        rb = dp.read_bytes()
        if rb.startswith(b"\xef\xbb\xbf"):
            raise RuntimeError(f"UTF-8 BOM in {doc_name}")
        if any((b < 32 and b not in (9, 10, 13)) or b == 127 for b in rb):
            raise RuntimeError(f"ASCII control byte in {doc_name}")

    for fname in ALL_FILES:
        raw = (root / fname).read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            raise RuntimeError(f"UTF-8 BOM in {fname}")

    for fname in PURE_FILES:
        tree = ast.parse((root / fname).read_text(encoding="utf-8"), filename=fname)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.name.split(".")[0] in FORBIDDEN_IMPORTS:
                        raise RuntimeError(f"Forbidden import {a.name} in {fname}")
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.module.split(".")[0] in FORBIDDEN_IMPORTS:
                    raise RuntimeError(f"Forbidden import {node.module} in {fname}")
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id in FORBIDDEN_CALLS:
                    raise RuntimeError(f"Forbidden call {node.func.id} in {fname}")
            if fname in ("vector_core.py", "vc05_codec.py", "micro_op_vm.py") and isinstance(node, (ast.Dict, ast.DictComp)):
                raise RuntimeError(f"Zero-Dict violated in {fname}")

def main() -> int:
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    check_static(root)
    import test_swarm_cluster
    st = test_swarm_cluster.run_all_tests()
    summary = f"AXIOMS_OK | SwarmCluster v3.2.2-Vector | 5k_ticks={st['ms_5k']}ms ({st['ticks_per_sec']} ticks/s) | VC05_exchanged={st['pulses_exchanged']}"
    print(summary)
    print(json.dumps({"passed": True, "score": 10.0, "invariants_ok": True, "summary": summary, "stats": st}))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
