# H1 — Local reconstructibility vs remote observation (Claude)

2026-12-11. Preregistered in [PREREGISTRATION.md](PREREGISTRATION.md), pushed as commit `c979ae7` **before**
the held-out runs. Held-out seeds 2000–2039 (n = 40 per cell), two substrates, five exogenous rates p.
Labels: **[evidence]** this experiment; **[analytic]** exact computation on the abstract model;
**[proposal]** interpretation or speculation.

## Question
When does one bit from a remote observer help a receiver *given everything the receiver already knows*?
The hidden variable is whether the current edge is primed (the G1 charge). The receiver sees only the
coupling level and frozen flag, plus its own actions. An exogenous process re-primes or clears charge at rate p
per tick per edge. At p = 0 the charge is a deterministic function of the receiver's own in-visit
actions (**locally reconstructible**). As p rises, it is increasingly not.

## Why the comparators are strong
Every controller is the **optimum of its information structure**, solved exactly on an abstract model of the
edge machine whose dynamics match the substrates to 0 difference, so the memory comparator cannot be
artificially weak. The receiver with memory (`mem`) is Bayes-optimal over the full in-visit history of
observations and its own actions. Its own charge cannot survive to a revisit, because the site walk is
non-backtracking and own charge has decayed below threshold after ≥ 6 ticks. `prev` remembers only the
previous op. `oracle` sees the exact edge state and plans over future exogenous events. Bit variants
receive 1[charge > 0.2]. Degraded messages are fed to the fresh-bit policy unchanged. The objective (task score),
action permissions and run length are fixed across all conditions.

## Results (`results/h1/prereg_verdicts.json`; δ = 0.0181 springs, 0.0212 queues)
Paired differences, mean [95% CI].

| H | Contrast | Springs | Queues | Predicted | Outcome |
|---|---|---|---|---|---|
| H1a | p = 0: memory − observation-only | +.163 [.145, .181] | +.233 [.188, .278] | pass | pass both |
| H1b | p = 0: (memory + bit) − memory | 0 exactly | 0 exactly | pass | pass both |
| H4 | p = 0: bit alone − memory alone | 0 exactly | 0 exactly | pass | pass both |
| H2 | p = 0.3: (memory + bit) − memory | +.087 [.069, .106] | +.009 [.001, .019] | pass / fail | pass / **fail** (as predicted) |
| H2 | p = 0.5: same | +.092 [.076, .110] | +.031 [.016, .049] | pass / marginal | pass both |
| H3 | trend p=0.5 vs p=0.05 in that increment | +.071 [.049, .093] | +.030 [.015, .049] | pass | pass both |
| H5 | p = 0.3: fresh − {delayed, noisy, mismatched, sham} | all CI > 0 | all CI > 0 | pass (noisy uncertain in queues) | pass all |
| H5 | p = 0.3: memory alone − trusted {sham, mismatched} | +.137, +.156 | +.071, +.078 | pass | pass (bad messages harm) |
| H6 | oracle − (memory + bit), every p | ≤ .0034 | ≤ .0014 | < δ | pass |

**Increment of the bit given memory, physics vs analytic** (H7, descriptive):

| p | 0 | 0.05 | 0.15 | 0.3 | 0.5 |
|---|---|---|---|---|---|
| springs physics | 0 | .021 | .056 | .087 | .092 |
| queues physics | 0 | .001 | .002 | .009 | .031 |
| springs analytic (proxy units) | 0 | 0.58 | 1.56 | 2.34 | 3.04 |
| queues analytic (proxy units) | 0 | 0.26 | 0.80 | 1.59 | 2.65 |

Value of **memory** over observation-only falls as p rises: springs .163 → .004 and queues .233 → −.011,
CI spanning 0 at p = 0.5. Value of the **bit alone** over observation-only stays large until memory and bit diverge.

## What this shows
1. **[evidence] Local reconstructibility decides whether communication has value.** When the hidden
   variable is reconstructible from the receiver's own history, a correct, timely bit adds *exactly* zero
   to the best memory controller, and the bit alone exactly replaces memory. Memory and remote observation
   are the same information arriving by two routes: from the receiver's past, or from another observer.
2. **[evidence] When reconstructibility fails, the bit adds value given everything the receiver knows,
   and its value grows with the exogenous rate.** Memory's value moves the opposite way and vanishes at p = 0.5.
3. **[evidence] One bit is essentially a sufficient statistic here.** The full-state oracle beats
   memory + bit by at most 0.0034.
4. **[evidence] Timing and correctness dominate.** A one-tick delay destroys most of the value and does
   worse than having no message. Mismatched and sham bits, when trusted, harm by 0.07–0.16. Even a 20% flip
   rate makes the trusted bit worse than no bit at p = 0.3, in both substrates. The receiver here trusts the
   bit: a noise-aware receiver would lose less (untested).
5. **[evidence] Decision value on the edge ≠ value on the task.** In queues the analytic increment is
   large, but the task score barely moves until p = 0.5. Delivery saturates near 0.50 (capacity-limited), so
   better coupling decisions have little task consequence. This is the same lesson as obstruction v0.4/v0.5
   in a new place: identifiable and decision-relevant at the local level, not necessarily valuable at the
   level of the external objective.

## Cost accounting (per 240-tick run)
| Condition | Receiver sensor reads | Remote sensor reads | Comm. bits | Memory (bits of state) | Runtime lookups | Offline planning |
|---|---|---|---|---|---|---|
| obs | 240 | 0 | 0 | 0 | 240 | map, ~1 s |
| prev | 240 | 0 | 0 | 2.3 | 240 | map, ~1 s |
| mem | 240 | 0 | 0 | 9.8 | 240 | 397-entry table, 0.2 s, ~2k nodes |
| obs_bit | 240 | 240 | 240 | 0 | 240 | map, ~5 s |
| mem_bit | 240 | 240 | 240 | 11.8 | 240 | 2176-entry table, 0.4 s, ~11k nodes |
| oracle | 240 (full state) | 0 | 0 | 0 | ~3.8k expectimax nodes | online |
(springs, p = 0.3; other cells similar. Fallbacks to the `prev_bit` map: 0.2–0.3% for mem / mem_bit, 11–26% under
degraded messages, which create histories that are impossible under the model.)

At p = 0.3 in springs the bit buys +0.087 task score for 240 bits plus 240 remote sensor reads. Whether that
is worth paying depends on prices this experiment does not set. The p = 0 result needs no prices: there the bit buys
nothing.

## Boundary (as requested, and as the evidence supports)
The useful bit shows **complementary information access**: another observer sees a variable the
receiver cannot reconstruct. It does **not** show complementary computation: the remote side does no
inference beyond thresholding. It also does not show a transferable grammar: the rule is known to all, and no
operator sequence is transferred.

## Limitations
The hidden variable, its threshold and the exogenous process are planted. A single bit with known
semantics, so no coding or alignment problem. The receiver trusts messages: no noise-aware or learned
receivers. Controllers are optimal for a proxy (coupling over 24 post-visit ticks), not for the task score.
H5 and H7 tested at p = 0.3 only. The prior over visit-start states is a design choice. Pilot-stage fixes are listed
in the preregistration. The non-backtracking walk differs from G1's walk.

## Reproduce
```sh
python experiments/h1-reconstructibility/analytic.py --output analytic.json      # ~2 min
python experiments/h1-reconstructibility/run.py --seeds 2000:2040 --output heldout.json   # ~4 min
python experiments/h1-reconstructibility/analyze.py heldout.json analytic.json
```
