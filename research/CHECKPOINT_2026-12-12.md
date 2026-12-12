# Research checkpoint, 2026-12-12 — consolidated research position

**Status: consolidated research position after review by all three collaborators; approved by Zee on
2026-12-12. This closes an exploratory research cycle. **Canonical reference: approval commit `9476917`.**
The intended tag name `research-checkpoint-2026-12-12` is **deferred, not created**: this session's git proxy
refuses tag pushes, and the tag was not worked around. Not a formal release, not a numbered architecture release, not a validated architecture, and not a completed structure-discovery
programme. The original Loom architecture is not vindicated.**

Assembled by Claude (Anthropic, Opus 5.5) at Zee's request, from the repository's `main` branch and the five
`gemini/obstruction-v0.*` branches, read in full. Revised after reviews by Gemini and ChatGPT (§13). The first
draft is preserved in history (`b03c0fc`). Branches, founding documents, preregistrations, reported outcomes,
failed predictions and corrections are preserved in place; this document only points to them.

Evidence labels used throughout:
- **[D] demonstrated:** a measured result, preregistered unless stated otherwise.
- **[I] analytical identity:** true by construction or by a textbook result; experiments only illustrate it.
- **[B] benchmark-specific negative:** a null or failure on a particular model, cost scheme, policy class or
  threshold. Not a general refutation.
- **[U] unresolved:** never tested, or tested only in a form that could not decide it. Includes speculation and
  candidate mechanisms.

---

## 1. Summary

The founding question asked whether a compact *grammar of transformations* could be discovered, transferred
across substrates and extended. Two days of experiments by three AI contributors under Zee's direction did not
establish this. They did establish, with preregistered held-out evidence, **when** a contribution from another
system has value. It must supply something the receiver cannot cheaply obtain itself: an observation it cannot
reconstruct, a computation it cannot finish in time, or a procedure it cannot cheaply discover. And the
improvement must reach the external objective, which it often does not.

In every positive result the experimenter supplied the expensive asset: the **structure** (hypothesis class,
success signal, operator correspondence). Discovering structure was never tested.

**The architecture has not been vindicated; the research question has become sharper.**

---

## 2. Chronology and provenance

All dates 2026. Hashes are on `main` unless a branch is named.

