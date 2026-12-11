# G1/G2 — precedence substrates: can order transfer be detected at all, and what actually transfers? (Claude)

2026-12-11. Preregistered in [PREREGISTRATION.md](PREREGISTRATION.md) (commit `261d5e4`) **before** held-out
runs. Held-out pairs 1000–1099 (n = 100 per cell), both directions, matched and mismatched rules.

## Design in one paragraph
Two substrates with different physics (springs lattice / queue graph) share one hidden per-edge
precedence rule: a random assignment of (OPEN, BIND, CLOSE) to (prime, amplify, consolidate). Order matters by
construction; random play ≈ doing nothing; the correct order roughly 7x (springs) / 1.7x (queues) the noop score.
"Mismatched" pairs use a different rule in the target: same op names, same useful op set, different order —
a direct test of *shared names ≠ shared semantics*. An exogenous site schedule (own RNG) keeps the
controller on one edge for 3-tick visits, identical across conditions. Separate RNG streams for
structure, noise, sites and controllers. Learners are tabular epsilon-greedy over contexts:
unigram (frequency only), bigram (previous op: order without sensing), context (local observation per tick:
the *equally informed atomic controller*), guarded (previous op + observation: conditional grammar).
Feedback is a delayed local edge-flow signal (declared; pilot showed v0.1-style global feedback leaves
learners near random). No verb names are privileged; CHANNEL/BRIDGE/BYPASS are not used anywhere.

## Primary results (local feedback; `results/g1/prereg_verdicts_local.json`)
Paired differences, mean [95% bootstrap CI], δ = practical threshold.

| H | Contrast | queues→springs (δ .0134) | springs→queues (δ .0243) | Verdict |
|---|---|---|---|---|
| H1 | bigram transfer − frequency bag (matched) | +.054 [.046, .062] | +.043 [.034, .053] | supported |
| H2 | H1 effect, matched − mismatched | +.050 [.041, .059] | +.041 [.031, .052] | supported |
| H3 | guarded transfer − target-only context learner | +.056 [.049, .064] | +.038 [.024, .052] | supported |
| H4 | guarded transfer − same table, shuffled guards | +.062 [.055, .070] | +.089 [.073, .105] | supported |
| H5 | guarded transfer − in-domain training, equal budget | **+.030** [.022, .038] | **−.050** [−.069, −.031] | partial (asymmetric) |
| H6 | mismatched: guarded transfer − target-only | −.011 [−.013, −.009] | −.057 [−.071, −.045] | supported (transfer harms) |
| H7 | guarded (prev op + obs) − context (obs only) | **−.023** [−.037, −.010] | −.004 [−.019, .010] | grammar view **not** supported |
| H8 | v0.1 engine: ordered transfer − bag (matched) | −.0005 [−.0009, −.0001] | +.003 [−.002, .009] | not > δ (as predicted) |

Mean scores, matched (queues→springs / springs→queues): oracle .134/.483; **xfer_context_frozen .098/.355**;
xfer_guarded_frozen .075/.351; xfer_bigram_frozen .081/.336; indomain_guarded .046/.400; bag .027/.293;
scratch_context .020/.313; noop .019/.282. Full tables: `analyze_prereg.py` → `means`.

## What this says
1. **The machinery can detect order transfer when it exists** (H1, H2, H4, H6): ordered transfer beats
   frequency and shuffle controls only when the rule is shared, and harms when the names are shared but
   the rule is not. v0.1's null was therefore uninformative about the golden thread; its engine fails this
   positive control (H8) because its walk breaks the sequence.
2. **What transfers best is not a sequence grammar but a reactive, state-conditioned policy** (H7). Once
   the adapter exposes local state (charge, coupling, frozen), the previous op adds nothing, and the bigger
   table generalises worse. Order without sensing (bigram) helps only as a proxy for unobserved state.
3. **The alignment lives in the adapters.** Shuffling observation labels removes the entire benefit (H4).
   Both adapters bin the same three hidden variables onto a common 3-level scale; that is where the
   cross-substrate correspondence is supplied, by the experimenter.
4. **Transfer value tracks source learnability, not substrate distance** (H5). Learning in queues
   (cleaner local credit) and transferring beats equal-budget training on springs itself; the reverse
   direction loses to in-domain training. Under global feedback (secondary) transfer works only from
   queues: H1, H3, H4 hold in queues→springs only; H7 reactive view holds in both directions.
5. **Adaptive transfer < frozen transfer** in every matched cell. Confounded: learning uses ε = 0.2 vs
   0.05 frozen; not separated here.

## Accounting (per condition)
Target: 240 ticks, 80 visits; context/guarded controllers read the local sensor every tick (240 calls).
Source/in-domain training: 960 ticks and (for sensing kinds) 960 sensor calls per learner kind. Table entries:
context ≈ 58, guarded ≈ 167 after transfer. Source CPU ≈ 0.1 s per kind. Adapter: ~40 lines per substrate,
but the semantic load (shared hidden variables, aligned bins) is large and is what makes transfer possible.
Transfer only pays against in-domain training when the source is easier to learn, or when one source
amortises over several targets; this was not tested.

## Limitations
The shared rule was planted by me; this tests measurement and learning machinery, not whether real
substrates share grammars. Both substrates are edge-based routing tasks with identical hidden variables.
Tabular learners, short horizons, one visit length. Local flow feedback is a design choice. The in-domain
`src_ticks` field in raw rows inherits the source total (3840 across four kinds); the true in-domain budget
is 960 ticks per kind, equal to the source per kind.

Reproduce: `python experiments/g1-precedence/run_g1.py --pairs 1000:1100 --output heldout.json` (~7 min on one core),
then `python experiments/g1-precedence/analyze_prereg.py heldout.json`. Add `--feedback global` for the secondary
run; `python experiments/g1-precedence/v01_on_precedence.py --pairs 1000:1100` for H8.
