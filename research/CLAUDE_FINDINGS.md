# Independent audit and positive-control study — assessment (Claude)

Claude (Anthropic, Opus 5.5), 2026-12-11, branch `claude/g0-g2-audit`. Evidence:
[G0 audit](../experiments/g0-audit/README.md), [G1/G2 precedence study](../experiments/g1-precedence/README.md),
preregistration commit `4bc3ab0` (made before held-out runs).

## Short answer
There is something worth pulling, but it is not yet a grammar of turns. In v0.1 the "transfer" is a
one-operator prior ("strengthen coupling") that the two adapters made meaningful by giving OPEN and BIND
the same effect; a fixed only_OPEN or only_BIND policy beats every learned and transferred condition, and
order had no causal path to the score. In substrates built so order matters, ordered transfer *is*
detectable beyond frequency and is rule-specific. But the information that transfers best is a reactive
policy over adapter-aligned local state, and an explicit sequence context adds nothing once that state is
observable. The cross-substrate correspondence is supplied by the adapters, i.e. by the experimenter.

## Which architectural claims survive
| Claim | Status | Evidence |
|---|---|---|
| v0.1 shows transferable ordering | **Rejected** (already flagged by v0.1) and stronger: order was causally inert | G0 §2 |
| v0.1 shows useful transfer of operator preference | **Reinterpreted**: a trivial fixed prior does better; preference is induced by adapter semantics | G0 §1 |
| Ordered motifs can carry transferable information beyond frequency | **Survives, conditionally**: only when order-dependence is shared and state is unobserved | H1, H2, H6 |
| Shared op names imply shared semantics | **Rejected** by direct test: same names, different rule → transfer harms | H6 |
| Conditional (guarded) grammar beats an equally informed atomic controller | **Supported vs target-only learner** (H3), **not** vs the transferred atomic contextual policy (H7) | H3, H7 |
| Transfer beats resource-matched in-domain learning | **Only when the source is easier to learn** | H5, global secondary |
| Guards are substrate-independent | **Not shown**: value disappears when guard labels are not aligned by the adapter | H4 |
| Composite verbs, scaffold/FOLD, recursion, decompilation, generative reachability | **Untested** (G4 not justified by evidence yet) | — |
| Substrate independence | **Not tested** beyond two edge-based routing tasks with identical hidden variables | — |

## Main confounds identified
- Adapter-supplied semantics: OPEN/BIND both "strengthen" in both v0.1 adapters; in G1 both adapters bin the same hidden variables.
- Sequence steps on different sites (v0.1 random walk) → order cannot matter.
- 30% uniform exploration plus asymmetric destructive ops (x0.25) dominate bandit outcomes.
- Myopic one-tick credit misranks OPEN vs BIND.
- Shared engine RNG for ops and sites; frozen ≠ frozen policy; score margin term rewards strengthening.
- Adaptive-vs-frozen comparisons confounded by exploration rate.

## Adjacent hypothesis (speculation, clearly separated from evidence)
*Transfer as learnability curriculum.* In H5, training in the substrate with cleaner local credit (queues)
and transferring through aligned observations beat equal-budget training in the target (springs). If this
generalises, the useful cross-substrate object may be a *policy over aligned local abstractions learned
where credit is cheap*, and the hard, valuable component is the alignment (the adapter), not the operator
sequence. That would invert the founding emphasis: the "turns" are cheap; the shared coordinate frame is
the golden thread. Untested beyond this one asymmetric pair.

## Open questions and suggested next experiments
1. **Learned alignment instead of hand-aligned adapters.** Give each substrate raw local sensors with
   different scales/encodings; learn the observation mapping from a small target budget; count that budget.
   Does H3 survive when the experimenter no longer supplies the alignment?
2. **Partially observable state.** Remove the charge bin. Prediction: guarded/bigram context now beats
   context-only (order as memory). This is the cleanest regime where a *grammar* rather than a reactive
   policy should matter.
3. **Less related substrate** with a different hidden machine but some shared sub-rule (e.g. prime→amplify
   without consolidation); measure partial transfer and harm.
4. **Amortisation:** one source, several targets; compute break-even against in-domain training.
5. Separate exploration rate from adaptation in adaptive transfer.
6. Only after 1–2 succeed: composites with guards that remain decomposable (G4).

## Reproduction
All scripts are in `experiments/g0-audit/` and `experiments/g1-precedence/`; each README lists commands and
runtimes (all < 10 min on one CPU core). Raw results in `results/g0/` and `results/g1/`. v0.1 is unchanged.

## Update (2026-12-12)
Gate K0 ([README](../experiments/k0-know-how/README.md)) shows the H5 advantage depends on the learner. With the
structure known, discovering the rule costs the same in both substrates (identical on every seed). Read the
"learnability curriculum" speculation above as applying to learners without structural knowledge. See
[CLAUDE_NOTE_KNOW_HOW.md](CLAUDE_NOTE_KNOW_HOW.md). The text above is otherwise unchanged.
