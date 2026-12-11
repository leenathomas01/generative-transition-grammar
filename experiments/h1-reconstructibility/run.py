"""Physics evaluation of reconstructibility conditions (Claude). Fixed objective: substrate task score
(delivery - hazard), fixed action permissions (5 ops), fixed 240-tick runs of 3-tick visits.
Run: python experiments/h1-reconstructibility/run.py --seeds 2000:2040 --output heldout.json
"""
import argparse, json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import recon as R, analytic as A
from precedence import site_schedule, ROLE_OPS
import itertools
PERMS = list(itertools.permutations(ROLE_OPS)); TICKS = 240; VIS = TICKS // 3
MEM_BITS = {'noop': 0, 'oracle': 0, 'obs': 0, 'obs_bit': 0, 'prev': np.log2(5), 'prev_bit': np.log2(5),
            'mem': 2 * (np.log2(6) + np.log2(5)), 'mem_bit': 2 * (np.log2(12) + np.log2(5))}

CONDS = {  # name: (controller, message source)
    'noop': ('noop', None), 'obs': ('obs', None), 'prev': ('prev', None), 'mem': ('mem', None),
    'obs_bit': ('obs_bit', 'fresh'), 'obs_bit_sham': ('obs_bit', 'sham'),
    'prev_bit': ('prev_bit', 'fresh'),
    'mem_bit': ('mem_bit', 'fresh'), 'mem_bit_delayed': ('mem_bit', 'delayed'), 'mem_bit_noisy': ('mem_bit', 'noisy'),
    'mem_bit_mismatched': ('mem_bit', 'mismatched'), 'mem_bit_sham': ('mem_bit', 'sham'),
    'oracle': ('oracle', None)}

def policies(sub, p):
    P = R.params(R.SUBS[sub]); S = R.scenarios(p, P, seed=0); pol = {}
    for kind in ('mem', 'mem_bit'): pol[kind] = R.optimise_history(kind, S, P)[0]
    for kind in ('obs', 'obs_bit', 'prev', 'prev_bit'):
        hk = 'mem_bit' if kind.endswith('bit') else 'mem'
        pol[kind] = R.optimise_map(kind, S, P, init=R.project_history(kind, pol[hk], hk, S, P))[0]
    pol['oracle'] = R.Oracle(p, P); return P, pol

def run_one(sub, seed, p, P, pol, cond):
    ctrl, msg = CONDS[cond]; cls = R.SUBS[sub]; rng = np.random.default_rng(seed * 101 + 7)
    pi = PERMS[rng.integers(6)]; role_op = {0: pi[0], 1: pi[1], 2: pi[2], 3: 'SPLIT', 4: 'FOLD'}
    w = cls(pi, seed * 13 + 1, seed * 17 + 2, TICKS); n = len(w.edges); sched = R.site_schedule_nb(w, seed * 19 + 3, VIS)
    er = np.random.default_rng(seed * 23 + 5); u = er.random((TICKS, n))           # exogenous stream (paired across conditions)
    ev = np.where(u < p / 2, 1, np.where(u < p, 2, 0))
    mr = np.random.default_rng(seed * 29 + 11); flips = mr.random(TICKS) < .2; sham = mr.random(TICKS) < .5; offs = mr.integers(1, n, TICKS)
    prev_bits = np.zeros(n, int); t = 0; fallbacks = 0; lookups = 0; comm = 0; rsense = 0; sense = 0
    oracle_nodes0 = pol['oracle'].nodes if ctrl == 'oracle' else 0
    for i in sched:
        key = (); prev = 5
        for s in range(3):
            w.c = R.exo(w.c, ev[t]); bits_now = (w.c > R.AMP_T).astype(int)
            kb = int(R.kbin(np.array([w.k[i]]), P)[0]); z = int(w.z[i])
            if msg is not None:
                rsense += 1; comm += 1
                b = {'fresh': bits_now[i], 'delayed': prev_bits[i], 'noisy': bits_now[i] ^ int(flips[t]),
                     'mismatched': bits_now[(i + offs[t]) % n], 'sham': int(sham[t])}[msg]
            else: b = 0
            if ctrl == 'noop': a = 4
            elif ctrl == 'oracle': a = pol['oracle'].act(float(w.c[i]), float(w.k[i]), bool(w.z[i]), s); sense += 1
            elif ctrl in ('obs', 'obs_bit', 'prev', 'prev_bit'):
                sense += 1; lookups += 1; a = int(pol[ctrl][R.ctx_index(ctrl, prev, kb, z, b)])
            else:
                sense += 1; lookups += 1; o = (kb, z) if ctrl == 'mem' else (kb, z, b); k2 = key + (o,)
                if k2 in pol[ctrl]: a = pol[ctrl][k2]
                else:
                    fallbacks += 1; fb = 'prev' if ctrl == 'mem' else 'prev_bit'; a = int(pol[fb][R.ctx_index(fb, prev, kb, z, b)])
                key = k2 + (a,)
            prev_bits = bits_now; w.step(role_op[a], i); prev = a; t += 1
    h = np.array(w.history)
    return dict(sub=sub, seed=seed, p=p, condition=cond, score=float(h[:, 2].mean()), delivery=float(h[:, 0].mean()), hazard=float(h[:, 1].mean()),
                receiver_sense_reads=sense, remote_sense_reads=rsense, comm_bits=comm, memory_bits=float(MEM_BITS[ctrl]),
                runtime_lookups=lookups, runtime_oracle_nodes=(pol['oracle'].nodes - oracle_nodes0) if ctrl == 'oracle' else 0, fallbacks=fallbacks, pi=list(pi))

def main(seeds, out, ps):
    rows = []; offline = {}; t0 = time.time()
    for sub in R.SUBS:
        for p in ps:
            c0 = time.process_time(); P, pol = policies(sub, p); offline[f'{sub}|{p}'] = time.process_time() - c0
            for seed in seeds:
                for cond in CONDS: rows.append(run_one(sub, seed, p, P, pol, cond))
    json.dump(dict(seeds=list(seeds), ps=list(ps), offline_policy_cpu_s=offline, wall_s=time.time() - t0, rows=rows), open(out, 'w'))
    return rows

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--seeds', default='0:10'); ap.add_argument('--output', default='pilot.json')
    ap.add_argument('--ps', default=','.join(map(str, A.PS))); a = ap.parse_args(); lo, hi = map(int, a.seeds.split(':'))
    rows = main(range(lo, hi), a.output, tuple(float(x) for x in a.ps.split(',')))
    import collections
    for sub in R.SUBS:
        for p in sorted({r['p'] for r in rows}):
            g = collections.defaultdict(list)
            for r in rows:
                if r['sub'] == sub and r['p'] == p: g[r['condition']].append(r['score'])
            print(sub, p, ' '.join(f"{c}={np.mean(v):.4f}" for c, v in g.items()), 'fallbacks', sum(r['fallbacks'] for r in rows if r['sub']==sub and r['p']==p))
