"""Evaluate preregistered H1-H7 exactly as written (Claude).
Run: python experiments/h1-reconstructibility/analyze.py results/h1/heldout_seeds2000-2039.json results/h1/analytic_decision_values.json
"""
import json, sys
import numpy as np
DELTA = {'springs': 0.0181, 'queues': 0.0212}; PS = (0.0, 0.05, 0.15, 0.3, 0.5)

def boot(d, B=4000, seed=0):
    d = np.asarray(d, float); r = np.random.default_rng(seed); m = d[r.integers(len(d), size=(B, len(d)))].mean(1)
    return [round(float(d.mean()), 4), round(float(np.percentile(m, 2.5)), 4), round(float(np.percentile(m, 97.5)), 4)]

def main(f, af):
    rows = json.load(open(f))['rows']; an = json.load(open(af)); S = {}
    for r in rows: S.setdefault((r['sub'], r['p'], r['condition']), {})[r['seed']] = r['score']
    def d(sub, p, a, b):
        ks = sorted(S[(sub, p, a)]); return np.array([S[(sub, p, a)][k] - S[(sub, p, b)][k] for k in ks])
    out = {}
    for sub in DELTA:
        dl = DELTA[sub]; o = out[sub] = {}
        x = boot(d(sub, 0.0, 'mem', 'obs')); o['H1a mem-obs p0'] = dict(est=x, pass_=x[0] > dl and x[1] > 0)
        x = boot(d(sub, 0.0, 'mem_bit', 'mem')); o['H1b membit-mem p0'] = dict(est=x, pass_=x[1] > -dl and x[2] < dl)
        for p in (0.3, 0.5):
            x = boot(d(sub, p, 'mem_bit', 'mem')); o[f'H2 membit-mem p{p}'] = dict(est=x, pass_=x[0] > dl and x[1] > 0)
        x = boot(d(sub, 0.5, 'mem_bit', 'mem') - d(sub, 0.05, 'mem_bit', 'mem')); o['H3 trend'] = dict(est=x, pass_=x[1] > 0)
        x = boot(d(sub, 0.0, 'obs_bit', 'mem')); o['H4 obsbit-mem p0'] = dict(est=x, pass_=x[1] > -dl and x[2] < dl)
        for X in ('delayed', 'noisy', 'mismatched', 'sham'):
            x = boot(d(sub, 0.3, 'mem_bit', f'mem_bit_{X}')); o[f'H5 fresh-{X} p0.3'] = dict(est=x, pass_=x[1] > 0)
        for X in ('sham', 'mismatched'):
            x = boot(d(sub, 0.3, 'mem', f'mem_bit_{X}')); o[f'H5 mem-{X} p0.3 (bad msg harms)'] = dict(est=x, pass_=x[1] > 0)
        o['H6 oracle-membit by p'] = {p: dict(est=boot(d(sub, p, 'oracle', 'mem_bit')), pass_=float(d(sub, p, 'oracle', 'mem_bit').mean()) < dl) for p in PS}
        o['H7 physics vs analytic bit|mem'] = {p: dict(physics=boot(d(sub, p, 'mem_bit', 'mem')), analytic=round(an[f'{sub}|{p}']['gaps']['bit_given_mem'], 3)) for p in PS}
        o['bit|obs by p (remote bit, no memory)'] = {p: boot(d(sub, p, 'obs_bit', 'obs')) for p in PS}
        o['mem-obs by p'] = {p: boot(d(sub, p, 'mem', 'obs')) for p in PS}
    means = {f'{s}|{p}': {c: round(float(np.mean(list(S[(s, p, c)].values()))), 4) for (ss, pp, c) in S if ss == s and pp == p} for s in DELTA for p in PS}
    return dict(hypotheses=out, means=means)

if __name__ == '__main__':
    r = main(*sys.argv[1:3]); json.dump(r, open('results/h1/prereg_verdicts.json', 'w'), indent=1)
    for sub, o in r['hypotheses'].items():
        print('==', sub)
        for k, v in o.items():
            if 'est' in v: print(f'  {k:38s} {v["est"]}  {"PASS" if v["pass_"] else "fail"}')
            else: print(f'  {k}:', {p: (x if not isinstance(x, dict) else {kk: vv for kk, vv in x.items()}) for p, x in v.items()})