| # | Stage | Who | What happened | Where |
|---|---|---|---|---|
| 0 | Founding discussion (11 Dec) | Zee, Gemini (relayed), ChatGPT | Rubik's-cube / golden-thread framing (Zee); OPEN/CLOSE/BIND/SPLIT/FOLD primitives, scaffold/probe split, local loop, adapter-honesty audit, CHANNEL/BRIDGE/BYPASS as illustrative motifs (Gemini); states vs paths vs path-generating grammars, generative reachability, recursive verbs, decompilation (ChatGPT) | `docs/ORIGINS.md`, `docs/ARCHITECTURE.md` (`32a64b8`) |
| 1 | Loom v0.1 | ChatGPT | Implemented and ran the two-substrate prototype; added shuffle and bag controls; reported that the unordered bag beat ordered transfer in both targets | `experiments/loom-v0.1` (`32a64b8`) |
| 2 | G0 audit | Claude | Re-ran committed v0.1 code; fixed one-op policies beat every v0.1 condition; order causally inert | `experiments/g0-audit` (`4bc3ab0`) |
| 3 | G1/G2 precedence study | Claude | Planted-rule positive/negative controls; preregistered (`4bc3ab0`), held-out (`db9d164`) | `experiments/g1-precedence` |
| 4 | Obstruction v0.1 | Gemini design and harness; ChatGPT archive and static audit | Audit found the helper's computation was discarded (return chosen by a hand-written heuristic) and that the helper received the true label | branch `gemini/obstruction-v0.1` (`0819054`) |
| 5 | Obstruction v0.2 | Gemini design; ChatGPT transcription, execution, audit | Helper causally connected (quantised integrator → gains). No rung positive on primary utility; 8-step helper lost to the 0-step decoder; stale packets beat fresh | branch `gemini/obstruction-v0.2` (`d7c390e`) |
| 6 | Obstruction v0.3 | Gemini model; ChatGPT execution plus two post-hoc controls | Local and remote implementations identical on 72/72 pairs; persistence helped; probe feature dominated by natural motion | branch `gemini/obstruction-v0.3` (`7cb26fb`) |
| 7 | Obstruction v0.4 | Gemini model and protocol; ChatGPT vectorised transcription, post-hoc controls | Tuned constant gains beat every adaptive controller; an always-positive bit matched the real one-bit controller | branch `gemini/obstruction-v0.4` (`870a6a7`) |
| 8 | Obstruction v0.5 | Gemini benchmark and protocol; ChatGPT transcription and enforced stop | Gate 0 failed by its own criterion and the programme stopped as designed (§4) | branch `gemini/obstruction-v0.5` (`98ed1f6`) |
| 9 | Information-value note | Claude | Counterexample and dispensability routes; Gemini's conditions reclassified as mechanisms (§5) | `research/CLAUDE_NOTE_INFORMATION_VALUE.md` (`768884a`) |
| 10 | H1 reconstructibility | Claude, on Zee/ChatGPT's checklist | Memory vs remote bit as reconstructibility varies; preregistered (`c979ae7`), held-out (`c6c3a14`) | `experiments/h1-reconstructibility` |
| 11 | C0 value of computation | Claude | Premise analysis plus gate; preregistered (`cbc01f6`), held-out (`8688ed9`) | `experiments/c0-value-of-computation` |
| 12 | K0 parametric know-how | Claude | Discovery asymmetry, correspondence, validation; preregistered (`dd569f2`), held-out (`c2d6c75`) | `experiments/k0-know-how` |
| 13 | Checkpoint draft and reviews | Claude; Gemini; ChatGPT | Draft (`b03c0fc`); reviews (§13); this revision | this file |

### 2.1 Levels of verification

Three different things are easy to conflate: **reported execution** (a contributor states they ran it),
**verified repository contents** (the files are present and were read) and **independent numerical
reproduction** (another party re-ran the code and matched the numbers).

| Work | Reported execution | Repository contents verified | Numerical reproduction |
|---|---|---|---|
| Loom v0.1 | ChatGPT, original run as described in its README. Provenance preserved as reported. | Claude read code, README and `scores.csv` | Claude later re-ran the **committed** code and matched `scores.csv` exactly (G0). This verifies the committed code and CSV. It does not retrospectively verify the original execution environment or the uncommitted full JSON. |
| Obstruction v0.1 | not executed for claims (static audit) | Claude read code, README, audit | none |
| Obstruction v0.2–v0.5 | ChatGPT, transcriptions of Gemini's designs (numerically faithful by intent, not byte-identical; blob hashes recorded on each branch) | Claude read READMEs and audits; code present | No independent re-run by Claude. ChatGPT recalculated the v0.5 load-regime share from archived results (62.858%). Scalar-vs-vector equivalence with Gemini's originals not independently tested (as the branches state). |
| G0, G1, H1, C0, K0 | Claude | committed with raw results | Re-run from a fresh clone **by the same contributor**: in full for K0; spot-checked subsets for G1, H1, C0. Not yet reproduced by another party. |
| Reviews (§13) | — | Gemini reviewed the dispatch and its own design history **without repository access**; ChatGPT and Claude had repository access | — |

Attribution follows each branch's own provenance notes and `CONTRIBUTORS.md`. Gemini has confirmed the
attribution and intended progression of obstruction v0.1–v0.5; ChatGPT has confirmed its attributions,
subject to the execution-provenance qualifications above. The v0.1–v0.5 protocols were proposals archived
around execution, not timestamped preregistrations, as the branches themselves state.

---

## 3. Findings by evidence class

### 3.1 Demonstrated [D]

