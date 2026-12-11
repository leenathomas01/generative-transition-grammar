"""Summaries with paired bootstrap CIs (sampling unit = pair). (Claude)"""
import json, sys
import numpy as np

def boot(d, B=4000, seed=0):
    d = np.asarray(d); r = np.random.default_rng(seed); idx = r.integers(len(d), size=(B, len(d)))
    m = d[idx].mean(1); return float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))

def table(rows, metric='score'):
    out = {}
    for (src, tgt) in sorted({(r['src'], r['tgt']) for r in rows}):
        for match in (True, False):
            g = [r for r in rows if r['src'] == src and r['tgt'] == tgt and r['match'] == match]
            byc = {}
            for r in g: byc.setdefault(r['condition'], {})[r['pair']] = r[metric]
            out[(src, tgt, match)] = byc
    return out

def diff(byc, a, b):
    ks = sorted(set(byc[a]) & set(byc[b])); return boot([byc[a][k] - byc[b][k] for k in ks])

if __name__ == '__main__':
    rows = json.load(open(sys.argv[1]))['rows']; metric = sys.argv[2] if len(sys.argv) > 2 else 'score'
    T = table(rows, metric)
    for key, byc in T.items():
        print(f"\n== {key[0]} -> {key[1]}  {'MATCHED' if key[2] else 'MISMATCHED'} pi  ({metric}, n={len(byc['random'])})")
        for c, v in sorted(byc.items(), key=lambda kv: -np.mean(list(kv[1].values()))):
            print(f"  {c:26s} {np.mean(list(v.values())):.4f}")
        for a, b in [('xfer_bigram_frozen', 'bag'), ('xfer_bigram_frozen', 'shufprev_bigram_frozen'), ('xfer_guarded_frozen', 'scratch_context'),
                     ('xfer_guarded_adaptive', 'scratch_context'), ('xfer_guarded_frozen', 'shufobs_guarded_frozen')]:
            m, lo, hi = diff(byc, a, b); print(f"  Δ {a} - {b}: {m:+.4f} [{lo:+.4f}, {hi:+.4f}]")
