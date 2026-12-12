"""Gate C0 — value of computation (Claude, 2026-12-12).

Before testing whether a *helper* can contribute computation, test whether computation on the
SAME information has any value for the external objective at all. Every controller here gets the
full shared state (graph, all edge states, physics model); the hidden-charge machinery of H1 is
handled by the H1 history-optimal policy at p = 0 (fully reconstructible), so information is held
fixed and only computation varies.

Per visit the controller chooses one of three plans, within the fixed 5-op permissions:
  invest : run the H1 optimal edge policy (prime/amplify/consolidate as needed)
  noop   : leave the edge alone
  weaken : SPLIT once, then nothing (unfreeze and halve coupling)
Controllers (all see the same state):
  invest_all          : always invest (the H1 controller)
  static_sp           : conventional, amortised once per instance: invest iff the edge lies on a
                        shortest source->sink path, else noop
  greedy_flow         : conventional, per decision O(E): invest iff edge's current flow >= median flow
  greedy_flow_weaken  : conventional: invest iff current flow >= median, else weaken
  static_sp_weaken    : conventional: invest on shortest-path edges, weaken all others
  rolloutbase_H{24,60}: rollout algorithm with the invest_all base policy as continuation along a
                        sampled future walk (common random numbers across plans)
  rollout_H{6,24,60}  : model-based lookahead: simulate each plan on a copy of the world for H ticks
                        (noop continuation) and take the best simulated score. The copy's noise RNG is
                        re-seeded from a separate stream, so rollouts never see the real future noise.
  noop                : floor
Costs recorded: simulated ticks (compute), CPU seconds.
"""
import copy, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'h1-reconstructibility')); sys.path.insert(0, os.path.join(HERE, '..', 'g1-precedence'))
import recon as R
from run import policies, PERMS
TICKS = 240; VIS = TICKS // 3

def shortest_path_edges(w, s=0, t=15):
    n = 16; adj = {u: [] for u in range(n)}
    for a, b in w.edges: adj[a].append(b); adj[b].append(a)
    def bfs(src):
        d = {src: 0}; q = [src]
        for u in q:
            for v in adj[u]:
                if v not in d: d[v] = d[u] + 1; q.append(v)
        return d
    ds, dt = bfs(s), bfs(t); D = ds[t]
    return {j for j, (a, b) in enumerate(w.edges) if ds.get(a, 99) + 1 + dt.get(b, 99) == D or ds.get(b, 99) + 1 + dt.get(a, 99) == D}

class Ctx:
    def __init__(self, P, pol, role_op):
        self.P, self.pol, self.role_op = P, pol, role_op
    def play(self, w, i, plan):
        """Execute a 3-tick plan on edge i; returns the 3 tick scores."""
        out = []
        if plan == 'invest':
            key = ()
            for s in range(3):
                kb = int(R.kbin(np.array([w.k[i]]), self.P)[0]); z = int(w.z[i]); k2 = key + ((kb, z),)
                a = self.pol['mem'].get(k2)
                if a is None: a = int(self.pol['prev'][R.ctx_index('prev', 5 if s == 0 else key[-1], kb, z, 0)])
                key = k2 + (a,); out.append(w.step(self.role_op[a], i))
        elif plan == 'noop': out = [w.step(None, i) for _ in range(3)]
        elif plan == 'weaken': out = [w.step('SPLIT', i), w.step(None, i), w.step(None, i)]
        return out

def sample_future(w, i, n, rr):
    """Future visits sampled from the same non-backtracking walk law (no knowledge of the real schedule)."""
    a, b = w.edges[i]; u = (a, b)[rr.integers(2)]; last = w.edges[i]; out = []
    for _ in range(n):
        nb = [x for x in w.neighbors(u) if x[1] != last] or w.neighbors(u); v, e = nb[rr.integers(len(nb))]
        out.append(w.eidx[e]); u, last = v, e
    return out