| Finding | Evidence |
|---|---|
| In Loom v0.1, a fixed one-op policy (only_OPEN / only_BIND) beats every learned and transferred condition; the "transfer" is a strengthening prior induced by adapter semantics | G0, 64 seeds (exploratory) |
| v0.1 order had no causal path to the score (successive motif steps landed on different random-walk edges) | G0 paired test (exploratory) |
| When a precedence rule is shared, ordered transfer beats frequency and shuffle controls; when names are shared but the rule is not, transfer **harms** | G1 H1, H2, H6 |
| Transferred guarded tables beat a target-only learner, but a state-conditioned reactive policy transfers as well or better than prev-op + state ("grammar view" not supported) | G1 H3, H7 |
| Shuffling observation labels removes the whole transfer benefit | G1 H4 |
| The v0.1 engine fails the positive control: it cannot exploit order even when order is transferable | G1 H8 |
| A remote bit adds exactly zero to an optimal memory controller when the hidden variable is locally reconstructible; its value grows with the exogenous rate when not, and memory's value vanishes as that rate rises | H1 H1a, H1b, H2, H3, H4 |
| Delayed, noisy (20%), mismatched or sham bits, when trusted, are worse than no bit | H1 H5 |
| One bit is essentially sufficient: the full-state oracle beats memory + bit by ≤ 0.0034 | H1 H6 |
| Extra computation on shared information lowers the springs task score; in queues it helps by ≈ δ against the strongest simple rule, plateauing at ~3 ms CPU per decision | C0 |
| Offloading one decision to a real second process is slower than local computation (5.0 vs 3.2 ms); verifying costs a full recompute | C0 boundary measurement (**exploratory**, one machine) |
| With the structure known, discovering the rule costs the same visits in both substrates, seed for seed (2.15 visits, 6.5 ticks) | K0b |
| Being given the rule is worth one instance's exploration damage: +0.027 springs (> δ), +0.012 queues (< δ) | K0a |
| Without operator correspondence the transmitted rule gives no measurable benefit | K0c |
| Correct transferred procedures are validated through use at zero cost | K0d |
| Obstruction programme: separation adds no capability (v0.3); constant gains beat adaptive controllers (v0.4); Gate 0 stopped the programme as designed (v0.5) | branches; exploratory pilots and post-hoc controls, see each README |

### 3.2 Analytical identities [I]

True by construction or by textbook results; experiments only illustrated them.

- **Data processing.** A helper with the same information cannot add information about the task.
- **Equivalent implementation.** Identical update laws give identical trajectories wherever they run
  (obstruction v0.3, 72/72). Separating them across substrates cannot by itself add capability.
- **Value of information** is the regret of the best fixed policy against the informed optimum, relative to a
  stated policy class.
- **Reconstructibility.** If the receiver's history determines the hidden variable, an optimal history policy
  gains nothing from a message about it (H1b, exactly 0).
- **Parallel equivalence.** With equal information, knowledge, priors and hardware, a helper is at most a second
  processor, worth no more than the extra computation it supplies minus the boundary cost.
- **Correspondence bound.** Under an unknown, uniformly random relabelling of operator names, a transmitted rule
  carries 0 bits about the target rule.
- **Validation through use.** When executing a correct procedure reveals its correctness, validation is free.
- **Amortisation equivalence.** Know-how retained after disconnection makes later instances identical whether it
  came from a source or from the receiver's own first instance.

### 3.3 Benchmark-specific negatives [B]

These say *this model, cost scheme, policy class or threshold* did not show the effect, nothing more.

- v0.1 ordered transfer < bag, on two edge-based routing simulations.
- Obstruction v0.2: no rung positive on primary utility under stipulated costs; stale > fresh (unexplained).
- Obstruction v0.4: tuned constant gains win; the task rewards high drive and damping.
- Obstruction v0.5: insufficient oracle decision value (0.079 < 0.15) under the specified benchmark, PID policy
  grid and threshold; 62.858% of the gap came from the viscous-load regime rather than polarity (ChatGPT's
  recalculation from archived results). See §4.
