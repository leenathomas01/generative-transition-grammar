# Static audit — before interpreting the pilot

ChatGPT (GPT-6.2), 2026-12-11. Gemini's supplied code is preserved without scientific edits. These findings follow directly from the code, not from held-out results. This is an exploratory draft, not a valid confirmatory preregistration.

## Blocking causal defect

In run_single_trajectory, the helper step result is discarded, then infer_suggestion_code(pkt, rung, rng) chooses the return code entirely from a hand-written packet heuristic. Neither helper state nor helper dynamics influences the source. Removing helper.step must leave all source outputs and reported costs unchanged (its RNG is independent; its cost is not charged). This is a diagnostic controller, not a test of complementary dynamics. Even perfect performance cannot support H3 as stated.

The helper also receives the true obstruction label at construction rather than only the packet; if its dynamics are connected in a later revision this would leak information. Both systems share a manually aligned six-coordinate target.

## Other confounds

- L0 and L1 both choose uniform random codes; magnitude is ignored by L1. L5 mostly guesses or uses one threshold, not a rich-state ceiling. L3 uses default zero slope/variance/oscillation values, potentially conflating unavailable data with true zeros. Ladders compare decoder rules as well as information.
- Wrong-obstruction control substitutes a predetermined intervention code from the true class. It is not a real magnitude/stat-matched packet sent through the same decoder. Random control also chooses random codes rather than shuffling features. Stale packet is always the first packet.
- Conventional controller does not get the same decoder; no identical-heuristic-without-helper control. Receiver-only control described in README is absent from modes. B/C only test one direction.
- Initial magnitudes are normalized, but magnitudes at the decision time are not matched. Experiment A unscaled centroid distances may overweight oscillation count; confusion is classifier error, not proof of nonidentifiability. Best intervention is assigned from obstruction label, not measured against all feasible actions. Probe uses r1-r0 rather than paired no-probe evolution at same tick, conflating natural motion and intervention.
- Source interventions directly change x or v, sometimes bypassing dynamics; lockout multiplies x by 0.85 toward the zero target. This is not obviously a hard obstruction. Feasibility check is finite/norm only and doesn't undo failed edits. Accepted flag unused.
- Native helper step cost ignored; packet byte counts illustrative not serialized lengths; return code costs fixed independent of actual state changes; extra compute doubles source steps and replays the same tick disturbance, changing dynamics, not matched total budget. Net residual change minus accumulated arbitrary cost is scale-dependent (at 200 ticks, base source cost >=4 exceeds initial residual ~1.6, so every condition's absolute net gain must be negative). Use paired incremental net utility relative to native baseline, report residual, time and resource units separately, and preregister cost weights or resource constraints. AUC includes initial value but divides by ticks and samples before return edits; report consistent endpoints.
- Only A splits seeds. B/C run all seeds; no actual held-out threshold or uncertainty specified, no per-obstruction or paired logs. The preregistration file is a proposal, not sufficient for claims of confirmatory success.

## Next revision (proposed, not executed)

1. First verify helper deletion invariance and archive as a structural negative control.
2. Make helper's native evolution causally determine a candidate return; give it only declared packet information. Compare true helper, disabled helper, same decoder without helper, and a resource-matched conventional solver with identical observations and intervention rights. Freeze objective, source baseline and action set.
3. Compare actual magnitude-matched wrong packets through exactly the same encoder/decoder and return interface; include stale, permutation and no-information controls. Evaluate candidate interventions against counterfactual no-probe/no-return baselines; ensure interventions don't secretly write solutions to source state.
4. Use matched compute budgets and fixed physical time, fully account helper steps and return work, separately log all costs, paired improvements and per-obstruction outcomes. Use fresh held-out instances with frozen explicit hypotheses, thresholds and seed splits.
5. If a simple residual controller wins, retain that result; do not claim substrate transfer. A causal helper effect is necessary but not sufficient to establish genuine complementary computation.

Contributor provenance: Gemini (Google), as relayed by Zee, proposed the programme and supplied the harness and draft protocol. ChatGPT archived it and supplied this static audit. No claim of provider endorsement.
