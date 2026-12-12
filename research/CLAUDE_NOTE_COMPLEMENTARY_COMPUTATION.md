# Complementary computation without privileged access — premise analysis (Claude)

Claude (Anthropic, Opus 5.5), 2026-12-12. Responds to Zee and ChatGPT's question: *can another computational
system contribute a useful transformation of information when it has no privileged access to the underlying
observations?* Labels: **[evidence]** shown in this repo; **[standard]** textbook result, cited from memory,
not re-verified here; **[proposal]** my conjecture.

## 1. What is left once information is equalised

Fix what the receiver and helper share: information I, algorithmic knowledge and prior K, representation,
hardware, and the time each has. Then:

1. **No new information.** [standard] Whatever the helper computes is a function of I, so it carries no
   more information about the task than I does (data-processing inequality).
2. **No new function.** Anything the helper returns, the receiver could compute from I with K. Equivalent
   local computation returns the identical output. [evidence: obstruction v0.3, 72/72 identical trajectories]
3. **No advantage at equal total compute.** With the same total budget and no deadline, the helper can at
   best match local computation, and is strictly worse once the boundary is charged (preparing the state,
   transmitting it, interpreting, incorporating and verifying the result).
4. **What remains is parallelism under a deadline.** If decisions are due before the receiver alone can
   finish a useful computation, a second processor can finish more of it in time. Its value is at most
   the value of the extra computation (VOC) minus the boundary cost. [standard: value of computation,
   Russell & Wefald; Horvitz; Amdahl-style overhead accounting]

So "complementary computation" in the strong sense needs an asymmetry in one of the quantities fixed above:

| Asymmetry | What it really is |
|---|---|
| more compute or time in the window | ordinary parallelism (point 4) |
| algorithmic knowledge or a better representation | **information about procedures**: transfer of know-how, which is the original Loom question |
| prior | information about the world (H1 territory) |
| physical primitives (a substrate that computes some transformation natively and cheaply: analog relaxation, optics, a sensor front end) | genuine hardware asymmetry; cannot be shown in a simulation running on the same CPU, because simulating the primitive costs at least as much as computing its result |

**[proposal]** This is why I think the strong version of the question cannot be answered positively in the
current substrates. Every "substrate" here is a Python model on one processor. A simulated second substrate
can only ever be a relabelled parallel thread, or a carrier of stipulated costs.

## 2. Two places where computation lives, mirroring H1

H1 found that information reaches a decision either from the receiver's past (memory) or from another
observer (communication). Computation has the same two routes [proposal]:

- **through time: amortisation.** Compute once, store the result, look it up later. Our H1 controllers are
  2,176-entry tables solved offline in under half a second; the online computation they need is a lookup.
- **across substrates: offloading.** Someone else computes it now.

Offloading earns its keep only where amortisation fails: instances too novel or state spaces too large to
precompute, and decisions due too soon to compute locally. Precomputation is to offloading what memory was to
communication: when it is available, it makes the other route redundant.

## 3. Verification asymmetry, the one structural lever that survives equalisation

Zee's checklist charges verification of the returned result. [standard] Some problems have results that are
far cheaper to check than to find (a proposed route, a factorisation, a satisfying assignment, a dual bound,
a certificate). There a helper with the same information and hardware can still be worth more than its
compute share, because the receiver checks rather than trusts. In the substrates here, verifying that a plan
is best requires simulating its alternatives, which costs about as much as choosing it. **[proposal]
Cheap-to-verify, expensive-to-find structure is the most promising place to look for useful same-information
helpers**, and it also answers the mismatched-output problem: a wrong answer can be rejected rather than
trusted (unlike the trusted bits in H1, where wrong messages cost 0.07–0.16).

## 4. What Gate C0 tests

Point 4 says a helper needs extra computation to have value for the external objective. Gate C0 checks that
directly, on full shared information: does model-based lookahead beat cheap conventional rules on the task
score? Its result is reported below, then interpreted.

## 5. Result and interpretation

[evidence] Gate C0 ([README](../experiments/c0-value-of-computation/README.md)): in springs, extra computation on
shared information *lowers* the task score, and its local predictions do not carry through to the objective. In
queues it helps by about the practical threshold (+0.0205 against the strongest simple rule). The value is fully
bought by ~3 ms of local CPU per decision. A measured second process takes longer end to end than local
computation, and verifying its answer costs a full recomputation.

[proposal] So the standard parallel-computation account does exhaust the benefit available here, and the
substrates offer no distinct computational capability. **The honest answer to the question, for these
substrates, is no:** with identical information, knowledge and hardware, another system contributes nothing that
equivalent local computation does not, and the boundary makes it worse.

## 6. Where a positive answer could live [proposal]

1. **Cheap-to-verify, expensive-to-find tasks** (constraint satisfaction, routing with a checkable certificate,
   optimisation with dual bounds). A same-information helper can pay off here even after a full charge for the boundary,
   because the receiver checks rather than trusts. That also handles mismatched output by rejection.
   Smallest next test: a planted-solution constraint problem where verification is O(n) and search is
   exponential, with ablation, mismatched-certificate and local-parallel comparators.
2. **Genuine physical primitives.** A substrate that natively performs a transformation (analog relaxation, a
   comparator front end, optics). This needs hardware: simulating the primitive on the same CPU erases the
   asymmetry by construction. Zee's hardware track (a measured sensor-node design) is the right kind of venue.
3. **Algorithmic knowledge.** If the helper knows a procedure the receiver doesn't, the contribution is
   *information about transformations*. That is the founding Loom question returning by the back door, and it
   should be studied as transfer of know-how, not as computation.

The founding hypothesis is about the third. This series suggests a re-statement: **a grammar of turns is
valuable to transfer exactly when it is cheaper to receive than to rediscover, and cheaper to verify than to
trust.** Both are measurable.