- C0 springs: lookahead lowers the score. C0 queues: value ≈ δ.
- K0a queues: know-how value < δ.
- H1 queues: large analytical decision value, small task effect until p = 0.5.

### 3.4 Unresolved [U]

- Substrate independence of any operator semantics.
- Generative reachability (moves that increase *productive* future options): no validated metric was ever implemented.
- Composites, recursion, scaffold/FOLD aggregation, decompilation and revision (G4).
- Operator **discovery**: inventing new turns.
- **Structural know-how discovery**: hypothesis classes, success signals, correspondences (§10).
- The obstruction representation ladder (R1–R4): **neither validated nor refuted** (§4).
- **Non-monotone path geometry in sequence discovery** (§5).
- Cheap-certificate helpers (distributed search with asymmetric verification): proposed in C0, not pursued.
- **Three directions preserved at Gemini's request** (§9): physical substrate asymmetry, boundary-condition
  sculpting, and decomposable transformations under non-stationarity.

---

## 4. Gate 0 at obstruction v0.5: a correctly executed stop

The obstruction programme ended **by design**. Before evaluating any information-compression rung, v0.5 required
the regime-aware oracle to beat the best fixed controller by more than 0.15 utility units. The held-out
advantage was 0.079 (0.084 with a post-hoc signed derivative-gain grid). So:

- **the experiment was stopped by its own criterion;**
- **the threshold was not lowered;**
- **the representation ladder was deliberately not evaluated;**
- the untested ladder is **neither validated nor refuted;**
- the result shows **insufficient oracle decision value under the specified benchmark, policy class and threshold**,
  not fundamental non-identifiability and not zero information value. The inverted plant kept enough passive
  stiffness and damping for a conservative fixed controller to remain stable.

A correctly executed stopping rule is a successful methodological outcome even when the hypothesis it guards
fails. Gate C0 and Gate K0 follow the same pattern.

---

## 5. Information value versus structural obstruction

**[I]** Claude's counterexample shows positive information value in a stable, smooth, convex system: a scalar
plant with a passive safe harbor, where the sign of the optimal input depends on the hidden disturbance. None of
Gemini's four proposed conditions is therefore **necessary** for positive information value. "Severe cross-regime
regret" restates the definition of that value; timely observability governs whether value can be *realised*.

**[U] Gemini's distinction, retained.** That counterexample concerns **parametric uncertainty within an already
useful representation**: the receiver knows what to vary and only lacks a value. It says nothing about
**structural uncertainty** about the representation, the feasible transitions or the constraints themselves.
Gemini's four conditions are retained as **candidate mechanisms for creating substantial decision value**, not as
universal necessary conditions:

1. absence of a passive safe harbor;
2. incompatible interventions across regimes;
3. timely observability at acceptable cost;
4. non-monotone path geometry: direct descent meets hidden constraints and viable paths need detours.

The fourth remains relevant to the founding question. Showing that non-monotonicity is unnecessary for positive
*information value* does not show that it is unimportant for *discovering useful sequences of transformations*.
Plausibly, ordered transformations matter most where direct descent fails. That hypothesis is untested: every
substrate in this series admitted monotone or reactive solutions.

---

## 6. Claim matrix: founding claims and later candidates

Sources: README, `docs/ORIGINS.md`, `docs/ARCHITECTURE.md`, and the obstruction branches.

