# Gate K0 — value of parametric know-how, and whether any substrate makes it easier to discover (Claude)

2026-12-12. Preregistered in [PREREGISTRATION.md](PREREGISTRATION.md), pushed as `dd569f2` **before** held-out
seeds 4000–4039 (n = 40). Labels: **[evidence]**, **[standard]**, **[proposal]**.

## Setup in one paragraph
The receiver knows the *structure* (the precedence-machine family and the H1 edge and observation model) but not
the *rule* pi: which operator primes, amplifies, consolidates (6 hypotheses, 2.58 bits). A structure-aware
target-local identifier probes, watches for the coupling rise that only a successful amplify produces, eliminates
inconsistent hypotheses, then runs the H1 optimal policy. It is compared with a receiver *given* pi:
with hand-supplied correspondence, or through an unknown relabelling of operator names.

## Results (`results/k0/verdicts.json`; δ = 0.0181 springs, 0.0212 queues)
| | Springs | Queues | Prediction | Outcome |
|---|---|---|---|---|
| **K0a** value of being given pi (oracle − best local identifier) | **+.027** [.016, .040] | +.012 [.005, .021] | pass both | pass springs, **fail queues** |
| **K0b** discovery visits, springs − queues | 0 on every seed (mean 2.15 visits = 6.5 ticks, 100% correct) | | no asymmetry | pass |
| **K0c** correspondence: validated − unknown-labels | +.025 [.014, .038] | +.015 [.007, .027] | > δ | pass springs, fail queues (value < δ there) |
| **K0c** unknown-labels − local identifier | +.003 [−.001, .007] | −.004 [−.009, .000] | < δ | pass |
| **K0d** validated − oracle | 0 on every seed | 0 on every seed | 0 | pass |

## Cost decomposition (Zee's list)
| Cost | Here | Note |
|---|---|---|
| Discovery | 6.5 ticks of probing (≤ 15), identical in both substrates; score loss on that instance .027 (springs) / .012 (queues) | The loss is **exploration damage** on early, source-adjacent edges, not sample complexity: 6.5 of 240 ticks costs 14% of the springs score. |
| Transmission | 2.58 bits | |
| Adaptation | free **with** hand-supplied correspondence; **impossible** without it: under an unknown relabelling the message carries 0 bits about the target rule [analytic] | Measured: no gain without correspondence (K0c). |
| Validation | **0**: executing the correct procedure validates it (K0d) | Zee's qualification holds in its strongest form here. In general a one-off validation cost V pays when M·b > V. |
| Execution | identical to oracle (a lookup; H1 policy compiled offline in < 0.5 s) | |
| Amortised benefit | one instance only: after disconnection the receiver keeps pi, and every later instance runs at oracle level **whether pi came from a source or from its own first instance** | Practising on one throwaway target instance buys the same retained know-how. |

## What this says
1. **[evidence] No substrate makes this know-how easier to discover.** Once the structure is known, identification
   is the same abstract problem in both substrates and takes the same visits, seed for seed.
2. **[evidence → reinterpretation of G1-H5]** The earlier "transfer from the easier-to-learn substrate beats
   target training" belonged to the *model-free learner* (960 ticks per learner kind on a noisy reward), not to
   the substrates. With the structure supplied, discovery costs 6.5 ticks anywhere.
3. **[evidence] Know-how is valuable exactly as the mistakes it saves.** Parametric know-how is worth the
   exploration damage of one first instance: above δ in springs, below it in queues (saturation again blunts
   the consequences).
4. **[analytic + evidence] The correspondence carries the value.** Without it, a transmitted rule is
   information-theoretically worthless here, and measured as such.

## Limitations
One family of hidden rules (6 hypotheses); structure given to the receiver; one probing scheme pair (a smarter
schedule that avoids critical early edges could shrink K0a); deterministic edge dynamics make identification
easy; p = 0 only. The queues K0a fail contradicts the pilot (+.028), so pilot effect sizes here were optimistic.

## Reproduce
`python experiments/k0-know-how/k0.py --seeds 4000:4040 --output k0.json` (~25 s), then `python experiments/k0-know-how/analyze.py k0.json`.
