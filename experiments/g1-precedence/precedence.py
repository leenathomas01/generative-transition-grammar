"""G1/G2 positive- and negative-control substrates for order transfer (Claude).

Why: in v0.1 the ops are near-commutative and each step of a motif lands on a different
random-walk edge, so order cannot matter (see experiments/g0-audit). A null there says
nothing about whether the architecture could detect transferable order. Here, order
matters BY CONSTRUCTION through a hidden per-edge precedence rule, and we ask whether
transfer of order is detectable beyond frequency, and whether it beats an equally
informed target-only learner once costs are counted.

Precedence rule: a role assignment pi maps {OPEN, BIND, CLOSE} to roles
(prime, amplify, consolidate). prime charges an edge; amplify raises coupling only in
proportion to charge (else slight damage); consolidate freezes coupling only above a
threshold (else halves it). SPLIT un-freezes and halves; FOLD does nothing. Coupling
leaks to baseline unless frozen. Productive per-edge order is therefore pi's order.
The rule is drawn per pair; no verb names are privileged (CHANNEL etc. are not used).

Two substrates with different physics and different parameters share only that rule:
  A 'springs': 4x4 nonlinear damped spring lattice, driven source, KE delivered at sink.
  B 'queues' : permuted ring + chords, drifting capacities, pressure routing, overflow hazard.
'mismatch' pairs use a different pi in the target: same useful op set, different order.

Engines act in visits: an exogenous site schedule (own RNG, identical across conditions)
places the controller on one edge for L=3 ticks. Feedback = change in global score over
the visit (declared global scalar feedback, as in v0.1). Optional local observation:
3-level charge bin x 3-level coupling bin x frozen flag, binned by the adapter
(adapter-specific thresholds, counted in accounting).
"""
import math
import numpy as np

OPS = ('OPEN', 'CLOSE', 'BIND', 'SPLIT', 'FOLD')
ROLE_OPS = ('OPEN', 'BIND', 'CLOSE')
L = 3

def roles_from_pi(pi):
    """pi: tuple of 3 ops in productive order -> op->role."""
    r = {o: 'none' for o in OPS}; r['SPLIT'] = 'split'
    for op, role in zip(pi, ('prime', 'amp', 'cons')): r[op] = role
    return r

class Base:
    # per-substrate constants overridden below
    charge_decay = .6; gain = .5; thresh = .45; leak = .04; base = .1; harm = .05
    def __init__(self, pi, seed_struct, seed_noise, ticks):
        self.roles = roles_from_pi(pi); self.ticks = ticks; self.t = 0
        self.rs = np.random.default_rng(seed_struct); self.rn = np.random.default_rng(seed_noise)
        self.build(); n = len(self.edges)
        self.k = np.full(n, self.base) + self.rs.uniform(0, .05, n); self.c = np.zeros(n); self.z = np.zeros(n, bool)
        self.history = []; self.flow_hist = []; self.flow = np.zeros(n); self.eidx = {e: i for i, e in enumerate(self.edges)}
    def neighbors(self, u):
        return [(b if a == u else a, (a, b)) for a, b in self.edges if u in (a, b)]
    def apply(self, op, i):
        role = self.roles[op]
        if role == 'prime': self.c[i] = 1.
        elif role == 'amp':
            if self.c[i] > .2: self.k[i] = min(1., self.k[i] + self.gain * self.c[i])
            else: self.k[i] = max(0., self.k[i] - self.harm)
            self.c[i] = 0.
        elif role == 'cons':
            if self.k[i] >= self.thresh: self.z[i] = True
            elif not self.z[i]: self.k[i] *= .5
        elif role == 'split': self.z[i] = False; self.k[i] *= .5
    def step(self, op, i):
        if op is not None: self.apply(op, i)
        self.c *= self.charge_decay
        nz = ~self.z; self.k[nz] += self.leak * (self.base - self.k[nz])
        d, h = self.physics(); s = d - h; self.history.append((d, h, s)); self.flow_hist.append(self.flow.copy()); self.t += 1
        return s
    def obs(self, i):
        cb = 0 if self.c[i] < .15 else (1 if self.c[i] < .5 else 2)
        kb = 0 if self.k[i] < self.kbins[0] else (1 if self.k[i] < self.kbins[1] else 2)
        return (cb, kb, int(self.z[i]))
    # v0.1 Engine compatibility (op applied to edge e, then one tick)
    source = 0
    def act(self, op, u, v, e):
        s = self.step(op, self.eidx[e]); return s, self.history[-1][1]

