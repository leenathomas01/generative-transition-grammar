"""G0: is the v0.1 bandit's credit (one-tick change in global score) informative about ops? (Claude)
Uniform-random op policy; per op, mean immediate delta vs its signal-to-noise ratio.
Run: python experiments/g0-audit/credit_signal.py
"""
import importlib.util, json, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('loom', os.path.join(HERE, '..', 'loom-v0.1', 'loom.py'))
loom = importlib.util.module_from_spec(spec); spec.loader.exec_module(loom)
out = {}
for name, cls in {'oscillator': loom.Oscillators, 'graph': loom.ConstraintGraph}.items():
    d = {o: [] for o in loom.OPS}
    for s in range(40):
        w = cls(3000 + s, 240); r = random.Random(s); u = w.source; last = 0.
        while w.t < w.ticks:
            op = r.choice(loom.OPS); v, e = r.choice(w.neighbors(u)); sc, _ = w.act(op, u, v, e); u = v
            if w.t > 1: d[op].append(sc - last)
            last = sc
    out[name] = {o: dict(mean=float(np.mean(x)), sd=float(np.std(x)), snr_per_sample=float(np.mean(x) / np.std(x)), n=len(x)) for o, x in d.items()}
    print(name); [print(f"  {o:6s} mean={v['mean']:+.6f} sd={v['sd']:.5f} snr={v['snr_per_sample']:+.3f}") for o, v in out[name].items()]
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else 'credit.json', 'w'), indent=1)
