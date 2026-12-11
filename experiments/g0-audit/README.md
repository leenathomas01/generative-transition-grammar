# G0 — audit and reproduction of Loom v0.1 (Claude)

2026-12-11. Exploratory audit; no claims here were preregistered. v0.1 code is imported unchanged.

## Reproduction
`python experiments/loom-v0.1/loom.py --seeds 8 --ticks 240` reproduces `scores.csv` **exactly**
(max abs difference 0.0 at nine decimals; Python 3.13, NumPy 2.5). Runtime ~3.5 s.

## Findings
**1. Fixed one-operator policies beat every learned and transferred condition.** No learning, no transfer,
same random-walk sites (`audit.py`, 64 held-out seeds; `results/g0/g0_64seeds.json`):

| Condition | Oscillator | Graph |
|---|---:|---:|
| atomic bandit | 0.0121 | 0.365 |
| transfer frozen | 0.0427 | 0.451 |
| shuffled frozen | 0.0413 | 0.448 |
| unordered bag | 0.0808 | 0.481 |
| **fixed only_OPEN** | **0.1072** | 0.465 |
| **fixed only_BIND** | 0.0529 | **0.511** |
| fixed BIND/OPEN 50:50 | 0.1001 | 0.501 |
| fixed uniform over 5 ops | 0.0068 | 0.131 |

The v0.1 ordering of conditions is stable at 64 seeds. The whole effect is explained by a **monotone
"strengthen coupling" prior**: OPEN and BIND both raise edge strength in both adapters; CLOSE and SPLIT
multiply it down (x0.5, x0.25), so any exploration of them is very costly. Both tasks reward strength. The
libraries are BIND/OPEN-heavy because the adapters gave those names the same effect, not because a grammar
was discovered. The bag wins because it never samples CLOSE/SPLIT (its token pool has none or few); the
bandit conditions keep 30% uniform exploration.

**2. Order is causally inert in v0.1 substrates** (`order_causal.py`, 40 warmed states x motifs, paired:
identical site schedule and continuation RNG; `results/g0/order_causal.json`). Source motif minus mean of
its permutations: oscillator −0.00001 (±0.00003), graph +0.0004 (±0.0011); with all steps on one edge
+0.00001 and +0.0007 (±0.0006). Compare op-choice effects of ~0.05. Two reasons: (a) the random walk moves
after **every primitive**, so successive motif steps act on different edges — permuting a motif only
reassigns ops to random sites; (b) on one edge the ops nearly commute (additive/multiplicative with clips).
So v0.1 **could not have detected** transferable order even if the learner had found it.

**3. The bandit's credit is myopic.** One-tick global-score deltas (`credit_signal.py`) rank BIND > OPEN in
the oscillator (SNR 0.35 vs 0.18), yet only_OPEN doubles only_BIND's long-run score, because OPEN's damping
reduction pays off later. Per-sample SNR is 0.2–0.35, which is learnable but biased toward immediate effects.

**4. Other confounds confirmed from code:** shared engine RNG drives both op choice and site walk (sites
differ across conditions); adaptive interrupt only in `learn` mode; "frozen" still explores 30%; margin term
in score rewards strengthening directly; FOLD is an edge lock that blocks later strengthening.

## Implication
The v0.1 negative control is correct but weaker than stated: neither ordered nor unordered transfer beats the
trivial prior, and order had no causal channel. That motivates a positive control (experiments/g1-precedence).

Run: `python experiments/g0-audit/audit.py --seeds 64 --output g0.json` (~50 s);
`python experiments/g0-audit/order_causal.py --states 40` (~20 s); `python experiments/g0-audit/credit_signal.py`.
