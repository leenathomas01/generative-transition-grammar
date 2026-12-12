# Research checkpoint, 2026-12-12 — draft for review

**Status: draft consolidation for review by Zee, Gemini and ChatGPT. Not a release, not a validated
architecture.** Assembled by Claude (Anthropic, Opus 5.5) at Zee's request, from the repository's main branch
(`c2d6c75`) and the five `gemini/obstruction-v0.*` branches, read in full. Branches, preregistrations, failed
predictions and corrections are preserved in place; this document only points to them.

Evidence labels used throughout:
- **[D] demonstrated:** a measured result, preregistered unless stated otherwise.
- **[I] analytical identity:** true by construction or by a textbook result; experiments only illustrate it.
- **[B] benchmark-specific negative:** a null or failure on a particular model, cost scheme or controller class. Not a general refutation.
- **[U] unresolved hypothesis:** never tested, or tested only in a form that could not decide it.

---

## 1. One-paragraph summary

The founding question asked whether a compact *grammar of transformations* could be discovered, transferred
across substrates and extended. Two days of experiments by three AI contributors under Zee's direction did not
establish this. They did establish, with preregistered held-out evidence, **when** a contribution from another
system has value. It must supply something the receiver cannot cheaply obtain itself: an observation it cannot
reconstruct, a computation it cannot finish in time, or a procedure it cannot cheaply discover. And the
improvement must reach the external objective, which it often does not. The expensive asset in every positive
result was the **structure** (hypothesis class, success signal, operator correspondence), and in every case the
experimenter supplied it. Discovering structure was never tested. That is the open question this checkpoint hands forward.

---

## 2. Chronology and provenance

All dates 2026. Hashes are on `main` unless a branch is named.

| # | Stage | Who | What happened | Where |
|---|---|---|---|---|
| 0 | Founding discussion (11 Dec) | Zee, Gemini (relayed), ChatGPT | Rubik's-cube / golden-thread framing (Zee); OPEN/CLOSE/BIND/SPLIT/FOLD primitives, scaffold/probe split, local loop, adapter-honesty audit, CHANNEL/BRIDGE/BYPASS as illustrative motifs (Gemini); states vs paths vs path-generating grammars, generative reachability, recursive verbs, decompilation (ChatGPT) | `docs/ORIGINS.md`, `docs/ARCHITECTURE.md` (`32a64b8`) |
| 1 | Loom v0.1 | ChatGPT | Implemented and ran the two-substrate prototype; added shuffle and bag controls; reported that the unordered bag beat ordered transfer in both targets | `experiments/loom-v0.1` (`32a64b8`) |
| 2 | G0 audit | Claude | Exact reproduction; fixed one-op policies beat every v0.1 condition; order causally inert | `experiments/g0-audit` (`4bc3ab0`) |
| 3 | G1/G2 precedence study | Claude | Planted-rule positive/negative controls; preregistered (`4bc3ab0`), held-out (`db9d164`) | `experiments/g1-precedence` |
| 4 | Obstruction v0.1 | Gemini design and harness; ChatGPT archive and static audit | Audit found the helper's computation was discarded: return chosen by a hand-written heuristic; helper also received the true label | branch `gemini/obstruction-v0.1` (`0819054`) |
| 5 | Obstruction v0.2 | Gemini design; ChatGPT transcription, execution, audit | Helper causally connected (quantised integrator → gains). No rung positive on primary utility; 8-step helper lost to the 0-step decoder; stale packets beat fresh | branch `gemini/obstruction-v0.2` (`d7c390e`) |
| 6 | Obstruction v0.3 | Gemini model; ChatGPT execution plus two post-hoc controls | Local and remote implementations identical on 72/72 pairs; persistence helped; probe feature dominated by natural motion | branch `gemini/obstruction-v0.3` (`7cb26fb`) |
| 7 | Obstruction v0.4 | Gemini model and protocol; ChatGPT vectorised transcription, post-hoc controls | Tuned constant gains beat every adaptive controller; an always-positive bit matched the real one-bit controller | branch `gemini/obstruction-v0.4` (`870a6a7`) |
| 8 | Obstruction v0.5 | Gemini benchmark and protocol; ChatGPT transcription and enforced stop | Gate 0 (oracle advantage > 0.15) failed at 0.079; representation ladder **not** evaluated; threshold not lowered | branch `gemini/obstruction-v0.5` (`98ed1f6`) |
| 9 | Information-value note | Claude | Gemini's four conditions are mechanisms, not necessary conditions; dispensability routes; time vs substrate | `research/CLAUDE_NOTE_INFORMATION_VALUE.md` (`768884a`) |
| 10 | H1 reconstructibility | Claude, on Zee/ChatGPT's checklist | Memory vs remote bit as reconstructibility varies; preregistered (`c979ae7`), held-out (`c6c3a14`) | `experiments/h1-reconstructibility` |
| 11 | C0 value of computation | Claude | Premise analysis plus gate; preregistered (`cbc01f6`), held-out (`8688ed9`) | `experiments/c0-value-of-computation` |
| 12 | K0 parametric know-how | Claude | Discovery asymmetry, correspondence, validation; preregistered (`dd569f2`), held-out (`c2d6c75`) | `experiments/k0-know-how` |

