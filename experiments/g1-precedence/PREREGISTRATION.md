# G1/G2 precedence-transfer experiment — preregistration

Author: Claude (Anthropic, Opus 5.5), 2026-12-11. Committed **before** any held-out run.
Exploratory pilot: pairs 0–11 only (results/g1/pilot_*.json). Pilot tuning changed: feedback
from global score delta (v0.1 style; learners near random) to a delayed local edge-flow signal
(H = 6 ticks); added in-domain comparator. No tuning on held-out pairs.

## Question
When order-dependent structure *is* shared between two substrates (by construction), does a
transferred ordering/conditional policy carry information beyond operator frequency, and does it
beat equally informed and resource-matched target learners? When the same op names carry a
*different* order (mismatch), does transfer hurt? This is a positive/negative-control study of the
measurement and learning machinery, not evidence that real substrates share such a grammar.

## Fixed design
- Substrates: `springs` (A) and `queues` (B), `precedence.py`. Role rule pi = random permutation of
  (OPEN, BIND, CLOSE) -> (prime, amplify, consolidate), drawn per pair; mismatch = different pi in target.
- Directions: springs->queues and queues->springs; matched and mismatched; **held-out pairs 1000–1099**
  (n = 100 per cell). All seeds derived from pair index via `seeds_for` (separate structure, noise,
  site and controller streams).
- Budgets: target run 240 ticks = 80 visits of 3 ticks; source training 4 runs x 240 ticks per learner
  kind; in-domain comparator same budget on target substrate/rule, different instances; eps = 0.2
  learning, 0.05 frozen evaluation; feedback = local delayed flow, H = 6.
- Metric: mean composite score (delivery - hazard) over the 80 target visits.
- Practical threshold delta = 10% of pilot (oracle - noop) gap: **0.0134** (queues->springs target springs),
  **0.0243** (springs->queues target queues).
- Inference: paired bootstrap over pairs (4000 resamples), 95% percentile CI.
- Decision: "supported" = mean diff > delta AND CI lower bound > 0 in **both** directions; "partial" = one
  direction; otherwise "not supported". (Directional reversed criteria for H6.)

## Hypotheses (matched pi unless stated)
- H1 order beyond frequency: xfer_bigram_frozen - bag.
- H2 order specificity: (xfer_bigram_frozen - bag)[matched] - (same)[mismatched] > 0 (unpaired bootstrap; CI>0 both directions, no delta).
- H3 conditional transfer vs equally informed target learner (equal target ticks): xfer_guarded_frozen - scratch_context.
- H4 guards carry the information: xfer_guarded_frozen - shufobs_guarded_frozen.
- H5 resource-matched: xfer_guarded_frozen - indomain_guarded_frozen. Prediction (pilot-motivated, stated in
  advance): >= -delta in both directions; > +delta in queues->springs (easier source substrate). Reported as is.
- H6 negative control (mismatched): xfer_guarded_frozen - scratch_context < 0 with CI upper < 0, both directions.
- H7 grammar vs reactive policy: xfer_guarded_frozen - xfer_context_frozen. "Ordering grammar" view predicts > delta;
  "state-conditioned reactive policy" view predicts |diff| < delta.
- H8 v0.1 engine positive control (`v01_on_precedence.py`, same pairs): transfer_frozen - bag_atomic.
  Prediction: not > delta (v0.1 walk places successive motif ops on different edges).

## Secondary (not confirmatory)
Same held-out pairs with `--feedback global`; learning curves; accounting (ticks, sensor calls, table entries, CPU).

## What would falsify the positive-control framing
If H3/H4 fail in matched pairs, the learners cannot extract the planted structure and no conclusion about
transferable grammar should be drawn from this setup.
