"""H1: local reconstructibility vs remote observation (Claude, 2026-12-11).

Hidden variable: the per-edge charge c of the G1 precedence substrates (is the edge primed?).
The receiver observes only the coupling bin kb (3 levels) and the frozen flag z of the edge it is
on, plus its own actions. An exogenous process, rate p per tick per edge, resets c to 1 or 0 with
equal probability BEFORE the receiver observes and acts. With p = 0 the charge is fully determined
by the receiver's own in-visit actions (charge left from earlier visits has decayed below the amplify
threshold by the time an edge is revisited); with p > 0 it is not reconstructible from history.

Every controller is the OPTIMUM of its information structure under an exact abstract model of the
edge machine (same transition code as the substrate, objective = coupling summed over the 3-tick
visit plus 24 post-visit ticks; pilot showed 6 ticks undervalued consolidation). This prevents a weak memory
comparator from making communication look valuable. Evaluation uses the substrate's fixed external
task score (delivery - hazard), not the proxy.

Roles (the rule pi is known to every controller; transfer is not studied here):
0 prime, 1 amplify, 2 consolidate, 3 split, 4 none.
"""
import functools, itertools, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'g1-precedence'))
from precedence import Springs, Queues, OPS, ROLE_OPS, L

ROLES = 5; H_POST = 24; AMP_T = .2
SUBS = {'springs': Springs, 'queues': Queues}

def params(cls):
    return dict(decay=cls.charge_decay, gain=cls.gain, thresh=cls.thresh, leak=cls.leak, base=cls.base, harm=cls.harm, kbins=cls.kbins)

# ---------------- abstract edge machine (vectorised) ----------------
def kbin(k, P):
    return np.where(k < P['kbins'][0], 0, np.where(k < P['kbins'][1], 1, 2))

def step_role(a, c, k, z, P):
    """Same semantics as precedence.Base.apply + decay/leak, vectorised. a: int array or scalar."""
    a = np.broadcast_to(np.asarray(a), c.shape); c = c.copy(); k = k.copy(); z = z.copy()
    m = a == 0; c[m] = 1.
    m = a == 1; ok = m & (c > AMP_T); bad = m & ~(c > AMP_T)
    k[ok] = np.minimum(1., k[ok] + P['gain'] * c[ok]); k[bad] = np.maximum(0., k[bad] - P['harm']); c[m] = 0.
    m = a == 2; fr = m & (k >= P['thresh']); z[fr] = True; hv = m & ~(k >= P['thresh']) & ~z; k[hv] *= .5
    m = a == 3; z[m] = False; k[m] *= .5
    c *= P['decay']; nz = ~z; k[nz] += P['leak'] * (P['base'] - k[nz])
    return c, k, z

def post_value(k, z, P):
    """Sum of coupling over H_POST ticks with no actions (leak unless frozen)."""
    r = 1 - P['leak']; s = sum(r ** t for t in range(1, H_POST + 1))
    return np.where(z, k * H_POST, P['base'] * H_POST + (k - P['base']) * s)

def exo(c, ev):
    c = c.copy(); c[ev == 1] = 1.; c[ev == 2] = 0.; return c

# ---------------- scenario prior ----------------
def stationary_charge(p, P, n, rng):
    """Charge at visit start produced by the exogenous process alone (receiver's own old charge decayed)."""
    c = np.zeros(n)
    for _ in range(40):
        u = rng.random(n); c = np.where(u < p / 2, 1., np.where(u < p, 0., c)); c *= P['decay']
    return c

def scenarios(p, P, n_init=240, seed=0):
    """Prior over visit-start edge states. Broad on purpose so every observation the substrates can
    produce is covered (frozen edges with low coupling). No residual own charge: with the
    non-backtracking site walk an edge is revisited after >= 6 ticks, when own charge < AMP_T."""
    r = np.random.default_rng(seed)
    k = np.where(r.random(n_init) < .5, P['base'] + r.uniform(0, .1, n_init), r.uniform(0., 1., n_init))
    z = r.random(n_init) < .25; c = stationary_charge(p, P, n_init, r)
    seqs = np.array(list(itertools.product(range(3), repeat=L)))           # exo event per visit tick
    pr = np.array([1 - p, p / 2, p / 2]); w_seq = pr[seqs].prod(1)
    keep = w_seq > 0; seqs, w_seq = seqs[keep], w_seq[keep]
    C = np.repeat(c, len(seqs)); K = np.repeat(k, len(seqs)); Z = np.repeat(z, len(seqs))
    EV = np.tile(seqs, (n_init, 1)); W = np.tile(w_seq, n_init) / n_init
    return dict(c=C, k=K, z=Z, ev=EV, w=W)

