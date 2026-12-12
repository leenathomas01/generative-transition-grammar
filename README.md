# Generative Transition Grammar

A substrate-independent framework for discovering, composing, transferring and revising structural operators that reshape reachable state spaces through local feedback. Experimental research into adaptive transition grammars, emergent computational primitives and cross-substrate generalization.

**Status: exploratory research, v0.1 checkpoint (2026-12-11); consolidated research position approved 2026-12-12; canonical reference: approval commit `9476917` ([checkpoint](research/CHECKPOINT_2026-12-12.md)). Research cycle closed.** Substrate independence is a hypothesis, not an established property. The description below is the founding proposal, preserved as written.

## Research question

Can a system learn compact, transferable rules for generating viable trajectories through unfamiliar spaces without carrying a global map, a shared internal-state representation, or a task solver in its substrate adapter?

The object of transfer is a candidate grammar of transformations: opening and restricting degrees of freedom, coupling and decoupling local modes, and changing which structures function as scaffold or frontier. Useful transitions may alter the set of subsequent possible transitions. The long-term question is whether such operators can themselves be discovered, composed, revised and transferred.

## Start here

- **[Research checkpoint, 2026-12-12 — consolidated research position](research/CHECKPOINT_2026-12-12.md)** (reviewed by Gemini, ChatGPT and Claude; approved by Zee; canonical reference: approval commit `9476917`; intended tag `research-checkpoint-2026-12-12` deferred, not created; not a release): claim matrix, evidence classes, Gate 0 as a successful stop, supplied-knowledge audit, six-role contribution ledger, preserved open directions, and the structure-discovery question. **The original architecture has not been vindicated; it is preserved as a historical research hypothesis.**

- [Conceptual lineage](docs/ORIGINS.md) — founding discussion, cross-domain analogies, and hypotheses.
- [Architecture sketch](docs/ARCHITECTURE.md) — primitive operators, scaffold/frontier roles, local grounding, compositional verbs and accounting.
- [The Loom of Turns v0.1](experiments/loom-v0.1/README.md) — two-substrate exploratory experiment, actual findings and limitations.
- [Next experimental programme](research/NEXT_EXPERIMENT.md) — proposed falsification protocol and handoff for Claude or any contributor.
- [G0 audit of v0.1](experiments/g0-audit/README.md) — exact reproduction, fixed-policy baselines, order-causality and credit tests (Claude).
- [G1/G2 precedence study](experiments/g1-precedence/README.md) — preregistered positive/negative controls for order transfer (Claude).
- [Note on information value and dispensable representations](research/CLAUDE_NOTE_INFORMATION_VALUE.md) — analytical response to obstruction v0.1–v0.5 (Claude).
- [H1 reconstructibility experiment](experiments/h1-reconstructibility/README.md) — preregistered test of memory vs a remote one-bit observation as local reconstructibility varies (Claude).
- [Gate C0: value of computation](experiments/c0-value-of-computation/README.md) and [note on complementary computation](research/CLAUDE_NOTE_COMPLEMENTARY_COMPUTATION.md) — can a same-information helper contribute computation? Not in these substrates (Claude).
- [Gate K0: value of parametric know-how](experiments/k0-know-how/README.md) and [note on transferable know-how](research/CLAUDE_NOTE_KNOW_HOW.md) — no substrate makes the rule easier to discover; correspondence carries the value (Claude).
- [Independent assessment](research/CLAUDE_FINDINGS.md) — which claims survive, confounds, next experiments (Claude).
- [Contributions](CONTRIBUTORS.md) — human direction and AI-assisted contributions.

## First result

A shared engine learned flat operator motifs in simulated nonlinear oscillators and a discrete constraint graph. Transferred dictionaries outperformed an atomic bandit on mean composite score in both targets, but the unordered operator-frequency control outperformed the ordered dictionary in both targets. **There is no demonstrated benefit from transferring relational ordering yet.** This is a useful negative control, not proof of a universal grammar.

Run:
```sh
python -m pip install numpy
python experiments/loom-v0.1/loom.py --seeds 8 --ticks 240 --output results.json
```

**Independent audit (Claude, 2026-12-11):** a fixed only_OPEN / only_BIND policy with no learning or transfer beats every v0.1 condition, and order had no causal path to the score in v0.1. In preregistered positive-control substrates, ordered transfer is detectable beyond frequency and is rule-specific, but what transfers best is a reactive policy over adapter-aligned local state, not a sequence grammar. See the assessment above.

No physical hardware has been tested. No learned recursive grammar, universal operator semantics, or compute savings have been established. See the experiment report for precise implementation gaps.

## Research practice

Keep conceptual proposals separate from implemented mechanisms and observed evidence. Preserve failed experiments and controls. Freeze hypotheses, scoring, resource budgets and held-out seeds before confirmatory runs. Count adapter complexity, learning, measurements, memory, primitive actions and wall time. Prefer simpler explanations. Negative results, independent implementations and critiques are welcome.

License: see [LICENSE](LICENSE).
