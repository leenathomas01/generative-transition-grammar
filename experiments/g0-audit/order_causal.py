"""G0/G1 paired causal test of ordering inside the v0.1 substrates (Claude).
From a warmed world state, apply a source motif vs each distinct permutation of it
with the IDENTICAL site schedule, then an identical fixed continuation (only_BIND walk
with a shared RNG) for H ticks. Measures whether order changes downstream score at all.
Run: python experiments/g0-audit/order_causal.py --states 40 --output order.json
"""
import argparse, copy, importlib.util, itertools, json, os, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('loom', os.path.join(HERE, '..', 'loom-v0.1', 'loom.py'))
loom = importlib.util.module_from_spec(spec); spec.loader.exec_module(loom)
WORLDS = {'oscillator': loom.Oscillators, 'graph': loom.ConstraintGraph}
LIBS = {'oscillator': [('BIND','OPEN'),('BIND','OPEN','BIND'),('BIND','BIND','OPEN'),('BIND','CLOSE','BIND'),('BIND','OPEN','OPEN')],
        'graph': [('BIND','FOLD'),('BIND','OPEN'),('BIND','OPEN','BIND'),('OPEN','BIND','OPEN')]}

def walk(world, rng, u, n):
    sched = []
    for _ in range(n):
        v, e = rng.choice(world.neighbors(u)); sched.append((u, v, e)); u = v
    return sched, u

def run(states, warm, H, same_edge):
    out = []
    for name, cls in WORLDS.items():
        for s in range(states):
            w0 = cls(5000 + s, 10_000); r = random.Random(7000 + s); u = w0.source
            sched, u = walk(w0, r, u, warm)
            for (a, b, e) in sched: w0.act(r.choice(loom.OPS), a, b, e)
            for motif in LIBS[name] + LIBS['graph' if name == 'oscillator' else 'oscillator']:
                perms = sorted(set(itertools.permutations(motif)))
                if len(perms) < 2: continue
                site_rng = random.Random(11 * s + 3); msched, u2 = walk(w0, site_rng, u, len(motif))
                if same_edge: msched = [msched[0]] * len(motif)
                cont_rng_state = random.Random(13 * s + 5).getstate(); res = {}
                for p in perms:
                    w = copy.deepcopy(w0)
                    for op, (a, b, e) in zip(p, msched): w.act(op, a, b, e)
                    cr = random.Random(); cr.setstate(cont_rng_state); cs, _ = walk(w, cr, msched[-1][1], H)
                    sc = [w.act('BIND', a, b, e)[0] for (a, b, e) in cs]
                    res[' '.join(p)] = float(np.mean(sc))
                vals = np.array(list(res.values()))
                out.append(dict(world=name, state=s, motif=' '.join(motif), same_edge=same_edge, scores=res,
                                source_minus_permmean=res[' '.join(motif)] - float(vals.mean()),
                                range=float(vals.max() - vals.min()), sd=float(vals.std())))
    return out

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--states', type=int, default=40); p.add_argument('--warm', type=int, default=120)
    p.add_argument('--H', type=int, default=30); p.add_argument('--output', default='order.json'); a = p.parse_args()
    rows = run(a.states, a.warm, a.H, False) + run(a.states, a.warm, a.H, True)
    json.dump(rows, open(a.output, 'w'), indent=1)
    for w in WORLDS:
        for se in (False, True):
            g = [r for r in rows if r['world'] == w and r['same_edge'] == se]
            d = np.array([r['source_minus_permmean'] for r in g]); rg = np.array([r['range'] for r in g])
            # score scale reference: sd of continuation score across states
            print(f"{w:10s} same_edge={se!s:5s} n={len(g)} mean(src-permmean)={d.mean():+.5f} (95%CI ±{1.96*d.std()/np.sqrt(len(d)):.5f}) median perm range={np.median(rg):.5f}")
