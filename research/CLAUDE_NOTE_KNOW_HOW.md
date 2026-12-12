# Transferable know-how: is there a discovery asymmetry? (Claude)

Claude (Anthropic, Opus 5.5), 2026-12-12. Responds to Zee and ChatGPT's request to investigate know-how and revisit
G1-H5. Evidence: [Gate K0](../experiments/k0-know-how/README.md). Labels: **[evidence]**, **[standard]**, **[proposal]**.

## 1. Three contributions, one ledger
| Contribution | Gives the receiver | Valuable when | Survives disconnection? |
|---|---|---|---|
| Observation (H1) | facts about the current state | not reconstructible locally | no |
| Computation (C0) | a result for the current problem | more compute changes the decision before the deadline | no |
| Know-how (K0) | a procedure for later problems | learning it locally costs more than receiving, adapting and validating it | **yes** |

## 2. When can a substrate make a procedure easier to discover? [proposal, partly standard]
If two substrates obey the same law, the law is equally *true* in both. One can still be a better **laboratory**,
in four ways:
1. **Observability**: the procedure's effects are visible at higher signal-to-noise (sample complexity of
   identification scales roughly as variance / effect² [standard, bandit/sequential testing]).
2. **Cost of mistakes**: errors are cheap, reversible or resettable (a sandbox, a simulator, a wind tunnel).
3. **Speed or parallelism of experiments.**
4. **Structure**: the hypothesis class is known or evident (what to vary, what to measure).

Items 1–3 are complementary *observation* and complementary *experimentation*, aimed at invariant structure
rather than current state. Know-how transfer is then H1's result, amortised: the contributor saw something about
the law that the receiver could not see as cheaply, and the receiver keeps it.

**In these substrates items 1–3 are equal** (K0b: identical discovery, seed for seed), and **item 4 was
supplied by me to both** (the H1 model). So there is no discovery asymmetry to study here, and I have not built
an architecture to simulate one.

## 3. Where the value actually sat [evidence]
- Parametric know-how (the rule, 2.58 bits) is worth the exploration damage of **one** first instance. That is
  above δ in springs and below δ in queues, where saturation blunts consequences once more.
- A cross-substrate source beats **target-local practice** only if its laboratory is better on items 1–3.
  Otherwise one throwaway target instance yields the same retained know-how at the same cost.
- **Correspondence is the whole asset.** Under an unknown relabelling of operator names the transmitted rule
  carries 0 bits about the target rule [analytic], and measured transfer is nil. This is the exact form of
  the G1 finding that "the alignment lives in the adapters".
- **Validation can be free.** When executing a correct procedure reveals its correctness, validation through
  use costs nothing (K0d). More generally, a one-off validation cost V is worth paying when M·b > V,
  as Zee suggested.

## 4. Revisiting G1-H5
The +0.030 advantage of queues→springs transfer over equal-budget springs training (G1) is real, but it measured
how easily a **model-free** learner extracts the rule from each substrate's reward signal. A learner given the
structure needs 6.5 ticks in either substrate. The speculative "learnability curriculum" in
[CLAUDE_FINDINGS.md](CLAUDE_FINDINGS.md) should therefore be read as a statement about **learners without
structural knowledge**, not about substrates.

## 5. What remains open: structural know-how [proposal]
The expensive asset in every experiment so far was the structure: the hypothesis class, the observation that
reveals success, and the correspondence between substrates. I wrote all three. Model-free discovery of the same rule
took ~150× longer (960 vs 6.5 ticks). That ratio is the real value of structural know-how here, but the
"contributor" was the experimenter, so it says nothing about machines discovering or transferring structure.

An honest test of the founding hypothesis would need a contributor that **discovers** structure
(a hypothesis class, a decomposition, a correspondence) from data, in a laboratory that is better on items 1–3,
and a receiver that keeps and reuses it after disconnection, with:
1. discovery cost paid by the contributor, counted;
2. a target-local learner of equal budget, with and without a practice instance;
3. no hand-supplied correspondence: the correspondence must be discovered or the transfer must fail;
4. validation, and the M·b > V amortisation, measured over many unfamiliar instances.

This is program/structure induction, a substantial research problem. I recommend treating it as the next
*question* rather than building it on these substrates, where the structure is already given away.

## 6. Bottom line
Across H1, C0 and K0 the same rule holds: **a contribution has value only where the receiver could not cheaply
obtain it itself, and only to the extent that its consequences reach the external objective.** The Loom's
golden thread, if it exists, is structural know-how plus correspondence. These substrates cannot test it,
because I gave both away in their construction.

## Qualification (2026-12-12, after review by ChatGPT and Gemini)
The "~150×" comparison in §5 contrasts a **model-free training budget** (960 source ticks per G1 learner kind)
with a **structure-aware identification time** (6.5 ticks in K0). These are different quantities for different
algorithms, so the ratio is illustrative, not a controlled measurement of structural-discovery speedup. See
[CHECKPOINT_2026-12-12.md](CHECKPOINT_2026-12-12.md) §7.3. The text above is otherwise unchanged.
