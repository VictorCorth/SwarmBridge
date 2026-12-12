"""test_swarm_cluster.py - End-to-End Runtime Suite for SwarmCluster v3.2.2-Vector."""

from pathlib import Path
import tempfile
import time
from cluster_substrate import ClusterSubstrate
from micro_op_vm import MicroOpVM, OP_MIX25, OP_NOP
from slot_router import SLOT_A_SYNTHESIS, SLOT_B_RECON
from swarm_engine import AutonomousSwarm, CloneEnsemble
from universal_translator import BinaryExperienceVault, SwarmGateway
from vc05_codec import FLAG_ACHIEVEMENT, encode_vector_frame
from vector_translator import VectorTranslator

def run_all_tests() -> dict:
    if SLOT_A_SYNTHESIS.base_url != "http://127.0.0.1" or SLOT_B_RECON.base_url != "http://127.0.0.1":
        raise RuntimeError("Invalid slot_router loopback base_url")

    # 1. CloneEnsemble with poisoned channel isolation
    ens = CloneEnsemble(z_threshold=3.0)
    res = ens.evaluate([10.0, 10.02, 9.98, 10.01, 95.0])
    if res.poisoned_channel != 4 or not (9.9 <= res.consensus_value <= 10.1):
        raise RuntimeError(f"CloneEnsemble failed to isolate poisoned channel 4: {res}")

    # 2. AutonomousSwarm spawn_subcluster + step + shutdown_zero_trace
    auto_sw = AutonomousSwarm(max_clusters=4)
    cid = auto_sw.spawn_subcluster("vec_species", {"a": 0.4, "b": 0.6})
    summ = auto_sw.step_cluster(cid, [10.0, 10.1, 9.9, 10.05], lambda p, c: (0.85, 5.0, True))
    if summ.cluster_id != cid or summ.best_fitness < 0.85:
        raise RuntimeError("AutonomousSwarm step failed")
    auto_sw.shutdown_zero_trace()

    # 3. ClusterSubstrate geometric budding/merging, MicroOpVM & multi-dim (1..16)
    sp = 0x42420001
    vm_prog = bytes([OP_MIX25, (0 << 4) | 1, OP_NOP, 0x00])
    sub = ClusterSubstrate(max_nodes=8, default_ttl=40, default_burst=8, drift_bud_threshold=3.5, merge_radius=0.12)
    n1 = sub.spawn_node(sp, dims=4, initial_anchor=(0.4, 0.5, 0.5, 0.5), ttl_ticks=50, agg_bytecode=vm_prog)
    bud_id = None
    for step in range(1, 12):
        sub.begin_tick()
        arm, vec = sub.ask_vec(n1)
        tel = [10.0, 10.02, 9.98, 10.01] if step <= 5 else [17.0, 17.1, 16.9, 17.05]
        _, bid, _ = sub.tell_vec(n1, arm, vec, tel, (0.6 + step * 0.02, 0.8), 0.6 + step * 0.02, auto_bud=True)
        if bid is not None:
            bud_id = bid
    if bud_id is None or sub.synapses.weight(n1, bud_id) <= 0.0:
        raise RuntimeError("Geometric budding or SynapseTable reinforcement failed")
    sub.merge_converged(sp)

    for d in (1, 2, 3, 4, 8, 16):
        d_sub = ClusterSubstrate(max_nodes=4)
        dn = d_sub.spawn_node(0x5500 + d, dims=d)
        d_sub.begin_tick()
        da, dv = d_sub.ask_vec(dn)
        if len(dv) != d:
            raise RuntimeError(f"Dimension mismatch for dims={d}")
        d_sub.tell_vec(dn, da, dv, [10.0, 10.0, 10.0, 10.0], (0.8, 0.8), 0.8)

    # 4. BinaryExperienceVault & PROBATION + RAIM + HMAC quarantine
    with tempfile.TemporaryDirectory() as td:
        vf = Path(td) / "v322.bin"
        vault = BinaryExperienceVault(vault_path=vf, zero_trace=False)
        if vault.capture_pulses(sub, expected_dims=4) < 1 or not vf.is_file():
            raise RuntimeError("BinaryExperienceVault capture failed")
        sub2 = ClusterSubstrate()
        if vault.warmup_node(sub2, sp, dims=4) is None:
            raise RuntimeError("BinaryExperienceVault warmup failed")

    k_ok, k_bad = b"swarm_v322_hmac_key", b"wrong_swarm_key"
    gw = SwarmGateway(substrate=sub, share_experience=True, auth_key=k_ok)
    gw.register_translator(sp, VectorTranslator.from_axes([(0.0, 1.0, 0.0, 0)] * 4))
    for _ in range(5):
        sub.begin_tick()
        a, v = sub.ask_vec(n1)
        sub.tell_vec(n1, a, v, [10.0, 10.0, 10.0, 10.0], (0.9, 0.9), 0.9)

    forged = encode_vector_frame(FLAG_ACHIEVEMENT, sp, 4, 100, 0.92, (0.45, 0.50, 0.50, 0.50), auth_key=k_bad)
    ok_forged, _ = gw.ingest_peer_pulse(forged, n1)
    if ok_forged:
        raise RuntimeError("Forged HMAC pulse bypassed PROBATION")

    poison = encode_vector_frame(FLAG_ACHIEVEMENT, sp, 4, 99, 0.99, (0.99, 0.01, 0.99, 0.01), auth_key=k_ok)
    ok_poison, reason = gw.ingest_peer_pulse(poison, n1)
    if ok_poison or "RAIM" not in reason:
        raise RuntimeError(f"Poisoned pulse bypassed RAIM: {reason}")

    valid = encode_vector_frame(FLAG_ACHIEVEMENT, sp, 4, 101, 0.92, (0.45, 0.50, 0.50, 0.50), auth_key=k_ok)
    ok_valid, _ = gw.ingest_peer_pulse(valid, n1)
    if not ok_valid:
        raise RuntimeError("Valid HMAC pulse rejected")

    # 5. 5,000-tick binary VC05 inter-cluster exchange benchmark
    b_sub = ClusterSubstrate(max_nodes=6, default_ttl=10000, default_burst=16)
    a_id = b_sub.spawn_node(sp, dims=4, ttl_ticks=10000)
    b_id = b_sub.spawn_node(sp, dims=4, ttl_ticks=10000)
    b_sub.synapses.reinforce(a_id, b_id, 0.5)
    t0 = time.perf_counter()
    exchanged = 0
    for _ in range(5000):
        b_sub.begin_tick()
        arm, vec = b_sub.ask_vec(a_id)
        rew = max(0.01, 1.0 - abs(vec[0] - 0.8) * 0.5)
        b_sub.tell_vec(a_id, arm, vec, [10.0, 10.0, 10.0, 10.0], (rew, 0.8), rew, auto_bud=False)
        for p_raw in b_sub.drain_pulses():
            ok_ex, _ = b_sub.screen_probation_frame(p_raw, b_id)
            if ok_ex:
                exchanged += 1
    ms_5k = round((time.perf_counter() - t0) * 1000.0, 2)
    return {"ms_5k": ms_5k, "ticks_per_sec": int(5000.0 / max(1e-6, ms_5k / 1000.0)), "pulses_exchanged": exchanged}

if __name__ == "__main__":
    st = run_all_tests()
    print(f"TEST_SWARM_CLUSTER_OK | 5k_ticks={st['ms_5k']}ms ({st['ticks_per_sec']} ticks/s) | VC05_exchanged={st['pulses_exchanged']}")
