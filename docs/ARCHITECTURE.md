# Architecture sketch: adaptive reachability grammar

Status: proposed, except for the explicitly limited v0.1 implementation. No claims of universality.

## Representation

Let a substrate have local state x, configuration-dependent legal actions A(x), and transitions T. A grammar operator acts on the conditions of future reachability as well as the state. Distinguish an observed increase in useful downstream continuation from an increase in raw branching. Reachability is task-, horizon- and budget-dependent.

The transferable object is a candidate operator specification (possibly with guards and typed local roles), not a source-system state, coordinates, weights or replay trace.

## Five initial primitives (Gemini proposal)

| Operator | Intended abstract effect |
|---|---|
| OPEN | Introduce degrees of freedom or relax a local constraint. |
| CLOSE | Restrict a degree of freedom or commit to a stabilizing constraint. |
| BIND | Couple local modes to create a synergy. |
| SPLIT | Decouple modes or remove an obstructive coupling. |
| FOLD | Re-index a stable substructure as scaffold / coarse unit; reversible under appropriate authority. |

These are hypotheses about shared semantics; the adapters must not supply hidden task-specific routing. A local restriction can increase downstream viable reachability, while expansion can reduce it through interference.

## Scaffold and frontier

A slower, higher-inertia scaffold preserves useful continuity; a faster probe/frontier explores local alternatives. These are roles, not fixed hardware. Promotion/demotion changes the active frame. Real FOLD must preserve an explicit decomposition and a way to test or undo aggregation.

## Local loop

1. Sense local friction, scatter, constraint pressure, and recent outcome changes using a fixed observation budget.
2. Select a primitive or composite using a shared controller.
3. Ground it through a thin local adapter; only legal local actuation and sensing, no global topology, pathfinding or target-specific policy.
4. Observe downstream viability, cost and hazard; retain or revise the move.

Global task outcome may be used by an external evaluator, but its use as controller feedback must be declared and ablated.

## Generative reachability (ChatGPT proposal)

A move's value is not exhausted by its immediate reward or branching count: it may alter the availability of further useful moves. One operational candidate is paired downstream task success under a fixed continuation policy and fixed continuation budget, compared with a no-op or matched intervention. Report horizon, uncertainty, hazard and cost. This is a proposed measurement, not a validated metric.

## Composition and failure

Recurring useful sequences may become new named verbs. A composite should retain its constituent operations, applicability guards, observed effect and cost. Recursion and new operators are later hypotheses, not free capabilities. On failure, interrupt safely, recover primitive decomposition, identify suspect steps by controlled comparisons, and revise on training data only. Do not redefine success to salvage a verb.

The illustrative CHANNEL (OPEN/BIND/CLOSE), BRIDGE (two CHANNELs plus FOLD), and BYPASS (revised route after obstruction) are scenarios from the design conversation, not discovered verbs. No implementation should preload these names or sequences into the learner under test.

## Invariance and adapter audit

Test cross-substrate effects against frequency, ordering, feedback, duration and target-site controls. Count grammar size, adapter code and parameters, any preprocessing, controller statistics and compute. An adapter line cap is only a screening heuristic; inspect semantic complexity and hidden solver information. Avoid assuming that naming two operations BIND proves they are equivalent.

A guarded sequence may be more transferable than a fixed macro. Test that claim before adding a recursive vocabulary. A controller that discovers operators must be independently evaluated against fixed task and safety criteria; this experimental architecture grants no external authority or autonomous persistence.