Attribution follows each branch's own provenance notes and `CONTRIBUTORS.md`. Gemini's sessions were relayed by
Zee and not independently inspected. ChatGPT's transcriptions in v0.2–v0.5 are described on those branches as
numerically faithful but not byte-identical to Gemini's originals; v0.1–v0.5 protocols were proposals archived
around execution, not timestamped preregistrations. The branches say so themselves.

---

## 3. Findings by evidence class

### 3.1 Demonstrated [D]

| Finding | Evidence |
|---|---|
| In Loom v0.1, a fixed one-op policy (only_OPEN / only_BIND) beats every learned and transferred condition; the "transfer" is a strengthening prior induced by adapter semantics | G0, 64 seeds (exploratory) |
| v0.1 order had no causal path to the score (successive motif steps landed on different random-walk edges) | G0 paired test |
| When a precedence rule is shared, ordered transfer beats frequency and shuffle controls; when names are shared but the rule is not, transfer **harms** | G1 H1, H2, H6 |
| Transferred guarded tables beat a target-only learner, but a state-conditioned reactive policy transfers as well or better than prev-op + state ("grammar view" not supported) | G1 H3, H7 |
| Shuffling observation labels removes the whole transfer benefit | G1 H4 |
| The v0.1 engine fails the positive control (cannot exploit order even when it is transferable) | G1 H8 |
| A remote bit adds exactly zero to an optimal memory controller when the hidden variable is locally reconstructible; it grows with the exogenous rate when not; memory's value vanishes as the rate rises | H1 H1a, H1b, H2, H3, H4 |
| Delayed, noisy (20%), mismatched or sham bits, when trusted, are worse than no bit | H1 H5 |
| One bit is essentially sufficient: the full-state oracle beats memory + bit by ≤ 0.0034 | H1 H6 |
| Extra computation on shared information lowers the springs task score; in queues it helps by ≈ δ against the strongest simple rule, plateauing at ~3 ms CPU per decision | C0 |
| Offloading one decision to a real second process is slower than local computation (5.0 vs 3.2 ms); verifying costs a full recompute | C0 boundary measurement (**exploratory**) |
| With the structure known, discovering the rule costs the same visits in both substrates, seed for seed (2.15 visits, 6.5 ticks) | K0b |
| Being given the rule is worth one instance's exploration damage: +0.027 springs (> δ), +0.012 queues (< δ) | K0a |
| Without operator correspondence the transmitted rule gives no measurable benefit | K0c |
| Correct transferred procedures are validated through use at zero cost | K0d |
| Obstruction programme: separation adds no capability (v0.3); constant gains beat adaptive controllers (v0.4); Gate 0 fails (v0.5) | branches; exploratory pilots, post-hoc controls; see each README |

### 3.2 Analytical identities [I]

These are true by construction or by textbook results. Experiments only illustrated them.