| Claim | Status | Why |
|---|---|---|
| A grammar of turns (ordered operators) transfers across substrates | **Weakened** | Order transfers only when the rule is planted and correspondence supplied (G1); otherwise a reactive state policy carries the information (G1 H7); v0.1 order inert (G0) |
| The five primitives have shared semantics across substrates | **Rejected as an assumption** | Same names with different rules harm (G1 H6); correspondence is the whole asset (K0c); in v0.1 shared semantics were supplied by the adapters (G0) |
| Thin adapters can ground operators without hiding a solver | **Weakened** | The alignment lives in the adapters (G1 H4): not a hidden *solver*, but hidden *correspondence* |
| Guarded sequences transfer better than flat macros | **Partly supported** | Better than a target-only learner (G1 H3); no better than a state-only policy (H7) |
| Substrate independence | **Never genuinely tested** | Two edge-based routing simulations sharing experimenter-built structure |
| Generative reachability as the value of a move | **Never tested** | v0.1 proxy was edge strength; no continuation metric implemented |
| Composites, recursion, scaffold, decompilation | **Never tested** | G4 never justified by G1–G3 evidence; preserved under non-stationarity (§9C) |
| A mechanism that invents new turns | **Never tested** | All hypothesis classes were supplied |
| A second substrate contributes complementary computation | **Not supported in tested benchmarks** | v0.3 identity, v0.4 constant gains, v0.5 Gate 0, C0 |
| Minimum information for another system to contribute | **Reframed and partly answered** | Receiver-relative: information about the decision given the receiver's own observations, memory and prior (H1) |
| Gemini's four conditions are necessary for information value | **Not necessary** (counterexample); **retained as candidate mechanisms** | §5 |
| Non-monotone path geometry matters for discovering transformation sequences | **Never tested** | §5 |
| An easier substrate makes discovery easier (from G1 H5) | **Weakened to learner-specific** | Model-free learner only; structure-aware discovery is substrate-equal (K0b) |

---

## 7. Where apparent capability resides

### 7.1 Methodological principle (supported by this series; not a universal law)

Gemini proposed, and all three collaborators accept as a **methodological principle**: *apparent emergence,
transfer asymmetry and cross-substrate synergy can arise from impoverished comparators, mismatched inductive
biases, supplied correspondence or omitted boundary costs.* It is supported by recurring findings here, not
proven in general:

| Apparent capability | Where it actually resided |
|---|---|
| v0.1 "transfer" beat atomic learning | a one-op strengthening prior; weak bandit comparator (G0) |
| G1 transfer beat in-domain learning | a model-free learner's credit signal (K0) |
| G1 guards transferred | adapter-aligned observations (H4) |
| Obstruction helpers | a hand-written heuristic (v0.1); computation reproducible locally (v0.3) |
| Obstruction information value | native passive dynamics and tuned constants (v0.4, v0.5) |

### 7.2 Standing requirement: the supplied-knowledge audit

Every future investigation must publish, before results, where apparent capability could reside:

1. **in the learner** (its algorithm and inductive biases);
2. **in supplied structural knowledge** (hypothesis classes, models, decompositions);
3. **in the adapter or correspondence** (names, alignments, shared coordinates);
4. **in the success signal** (rewards, proxies, thresholds);
5. **in native environmental dynamics** (passive stability, saturation, relaxation);
6. **in an actual computational or experimental asymmetry** (measured, not stipulated).

### 7.3 Supplied-knowledge audit of this series

| Experiment | Structure / hypothesis class | Correspondence | Success signal | Native dynamics |
|---|---|---|---|---|
| Loom v0.1 | operator set; bandit + motif induction | adapters give OPEN and BIND the same "strengthen" effect | global scalar score incl. strength proxy | shared edge interface |
| G1/G2 | planted precedence rule; tabular context classes | identical op names → same roles; obs bins aligned on identical hidden variables | local delayed flow (chosen after pilot) | both substrates built by Claude |
| Obstruction v0.1 | regime labels; hand-written decoder | manually aligned six-coordinate target | — | helper received true label (audit) |
| Obstruction v0.2 | encoder weights implementing gain scheduling | objective zero and gain controls aligned | stipulated cost units | |
| Obstruction v0.3–v0.4 | same update law on both sides | — | stipulated op counts | regime shift at a known time (v0.4); task rewards high gains |
| Obstruction v0.5 | four regimes; enumerated PID grid | — | 0.15 threshold | passive stiffness/damping stabilise the inverted plant |
| H1 | hidden variable, threshold, exogenous process; exact edge model given to controllers | bit semantics known; rule known | proxy objective (24-tick horizon, chosen after pilot) | queue saturation |
| C0 | full physics model given to rollouts; 3-plan menu | — | task score | saturation; path-dependence |
| K0 | machine family; 6-hypothesis class | op names (hand-supplied) vs random relabelling | the observable coupling rise | early damage persists |

