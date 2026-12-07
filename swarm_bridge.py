"""swarm_bridge.py - Thread-safe SwarmBridge adapter over Sans-I/O EvoCore (UTF-8 without BOM)."""

from contextlib import contextmanager
import json
import os
import pathlib
import threading
import time
from typing import Any, Dict, Iterator, List, Optional

from evo_core import EvoCore, SwarmConfig


class LeaseStep:
    """Thread-safe lease step / bridge facade over EvoCore."""

    def __init__(self, bridge: "SwarmBridge", ticket_id: int, params: Dict[str, Any]) -> None:
        self._bridge = bridge
        self.ticket_id = ticket_id
        self.params = params
        self._t0 = time.perf_counter()
        self.reported = False

    def report(self, score: float, ok=True, latency_ms=None) -> bool:
        if self.reported:
            return False
        self.reported = True
        dt = float(latency_ms) if latency_ms is not None else max(1.0, (time.perf_counter() - self._t0) * 1000.0)
        with self._bridge._lock:
            self._bridge.core.feed_entropy(os.urandom(16))
        return self._bridge.core.tell(self.ticket_id, float(score), dt, bool(ok))


class SwarmBridge:
    """Thread-safe lease step / bridge facade over EvoCore."""

    def __init__(self, namespace: Any, param_specs: Dict[str, Any], bus_dir: Optional[Any] = None, config: Optional[SwarmConfig] = None) -> None:
        self.namespace = str(namespace)
        self.param_specs = dict(param_specs)
        self.bus_dir = pathlib.Path(bus_dir) if bus_dir else None
        self._lock = threading.RLock()
        self._node_id = os.urandom(6).hex()
        self.core = EvoCore(base_params={k: 0.5 for k in self.param_specs}, config=config, initial_entropy=os.urandom(32))

    def _map_params(self, raw_params: Dict[str, float]) -> Dict[str, Any]:
        out = {}
        for k, spec in self.param_specs.items():
            u = max(0.0, min(1.0, float(raw_params.get(k, 0.5))))
            if isinstance(spec, (list, tuple)) and len(spec) == 2 and isinstance(spec[0], (int, float)):
                lo, hi = spec
                out[k] = int(round(lo + u * (hi - lo))) if isinstance(lo, int) and isinstance(hi, int) else round(float(lo) + u * (float(hi) - float(lo)), 6)
            else:
                out[k] = spec[min(len(spec)-1, int(u*len(spec)))]
        return out

    @contextmanager
    def lease(self) -> Iterator[LeaseStep]:
        with self._lock:
            tid, raw = self.core.ask()
        step = LeaseStep(self, tid, self._map_params(raw))
        try:
            yield step
        finally:
            if not step.reported:
                with self._lock:
                    step.report(0.0, ok=False)

    def sync_bus(self) -> int:
        if not self.bus_dir:
            return 0
        self.bus_dir.mkdir(parents=True, exist_ok=True)
        with self._lock:
            pulse = self.core.export_consensus_pulse()
            payload = {
                'namespace': self.namespace,
                'node_id': self._node_id,
                'ts': time.time(),
                'pulse': pulse
            }
            tmp_path = self.bus_dir / f'pulse_{self.namespace}_{self._node_id}.tmp'
            dst_path = self.bus_dir / f'pulse_{self.namespace}_{self._node_id}.json'
            tmp_path.write_text(json.dumps(payload), encoding='utf-8')
            os.replace(tmp_path, dst_path)
        imported = 0
        for p in sorted(self.bus_dir.glob('pulse_*.json')):
            try:
                data = json.loads(p.read_text(encoding='utf-8'))
                if data['namespace'] == self.namespace and data['node_id'] != self._node_id:
                    with self._lock:
                        if self.core.ingest_consensus_pulse(data.get('pulse', {})) > 0:
                            imported += 1
            except json.JSONDecodeError:
                pass
        return imported

    def emit_signal(self, topic: str, severity: str = "info") -> bool:
        if not self.bus_dir:
            return False
        self.bus_dir.mkdir(parents=True, exist_ok=True)
        signal_path = self.bus_dir / f'signal_{int(time.time()*1000)}_{os.urandom(3).hex()}.json'
        payload = {
            'namespace': self.namespace,
            'node_id': self._node_id,
            'topic': str(topic),
            'severity': str(severity),
            'ts': time.time()
        }
        signal_path.write_text(json.dumps(payload), encoding='utf-8')
        return True

    def read_signals(self, target_namespace: Optional[str] = None) -> List[Dict[str, Any]]:
        signals = []
        for p in sorted(self.bus_dir.glob('signal_*.json')):
            try:
                data = json.loads(p.read_text(encoding='utf-8'))
                if not target_namespace or data['namespace'] == target_namespace:
                    signals.append(data)
            except json.JSONDecodeError:
                pass
        return signals
