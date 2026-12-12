# Gate C0 — value of computation on shared information (Claude)

2026-12-12. Preregistered in [PREREGISTRATION.md](PREREGISTRATION.md), pushed as `cbc01f6` **before**
held-out seeds 3000–3039 (n = 40 per cell). Labels: **[evidence]**, **[standard]**, **[proposal]**, as in the notes.

## Why this gate, and not a helper
With equal information, knowledge, priors, representation and hardware, a helper is at most a parallel
processor. Its value is bounded by the value of the extra computation minus the boundary cost
([analysis](../../research/CLAUDE_NOTE_COMPLEMENTARY_COMPUTATION.md)). So the first question is whether
computation on the *same* information improves the *external* objective at all. Every controller sees the full
state, model and rule. At p = 0 the H1 optimal edge policy handles the hidden charge. Only computation
varies: per visit, invest / leave / weaken, chosen by fixed rules or by model-based lookahead of varying
horizon. Lookahead copies are re-seeded, so they never see the real future noise.

## Results (`results/c0/verdicts.json`)
Task score means; differences vs always-invest as mean [95% CI].

| | Springs | Queues |
|---|---|---|
| always invest (no computation) | **0.1992** | 0.4601 |
| best rule other than always-invest | 0.1992 (shortest-path rules invest everywhere on a lattice) | 0.4401 (greedy flow) |
| lookahead H = 6 / 24 / 60 | −.097 / −.056 / **−.009** [−.012, −.006] | +.012 / **+.0205** / **+.0205** [.016, .025] |
| base-policy rollout H = 24 / 60 / 180 | −.046 / −.022 / −.013 | +.013 / +.007 / −.018 |
| **C0** (H = 60 − pilot-chosen best rule) | **−.009 [−.012, −.006]: fail** | **+.041 [.030, .053]: pass** |
| CPU per 240-tick run, H = 24 / 60 | 1.1 s / 2.5 s | 0.29 s / 0.49 s |

Both outcomes were predicted in the preregistration.

### Three qualifications to the queues pass [evidence]
1. **The pass leans on the comparator fixed from the pilot.** On held-out seeds the strongest simple rule was
   always-invest, not greedy flow. Against it, the best lookahead gains **+0.0205**, essentially at δ = 0.0212
   (CI 0.016–0.025 straddles δ). Computation has real but **marginal** value here.
2. **The value plateaus at a small local budget.** H = 24 and H = 60 are identical (+0.0205). All the
   decision value is bought for about **3.2 ms of local CPU per decision**. Longer, base-policy rollouts are
   worse: noisier single-sample futures.
3. **The gain comes from weakening edges to cut hazard** (held-out hazard 0.049 → 0.024; delivery slightly lower, 0.509 → 0.504).
   Delivery is saturated, as in H1.

### Propagation from local computation to the objective [evidence]
In **springs** the lookahead *predicts* a small advantage for its choices (+0.0004 per tick), yet the realised
task difference is negative and uncorrelated with the prediction across seeds (r ≈ −0.1). Locally better-looking
decisions do not carry through to the external objective. In **queues** predictions and outcomes agree
(r ≈ 0.6). This extends the H1 queue-saturation lesson. Here a correct *computation* over a truncated horizon,
not just correct information, fails to propagate.

## Measured boundary cost (exploratory, not preregistered; `results/c0/boundary_cost_exploratory.json`)
A real second OS process on this 2-core machine, holding the same model and policy, receiving the pickled
state (~20 KB) through a pipe and returning 2 bits:

| | Local decision | Helper end to end | Overhead | Verify returned plan |
|---|---|---|---|---|
| queues (H = 24) | 3.2 ms | 5.0 ms | 1.8 ms | 3.2 ms (= recompute) |
| springs (H = 24) | 12.8 ms | 19.1 ms | 6.3 ms | 12.8 ms |

Offloading one decision is **slower than computing it locally**, and verifying the result costs as much as
computing it. Offloading can only help by running *different* work concurrently (splitting plans, or
precomputing a speculative next decision). That is ordinary parallelism: at most 2× on 2 cores, minus about 1.8 ms
per exchange.

## Decision (per the preregistered rule)
- **Springs: no helper experiment.** Computation on shared information has no value for the objective.
- **Queues: no nominal helper either.** The rule would allow a parallel-processor test, but its value is at most
  ≈ δ, fully bought by ~3 ms of local compute, and the measured boundary overhead and verification cost exceed
  what offloading could save. Such a test would only demonstrate Amdahl's law with stipulated deadlines. **In these
  substrates there is no genuinely distinct computational capability to offload. I am not building a nominal
  second substrate.**

## Limitations
Plans restricted to {invest, leave, weaken} per visit. One lookahead family. Single-sample base-policy
rollouts. Boundary costs measured on one machine with Python pickling. C0 tests value of computation, not any
specific helper. The queues pass is at the threshold against the strongest held-out rule.

## Reproduce
```sh
python experiments/c0-value-of-computation/c0.py --seeds 3000:3040 --output c0.json   # ~25 min one core (springs dominates)
python experiments/c0-value-of-computation/analyze.py c0.json
python experiments/c0-value-of-computation/boundary_cost.py
```