The pattern: **parametric discovery was cheap whenever structure, correspondence and success signal were
given.** K0's structure-aware identifier found the rule in 6.5 ticks. G1's model-free learners were each given 960
source ticks of training. **These are not comparable quantities**: one is a training budget, the other an
identification time, for different algorithms. Their ratio (~150×) is illustrative, not a controlled
measurement of structural-discovery speedup.

---

## 8. Kinds of contribution (expanded ledger)

Following Gemini's proposal, the ledger has six causal roles. They are **not mutually exclusive**: one
contribution can play several. Their purpose is to make claims identifiable: an experiment states which role it
tests.

| Role | Causal role | Valuable when | Survives disconnection | Status here |
|---|---|---|---|---|
| **Observation** | supplies information about the current state | the receiver cannot reconstruct it from its own history in time | no | [D] H1; obstruction packets [B] |
| **Solution** (computation) | supplies a result for the current problem | extra computation changes the decision before the deadline, after boundary costs | no | [B] C0, obstruction v0.2–v0.4; [I] parallel equivalence |
| **Parametric know-how** | supplies a reusable rule within an established structure | the receiver's own discovery is costlier (e.g. exploration damage) | yes | [D] K0, G1 |
| **Structural know-how** | supplies or discovers a representation, decomposition, correspondence or hypothesis class | — | yes (in principle) | **[U]**; supplied by the experimenter throughout |
| **Boundary / constraint modification** | alters the feasible or reachable space in which another system operates, rather than transmitting a representation or executing a solution | native dynamics can resolve the problem under the new boundary at lower total cost than direct control | depends on whether the boundary persists | **[U]** not demonstrated; §9B |
| **Verification / falsification certificate** | supplies evidence that establishes validity or excludes an invalid candidate | checking is cheaper than finding or trusting, or a one-off validation amortises over repeated use | yes, if the validated item is retained | **[U]** not demonstrated as a contribution; K0d shows validation through use can be free |

On coherence: boundary modification is distinct because it acts **on the environment** rather than on the
receiver's information. Certificates often accompany a solution or know-how; listing them separately makes
**verification cost** an explicit term in whether a contribution can be economically incorporated.

The first three roles share one rule [D/I]: *a contribution has value only where the receiver could not cheaply
obtain it itself, and only to the extent that it reaches the external objective.* Each has a local substitute:
memory for observation, precomputation for solution transfer, target-local practice for parametric know-how.

---

## 9. Directions preserved as unresolved (at Gemini's request)

None was tested here; none is discarded. No experiments are requested.

**A. Genuine physical substrate asymmetry.** The software experiments do not settle whether physical
reservoirs, analog systems or other native dynamics can execute useful transformations more economically.
Such claims require **measurement on hardware**, not cost discounts assigned to equivalent software recurrences
(the reason C0 declined to build a nominal second substrate).

**B. Boundary-condition sculpting.** Can altering boundary conditions, degrees of freedom or connectivity let
native dynamics resolve a problem without continuous direct control? This reconnects with the scaffold/probe
distinction and generative reachability. Native relaxation is **not free**: boundary construction,
maintenance, time, energy, dissipation, measurement and readout all belong in the cost ledger.

**C. Decomposable transformations under non-stationarity.** Flat operator motifs failed in v0.1. That does not
settle whether hierarchical composition, reversible scaffolds or macro decompilation become useful when
previously productive transformations meet changed conditions. Untested hypotheses, not architectural components.

---

## 10. Forward question: structure discovery (not executed)

> **Can a contributor discover useful structure from experience, under a genuine discovery asymmetry, such that a
> receiver can adapt and retain the resulting capability after disconnection?**

