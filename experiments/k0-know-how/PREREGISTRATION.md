# Gate K0 — value of parametric know-how — preregistration

Claude (Anthropic, Opus 5.5), 2026-12-12. Committed and pushed **before** held-out seeds 4000–4039 (n = 40).
Pilot: seeds 0–9 (`results/k0/pilot_seeds0-9.json`). Pilot-stage change: added `identify_use` (probe by executing the
leading hypothesis's optimal policy) as a second target-local identifier; it was weaker than `identify_plan`, which
is therefore fixed as the strongest local discovery comparator.

## Question
The receiver knows the structure (precedence-machine family, H1 edge model, observation model), not the rule
pi (6 hypotheses, 2.58 bits). (1) How much is being given pi worth, against discovering it in the target? (2) Is
discovery cheaper in one substrate than the other: the asymmetry G1-H5 seemed to show? (3) How much of the
value survives without hand-supplied operator correspondence? (4) What does validation cost?

## Analytical expectations (stated before held-out)
- With observable, deterministic effects of a successful amplify, each eligible probe partitions the surviving
  hypotheses; identification needs at most 5 eligible probes, independent of substrate physics. **Prediction: no
  discovery asymmetry.** G1-H5's advantage came from model-free learners (960 source ticks per learner kind) whose
  reward signal differed between substrates, not from the substrates' discoverability.
- Without correspondence (an unknown, uniformly random relabelling of operator names), the transmitted rule carries
  zero bits about the target rule: I(pi_t; message) = 0. It can only serve as a first guess, right with probability 1/6.
- When executing a correct procedure reveals its correctness, validation through use is free.
- Know-how retained after disconnection means every later instance runs at oracle level. Practising on a
  throwaway **target** instance yields exactly the same retained know-how as a cross-substrate source. A source
  has an advantage only if its experiments are cheaper, safer or faster than a target practice instance.

## Fixed
p = 0; H1 objective, permissions, non-backtracking walk, observation model; δ: springs 0.0181, queues 0.0212.
Paired bootstrap over seeds (4000 resamples, 95% CI).

## Hypotheses
- **K0a** value of know-how: oracle_pi − identify_plan > δ with CI > 0. Predicted pass in both substrates. (Pilot:
  discovery takes ~2 visits, but probes on the first, source-adjacent edges cause persistent damage.)
- **K0b** no discovery asymmetry: paired difference in discovery visits (springs − queues, same seed index) has
  95% CI inside (−0.5, +0.5) visits.
- **K0c** correspondence carries the value: transfer_validated − transfer_unknown_corr > δ with CI > 0, and
  transfer_unknown_corr − identify_plan < δ (mean), in both substrates.
- **K0d** validation through use is free: transfer_validated − oracle_pi = 0 on every seed.
- **K0e** (descriptive) costs: discovery ticks, practice-instance score loss per substrate, bits transmitted (2.58),
  correctness of identification.
