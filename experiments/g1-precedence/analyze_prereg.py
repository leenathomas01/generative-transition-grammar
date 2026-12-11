"""Evaluate preregistered H1-H7 (and H8 if present) exactly as specified. (Claude)
Run: python experiments/g1-precedence/analyze_prereg.py results/g1/heldout_1000-1049_local.json results/g1/heldout_1050-1099_local.json
"""
import json, sys
import numpy as np
DELTA = {('queues', 'springs'): 0.0134, ('springs', 'queues'): 0.0243}

def boot(d, B=4000, seed=0):
    d = np.asarray(d, float); r = np.random.default_rng(seed); m = d[r.integers(len(d), size=(B, len(d)))].mean(1)
    return float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))

def cell(rows, src, tgt, match):
    byc = {}
    for r in rows:
        if r['src'] == src and r['tgt'] == tgt and r['match'] == match: byc.setdefault(r['condition'], {})[r['pair']] = r['score']
    return byc

def paired(byc, a, b):
    ks = sorted(byc[a]); return [byc[a][k] - byc[b][k] for k in ks]

def verdict(results, rule):
    ok = [rule(*v) for v in results]; return 'supported' if all(ok) else ('partial' if any(ok) else 'not supported')

def main(files):
    rows = sum((json.load(open(f))['rows'] for f in files), [])
    dirs = [('queues', 'springs'), ('springs', 'queues')]; report = {}
    means = {}
    for d in dirs:
        for m in (True, False):
            byc = cell(rows, *d, m); means[f"{d[0]}->{d[1]} {'matched' if m else 'mismatched'}"] = {c: round(float(np.mean(list(v.values()))), 4) for c, v in sorted(byc.items(), key=lambda kv: -np.mean(list(kv[1].values())))}
    specs = {'H1': ('xfer_bigram_frozen', 'bag', True), 'H3': ('xfer_guarded_frozen', 'scratch_context', True),
             'H4': ('xfer_guarded_frozen', 'shufobs_guarded_frozen', True), 'H5': ('xfer_guarded_frozen', 'indomain_guarded_frozen', True),
             'H6': ('xfer_guarded_frozen', 'scratch_context', False), 'H7': ('xfer_guarded_frozen', 'xfer_context_frozen', True)}
    for h, (a, b, m) in specs.items():
        res = []
        for d in dirs:
            mu, lo, hi = boot(paired(cell(rows, *d, m), a, b)); res.append((mu, lo, hi, DELTA[d]))
            report.setdefault(h, {})[f'{d[0]}->{d[1]}'] = dict(diff=round(mu, 4), ci=[round(lo, 4), round(hi, 4)], delta=DELTA[d], n=len(cell(rows, *d, m)[a]))
        if h in ('H1', 'H3', 'H4'): report[h]['verdict'] = verdict(res, lambda mu, lo, hi, dl: mu > dl and lo > 0)
        elif h == 'H6': report[h]['verdict'] = verdict(res, lambda mu, lo, hi, dl: hi < 0)
        elif h == 'H5':
            report[h]['verdict_noninferior(>=-delta)'] = verdict(res, lambda mu, lo, hi, dl: mu >= -dl)
            report[h]['q->s_superior(>delta,CI>0)'] = bool(res[0][0] > res[0][3] and res[0][1] > 0)
        elif h == 'H7':
            report[h]['grammar_view(>delta,CI>0)'] = verdict(res, lambda mu, lo, hi, dl: mu > dl and lo > 0)
            report[h]['reactive_view(|diff|<delta)'] = verdict(res, lambda mu, lo, hi, dl: abs(mu) < dl)
    # H2 unpaired: matched effect minus mismatched effect
    res = []
    for d in dirs:
        em = np.array(paired(cell(rows, *d, True), 'xfer_bigram_frozen', 'bag')); ex = np.array(paired(cell(rows, *d, False), 'xfer_bigram_frozen', 'bag'))
        r = np.random.default_rng(1); bs = [em[r.integers(len(em), size=len(em))].mean() - ex[r.integers(len(ex), size=len(ex))].mean() for _ in range(4000)]
        mu = em.mean() - ex.mean(); lo, hi = np.percentile(bs, [2.5, 97.5]); res.append((mu, lo, hi, 0))
        report.setdefault('H2', {})[f'{d[0]}->{d[1]}'] = dict(diff=round(float(mu), 4), ci=[round(float(lo), 4), round(float(hi), 4)])
    report['H2']['verdict'] = verdict(res, lambda mu, lo, hi, dl: lo > 0)
    return dict(means=means, hypotheses=report)

if __name__ == '__main__':
    out = main(sys.argv[1:]); print(json.dumps(out['hypotheses'], indent=1))
