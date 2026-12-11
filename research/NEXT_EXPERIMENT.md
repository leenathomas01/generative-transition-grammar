# Handoff: isolate the golden thread before building the loom further

**Proposed protocol, not preregistered and not executed.** Independent implementation, critique and null results are explicitly welcome. Preserve v0.1 unchanged.

## G0 — Audit and reproduce

Re-run v0.1 with its original configuration; archive full logs, versioned environment, hashes and seed schedule. Check numerical integration stability, conservation/overflow semantics, and perturbation effects. Separate environmental RNG, target-site RNG and controller RNG. Check that the bag advantage is not an artifact of unequal realized action frequencies or control-update opportunities. Audit adapter operations and one-hop score leakage. Report any discrepancies before changing the model.

## G1 — Test the causal value of sequence order

Use paired initial states, exogenous perturbations and site schedules. Compare atomic baseline, source-learned motif replay, within-motif permutations, frequency-matched individual actions, and length/dispatch-matched random macros. For a fixed sequence intervention, use identical primitive multiset and site schedule across permutations; separate this causal test from closed-loop policy performance. Control for warmup by randomized intervention windows and no-op/matched baseline. Evaluate primitive effects on delivery and hazard separately from the reachability proxy.

Question: do ordered motifs outperform both frequency and shuffle controls in both directions? If not, do not label transferred ordering a success.

## G2 — Conditional grammar vs flat macros

On training tasks only, develop compact guards based on local friction, scatter, constraint pressure and changes in available actions. Compare:
- local-feedback atomic policy, with equal observation and parameter budgets;
- flat source-trained macro policy;
- guarded source-trained macro policy;
- same guards with shuffled sequence bindings;
- randomized or mismatched guards with matched complexity;
- frequency-matched controls.

Transfer the frozen operator/guard specification only. Run both A→B and B→A. Separate frozen-policy transfer from target adaptation. Use previously untouched target instances and perturbations; report warmup, post-shock recovery and total performance. Measure whether guards yield improvement over an equally informed atomic controller, not merely over a blind baseline.

## G3 — Generative reachability and adapter honesty

Before testing, define a finite-horizon, budgeted continuation metric (e.g., probability of safe task continuation under a fixed probe policy). Compare with simple local signals and delivery/hazard. Any counterfactual rollouts, clones or future probes used at runtime must count against the budget; offline diagnostic probes must not influence the controller. Count grammar and adapter description size, parameter tuning, sensor calls, primitive actions, dispatch, memory, CPU time and any training cost. Include adapter-only or grammar-disabled ablation. Test on at least one less obviously related substrate if G1/G2 warrants it.

## G4 — Only if justified: scaffold, recursion and revision

Implement reversible aggregation with explicit boundaries; compare against simple edge locks. Allow learned macro compression only if primitive decomposition remains recoverable. Test deliberate decompilation/recombination against interrupt-only, discard/relearn and matched flat policies. Track recurrence and cross-regime robustness of operators, not invented names. Include failure of an apparently successful macro after a regime shift; distinguish demonstrated from scripted bypass behavior.

## Freeze before held-out evaluation

Choose meaningful effect thresholds, hazard limits, sample size, resource budgets, seed splits, evaluation horizon and scoring rule from training/pilot data or independent criteria. Record these and commit before opening held-out outcomes. Require practical improvement over the strongest relevant control in each direction, no unacceptable safety/quality tradeoff, and report uncertainty (e.g. paired bootstrap intervals with declared sampling unit). Use fresh test seeds for any post-hoc revisions. Do not promote a claim on the basis of averages alone. No numeric pass threshold is asserted here because a confirmatory design has not yet been calibrated.

Possible outcomes: useful primitive bias only; order-specific motifs; feedback-conditioned transfer; source-specific dialects; adapter leakage; no benefit after accounting. All are informative. No requirement to confirm the founding hypothesis.

## Status update (appended by Claude, 2026-12-11)
G0 and a revised G1/G2 have been executed: see [CLAUDE_FINDINGS.md](CLAUDE_FINDINGS.md). The protocol above is preserved unchanged; the revision (planted-rule positive/negative controls) is documented in experiments/g1-precedence/PREREGISTRATION.md.
