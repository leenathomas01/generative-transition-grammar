"""Analytical decision-value table (exact on the abstract edge model; no substrate physics). (Claude)
For each substrate and exogenous rate p: optimal value of each information structure, plus the
incremental value of the remote bit given each local structure.
Run: python experiments/h1-reconstructibility/analytic.py --output analytic.json
"""
import argparse, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import recon as R
PS = (0.0, 0.05, 0.15, 0.3, 0.5)

def solve(sub, p, seed=0):
    P = R.params(R.SUBS[sub]); S = R.scenarios(p, P, seed=seed); out = {}; pol = {}; cost = {}
    out['noop'] = R.noop_value(S, P)
    hist = {}
    for kind in ('mem', 'mem_bit'):
        t0 = time.process_time(); h, v, n = R.optimise_history(kind, S, P); out[kind] = v; hist[kind] = h
        pol[kind] = {repr(k): a for k, a in h.items()}; cost[kind] = time.process_time() - t0; cost[kind + '_nodes'] = n
    for kind in ('obs', 'obs_bit', 'prev', 'prev_bit'):
        hk = 'mem_bit' if kind.endswith('bit') else 'mem'
        t0 = time.process_time(); mp, v = R.optimise_map(kind, S, P, init=R.project_history(kind, hist[hk], hk, S, P)); out[kind] = v; pol[kind] = mp.tolist(); cost[kind] = time.process_time() - t0
    o = R.Oracle(p, P); t0 = time.process_time(); out['oracle'] = o.abstract_value(S); cost['oracle'] = time.process_time() - t0
    gaps = dict(bit_given_obs=out['obs_bit'] - out['obs'], bit_given_prev=out['prev_bit'] - out['prev'],
                bit_given_mem=out['mem_bit'] - out['mem'], mem_over_obs=out['mem'] - out['obs'], oracle_over_mem_bit=out['oracle'] - out['mem_bit'],
                oracle_minus_noop=out['oracle'] - out['noop'])
    return out, gaps, pol, cost

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--output', default='analytic.json'); a = ap.parse_args(); res = {}
    for sub in R.SUBS:
        for p in PS:
            v, g, pol, cost = solve(sub, p); res[f'{sub}|{p}'] = dict(values=v, gaps=g, policies=pol, offline_cpu_s=cost)
            print(sub, p, {k: round(x, 3) for k, x in v.items()}); print('    gaps', {k: round(x, 3) for k, x in g.items()}, 'cpu', {k: round(x, 1) for k, x in cost.items()})
    json.dump(res, open(a.output, 'w'))
