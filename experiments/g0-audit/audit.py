"""G0 audit of Loom v0.1 (Claude). Imports the frozen v0.1 code unchanged.
Adds: realized-op counting, fixed-policy baselines, score decomposition, larger seed sets.
Run: python experiments/g0-audit/audit.py --seeds 64 --output g0.json
"""
import argparse, importlib.util, json, os, random
from collections import Counter, defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('loom', os.path.join(HERE, '..', 'loom-v0.1', 'loom.py'))
loom = importlib.util.module_from_spec(spec); spec.loader.exec_module(loom)
WORLDS = {'oscillator': loom.Oscillators, 'graph': loom.ConstraintGraph}

class Counting(loom.Engine):
    """Same engine; records realized primitive ops. Does not alter behaviour or RNG use."""
    def observe(self, op, delta, t):
        self.realized = getattr(self, 'realized', Counter()); self.realized[op] += 1
        super().observe(op, delta, t)

class Fixed(loom.Engine):
    """Fixed stochastic op policy: no learning, no transfer. Same random local walk as v0.1."""
    def __init__(self, seed, probs):
        super().__init__(seed, 'atomic'); self.ops, self.p = zip(*probs.items())
    def choose(self):
        return (self.rng.choices(self.ops, weights=self.p)[0],)
    def observe(self, op, delta, t):
        self.realized = getattr(self, 'realized', Counter()); self.realized[op] += 1

FIXED = {
    'uniform5': dict.fromkeys(loom.OPS, 1),
    'only_BIND': {'BIND': 1},
    'only_OPEN': {'OPEN': 1},
    'BIND_OPEN_5050': {'BIND': 1, 'OPEN': 1},
    'no_CLOSE_SPLIT': {'OPEN': 1, 'BIND': 1, 'FOLD': 1},
    'only_CLOSE': {'CLOSE': 1},
}

def libraries(seeds, ticks):
    libs = {}
    for name, cls in WORLDS.items():
        count = defaultdict(int)
        for s in range(seeds):
            e = loom.Engine(100 + s); e.run(cls(1000 + s, ticks))
            for v in e.verbs: count[v] += 1
        libs[name] = sorted(count, key=lambda v: (-count[v], v))[:6]
    return libs

def main(seeds, ticks, train_seeds, out):
    libs = libraries(train_seeds, ticks)
    rows = []
    for target, cls in WORLDS.items():
        src = next(n for n in WORLDS if n != target); lib = libs[src]
        rng = random.Random(42); shuf = []
        for v in lib:
            v = list(v); rng.shuffle(v); shuf.append(tuple(v))
        conds = [('atomic', 'atomic', ()), ('learn_local', 'learn', ()), ('transfer_frozen', 'frozen', lib),
                 ('transfer_adaptive', 'learn', lib), ('shuffled_frozen', 'frozen', shuf), ('bag_atomic', 'bag', lib)]
        for s in range(seeds):
            for label, mode, d in conds:
                e = Counting(9000 + s, mode, d); r = e.run(cls(2000 + s, ticks))
                rows.append(dict(target=target, seed=s, condition=label, realized=dict(e.realized), **{k: r[k] for k in ('delivery', 'hazard', 'score')}))
            for label, probs in FIXED.items():
                e = Fixed(9000 + s, probs); w = cls(2000 + s, ticks); r = e.run(w)
                rows.append(dict(target=target, seed=s, condition='fixed_' + label, realized=dict(e.realized), **{k: r[k] for k in ('delivery', 'hazard', 'score')}))
    summ = {}
    for t in WORLDS:
        summ[t] = {}
        conds = sorted({r['condition'] for r in rows if r['target'] == t}, key=lambda c: [r['condition'] for r in rows].index(c))
        for c in conds:
            g = [r for r in rows if r['target'] == t and r['condition'] == c]
            tot = Counter();
            for r in g: tot.update(r['realized'])
            n = sum(tot.values())
            summ[t][c] = dict(score=float(np.mean([r['score'] for r in g])), sd=float(np.std([r['score'] for r in g])),
                              delivery=float(np.mean([r['delivery'] for r in g])), hazard=float(np.mean([r['hazard'] for r in g])),
                              op_freq={o: round(tot[o] / n, 3) for o in loom.OPS})
    res = dict(config=dict(seeds=seeds, ticks=ticks, train_seeds=train_seeds), libraries={k: [list(v) for v in l] for k, l in libs.items()}, summary=summ, rows=rows)
    json.dump(res, open(out, 'w'), indent=1)
    for t in summ:
        print(t)
        for c, v in summ[t].items():
            print(f"  {c:24s} score={v['score']:.4f}±{v['sd']:.4f} del={v['delivery']:.4f} haz={v['hazard']:.4f} ops={v['op_freq']}")

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--seeds', type=int, default=8); p.add_argument('--train-seeds', type=int, default=8)
    p.add_argument('--ticks', type=int, default=240); p.add_argument('--output', default='g0.json'); a = p.parse_args()
    main(a.seeds, a.ticks, a.train_seeds, a.output)
