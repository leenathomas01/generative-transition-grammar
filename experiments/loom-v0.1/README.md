# THE LOOM OF TURNS — v0.1

Exploratory pilot, 2026-12-11. Code is the original executed prototype. Requires Python 3.10+ and NumPy.

```sh
python loom.py --seeds 8 --ticks 240 --output results.json
```

Original run: 16 training runs (8 per substrate), 96 held-out runs (8 seeds per target x 6 conditions), 240 primitive ticks per run, intervention at tick 120. Engine seed 100+s and world seed 1000+s for training; 9000+s and 2000+s for held-out. Library transfers only, not weights, topology, state or learned selection statistics. Receiver learns bandit statistics online; frozen means dictionary frozen, not a frozen policy.

## Proposed vs implemented

- A: 4x4 nonlinear spring-coupled damped oscillators, sinusoidal source, dissipative sink; two central damping coefficients triple halfway through. Actions can later change damping.
- B: 16-node randomized ring and chords, drifting capacities, local queue-pressure routing, interference, exclusive hub halfway through.
- Shared engine: random local walk, adaptive operator-selection bandit, motifs of length 2–4 admitted after three observed occurrences with mean delta >0.001. Maximum eight per learning run; top six by training-run frequency transferred.
- OPEN/CLOSE/BIND/SPLIT/FOLD act on edge or node knobs. FOLD is an edge lock, not true aggregation. Adaptive mode interrupts on delta < -0.035 or hazard >0.25; this is not recursive causal decompilation.
- Score = normalized delivery - hazard + 0.03 * mean one-hop unlocked edge strength. This is not true generative reachability. Global scalar task feedback is supplied to the engine.
- Controls: atomic bandit; local macro learning; frozen transfer; adaptive transfer; within-motif shuffled frozen library; independent atomic draws from library token counts. All get 240 primitive ticks. The bag is not matched to realized macro execution frequency.

## Results

Mean composite score (higher better; do not compare absolute score across worlds):

| Condition | Oscillator | Graph |
|---|---:|---:|
| Atomic | 0.012510 | 0.441558 |
| Local learning | 0.037113 | 0.411124 |
| Frozen transfer | 0.042462 | 0.486777 |
| Adaptive transfer | 0.043067 | 0.466005 |
| Shuffled frozen | 0.039579 | 0.513075 |
| Unordered bag | 0.084107 | 0.514953 |

Frozen transfer beat atomic in 8/8 oscillator seeds and 5/8 graph seeds; shuffled in 5/8 and 3/8; bag in 0/8 and 3/8. **No evidence here that ordering beats a simple frequency explanation across substrates.** The unordered bag achieves higher means in both.

### Discovered libraries (training frequency order)

Oscillator: BIND OPEN; BIND OPEN BIND; OPEN BIND; BIND BIND OPEN; BIND CLOSE BIND; BIND OPEN OPEN.

Graph: BIND FOLD; BIND OPEN; BIND OPEN BIND; OPEN BIND; OPEN BIND OPEN; OPEN BIND OPEN BIND.

No CHANNEL, BRIDGE or BYPASS was hardcoded or demonstrated. See [paired scores](scores.csv) for original held-out scores rounded to nine decimals. Full event logs and metrics can be regenerated using the command above; the full original JSON was not uploaded to this checkpoint.

## Limitations

Both worlds share an edge-based interface, so the test is weaker than arbitrary substrate independence. The physical model is a simulation; oscillator saturation was rare. The interventions need not produce macro failure. The graph and oscillators are both routing tasks. Positive score deltas can reflect warmup, not causal motif effect. The edge-strength proxy rewards a simple bias toward strengthening; OPEN and BIND both increase strength. Site selection is a random local walk whose RNG consumption can differ across conditions. Shuffling and bag controls do not match realized frequency, selection policy or exact site schedule. No true scaffold aggregation, local regime guards, recursive verb induction, explicit recombination, or path isomorphism test. No full accounting of compute, feedback, memory or adapter cost. Small exploratory sample; no preregistration or inferential claim.

The lesson: before expanding the architecture, test whether order conditional on local feedback carries any incremental benefit beyond primitive preferences.