class Springs(Base):
    charge_decay = .55; gain = .55; thresh = .45; leak = .04; base = .08; harm = .05
    kbins = (.2, .45)
    def build(self):
        self.edges = [(i, i + d) for i in range(16) for d in (1, 4) if i + d < 16 and (d == 4 or i % 4 != 3)]
        self.x = self.rs.normal(0, .02, 16); self.v = np.zeros(16); self.dmp = np.full(16, .15); self.dmp[15] = .5
        self.ii, self.jj = np.array(self.edges).T
    def physics(self):
        dt = .04; delivered = 0.; hazard = 0.; k = self.k * 2.0; fl = np.zeros(len(self.edges))
        for j in range(10):
            f = -.7 * self.x - .12 * self.x ** 3 - self.dmp * self.v
            f[0] += 1.1 * math.sin((self.t * 10 + j) * dt * .85)
            q = k * (self.x[self.jj] - self.x[self.ii]); np.add.at(f, self.ii, q); np.add.at(f, self.jj, -q)
            self.v += dt * f; self.x += dt * self.v
            fl += np.abs(q * (self.v[self.jj] - self.v[self.ii])) / 10
            delivered += .5 * self.v[15] ** 2 / 10
            hazard += np.mean(np.maximum(0, (self.x[1:15] ** 2 + self.v[1:15] ** 2) - 2.)) / 10
        self.flow = fl * 100
        return min(1., 20 * delivered), min(1., hazard)

class Queues(Base):
    charge_decay = .7; gain = .4; thresh = .38; leak = .06; base = .12; harm = .04
    kbins = (.22, .38)
    def build(self):
        p = [0] + list(self.rs.permutation(np.arange(1, 16))); es = {tuple(sorted((int(p[i]), int(p[(i + 1) % 16])))) for i in range(16)}
        while len(es) < 28: es.add(tuple(sorted(map(int, self.rs.choice(16, 2, replace=False)))))
        self.edges = sorted(es); self.cap = self.rs.uniform(.4, 1., 16); self.q = np.zeros(16)
        self.a_, self.b_ = np.array(self.edges).T
    def physics(self):
        self.cap = np.clip(self.cap + self.rn.normal(0, .025, 16), .25, 1.); self.q[0] += 1.
        qa, qb = self.q[self.a_], self.q[self.b_]; hi = np.where(qa >= qb, self.a_, self.b_); lo = np.where(qa >= qb, self.b_, self.a_)
        amt = np.minimum(self.k * np.abs(qa - qb) * .35, self.cap[lo])
        out = np.zeros(16); np.add.at(out, hi, amt); inc = np.zeros(16); np.add.at(inc, lo, amt)
        fo = np.minimum(1., self.q / np.maximum(out, 1e-9)); fi = np.minimum(1., self.cap / np.maximum(inc, 1e-9))
        moved = amt * fo[hi] * fi[lo]; self.flow = moved.copy(); ch = np.zeros(16); np.add.at(ch, hi, -moved); np.add.at(ch, lo, moved)
        interference = np.maximum(0, inc - self.cap).sum()
        self.q += ch; d = self.q[15]; self.q[15] = 0.
        ov = np.maximum(self.q - 6, 0).sum(); self.q = np.minimum(self.q, 6.)
        return min(1., d), min(1., (interference + ov) / 16)

SUBSTRATES = {'springs': Springs, 'queues': Queues}

def site_schedule(world, seed, visits):
    """Exogenous random walk over edges; independent of controller and of actions."""
    r = np.random.default_rng(seed); u = 0; out = []
    for _ in range(visits):
        nb = world.neighbors(u); v, e = nb[r.integers(len(nb))]; out.append(world.eidx[e]); u = v
    return out