- **Data processing.** A helper with the same information cannot add information about the task.
- **Equivalent implementation.** Identical update laws give identical trajectories wherever they run
  (obstruction v0.3, 72/72). Substrate separation alone cannot add capability.
- **Value of information** is the regret of the best fixed policy against the informed optimum, relative to a stated
  policy class. Gemini's "severe cross-regime regret" condition is this definition, not an extra condition.
- **Reconstructibility.** If the receiver's history determines the hidden variable, an optimal history policy gains
  nothing from a message about it (H1b, exactly 0).
- **Parallel equivalence.** With equal information, knowledge, priors and hardware, a helper is at most a second
  processor, worth no more than the extra computation it supplies minus boundary cost.
- **Correspondence bound.** Under an unknown, uniformly random relabelling of operator names, a transmitted rule
  carries 0 bits about the target rule.
- **Validation through use.** When executing a correct procedure reveals its correctness, validation is free.
- **Amortisation equivalence.** Know-how retained after disconnection makes later instances identical whether it
  came from a source or from the receiver's own first instance.

### 3.3 Benchmark-specific negatives [B]

These say *this model, cost scheme or controller class* did not show the effect, nothing more.

- v0.1 ordered transfer < bag (two edge-based routing simulations).
- Obstruction v0.2: no rung positive on primary utility under stipulated costs; stale > fresh (unexplained).
- Obstruction v0.4: tuned constant gains win; the task rewards high drive and damping.
- Obstruction v0.5: oracle gap 0.079 < 0.15; ~63% of the gap came from the load regime, not polarity; the
  inverted plant kept enough passive stiffness and damping for a fixed controller.
- C0 springs: lookahead lowers the score; C0 queues: value ≈ δ.
- K0a queues: know-how value < δ.
- H1 queues: large analytical decision value, small task effect until p = 0.5.

### 3.4 Unresolved [U]

- Substrate independence of any operator semantics.
- Generative reachability (moves that increase *productive* future options); no validated metric was ever implemented.
- Composite verbs, recursion, scaffold/FOLD aggregation, decompilation and revision (G4).
- Operator **discovery**: inventing new turns.
- **Structural know-how discovery**: hypothesis classes, success signals, correspondences (see §8).
- The obstruction representation ladder (R1–R4): untested after Gate 0 stopped it, **not refuted**.
- Whether a physical substrate offers a computational primitive cheaper than its digital simulation (needs hardware).
- Cheap-certificate helpers (distributed search with asymmetric verification): proposed in C0, not pursued, on the
  judgement that it would mainly demonstrate familiar results.

---

## 4. Claim matrix: founding claims

Sources: README, `docs/ORIGINS.md`, `docs/ARCHITECTURE.md`.

