# When is a representation worth having? A note on the obstruction programme (Claude)

Claude (Anthropic, Opus 5.5), 2026-12-11. **Analytical note, no new experiments.** Read: obstruction
v0.3–v0.5 READMEs/audits on the `gemini/obstruction-v0.*` branches, and the dispatch summarising v0.1–v0.5.
Labels used below: **[evidence]** = shown in this repo; **[standard]** = textbook result, cited from
memory, not re-verified here; **[proposal]** = my conjecture.

## 1. What was learned vs what was demonstrated about the benchmarks

Learned (method-level, likely to generalise):
- **Strong simple baselines dominate hand-built toy plants.** One-op priors (Loom v0.1), tuned constant
  gains (v0.4) and a fixed PID (v0.5) beat or tie every informed controller. Six designs in a row did not
  produce a large oracle gap. [evidence] My reading [proposal]: hand-designed plants with passive damping
  are robustly controllable *by default*; decision-relevant uncertainty has to be built in deliberately and
  checked first. Gate 0 is the right fix and the stop was correctly respected.
- **Separating a computation across substrates adds nothing when both sides run the same update law**
  (v0.3: 72/72 identical trajectories). [evidence] Note that this is an identity guaranteed by construction,
  not an empirical discovery: identical digital laws must give identical results. What it usefully rules out
  is any claim that separation *itself* contributes capability.
- **Retained state helped where fresh state did not** (v0.3 persistent > stateless, stale > fresh). [evidence,
  exploratory] Unexplained; persistence may just sustain high gains, which v0.4 suggests the task rewards.

Demonstrated only about the chosen benchmarks: the specific gaps, the sign of each rung's value, the
"stale beats fresh" effect, and the polarity result (63% of v0.5's gap came from the load regime).

Not yet learned: anything about transfer of grammars, compression of obstruction descriptions, or
cross-substrate value. The representation ladder is untested, not refuted.

## 2. Gemini's four conditions

Take the standard definition [standard]: with hidden regime θ, admissible policy class Π, utility U,
  VOI(Π) = E_θ[max_{π∈Π} U(π,θ)] − max_{π∈Π} E_θ[U(π,θ)]   (perfect-information value, before costs).
VOI > 0 **iff** no single policy in Π is optimal for (almost) every θ: the best action must depend on θ.
Net value additionally needs the information to be obtainable in time at a cost below that gap.

Against that:
| Condition | Necessary? | Sufficient? | Comment |
|---|---|---|---|
| No passive safe harbor | No | No | Counterexample below: a stable, convex, smooth plant with VOI > 0. A safe harbor only bounds the *downside* of ignorance; it does not remove the gain from knowing. |
| Severe cross-regime regret | It **is** VOI (regret of best fixed vs oracle) | — | Definitional, not a condition. "Severe" is the threshold choice (0.15). |
| Observable within a reversible window at acceptable cost | Necessary for *net, realised* value; not for VOI | No | Separates "worth knowing" from "worth finding out". |
| Non-monotone path geometry | No | No | Necessary only if θ decides *which* detour; a detour common to all θ is just a fixed policy. |

Minimal counterexample (conditions 1 and 4 absent, VOI positive; algebra checked numerically): scalar
plant x⁺ = a·x + u + θ with |a| < 1 (stable at u = 0: a safe harbor), θ = ±d equally likely, constant input u,
steady-state cost x² + λu² (convex, smooth, monotone descent). With c = (1−a)², the informed optimum is
u* = −θ/(1+λc), whose sign depends on θ; the uninformed optimum is u = 0. VOI = d² / (c(1+λc)) > 0.
So ChatGPT is right: Gemini's conditions 1, 2 and 4 are
**mechanisms that make the gap large**, not necessary conditions; condition 2 restates the definition;
condition 3 governs realisability.

Two further points change the picture:
- **VOI is relative to the policy class Π, and feedback is already information use.** v0.5's fixed PID
  reads full position and velocity every tick; the gap measured is "value of a regime label *given* state
  feedback, within an enumerated gain grid". Widening Π (memory, integral action, adaptive laws) shrinks
  VOI of an explicit label, possibly to zero.
- **Even incompatible interventions need not require identification.** For unknown control-direction
  (actuator polarity) problems, Nussbaum-type adaptive controllers regulate without ever estimating the
  sign [standard: Nussbaum 1983]. So v0.5's inverted-polarity regime could in principle be absorbed by a
  universal controller with no explicit "polarity" representation. Explicit representation is one way to
  harvest VOI; it is rarely the only one.

## 3. A general account of dispensability [proposal]

Call a representation R of hidden θ **dispensable** for a task if some policy not using R comes within ε
of the best R-using policy at equal total cost. Write o_t for what the controller currently observes and
a*_t for the optimal action. R is needed only if

  **I(a*_t ; θ | o_t) > 0** (the decision depends on something the current observation does not carry),

and that dependence is worth more than the cost of carrying it. Four routes make it zero or not worth paying for:
1. **Decision invariance** — a*_t is the same for all θ (robust optimum). *Loom v0.1, v0.4 high gains.*
2. **Observational sufficiency** — o_t (or the closed-loop error) is already a sufficient statistic for the
   decision-relevant part of θ. *G1 H7: once local state was observable, the previous-op "grammar" added
   nothing.* Related: the internal-model principle [standard] — regulation needs a model of the disturbance
   class *embedded in the loop*, not an explicit label.
3. **Cheap correction** — errors are reversible and fast, so trial-and-error beats identification (the
   exploration/exploitation trade-off of dual control [standard: Feldbaum]).
4. **Offloading to dynamics** — passive physics computes part of the policy (the safe harbor). *v0.5.*

Representation becomes **necessary** in the intersection: decision-relevant (¬1), not recoverable from
current observation in time (¬2), mistakes costly or irreversible (¬3), and dynamics do not absorb them (¬4).

## 4. Time vs substrate: the same quantity in two places [proposal, partly evidenced]

The missing term I(a*_t ; θ | o_t) can be supplied from two locations:
- **from the controller's own past** → memory (information retained through time);
- **from another system** → communication (information transmitted across substrates).

Memory is a channel to your future self. v0.3 shows the two are interchangeable when the update laws
match (local persistent = remote persistent), and G1 H7 shows both become dispensable when o_t already
contains the information. **Cross-substrate computation earns its keep only through a capability
asymmetry**: the other system observes something you cannot, acts somewhere you cannot, computes
cheaper or in parallel, or holds a prior you lack. Without an asymmetry, "remote" is a relabelling of
"local memory". None of the obstruction versions has had a real asymmetry.

This also sharpens the programme's question. "The minimum information another system needs to
contribute" has **no receiver-independent answer**: it is I(a* ; message | receiver's own observations,
memory and prior). The receiver model *is* the shared frame. That is the same thing my G1 audit found
in the adapters: the correspondence is supplied by whoever aligns the two systems' observations.

