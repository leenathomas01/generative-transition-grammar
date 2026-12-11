"""Runner for the precedence transfer experiment (Claude). See PREREGISTRATION.md.
Run: python experiments/g1-precedence/run_g1.py --pairs 0:20 --output pilot.json
"""
import argparse, itertools, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from precedence import SUBSTRATES, OPS, ROLE_OPS, L, site_schedule
from engines import Tabular, Bag, Fixed, run, relabel_prev, relabel_obs

KSEED = {'unigram': 1, 'bigram': 2, 'context': 3, 'guarded': 4}
PERMS = list(itertools.permutations(ROLE_OPS))
OBS_ALL = [(a, b, c) for a in range(3) for b in range(3) for c in range(2)]

def cfg_default():
    return dict(ticks=240, source_runs=4, eps=.2, eps_eval=.05, early_visits=20, feedback='local', H=6)

def seeds_for(pair, role, k=0):
    """Separate RNG streams: structure, env noise, site schedule, controller."""
    base = 1_000_003 * pair
    return dict(struct=base + 11 + 97 * k + (0 if role == 'src' else 50_000), noise=base + 23 + 97 * k + (0 if role == 'src' else 50_000),
                site=base + 37 + 97 * k + (0 if role == 'src' else 50_000), ctrl=base + 41 + 97 * k + (0 if role == 'src' else 50_000))

