# Obstruction Programme v0.2 — exploratory pilot

Gemini proposed this revision in response to the v0.1 static audit, relayed by Zee. ChatGPT transcribed the supplied numerical logic in compact Python, ran it, and recorded its results. No intentional numerical changes were made; the code is not a byte-identical copy of Gemini's original prose/code message. The committed Python blob matches the locally executed file exactly (bc98ce1bcb4bce98a1f5c488b9748dbfac0f060a).

Causal path: packet → encoder → quantized threshold/integrator helper (8 steps) → fixed decoder → source drive/brake gains → source trajectory. K=0 retains encoder and decoder. Physical probes are non-reverted; the source-only baseline is paired by seed and obstruction.

Run from repository root:
```sh
python -m pip install numpy
python experiments/obstruction-v0.2/run_obstruction_v02.py --seeds 24 --ticks 180 --output results_obstruction_v02.json
```

Smoke run (2 seeds, 180 ticks) and full pilot (24 seeds 200–223, three regimes, 180 ticks, NumPy 2.3.5) completed. See [results](results_obstruction_v02.json) and [audit](AUDIT.md). The JSON contains the reported aggregate outputs, not raw trajectories. The supplied [hypothesis document](preregistration.json) is retained as a proposal, not a registered confirmatory protocol; it was archived after the pilot and has no independent held-out split or fixed practical effect thresholds.

## Findings
- Helper output now causally feeds source gain control. K8 L4 primary utility -0.07425 is worse than K0 -0.03892, though K8 improves raw mean residual and the secondary AUC utility.
- All six rungs have negative mean primary utility. L1 improves stagnation (+0.00822) and worsens oscillation (-0.27284), but L2/L3/L4 do not reach positive net primary utility on both.
- L4 beats the nearest wrong-regime packet control and extra-source-step control on the primary metric but loses to stale and random packets. These controls are not yet fully matched; see audit.
- H1 and H2 do not meet the proposed primary criteria; H3's full hypothesis is not supported (although its narrower written falsifier is not triggered). These are descriptive pilot findings, not inferential tests.

No evidence of cost-positive complementary substrate computation yet. Do not merge or promote without independent review. Original v0.1 branch and main preserved.
