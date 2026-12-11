"""Positive control for the ORIGINAL v0.1 engine (Claude): run loom-v0.1's Engine unchanged
(random-walk sites, motif induction, bandit, global score-delta feedback) on the precedence
substrates where order is transferable by construction. If the v0.1 engine cannot show
ordered > bag here, its v0.1 null could not have detected a golden thread.
Run: python experiments/g1-precedence/v01_on_precedence.py --pairs 1000:1100 --output v01_pc.json
"""
import argparse, importlib.util, itertools, json, os, random, sys
from collections import defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location('loom', os.path.join(HERE, '..', 'loom-v0.1', 'loom.py'))
loom = importlib.util.module_from_spec(spec); spec.loader.exec_module(loom)
from precedence import SUBSTRATES, ROLE_OPS
PERMS = list(itertools.permutations(ROLE_OPS))

def wrap(cls):
    class W(cls):
        def step(self, op, i):
            s = super().step(op, i); d, h, _ = self.history[-1]; self.history[-1] = (d, h, 0., s); return s
    return W

def main(pairs, out):
    rows = []
    for pair in pairs:
        for src, tgt in (('springs', 'queues'), ('queues', 'springs')):
            for match in (True, False):
                rng = np.random.default_rng(pair * 7919 + (0 if src == 'springs' else 1) + (0 if match else 2))
                pi_s = PERMS[rng.integers(6)]; pi_t = pi_s if match else [p for p in PERMS if p != pi_s][rng.integers(5)]
                S, T = wrap(SUBSTRATES[src]), wrap(SUBSTRATES[tgt]); count = defaultdict(int)
                for s in range(8):
                    e = loom.Engine(100 + s + 31 * pair); e.run(S(pi_s, pair * 31 + s, pair * 37 + s, 240))
                    for v in e.verbs: count[v] += 1
                lib = sorted(count, key=lambda v: (-count[v], v))[:6]
                r2 = random.Random(42); shuf = []
                for v in lib:
                    v = list(v); r2.shuffle(v); shuf.append(tuple(v))
                for label, mode, d in [('atomic', 'atomic', ()), ('transfer_frozen', 'frozen', lib), ('shuffled_frozen', 'frozen', shuf), ('bag_atomic', 'bag', lib)]:
                    res = loom.Engine(9000 + pair, mode, d).run(T(pi_t, pair * 41 + 7, pair * 43 + 7, 240))
                    rows.append(dict(pair=pair, src=src, tgt=tgt, match=match, condition=label, score=res['score'], library=[list(v) for v in lib]))
    json.dump(rows, open(out, 'w'))
    for src, tgt in (('springs', 'queues'), ('queues', 'springs')):
        for match in (True, False):
            g = [r for r in rows if r['src'] == src and r['match'] == match]
            byc = defaultdict(dict)
            for r in g: byc[r['condition']][r['pair']] = r['score']
            d = np.array([byc['transfer_frozen'][p] - byc['bag_atomic'][p] for p in byc['atomic']])
            b = np.random.default_rng(0).integers(len(d), size=(4000, len(d))); m = d[b].mean(1)
            print(src, '->', tgt, 'matched' if match else 'mismatch', {c: round(float(np.mean(list(v.values()))), 4) for c, v in byc.items()},
                  f'frozen-bag {d.mean():+.4f} [{np.percentile(m,2.5):+.4f},{np.percentile(m,97.5):+.4f}]')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--pairs', default='0:12'); ap.add_argument('--output', default='v01_pc.json'); a = ap.parse_args()
    lo, hi = map(int, a.pairs.split(':')); main(range(lo, hi), a.output)