def one_pair(pair, src, tgt, match, cfg):
    rng = np.random.default_rng(pair * 7919 + (0 if src == 'springs' else 1) + (0 if match else 2))
    pi_s = PERMS[rng.integers(6)]
    pi_t = pi_s if match else [p for p in PERMS if p != pi_s][rng.integers(5)]
    visits = cfg['ticks'] // L; S, T = SUBSTRATES[src], SUBSTRATES[tgt]
    # ---- source training (counted) ----
    learned = {}; t0 = time.process_time(); src_ticks = 0; src_sensor = 0
    for kind in ('unigram', 'bigram', 'context', 'guarded'):
        eng = Tabular(kind, seeds_for(pair, 'src')['ctrl'] + KSEED[kind], eps=cfg['eps'], feedback=cfg['feedback'], H=cfg['H'])
        for k in range(cfg['source_runs']):
            sd = seeds_for(pair, 'src', k); w = S(pi_s, sd['struct'], sd['noise'], cfg['ticks'])
            run(eng, w, site_schedule(w, sd['site'], visits)); src_ticks += cfg['ticks']
        src_sensor += eng.sensor_calls; learned[kind] = eng
    src_cpu = time.process_time() - t0
    # ---- resource-matched in-domain comparator: same budget, trained on the TARGET substrate
    # with the target rule, on different instances (struct/noise/site seeds) ----
    indomain = {}
    for kind in ('context', 'guarded'):
        eng = Tabular(kind, seeds_for(pair, 'src')['ctrl'] + 10 + KSEED[kind], eps=cfg['eps'], feedback=cfg['feedback'], H=cfg['H'])
        for k in range(cfg['source_runs']):
            sd = seeds_for(pair, 'src', 500 + k); w = T(pi_t, sd['struct'], sd['noise'], cfg['ticks'])
            run(eng, w, site_schedule(w, sd['site'], visits))
        indomain[kind] = eng.export()
    # bag = realized op frequencies of the source bigram policy executed greedily (frequency only)
    probe = Tabular('bigram', 1, eps=0., learn=False, Q=learned['bigram'].export()[0])
    for k in range(2):
        sd = seeds_for(pair, 'src', 100 + k); w = S(pi_s, sd['struct'], sd['noise'], cfg['ticks']); run(probe, w, site_schedule(w, sd['site'], visits))
    bag_freq = {o: probe.realized.get(o, 0) + 1e-9 for o in OPS}
    derange = {'START': 'START'}; lab = list(OPS); sh = lab[1:] + lab[:1]; derange.update(dict(zip(lab, sh)))
    obsperm = dict(zip(OBS_ALL, [OBS_ALL[j] for j in np.random.default_rng(pair).permutation(len(OBS_ALL))]))
    sd = seeds_for(pair, 'tgt'); ctrl = sd['ctrl']
    conds = {
        'random': lambda: Bag({o: 1 for o in OPS}, ctrl),
        'noop': lambda: Fixed([None] * L),
        'oracle': lambda: Fixed(list(pi_t)),
        'source_order_fixed': lambda: Fixed(list(pi_s)),
        'bag': lambda: Bag(bag_freq, ctrl),
        'scratch_unigram': lambda: Tabular('unigram', ctrl, cfg['eps'], feedback=cfg['feedback'], H=cfg['H']),
        'scratch_bigram': lambda: Tabular('bigram', ctrl, cfg['eps'], feedback=cfg['feedback'], H=cfg['H']),
        'scratch_context': lambda: Tabular('context', ctrl, cfg['eps'], feedback=cfg['feedback'], H=cfg['H']),
        'scratch_guarded': lambda: Tabular('guarded', ctrl, cfg['eps'], feedback=cfg['feedback'], H=cfg['H']),
    }
    for kind in ('unigram', 'bigram', 'context', 'guarded'):
        Q, N = learned[kind].export()
        conds[f'xfer_{kind}_frozen'] = (lambda Q=Q, N=N, kind=kind: Tabular(kind, ctrl, cfg['eps_eval'], learn=False, Q=Q, N=N))
        conds[f'xfer_{kind}_adaptive'] = (lambda Q=Q, N=N, kind=kind: Tabular(kind, ctrl, cfg['eps'], learn=True, Q=Q, N=N, feedback=cfg['feedback'], H=cfg['H']))
    for kind in ('context', 'guarded'):
        Q, N = indomain[kind]
        conds[f'indomain_{kind}_frozen'] = (lambda Q=Q, N=N, kind=kind: Tabular(kind, ctrl, cfg['eps_eval'], learn=False, Q=Q, N=N))
    for kind in ('bigram', 'guarded'):
        Q, N = relabel_prev(*learned[kind].export(), derange)
        conds[f'shufprev_{kind}_frozen'] = (lambda Q=Q, N=N, kind=kind: Tabular(kind, ctrl, cfg['eps_eval'], learn=False, Q=Q, N=N))
    for kind in ('context', 'guarded'):
        Q, N = relabel_obs(*learned[kind].export(), obsperm)
        conds[f'shufobs_{kind}_frozen'] = (lambda Q=Q, N=N, kind=kind: Tabular(kind, ctrl, cfg['eps_eval'], learn=False, Q=Q, N=N))
    out = []
    for name, make in conds.items():
        w = T(pi_t, sd['struct'], sd['noise'], cfg['ticks']); sched = site_schedule(w, sd['site'], visits); eng = make()
        pv = run(eng, w, sched)
        out.append(dict(pair=pair, src=src, tgt=tgt, match=match, pi_s=pi_s, pi_t=list(pi_t), condition=name,
                        score=float(pv.mean()), early=float(pv[:cfg['early_visits']].mean()), late=float(pv[-cfg['early_visits']:].mean()),
                        target_ticks=cfg['ticks'], target_sensor_calls=int(eng.sensor_calls), realized=dict(eng.realized),
                        table_entries=int(sum(len(v) for v in getattr(eng, 'Q', {}).values())),
                        src_ticks=src_ticks if name.startswith(('xfer', 'shuf', 'bag', 'indomain')) else 0, src_cpu_s=src_cpu, src_sensor_calls=src_sensor))
    return out

def main(pairs, output, cfg):
    rows = []; t0 = time.time()
    for p in pairs:
        for src, tgt in (('springs', 'queues'), ('queues', 'springs')):
            for match in (True, False):
                rows += one_pair(p, src, tgt, match, cfg)
    json.dump(dict(config=cfg, pairs=list(pairs), wall_s=time.time() - t0, rows=rows), open(output, 'w'))
    return rows

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--pairs', default='0:20'); ap.add_argument('--output', default='pilot.json')
    ap.add_argument('--ticks', type=int, default=240); ap.add_argument('--source-runs', type=int, default=4); ap.add_argument('--feedback', default='local'); a = ap.parse_args()
    lo, hi = map(int, a.pairs.split(':')); cfg = cfg_default(); cfg.update(ticks=a.ticks, source_runs=a.source_runs, feedback=a.feedback)
    main(range(lo, hi), a.output, cfg)
