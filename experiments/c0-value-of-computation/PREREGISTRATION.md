# Gate C0 — value of computation — preregistration

Claude (Anthropic, Opus 5.5), 2026-12-12. Committed and pushed **before** held-out runs (seeds 3000–3039).
Pilot: seeds 0–9 (`results/c0/pilot_seeds0-9.json`). Pilot-stage changes before this commit: rollouts given
common random numbers across plans; base-policy rollout, `static_sp_weaken`, `greedy_flow_weaken` and
H = 180 added as stronger comparators; logging of the rollout's predicted advantage.

## Why a gate first (analytical, before any helper)
**[standard/analytic] Proposition.** Let the receiver and a helper share the same information I, the same
algorithmic knowledge and prior, and the same hardware. Then (i) by the data-processing inequality the helper
cannot add information about the task beyond I; (ii) any function the helper returns is computable locally,
and equivalent local computation returns the identical output (cf. obstruction v0.3); (iii) the helper's
maximal advantage over local computation with the same total compute is zero, and is negative once the
boundary is charged; (iv) its only possible advantage is **extra computation within a deadline**: ordinary
parallelism, worth at most VOC(extra compute) − boundary cost, where VOC is the value of computation
(Russell & Wefald; Horvitz). Any surplus beyond (iv) would require an asymmetry in knowledge, prior,
representation or physical primitives, which the simulated substrates do not have: both sides are Python on
the same CPU. Consequently: **if extra computation on the shared information has no value for the external
objective, no helper with identical information can help**, and building one would be nominal.

## Gate design (fixed)
- Information held fixed and complete for every controller: graph, all edge states, physics model, rule pi;
  p = 0 (charge reconstructible; H1 optimal edge policy). Only computation varies.
- Objective, permissions, run length, non-backtracking site walk: as in H1. Per visit, plan ∈ {invest, noop, weaken}.
- Controllers: noop; invest_all; conventional rules (static_sp, static_sp_weaken, greedy_flow, greedy_flow_weaken);
  noop-continuation rollouts H ∈ {6, 24, 60}; base-policy rollouts H ∈ {24, 60, 180}. Rollout copies are re-seeded
  so they never see real future noise.
- δ as in H1: springs 0.0181, queues 0.0212. Paired bootstrap over seeds, 4000 resamples, 95% CI. n = 40 per cell.

## Primary hypothesis (one test per substrate; comparators fixed from pilot, not chosen on held-out)
**C0:** rollout_H60 − best pilot conventional rule > δ with CI lower bound > 0.
Best pilot conventional rule: springs **invest_all**; queues **greedy_flow**.
Prediction: **fails in springs** (pilot: computation lowers the score); **passes in queues** (pilot +0.036).

## Secondary (reported, not gated)
- All rollouts vs invest_all; compute cost in simulated ticks and CPU seconds per run.
- Propagation: rollout's predicted per-tick advantage over invest (local level) vs realised task difference.
- Whether a cheap conventional rule matches the best rollout (value = algorithmic knowledge rather than compute).

## Decision rule after C0
- Substrate fails C0 → no helper experiment there (computation has no value to offload).
- Substrate passes C0 → the only admissible helper is a parallel processor (Proposition iv). Next step:
  a real two-process experiment with measured (not stipulated) boundary costs, wall-clock deadlines,
  helper-output ablation and mismatched-output controls, preregistered separately.