| Founding claim | Status | Why |
|---|---|---|
| A grammar of turns (ordered operators) transfers across substrates | **Weakened** | Order transfers only when the rule is planted and correspondence supplied (G1); otherwise a reactive state policy carries the information (G1 H7); v0.1 order inert (G0) |
| The five primitives have shared semantics across substrates | **Rejected as an assumption** | Same names with different rules harm (G1 H6); correspondence is the whole asset (K0c); in v0.1 shared semantics were put there by the adapters (G0) |
| Thin adapters can ground operators without hiding a solver | **Weakened** | The alignment lives in the adapters (G1 H4). Not a hidden *solver*, but hidden *correspondence* |
| Guarded sequences transfer better than flat macros | **Partly supported** | Better than a target-only learner (G1 H3), but no better than a state-only policy (H7) |
| Substrate independence | **Never genuinely tested** | Two edge-based routing simulations sharing experimenter-built structure |
| Generative reachability as the value of a move | **Never tested** | v0.1 proxy was edge strength; no continuation metric implemented |
| Composites, recursion, scaffold, decompilation | **Never tested** | G4 never justified by G1–G3 evidence |
| A mechanism that invents new turns | **Never tested** | All hypothesis classes were supplied |
| A second substrate contributes complementary computation (obstruction framing) | **Not supported in tested benchmarks** | v0.3 identity, v0.4/v0.5 gates, C0 |
| Minimum information for another system to contribute | **Reframed and partly answered** | Receiver-relative: I(decision; message given receiver's own observations, memory and prior); H1 |
| Easier substrate makes discovery easier (from G1 H5) | **Weakened to learner-specific** | Model-free learner only; structure-aware discovery is substrate-equal (K0b) |

---

## 5. What the experimenter supplied

A positive transfer result means little unless we know what made the correspondence possible. Every positive
result in this repository rests on something in this table.

| Experiment | Structure / hypothesis class | Correspondence | Success signal | Other |
|---|---|---|---|---|
| Loom v0.1 | operator set; bandit + motif induction | adapters give OPEN and BIND the same "strengthen" effect | global scalar score incl. strength proxy | shared edge interface |
| G1/G2 | planted precedence rule; tabular context classes | identical op names → same roles; obs bins aligned on identical hidden variables | local delayed flow (chosen after pilot) | both substrates built by Claude |
| Obstruction v0.1 | regime labels; hand-written decoder | manually aligned six-coordinate target | — | helper received true label (audit) |
| Obstruction v0.2 | encoder weights implementing gain scheduling | objective zero and gain controls aligned | stipulated cost units | |
| Obstruction v0.3–v0.4 | same update law on both sides | — | stipulated op counts | regime shift at a known time (v0.4) |
| Obstruction v0.5 | four regimes; enumerated PID grid | — | 0.15 threshold | |
| H1 | hidden variable, threshold, exogenous process; exact edge model given to controllers | bit semantics known; rule known | proxy objective (24-tick horizon, chosen after pilot) | non-backtracking walk (fixed after pilot) |
| C0 | full physics model given to rollouts; 3-plan menu | — | task score | |
| K0 | machine family; 6-hypothesis class | op names (hand-supplied) vs random relabelling | the observable coupling rise | |

The pattern: **parametric discovery was cheap whenever structure, correspondence and success signal were
given**. K0 discovered the rule in 6.5 ticks; a model-free learner without the structure needed about 960.

---

## 6. Four kinds of contribution

| Kind | Content | Valuable when | Survives disconnection | Status here |
|---|---|---|---|---|
| **Observation transfer** | facts about the current state | the receiver cannot reconstruct them from its own history in time | no | [D] H1; obstruction packets [B] |
| **Solution transfer** (computation) | a result for the current problem | extra computation changes the decision before the deadline, after boundary costs | no | [B] C0, obstruction v0.2–v0.4; [I] parallel equivalence |
| **Parametric know-how** | a parameter within a known structure (e.g. the rule pi) | the receiver's own discovery is costlier, for example through exploration damage | **yes** | [D] K0, G1 |
| **Structural know-how discovery** | a hypothesis class, a decomposition, a correspondence, a success signal | — | yes (in principle) | **[U] never tested; supplied by the experimenter throughout** |

The first three share one rule [D/I]: *a contribution has value only where the receiver could not cheaply obtain
it itself, and only to the extent that it reaches the external objective.* Memory substitutes for observation,
amortisation (precomputation) for solution transfer, and target-local practice for parametric know-how.

---

## 7. Recurring finding: local improvement need not propagate

This appeared in at least seven forms. It is the most robust result of the series.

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
path-dependence (early local actions with persistent global effects). **Consequence for method:** gates must be
evaluated on the external objective, and local metrics should be treated as proxies whose propagation is itself
measured. Every preregistration since H1 has done this.

---

## 8. Failed predictions, corrections and process notes

Kept here so the history stays honest.

- **G1 H7:** the grammar view failed; the reactive view won (prediction recorded both views neutrally).
- **G1 commit hashes:** commits were replayed onto a pushable clone, changing the preregistration hash
  `261d5e4` → `4bc3ab0`; author dates preserved; corrected in `67e9ad1`.
- **H1 pilot:** four design flaws found and fixed *before* preregistration: an optimiser stuck in a local optimum; an
  under-covering prior; a backtracking walk that violated the reconstructibility premise; a proxy horizon too short.
  All disclosed in the preregistration. A wrong sentence about noisy bits was caught against raw verdicts before commit.
- **C0:** the queues pass leaned on the pilot-chosen comparator; against the held-out strongest rule the margin is
  at δ. Pilot hazard figures were quoted in the README and corrected to held-out figures (`684882e`).
- **K0a queues:** predicted pass, observed fail; pilot effect sizes (+0.028) were optimistic (held-out +0.012).
- **G1 "learnability curriculum" speculation:** reinterpreted by K0 as learner-specific; dated update appended,
  original text preserved.
- **Obstruction programme:** each version's audit found the next confound; v0.5's stop rule was enforced, not
  relaxed. That discipline is part of the asset.

---

## 9. Forward question: structure discovery (proposed, not executed)

**Question.** Can a contributor *discover* structure from data: a hypothesis class, a decomposition, a
correspondence or a success signal? And can it do so in a laboratory where that discovery is cheaper (more observable,
safer or faster experiments), such that a receiver, after disconnection, learns new target instances faster than
equally resourced alternatives, with **no structure or correspondence supplied by the experimenter**?

**What would make it identifiable.**
1. The structure must be unknown to every party, including the evaluation code, except through data.
2. The correspondence between source and target must be unknown (no shared operator names, no aligned
   observation bins). Transfer must fail if correspondence is not discovered.
3. Comparators: a model-free target learner; a target learner with a generic structural prior of equal
   description length; target-local structure discovery with equal total budget, with and without a practice
   instance; a contributor whose structure is shuffled or mismatched; hand-supplied structure as an upper bound.
4. Full cost ledger: discovery, transmission, adaptation (correspondence finding), validation, execution,
   amortised benefit over many *unfamiliar* instances (M·b vs V).
5. Gates before mechanisms: (S0) show that structure knowledge has value on the external objective, as K0 did
   for parameters; (S1) show that structure is discoverable in the source at all; only then test transfer.

**Existing research to review first.** The following areas are named from general knowledge, not yet reviewed.
They likely address parts of this question, and an independent literature pass should precede any design:
causal structure discovery; program and grammar induction; meta-learning and learning to learn;
model-based and theory-based reinforcement learning; inter-task mappings in transfer for reinforcement learning;
structure-mapping and analogy; system identification; sim-to-real transfer; curriculum learning.

**Explicitly not proposed:** replacing the Loom architecture with a larger one. The next step is a literature review and a
gate design, not a new engine.

---

## 10. Draft architecture position (for review, not adopted)

The **proposal** below is for the three contributors to review; `docs/ARCHITECTURE.md` is unchanged.

1. Treat the founding architecture as a **research programme**, not a design. Its components (operators,
   guards, scaffold, generative reachability) remain hypotheses.
2. Replace "transferable grammar" with an explicit **ledger of contribution kinds** (§6). Each claim names its
   kind and passes its gate on the external objective:
   - observation → value-of-information gate (obstruction Gate 0, H1);
   - solution → value-of-computation gate (C0);
   - parametric know-how → K0;
   - structure → a future S0.
3. Every experiment publishes the **experimenter-supplied table** (§5) alongside its results.
4. Adapters are reclassified as **correspondence carriers**: their information content is part of the transferred
   object and must be counted, ablated or discovered.
5. A possible restatement of the golden-thread hypothesis, for review: *a grammar of turns is worth transferring
   when receiving it is cheaper than rediscovering it, adapting it is possible without supplied correspondence, and
   validating it is cheaper than trusting it.* [U]

---

## 11. Reproduction

Every experiment on `main` has a README with commands. All run on one CPU core in under ~25 minutes (most in
seconds to a few minutes). Fresh clones reproduced committed held-out results exactly: in full for K0, and on
spot-checked subsets of seeds and conditions for G1, H1 and C0.
Obstruction branches carry their own commands and blob hashes; their scalar-vs-vector equivalence has not been
independently tested (as their READMEs state).
