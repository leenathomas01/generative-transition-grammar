# Obstruction v0.3 — audit and exploratory results

Gemini supplied the proposal and numerical model through Zee. ChatGPT transcribed and executed it, added two post-hoc controls, and archived this branch. No intentional numerical changes to supplied model. Python 3.13.5 / NumPy 2.3.5. Smoke: 2 seeds; full pilot: 24 seeds 300–323, three regimes, 180 ticks. No independent confirmatory split or preregistration. v0.1/v0.2 and main unchanged.

## Reproduce
From this directory:
    python run_obstruction_v03.py --seeds 24 --ticks 180 --output results_obstruction_v03.json
    python audit_controls.py

The committed executable and audit script match the executed files by blob SHA (7a7ca9827962d65aacc96b5d2b6f8651634746b7 and e8b50968d1ab0187aade3a8261636c6d1ce9fb3f). The audit script generates a JSON archive with per-seed local persistent results; the pilot summary is included. The added control modifies the execution branch of the compact transcription at runtime and checks equivalence with the original remote persistent branch.

## Main findings
At equal stipulated op cost, net final / net AUC relative to paired native baseline:
- local stateless -0.03476 / +0.02339; remote stateless -0.04516 / +0.01299.
- remote persistent +0.00947 / +0.03764; equivalent local persistent +0.019865722128143578 / +0.048037931251222625.
- stale remote -0.01938 / +0.01996; wrong-packet remote -0.07462 / -0.03255.
- local persistent by regime, final net: stagnation -0.0146785; oscillation +0.0280017; drift +0.0462740.
All 72 pairs exactly match their corresponding local/remote final residual, AUC and emitted packets. Local persistence matches the full remote recurrence, including carry factor 0.65. Persistence is a candidate useful mechanism; distinct substrate has no demonstrated computational advantage. Stale packets still beat fresh stateless on both raw and cost-adjusted endpoints, but explanation requires gain traces and fixed-gain baselines.

## Cost break-even (conditional on supplied accounting)
Local recurrence 158 charged ops per consultation (8 encoder +144 update +6 decoder). Remote L4: 40 +144 gamma (20 packet +8 encoder +12 decoder/return). Equal trajectories imply remote cheaper iff gamma <118/144=0.819444... . At gamma=.25, stateless net final about -0.00196, persistent +0.05267; at gamma=.05, +0.00956 and +0.06419. These are mathematical sensitivity results under assumed costs, not measured hardware efficiencies. Counters are manually assigned, not instrumented actual operations; source probe ops counted twice, packet creation not charged locally, persistence copy and gain application not consistently charged, actual communication, memory, latency and actuation energy omitted. The 0.25 scenario is calculated in the source but not included in its summary. Extra-local compute uses 4320 extra counted operations vs 1216 for remote L4 at parity: not budget-matched; the finite-difference controller has model access and a myopic objective.

## Probe audit
Orthogonality to position error is not zero mechanical work; force dot velocity may be nonzero. In the implemented integrator, probe is added to acceleration, so one-step displacement difference is 0.32*dt^2, not 0.32*dt; natural motion is not subtracted and cross terms exist. First consultation, 72 matched state clones: mean reported absolute probe feature vs mean absolute same-state probe-minus-no-probe residual:
- stagnation 0.0178326216573 vs 0.00000368886739751
- oscillation 0.0231778919964 vs 0.0000657809245031
- drift 0.0181847179661 vs 0.0000730808443180
Thus the feature is dominated by natural residual evolution, not isolated reactivity. A probe-feature advantage cannot be attributed to active sensing. Add actual paired probe/control measurements and probe-present-but-feature-withheld control; compare ordinary history features at equal information and cost.

## Other limits
Strict matching succeeds for all 288 consultations, mean residual difference .00494; no fallback occurred on these runs. Donors nevertheless come from the same seeds and assisted episodes, not independent donors or matched times; no feature-distribution matching beyond magnitude. Source-only uses fixed gains, not tuned constant gains or stateful conventional gain scheduling. AUC includes initial point and divides by ticks. Endpoint can favor transient crossing; velocity and hold criteria still absent. No hardware or distinct native computing substrate is represented: both execute identical digital update laws. Persistence could just sustain high gains, so compare fixed gains, first-packet hold, conventional memory and local persistent recurrence before adding more architecture. Proposed explanatory mechanisms from v0.2 remain hypotheses, not demonstrated by aggregates.

Next: keep objective and horizon fixed; freeze train/eval split, reach-and-hold criterion, energy budget and resource model. Test whether history/state retention contributes over equally informed, tuned fixed-gain and conventional controllers, and whether true intervention-response data adds utility beyond natural motion. Only investigate cross-substrate implementation after measuring actual cost or operational capability asymmetry. Do not infer golden-thread transfer from this pilot.
