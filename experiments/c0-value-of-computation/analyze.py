"""Evaluate the preregistered Gate C0 and secondary measures (Claude).
Run: python experiments/c0-value-of-computation/analyze.py results/c0/heldout_*.json
"""
import json, sys
import numpy as np
DELTA = {'springs': 0.0181, 'queues': 0.0212}; BEST_CONV = {'springs': 'invest_all', 'queues': 'greedy_flow'}

def boot(d, B=4000, seed=0):
    d = np.asarray(d, float); r = np.random.default_rng(seed); m = d[r.integers(len(d), size=(B, len(d)))].mean(1)
    return [round(float(d.mean()), 4), round(float(np.percentile(m, 2.5)), 4), round(float(np.percentile(m, 97.5)), 4)]

def main(files):
    rows = sum((json.load(open(f))['rows'] for f in files), []); S = {}; R = {}
    for r in rows: S.setdefault((r['sub'], r['condition']), {})[r['seed']] = r['score']; R[(r['sub'], r['condition'], r['seed'])] = r
    out = {}
    for sub in DELTA:
        def d(a, b):
            ks = sorted(S[(sub, a)]); return np.array([S[(sub, a)][k] - S[(sub, b)][k] for k in ks])
        x = boot(d('rollout_H60', BEST_CONV[sub])); dl = DELTA[sub]
        o = out[sub] = {'n': len(S[(sub, 'noop')]), 'C0 rollout_H60 - ' + BEST_CONV[sub]: dict(est=x, delta=dl, pass_=x[0] > dl and x[1] > 0)}
        conds = sorted({c for (s, c) in S if s == sub}, key=lambda c: -np.mean(list(S[(sub, c)].values())))
        o['means'] = {c: round(float(np.mean(list(S[(sub, c)].values()))), 4) for c in conds}
        o['vs invest_all'] = {c: boot(d(c, 'invest_all')) for c in conds if c != 'invest_all'}
        o['cost'] = {c: dict(sim_ticks=float(np.mean([R[(sub, c, k)]['sim_ticks'] for k in S[(sub, c)]])), cpu_s=round(float(np.mean([R[(sub, c, k)]['cpu_s'] for k in S[(sub, c)]])), 2)) for c in conds}
        prop = {}
        for c in conds:
            if 'rollout' in c:
                pa = np.array([R[(sub, c, k)]['pred_adv_per_tick'] for k in sorted(S[(sub, c)])]); real = d(c, 'invest_all')
                prop[c] = dict(predicted_adv_per_tick=round(float(pa.mean()), 4), realised_vs_invest=round(float(real.mean()), 4),
                               corr_across_seeds=round(float(np.corrcoef(pa, real)[0, 1]), 3))
        o['propagation'] = prop
    return out

if __name__ == '__main__':
    out = main(sys.argv[1:]); json.dump(out, open('results/c0/verdicts.json', 'w'), indent=1); print(json.dumps(out, indent=1))