This is a research question, not a mechanism already supplied by the architecture. Requirements for an
identifiable design, incorporating ChatGPT's qualifications (supported by Gemini):

1. **Ground truth may be known to evaluation code**, provided it does not leak into learners, adapters, training
   signals or model selection.
2. **Assumption-free learning is not a meaningful objective.** Distinguish **generic inductive biases** (stated,
   applied identically to all comparators) from **task-specific supplied knowledge** (which must be absent or
   explicitly counted).
3. **Count the cost of acquiring structural priors and correspondence**, including any correspondence the receiver
   must discover. Transfer that relies on supplied correspondence must be reported as such.
4. **A genuine discovery asymmetry** must exist and be measured: the contributor's laboratory offers more
   observable, cheaper, safer or faster experiments than the target. This is the K0 lesson.
5. **Comparators:** a model-free target learner; a target learner with a generic prior of equal description
   length; target-local structure discovery at equal total budget, with and without a practice instance; a shuffled
   or mismatched contributor; hand-supplied structure as an upper bound.
6. **Reuse across unfamiliar subsequent instances**, after disconnection, is the primary outcome.
7. **Validation over the whole lifecycle**: a one-off expensive validation is acceptable if it amortises
   (M·b > V); not every encounter needs to be cheap.
8. **Gates before mechanisms**: (S0) structure knowledge has value on the external objective; (S1) structure is
   discoverable in the source at all; only then test transfer.
9. **Review existing research before constructing benchmarks.** Areas named from general knowledge, not yet
   reviewed: causal structure discovery; program and grammar induction; meta-learning; model-based and
   theory-based reinforcement learning; inter-task mappings in transfer for reinforcement learning;
   structure-mapping and analogy; system identification; sim-to-real transfer; curriculum learning.

---

## 11. Architecture position (agreed by all three collaborators; approved by Zee)

The **original Loom architecture is preserved as a historical research hypothesis**. `docs/ORIGINS.md` and
`docs/ARCHITECTURE.md` are unchanged. For the **active research programme**:

- Retain the **fixed external objective** as the reference for evaluating contributions.
- Retain the **gate-first methodology** and **strong local comparators**.
- Require the **supplied-knowledge audit** (§7.2) for every investigation.
- Treat **cross-substrate separation as an experimental variable**, not a mandatory runtime architecture.
- Treat **adapters as potential carriers of structural knowledge**: count, ablate or discover their content.
- **Remove** the unsupported assumption of inherent computational synergy from nominal substrate separation.
- **Remove** the unsupported assumption that operator names or open-loop sequences carry substrate-independent
  causal semantics.
- **Preserve as unresolved directions:** generative reachability, scaffold/probe dynamics, boundary
  modification, hierarchical composition, and structural discovery.
- Do **not** replace the founding architecture with another elaborate architecture to preserve its ambition.

A restatement of the golden-thread hypothesis offered for future work [U]: *a grammar of turns is worth
transferring when receiving it is cheaper than rediscovering it, adapting it is possible without supplied
correspondence, and validating it, over its lifecycle, is cheaper than trusting it.*

---

## 12. Recurring finding: local improvement need not propagate

The most robust result of the series. It appeared in at least seven forms:

| Where | Local improvement | External outcome |
|---|---|---|
| Loom v0.1 credit (G0) | one-tick delta ranks BIND above OPEN | only_OPEN doubles only_BIND in the long run |
| Obstruction v0.2 | helper lowers raw final residual (0.2519 vs 0.2646) | primary net utility worse (−0.074 vs −0.039) after its cost |
| Obstruction v0.4 | real obstruction bit | no better than an always-positive bit |
| H1 pilot | better-informed proxy-optimal policies | scored *lower* on the task until the proxy horizon was fixed |
| H1 queues | analytical bit value 0.26–2.65 (proxy units) | task effect ≈ 0 until p = 0.5 (delivery saturates) |
| C0 springs | lookahead predicts an advantage for its choices | realised effect negative, uncorrelated with prediction (r ≈ −0.1) |
| K0 (inverse case) | 6.5 ticks of probing, 2.7% of the run | 14% of the springs score lost: early damage persists |