def rollout_choose(ctx, w, i, H, rr, counter, base=False):
    """One-step lookahead over the 3 plans. Continuation: noop on all edges, or (base=True) the base
    policy invest_all along a sampled future walk (rollout algorithm; improves on the base policy when
    the model and expectations are exact)."""
    best = None; vals = {}; fut = sample_future(w, i, (H - 3) // 3, rr) if base else None; ns = rr.integers(2**63)
    for plan in ('invest', 'noop', 'weaken'):
        c = copy.deepcopy(w); c.rn = np.random.default_rng(ns)   # no peeking at real noise; common random numbers across plans
        sc = ctx.play(c, i, plan)
        if base:
            for j in fut: sc += ctx.play(c, j, 'invest')
        else: sc += [c.step(None, i) for _ in range(H - 3)]
        counter[0] += H
        v = float(np.sum(sc))
        vals[plan] = v
        if best is None or v > best[0]: best = (v, plan)
    counter[1].append((best[0] - vals['invest']) / H)   # predicted per-tick advantage over invest (local level)
    return best[1]

def run_one(sub, seed, cond, P, pol):
    cls = R.SUBS[sub]; rng = np.random.default_rng(seed * 101 + 7); pi = PERMS[rng.integers(6)]
    role_op = {0: pi[0], 1: pi[1], 2: pi[2], 3: 'SPLIT', 4: 'FOLD'}
    w = cls(pi, seed * 13 + 1, seed * 17 + 2, TICKS); sched = R.site_schedule_nb(w, seed * 19 + 3, VIS)
    ctx = Ctx(P, pol, role_op); sp = shortest_path_edges(w); rr = np.random.default_rng(seed * 31 + 9)
    sim = [0, []]; plans = []; t0 = time.process_time()
    for i in sched:
        if cond == 'noop': plan = 'noop'
        elif cond == 'invest_all': plan = 'invest'
        elif cond == 'static_sp': plan = 'invest' if i in sp else 'noop'
        elif cond == 'greedy_flow': plan = 'invest' if w.t == 0 or w.flow[i] >= np.median(w.flow) else 'noop'
        elif cond == 'greedy_flow_weaken': plan = 'invest' if w.t == 0 or w.flow[i] >= np.median(w.flow) else 'weaken'
        elif cond == 'static_sp_weaken': plan = 'invest' if i in sp else 'weaken'
        elif cond.startswith('rollout_H'): plan = rollout_choose(ctx, w, i, int(cond[9:]), rr, sim)
        elif cond.startswith('rolloutbase_H'): plan = rollout_choose(ctx, w, i, int(cond[13:]), rr, sim, base=True)
        plans.append(plan); ctx.play(w, i, plan)
    h = np.array(w.history)
    return dict(sub=sub, seed=seed, condition=cond, score=float(h[:, 2].mean()), delivery=float(h[:, 0].mean()), hazard=float(h[:, 1].mean()),
                sim_ticks=sim[0], pred_adv_per_tick=float(np.mean(sim[1])) if sim[1] else 0., cpu_s=time.process_time() - t0, frac_invest=plans.count('invest') / len(plans),
                frac_weaken=plans.count('weaken') / len(plans), sp_edges=len(sp), n_edges=len(w.edges))

CONDS = ('noop', 'invest_all', 'static_sp', 'static_sp_weaken', 'greedy_flow', 'rollout_H6', 'rollout_H24', 'rollout_H60', 'rolloutbase_H24', 'rolloutbase_H60', 'greedy_flow_weaken', 'rolloutbase_H180')

if __name__ == '__main__':
    import argparse, json
    ap = argparse.ArgumentParser(); ap.add_argument('--seeds', default='0:10'); ap.add_argument('--output', default='c0.json')
    ap.add_argument('--subs', default='springs,queues'); ap.add_argument('--conds', default=','.join(CONDS)); a = ap.parse_args(); conds = a.conds.split(','); lo, hi = map(int, a.seeds.split(':')); rows = []
    for sub in a.subs.split(','):
        P, pol = policies(sub, 0.0)
        for seed in range(lo, hi):
            for c in conds: rows.append(run_one(sub, seed, c, P, pol))
        for c in conds:
            g = [r for r in rows if r['sub'] == sub and r['condition'] == c]
            print(sub, f"{c:12s} score={np.mean([r['score'] for r in g]):.4f} del={np.mean([r['delivery'] for r in g]):.4f} haz={np.mean([r['hazard'] for r in g]):.4f} invest={np.mean([r['frac_invest'] for r in g]):.2f} weaken={np.mean([r['frac_weaken'] for r in g]):.2f} sim={np.mean([r['sim_ticks'] for r in g]):.0f} cpu={np.mean([r['cpu_s'] for r in g]):.2f}", flush=True)
    json.dump(dict(rows=rows), open(a.output, 'w'))