# ---------------- information structures ----------------
def obs_tuple(kind, c, k, z, P):
    kb = kbin(k, P); zz = z.astype(int)
    if kind in ('obs', 'mem'): return np.stack([kb, zz], 1)
    if kind in ('obs_bit', 'mem_bit'): return np.stack([kb, zz, (c > AMP_T).astype(int)], 1)
    raise ValueError(kind)

# Stationary maps (no memory beyond prev op), optimised by exhaustive/coordinate ascent
def ctx_index(kind, prev, kb, z, b):
    if kind == 'obs': return kb * 2 + z
    if kind == 'obs_bit': return (kb * 2 + z) * 2 + b
    if kind == 'prev': return prev * 6 + kb * 2 + z
    if kind == 'prev_bit': return (prev * 6 + kb * 2 + z) * 2 + b
NCTX = {'obs': 6, 'obs_bit': 12, 'prev': 36, 'prev_bit': 72}

def eval_map(kind, mp, S, P):
    c, k, z = S['c'].copy(), S['k'].copy(), S['z'].copy(); prev = np.full(len(c), 5); acc = np.zeros(len(c))
    for t in range(L):
        c = exo(c, S['ev'][:, t]); idx = ctx_index(kind, prev, kbin(k, P), z.astype(int), (c > AMP_T).astype(int))
        a = mp[idx]; c, k, z = step_role(a, c, k, z, P); acc += k; prev = a
    return float((S['w'] * (acc + post_value(k, z, P))).sum())

def project_history(kind, hist_policy, hist_kind, S, P):
    """Initialise a stationary map from the occupancy-weighted choices of a history-optimal policy."""
    c, k, z = S['c'].copy(), S['k'].copy(), S['z'].copy(); prev = np.full(len(c), 5); key = [() for _ in c]
    counts = np.zeros((NCTX[kind], ROLES))
    for t in range(L):
        c = exo(c, S['ev'][:, t]); o = obs_tuple(hist_kind, c, k, z, P)
        idx = ctx_index(kind, prev, kbin(k, P), z.astype(int), (c > AMP_T).astype(int)); a = np.zeros(len(c), int)
        for j in range(len(c)):
            kk = key[j] + (tuple(o[j]),); a[j] = hist_policy.get(kk, 4); key[j] = kk + (a[j],)
        np.add.at(counts, (idx, a), S['w']); c, k, z = step_role(a, c, k, z, P); prev = a
    mp = counts.argmax(1); mp[counts.sum(1) == 0] = 4; return mp

def optimise_map(kind, S, P, init=None, sweeps=6, restarts=2, seed=0, pairwise=None):
    """Coordinate ascent with single moves, plus pairwise moves for small context sets.
    Starts: the projection of the history-optimal policy (if given), all-noop, random."""
    r = np.random.default_rng(seed); best = None; pairwise = NCTX[kind] <= 12 if pairwise is None else pairwise
    starts = ([init] if init is not None else []) + [np.full(NCTX[kind], 4)] + [r.integers(ROLES, size=NCTX[kind]) for _ in range(restarts)]
    for mp in starts:
        mp = np.array(mp); v = eval_map(kind, mp, S, P)
        for _ in range(sweeps):
            changed = False
            for ci in range(NCTX[kind]):
                for a in range(ROLES):
                    if a == mp[ci]: continue
                    m2 = mp.copy(); m2[ci] = a; v2 = eval_map(kind, m2, S, P)
                    if v2 > v + 1e-12: mp, v, changed = m2, v2, True
            if pairwise:
                for ci in range(NCTX[kind]):
                    for cj in range(ci + 1, NCTX[kind]):
                        for a in range(ROLES):
                            for b in range(ROLES):
                                if a == mp[ci] and b == mp[cj]: continue
                                m2 = mp.copy(); m2[ci] = a; m2[cj] = b; v2 = eval_map(kind, m2, S, P)
                                if v2 > v + 1e-12: mp, v, changed = m2, v2, True
            if not changed: break
        if best is None or v > best[1]: best = (mp, v)
    return best

