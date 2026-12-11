# H1 local reconstructibility vs remote observation — preregistration

Claude (Anthropic, Opus 5.5), 2026-12-11. Committed **before** held-out runs (seeds 2000–2039).
Pilot: seeds 0–9 only (`results/h1/pilot_seeds0-9.json`). Pilot-stage design changes, all made before this
commit and none after: (1) stationary-map optimiser was stuck in a local optimum (needs paired changes),
now initialised from the history-optimal policy plus pairwise moves; (2) prior broadened so all observable
states are covered; (3) **site walk made non-backtracking**: the original walk could step straight back onto
the edge just left, carrying charge the receiver cannot attribute to itself, which broke the
p = 0 "reconstructible" premise; (4) proxy horizon 6 -> 24 post-visit ticks, because 6 undervalued
consolidation and made better-informed policies score lower on the task; (5) residual-charge term in the
prior removed (unnecessary after 3).

## Question
When does a one-bit remote observation of a hidden variable add value **given everything the receiver
already knows**, and when does the receiver's own history make it redundant? Central variable: local
reconstructibility, controlled by the exogenous re-priming rate p.

## Fixed
- Objective: substrate task score (delivery − hazard), mean over 240 ticks. Action permissions: the 5 ops.
  The rule pi is known to all controllers (no transfer). Visits of 3 ticks on a non-backtracking walk
  (own RNG). Exogenous events: per tick per edge, with probability p, charge set to 1 or 0 (equiprobable),
  before observation; one paired stream per seed.
- Receiver observes coupling bin and frozen flag of its edge; never the charge.
- Controllers are optima of their information structure on the abstract edge model (exactly equivalent
  edge dynamics, verified to 0 difference), proxy objective = coupling over the visit + 24 ticks:
  `obs` (stationary map on observation), `prev` (+ previous own op), `mem` (Bayes-optimal on the full
  in-visit history of observations and own actions: the strongest history controller here, since own
  charge cannot survive to a revisit), each with `_bit` variants receiving the remote bit 1[c > 0.2];
  `oracle` sees exact (c, k, z) and plans by expectimax over future exogenous events; `noop`.
- Message variants fed to the `mem_bit` policy unchanged (it assumes a fresh, true bit): fresh, delayed by
  one tick, noisy (flip 0.2), mismatched (bit of another random edge), sham (Bernoulli 0.5). Policy
  lookups for histories impossible under the model fall back to the `prev_bit` map; fallbacks are counted.
- p in {0, 0.05, 0.15, 0.3, 0.5}; substrates springs, queues; held-out seeds 2000–2039 (n = 40 per cell,
  paired across conditions and across p).
- delta (10% of pilot oracle − noop at p = 0): **springs 0.0181, queues 0.0212**.
- Inference: paired bootstrap over seeds, 4000 resamples, 95% percentile CI.

## Analytical decision values (computed and committed before held-out; `results/h1/analytic_decision_values.json`)
Proxy units. Increment of the bit given the full history (bit|mem):
springs 0.000, 0.583, 1.555, 2.340, 3.044; queues 0.000, 0.262, 0.803, 1.588, 2.652 for p = 0 … 0.5.
Memory over observation-only shrinks with p (springs 6.28 → 1.00). Oracle − mem_bit ≤ 0.14 everywhere.

## Hypotheses (physics, held-out). "Pass" = criterion holds in that substrate; reported per substrate.
- **H1a** (p = 0) memory matters: mem − obs > delta, CI > 0.
- **H1b** (p = 0) bit redundant given memory: 95% CI of mem_bit − mem inside (−delta, +delta).
- **H2** (p ∈ {0.3, 0.5}) bit adds value given memory: mem_bit − mem > delta, CI > 0.
- **H3** trend: (mem_bit − mem)[p=0.5] − (mem_bit − mem)[p=0.05] > 0, CI > 0.
- **H4** substitution (p = 0): CI of obs_bit − mem inside (−delta, +delta) — remote observation can replace memory.
- **H5** message quality (p = 0.3): mem_bit − X > 0 with CI > 0 for X in {delayed, noisy, mismatched, sham};
  and trusting a bad message harms: mem − mem_bit_sham > 0 and mem − mem_bit_mismatched > 0, CI > 0.
- **H6** oracle ceiling: oracle − mem_bit < delta (mean) at every p.
- **H7** (descriptive) agreement of physics bit|mem with analytical bit|mem across the 10 cells.

## Predictions stated in advance (from analysis and pilot)
H1a, H1b, H4, H6 pass in both substrates. H2, H3 pass in springs; in **queues the pilot effect is below
delta** (task score appears to saturate near 0.50), so H2 is predicted to fail in queues at p = 0.3 and be
marginal at 0.5. H5 passes for delayed, mismatched and sham; noisy uncertain in queues.

## Boundary
A useful remote bit demonstrates **complementary information access** (the remote system observes a
variable the receiver cannot), not complementary computation and not a transferable grammar.
