"""Controllers for the precedence experiment (Claude). All share: exogenous site schedule,
visits of L ticks, feedback = mean score this visit minus mean score previous visit,
credited to every (context, op) decision in the visit. epsilon-greedy over tabular values.

Context types (what the policy conditions on):
  unigram : nothing                         (operator preference only)
  bigram  : previous op within the visit   (ordering, no sensing)
  context : local obs read every tick      (equally informed atomic controller)
  guarded : (previous op, local obs)       (conditional grammar)
"""
from collections import defaultdict, Counter
import numpy as np
from precedence import OPS, L

def ctx_of(kind, prev, obs):
    if kind == 'unigram': return ()
    if kind == 'bigram': return (prev,)
    if kind == 'context': return (obs,)
    if kind == 'guarded': return (prev, obs)
    raise ValueError(kind)

class Tabular:
    """feedback='global': mean global score this visit minus previous visit (as v0.1, myopic).
    feedback='local': delayed local flow on the visited edge over the visit plus H further
    ticks, minus that edge's flow in the tick before the visit. Updates are applied once
    the H ticks have elapsed (no lookahead, no clones)."""
    def __init__(self, kind, seed, eps=.2, learn=True, Q=None, N=None, prior_w=0., feedback='local', H=6):
        self.feedback = feedback; self.H = H; self.pending = []
        self.kind = kind; self.r = np.random.default_rng(seed); self.eps = eps; self.learn = learn
        self.Q = defaultdict(lambda: np.zeros(len(OPS))); self.N = defaultdict(lambda: np.zeros(len(OPS)))
        if Q is not None:
            for c, v in Q.items(): self.Q[c] = np.array(v, float)
            for c, v in (N or {}).items(): self.N[c] = np.minimum(np.array(v, float), prior_w) if prior_w else np.array(v, float)
        self.sensor_calls = 0; self.decisions = 0; self.realized = Counter()
    def pick(self, c):
        self.decisions += 1
        if self.r.random() < self.eps: return int(self.r.integers(len(OPS)))
        q = self.Q[c]; best = np.flatnonzero(q == q.max()); return int(self.r.choice(best))
    def visit(self, world, i, last_mean):
        prev = 'START'; trace = []; scores = []
        for _ in range(L):
            obs = None
            if self.kind in ('context', 'guarded'): obs = world.obs(i); self.sensor_calls += 1
            c = ctx_of(self.kind, prev, obs); a = self.pick(c); op = OPS[a]
            self.realized[op] += 1; trace.append((c, a)); scores.append(world.step(op, i)); prev = op
        m = float(np.mean(scores))
        if self.learn:
            if self.feedback == 'global': self.update(trace, m - last_mean)
            else:
                t_end = world.t; self.pending.append((t_end - L, t_end + self.H, i, trace))
                ready = [p for p in self.pending if p[1] <= world.t]; self.pending = [p for p in self.pending if p[1] > world.t]
                fh = world.flow_hist
                for t0, t1, j, tr in ready:
                    before = fh[t0 - 1][j] if t0 >= 1 else 0.
                    self.update(tr, float(np.mean([fh[t][j] for t in range(t0, t1)])) - before)
        return m
    def update(self, trace, rwd):
        for c, a in trace:
            self.N[c][a] += 1; self.Q[c][a] += (rwd - self.Q[c][a]) / self.N[c][a]
    def export(self):
        return {c: v.tolist() for c, v in self.Q.items()}, {c: v.tolist() for c, v in self.N.items()}

class Bag:
    """iid ops from a frequency table (no order, no sensing)."""
    def __init__(self, freq, seed):
        self.r = np.random.default_rng(seed); ops, p = zip(*freq.items()); self.ops = list(ops); p = np.array(p, float); self.p = p / p.sum()
        self.sensor_calls = 0; self.realized = Counter()
    def visit(self, world, i, last_mean):
        sc = []
        for _ in range(L):
            op = self.ops[self.r.choice(len(self.ops), p=self.p)]; self.realized[op] += 1; sc.append(world.step(op, i))
        return float(np.mean(sc))

class Fixed:
    def __init__(self, plan): self.plan = plan; self.sensor_calls = 0; self.realized = Counter()
    def visit(self, world, i, last_mean):
        sc = []
        for op in self.plan:
            if op: self.realized[op] += 1
            sc.append(world.step(op, i))
        return float(np.mean(sc))

def run(engine, world, schedule):
    last = 0.; per_visit = []
    for i in schedule:
        last = engine.visit(world, i, last); per_visit.append(last)
    return np.array(per_visit)

def relabel_prev(Q, N, perm):
    """Shuffle-control: permute the previous-op labels of a bigram/guarded table."""
    def f(c):
        return (perm.get(c[0], c[0]),) + tuple(c[1:]) if c else c
    return {f(c): v for c, v in Q.items()}, {f(c): v for c, v in N.items()}

def relabel_obs(Q, N, perm):
    """Mismatched-guard control: permute observation labels (matched complexity)."""
    def f(c):
        if not c: return c
        if len(c) == 1: return (perm.get(c[0], c[0]),)
        return (c[0], perm.get(c[1], c[1]))
    return {f(c): v for c, v in Q.items()}, {f(c): v for c, v in N.items()}