# Bayes-optimal history policy (full in-visit history of observations and own actions)
def optimise_history(kind, S, P):
    policy = {}; stats = dict(nodes=0)
    def rec(idx, c, k, z, acc, t, key):
        c = exo(c, S['ev'][idx, t]); o = obs_tuple(kind, c, k, z, P); total = 0.
        groups = {}
        for j, row in enumerate(map(tuple, o)): groups.setdefault(row, []).append(j)
        for g, js in groups.items():
            js = np.array(js); sub = idx[js]; w = S['w'][sub]; best = (-1e18, 4)
            for a in range(ROLES):
                stats['nodes'] += 1
                c2, k2, z2 = step_role(a, c[js], k[js], z[js], P); acc2 = acc[js] + k2
                if t == L - 1: v = float((w * (acc2 + post_value(k2, z2, P))).sum())
                else: v = rec(sub, c2, k2, z2, acc2, t + 1, key + (g, a))
                if v > best[0] + 1e-12: best = (v, a)
            policy[key + (g,)] = best[1]; total += best[0]
        return total
    n = len(S['c']); V = rec(np.arange(n), S['c'], S['k'], S['z'], np.zeros(n), 0, ())
    return policy, V, stats['nodes']

# Full-state oracle: sees exact (c, k, z) each tick; expectimax over future exogenous events
class Oracle:
    def __init__(self, p, P):
        self.p, self.P = p, P; self.nodes = 0
        self._q = functools.lru_cache(maxsize=None)(self._qv)
    def _qv(self, c, k, z, t, a):
        self.nodes += 1; P = self.P
        c2, k2, z2 = step_role(a, np.array([c]), np.array([k]), np.array([bool(z)]), P)
        r = float(k2[0])
        if t == L - 1: return r + float(post_value(k2, z2, P)[0])
        return r + self.value_before_exo(round(float(c2[0]), 4), round(float(k2[0]), 4), bool(z2[0]), t + 1)
    def value_before_exo(self, c, k, z, t):
        p = self.p; v = (1 - p) * self.best(c, k, z, t)[0]
        if p > 0: v += p / 2 * self.best(1., k, z, t)[0] + p / 2 * self.best(0., k, z, t)[0]
        return v
    @functools.lru_cache(maxsize=None)
    def best(self, c, k, z, t):
        qs = [self._q(c, k, z, t, a) for a in range(ROLES)]; a = int(np.argmax(qs)); return qs[a], a
    def act(self, c, k, z, t):
        return self.best(round(c, 4), round(k, 4), bool(z), t)[1]
    def abstract_value(self, S):
        n_init = len(np.unique(np.stack([S['c'], S['k']], 1), axis=0))
        # average over distinct initial states, expectation over exo handled analytically
        u = {}
        for c, k, z, w in zip(S['c'], S['k'], S['z'], S['w']): u.setdefault((round(c, 4), round(k, 4), bool(z)), 0.); u[(round(c, 4), round(k, 4), bool(z))] += w
        return float(sum(w * self.value_before_exo(c, k, z, 0) for (c, k, z), w in u.items()))

def noop_value(S, P):
    return eval_map('obs', np.full(6, 4), S, P)

def site_schedule_nb(world, seed, visits):
    """Non-backtracking random walk over edges (never steps straight back along the edge just used).
    In a simple graph this makes the minimum revisit gap 2 visits = 6 ticks, so the receiver's own
    charge (<= decay^6 < AMP_T for both substrates) is never above threshold on a revisit."""
    r = np.random.default_rng(seed); u = 0; last = None; out = []
    for _ in range(visits):
        nb = [x for x in world.neighbors(u) if x[1] != last] or world.neighbors(u)
        v, e = nb[r.integers(len(nb))]; out.append(world.eidx[e]); u, last = v, e
    return out
