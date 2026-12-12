"""Gate K0 — value of parametric know-how (Claude, 2026-12-12).

The receiver knows the STRUCTURE (the precedence-machine family and its edge model, as in H1) but not the
rule pi (which of OPEN/BIND/CLOSE primes, amplifies, consolidates: 6 hypotheses, log2 6 = 2.58 bits).
Question: how much is being *given* pi worth, compared with discovering it in the target?
If a model-based identifier finds pi in a few visits, transferred parametric know-how is worth little in
either substrate, and the G1 "easier source" advantage belonged to the model-free learner, not the substrate.

Controllers (p = 0, H1 observation model: coupling bin and frozen flag; charge hidden):
  oracle_pi            : knows pi; H1 optimal history policy all run (= perfect transferred know-how,
                         hand-supplied correspondence, free validation)
  identify_plan        : target-local discovery. On eligible visits (coupling bin <= 1, so a rise is visible)
                         plays the fixed (prime, amplify, consolidate) plan of the leading surviving
                         hypothesis, records at which ticks the coupling bin rose (rises happen only on a
                         successful amplify) and eliminates hypotheses whose predicted rise ticks differ.
                         Leaves ineligible edges alone. Once one hypothesis survives, switches to the H1
                         optimal policy for it. Hypothesis order random (own RNG).
  identify_use         : same, but probes by executing the H1 optimal policy of the leading hypothesis
                         (a correct guess loses nothing; fewer bits per probe).
  transfer_validated   : receives the true pi (hand-supplied correspondence) as first hypothesis and
                         validates it through use (identify_use machinery).
  transfer_unknown_corr: receives pi_source mapped through an unknown random relabelling of operator
                         names (no correspondence): it becomes the first hypothesis, nothing more.
  noop                 : floor.
"""
import itertools, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'h1-reconstructibility')); sys.path.insert(0, os.path.join(HERE, '..', 'g1-precedence'))
import recon as R
from run import policies
from precedence import ROLE_OPS
PERMS = list(itertools.permutations(ROLE_OPS)); TICKS = 240; VIS = TICKS // 3

def predicted_rises(h, ops, decay):
    """Ticks (0..2) at which a successful amplify occurs if hypothesis h (pi) is true and ops are played
    from zero charge (true at p = 0: own charge < threshold on any revisit)."""
    c = 0.; out = []
    for t, op in enumerate(ops):
        if op == h[0]: c = 1.
        elif op == h[1]:
            if c > R.AMP_T: out.append(t)
            c = 0.
        c *= decay
    return tuple(out)

class Controller:
    def __init__(self, kind, pi_true, P, pol, rng, cls):
        self.kind, self.P, self.pol, self.cls = kind, P, pol, cls; self.pi_true = pi_true
        order = [PERMS[j] for j in rng.permutation(6)]
        if kind == 'transfer_validated': first = pi_true
        elif kind == 'transfer_unknown_corr':
            sigma = dict(zip(ROLE_OPS, [ROLE_OPS[j] for j in rng.permutation(3)])); first = tuple(sigma[o] for o in pi_true)
        else: first = None
        if first is not None: order = [first] + [h for h in order if h != first]
        self.probe = 'use' if kind in ('identify_use', 'transfer_validated') else 'plan'
        self.H = order if kind != 'oracle_pi' else [pi_true]; self.discovery_visits = 0; self.discovery_ticks = 0; self.ineligible_skips = 0
    def identified(self): return len(self.H) == 1
    def visit(self, w, i):
        if self.kind == 'noop': return [w.step(None, i) for _ in range(3)]
        if self.identified(): return self.exploit(w, i, self.H[0])
        kb0 = int(R.kbin(np.array([w.k[i]]), self.P)[0])
        if kb0 >= 2: self.ineligible_skips += 1; self.discovery_ticks += 3; return [w.step(None, i) for _ in range(3)]
        h = self.H[0]; prev = kb0; rises = []
        if self.probe == 'use':      # execute the H1 optimal policy of the leading hypothesis (validation through use)
            sc, ops = self.exploit(w, i, h, record=True); kbs = self._kbs
        else:                        # fixed informative plan (prime, amplify, consolidate) of the leading hypothesis
            ops = list(h); sc = []; kbs = []
            for op in ops: sc.append(w.step(op, i)); kbs.append(int(R.kbin(np.array([w.k[i]]), self.P)[0]))
        for t, kb in enumerate(kbs):
            if kb > prev: rises.append(t)
            prev = kb
        self.H = [g for g in self.H if predicted_rises(g, ops, self.cls.charge_decay) == tuple(rises)]
        self.discovery_visits += 1; self.discovery_ticks += 3
        if not self.H: raise RuntimeError('all hypotheses eliminated (model violated)')
        return sc
    def exploit(self, w, i, pi, record=False):
        role_op = {0: pi[0], 1: pi[1], 2: pi[2], 3: 'SPLIT', 4: 'FOLD'}; key = (); sc = []; ops = []; self._kbs = []
        for s in range(3):
            kb = int(R.kbin(np.array([w.k[i]]), self.P)[0]); z = int(w.z[i]); k2 = key + ((kb, z),)
            a = self.pol['mem'].get(k2)
            if a is None: a = int(self.pol['prev'][R.ctx_index('prev', 5 if s == 0 else key[-1], kb, z, 0)])
            key = k2 + (a,); sc.append(w.step(role_op[a], i)); ops.append(role_op[a]); self._kbs.append(int(R.kbin(np.array([w.k[i]]), self.P)[0]))
        return (sc, ops) if record else sc

CONDS = ('noop', 'oracle_pi', 'identify_plan', 'identify_use', 'transfer_validated', 'transfer_unknown_corr')

def run_one(sub, seed, cond, P, pol):
    cls = R.SUBS[sub]; rng = np.random.default_rng(seed * 101 + 7); pi = PERMS[rng.integers(6)]
    w = cls(pi, seed * 13 + 1, seed * 17 + 2, TICKS); sched = R.site_schedule_nb(w, seed * 19 + 3, VIS)
    ctl = Controller(cond, pi, P, pol, np.random.default_rng(seed * 37 + 1), cls)
    for i in sched: ctl.visit(w, i)
    h = np.array(w.history)
    return dict(sub=sub, seed=seed, condition=cond, score=float(h[:, 2].mean()), identified=ctl.identified(),
                correct=bool(ctl.identified() and ctl.H[0] == pi), discovery_visits=ctl.discovery_visits,
                discovery_ticks=ctl.discovery_ticks, ineligible_skips=ctl.ineligible_skips, pi=list(pi))

if __name__ == '__main__':
    import argparse, json
    ap = argparse.ArgumentParser(); ap.add_argument('--seeds', default='0:10'); ap.add_argument('--output', default='k0.json'); a = ap.parse_args()
    lo, hi = map(int, a.seeds.split(':')); rows = []
    for sub in R.SUBS:
        P, pol = policies(sub, 0.0)
        for seed in range(lo, hi):
            for c in CONDS: rows.append(run_one(sub, seed, c, P, pol))
        for c in CONDS:
            g = [r for r in rows if r['sub'] == sub and r['condition'] == c]
            print(sub, f"{c:22s} score={np.mean([r['score'] for r in g]):.4f} correct={np.mean([r['correct'] for r in g]):.2f} "
                  f"disc_visits={np.mean([r['discovery_visits'] for r in g]):.2f} disc_ticks={np.mean([r['discovery_ticks'] for r in g]):.1f} "
                  f"max_disc_ticks={max(r['discovery_ticks'] for r in g)}")
    json.dump(dict(rows=rows), open(a.output, 'w'))