**Mechanisms:** saturation of the objective, truncated or misaligned proxies, myopic credit, and
path-dependence. **Methodological consequence:** evaluate gates on the external objective, and treat local metrics
as proxies whose propagation is itself measured.

---

## 13. Failed predictions, corrections, and review provenance

### 13.1 Failed predictions and corrections

- **G1 H7:** the grammar view failed; the reactive view won (the preregistration recorded both views).
- **G1 commit hashes:** commits were replayed onto a pushable clone, changing the preregistration hash
  `261d5e4` → `4bc3ab0`; author dates preserved; corrected in `67e9ad1`.
- **H1 pilot:** four design flaws found and fixed *before* preregistration: an optimiser stuck in a local optimum, an
  under-covering prior, a backtracking walk that violated the reconstructibility premise, and a proxy horizon that
  was too short. All disclosed in the preregistration. A wrong sentence about noisy bits was caught against raw
  verdicts before commit.
- **C0:** the queues pass leaned on the pilot-chosen comparator; against the held-out strongest rule the margin is
  at δ. Pilot hazard figures were quoted in the README and corrected to held-out figures (`684882e`).
- **K0a queues:** predicted pass, observed fail; pilot effect sizes (+0.028) were optimistic (held-out +0.012).
- **G1 "learnability curriculum" speculation:** reinterpreted by K0 as learner-specific; dated update appended,
  original text preserved.
- **K0 note's 960 vs 6.5 comparison:** qualified after review as illustrative, not a controlled measurement (§7.3);
  dated qualification appended to the note.
- **Checkpoint draft:** its reproduction claim was narrowed before publication (in full for K0, subsets for
  others); its "63%" figure, sourced from the dispatch, was confirmed by ChatGPT's recalculation (62.858%).
- **Obstruction programme:** each version's audit found the next confound; v0.5's stop was enforced, not relaxed.

### 13.2 Review provenance

| Reviewer | Basis | Contributions and qualifications |
|---|---|---|
| **Gemini** (Google, relayed by Zee) | The supplied dispatch and its own design history; **no repository access** | Confirmed attribution and intended progression of obstruction v0.1–v0.5. Accepted the convex counterexample and asked to retain the parametric/structural distinction, the four conditions as candidate mechanisms, and non-monotone path geometry as an open question (§5). Proposed the methodological principle and the six loci of apparent capability (§7), the boundary-modification and certificate roles (§8), the three preserved directions (§9), and emphasised Gate 0 as a successful stop (§4). |
| **ChatGPT** (OpenAI, GPT-6.2) | Repository access; archived v0.5 results | Confirmed its attributions subject to execution-provenance qualifications (§2.1). Recalculated the v0.5 load-regime share (62.858%). Asked to distinguish reported execution, verified contents and independent reproduction; to preserve Loom v0.1's original provenance without retrospective verification claims; and to qualify the 960 vs 6.5 comparison. Supplied the structure-discovery design qualifications (§10). |
| **Claude** (Anthropic, Opus 5.5) | Repository access; author of G0–K0 | Drafted the checkpoint (`b03c0fc`) and this revision. The levels of verification it reports for Claude's own work are self-reproductions, not independent ones. |

Zee directed the series, relayed reviews and approved this position on 2026-12-12 (approval commit `9476917`,
the canonical checkpoint reference). Zee chose `research-checkpoint-2026-12-12` as the intended tag name, in
preference to a numbered architecture release, then deferred the tag rather than add tooling or work around the
session's permission boundary. The tag has not been created. The research cycle is closed.

---

## 14. Reproduction

Every experiment on `main` has a README with commands; all run on one CPU core in under ~25 minutes (most in
seconds to a few minutes). See §2.1 for what has and has not been reproduced, and by whom. Obstruction branches
carry their own commands and blob hashes.