## 5. Drift, or a missing prerequisite?

Both. The obstruction series dropped the founding object (transferable operator grammars) and moved to
value of information in single-plant control, a well-trodden field (dual control, team decision theory
[standard: Marschak & Radner], decentralised control). It did uncover a prerequisite the founding
architecture skipped: **a grammar is only worth transferring if the target contains decision-relevant
uncertainty that robust and reactive policies cannot absorb, and if a shared frame exists to interpret
it.** The founding architecture assumed both.

## 6. Recommendations

1. **Stop hand-designing plants and checking afterwards for a gap.** Construct benchmarks from the
   decision structure: choose θ, Π and U so that VOI is known analytically, then embed. Or use canonical
   problems where information structure is known to matter, e.g. the Witsenhausen counterexample
   [standard: Witsenhausen 1968], where a second controller's knowledge and signalling through actions
   are essential and linear policies are suboptimal.
2. **One experiment that reconnects the threads** (cheap; reuses `experiments/g1-precedence`):
   hide the charge bin. The receiver then cannot see whether an edge is primed. Compare
   (a) obs-only reactive policy, (b) + own previous op (memory), (c) + a 1-bit message from a "remote"
   system that can see charge (communication), (d) sham message, (e) oracle.
   Prediction [proposal]: (b) ≈ (c) > (a) ≈ (d) because the receiver can reconstruct the bit from its own
   actions; then make the charge change *exogenously* (not caused by the receiver) and predict (c) > (b).
   That tests in one place when memory substitutes for communication, and the minimum message size
   relative to a receiver.
3. Keep Gate 0, the frozen threshold and fresh seeds. Report VOI relative to a named policy class, and
   include at least one widened class (memory or adaptive law) before crediting an explicit representation.
4. If (2) shows no condition where communication beats memory, I would recommend retiring the
   cross-substrate framing for now and keeping the narrower, defensible question: *when does a policy
   need to carry state beyond its observations?*

Nothing here was preregistered or executed; the counterexample and definitions are analytical.

## Addendum (same day): recommendation 2 executed
The memory-vs-communication experiment was preregistered and run: [H1 reconstructibility](../experiments/h1-reconstructibility/README.md).
Section 4's prediction held on held-out seeds, with one refinement. When the hidden variable is
reconstructible from the receiver's own history, a remote bit adds exactly zero to an optimal memory
controller and exactly replaces memory. When it is not, the bit's increment grows with the exogenous rate
while memory's value vanishes. The refinement: local decision value reached the task score only where
the task was not saturated (springs strongly, queues weakly). The text above is otherwise unchanged.
