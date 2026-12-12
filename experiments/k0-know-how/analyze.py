"""Evaluate preregistered K0a-K0e (Claude). Run: python experiments/k0-know-how/analyze.py results/k0/heldout_seeds4000-4039.json"""
import json, sys
import numpy as np
DELTA = {'springs': 0.0181, 'queues': 0.0212}

def boot(d, B=4000, seed=0):
    d = np.asarray(d, float); r = np.random.default_rng(seed); m = d[r.integers(len(d), size=(B, len(d)))].mean(1)
    return [round(float(d.mean()), 4), round(float(np.percentile(m, 2.5)), 4), round(float(np.percentile(m, 97.5)), 4)]

def main(f):
    rows = json.load(open(f))['rows']; S = {(r['sub'], r['condition'], r['seed']): r for r in rows}; seeds = sorted({r['seed'] for r in rows}); out = {}
    for sub, dl in DELTA.items():
        d = lambda a, b, k='score': np.array([S[(sub, a, s)][k] - S[(sub, b, s)][k] for s in seeds])
        o = out[sub] = {}
        x = boot(d('oracle_pi', 'identify_plan')); o['K0a oracle - identify_plan'] = dict(est=x, delta=dl, pass_=x[0] > dl and x[1] > 0)
        o['  (secondary) oracle - identify_use'] = dict(est=boot(d('oracle_pi', 'identify_use')))
        x1 = boot(d('transfer_validated', 'transfer_unknown_corr')); x2 = boot(d('transfer_unknown_corr', 'identify_plan'))
        o['K0c validated - unknown_corr'] = dict(est=x1); o['K0c unknown_corr - identify_plan'] = dict(est=x2)
        o['K0c pass'] = bool(x1[0] > dl and x1[1] > 0 and x2[0] < dl)
        dd = d('transfer_validated', 'oracle_pi'); o['K0d validated - oracle (max abs)'] = dict(max_abs=float(np.abs(dd).max()), pass_=bool(np.abs(dd).max() == 0))
        g = [S[(sub, 'identify_plan', s)] for s in seeds]
        o['K0e'] = dict(discovery_visits=round(float(np.mean([r['discovery_visits'] for r in g])), 2), discovery_ticks=round(float(np.mean([r['discovery_ticks'] for r in g])), 2),
                        practice_score_loss=boot(d('oracle_pi', 'identify_plan')), correct=float(np.mean([r['correct'] for r in g])), bits=round(float(np.log2(6)), 2))
    dv = np.array([S[('springs', 'identify_plan', s)]['discovery_visits'] - S[('queues', 'identify_plan', s)]['discovery_visits'] for s in seeds])
    x = boot(dv); out['K0b discovery visits springs - queues'] = dict(est=x, pass_=x[1] > -0.5 and x[2] < 0.5, identical_all_seeds=bool((dv == 0).all()))
    return out

if __name__ == '__main__':
    out = main(sys.argv[1]); json.dump(out, open('results/k0/verdicts.json', 'w'), indent=1); print(json.dumps(out, indent=1))
