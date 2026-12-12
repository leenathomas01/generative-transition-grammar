"""Exploratory (not preregistered): measured boundary cost of offloading one rollout decision to a second
OS process on this machine, vs computing it locally. (Claude)
Measures: pickled state size; serialise/deserialise time; pipe round-trip with the state; local compute time
of one rollout_H24 decision; helper end-to-end time for the same decision (prepare + transmit + compute +
return + incorporate). Verification cost = recomputing the decision (no cheaper certificate exists here).
Run: python experiments/c0-value-of-computation/boundary_cost.py
"""
import json, multiprocessing as mp, os, pickle, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c0
from run import policies
import recon as R

def setup(sub, seed=4000):
    P, pol = policies(sub, 0.0); cls = R.SUBS[sub]; rng = np.random.default_rng(seed * 101 + 7); pi = c0.PERMS[rng.integers(6)]
    role_op = {0: pi[0], 1: pi[1], 2: pi[2], 3: 'SPLIT', 4: 'FOLD'}; w = cls(pi, seed * 13 + 1, seed * 17 + 2, c0.TICKS)
    for _ in range(60): w.step(None, 0)
    return c0.Ctx(P, pol, role_op), w

def helper(conn, sub):
    ctx, _ = setup(sub)                       # helper holds the same policy/model (same knowledge, prepared once)
    while True:
        msg = conn.recv_bytes()
        if not msg: break
        w, i, seed = pickle.loads(msg); plan = c0.rollout_choose(ctx, w, i, 24, np.random.default_rng(seed), [0, []])
        conn.send_bytes(plan.encode())

def main():
    out = {}
    for sub in ('springs', 'queues'):
        ctx, w = setup(sub); N = 60
        t = time.perf_counter(); [c0.rollout_choose(ctx, w, 3, 24, np.random.default_rng(s), [0, []]) for s in range(N)]; local = (time.perf_counter() - t) / N
        b = pickle.dumps((w, 3, 0)); t = time.perf_counter(); [pickle.loads(pickle.dumps((w, 3, s))) for s in range(N)]; ser = (time.perf_counter() - t) / N
        a, bconn = mp.Pipe(); p = mp.Process(target=helper, args=(bconn, sub)); p.start()
        a.send_bytes(pickle.dumps((w, 3, 0))); a.recv_bytes()                     # warm-up
        t = time.perf_counter()
        for s in range(N): a.send_bytes(pickle.dumps((w, 3, s))); a.recv_bytes()
        remote = (time.perf_counter() - t) / N; a.send_bytes(b''); p.join()
        out[sub] = dict(state_bytes=len(b), local_decision_ms=round(1e3 * local, 3), serialise_roundtrip_ms=round(1e3 * ser, 3),
                        remote_end_to_end_ms=round(1e3 * remote, 3), boundary_overhead_ms=round(1e3 * (remote - local), 3),
                        verification_ms=round(1e3 * local, 3), message_bits_returned=2)
        print(sub, out[sub])
    json.dump(out, open('results/c0/boundary_cost_exploratory.json', 'w'), indent=1)

if __name__ == '__main__':
    main()
