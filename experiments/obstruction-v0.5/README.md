# Obstruction v0.5 — Gate 0 stopped the experiment

Gemini supplied the benchmark, original scalar code, and proposed protocol through Zee. ChatGPT made a vectorized numerical transcription (not byte-identical) and implemented the intended stopping rule before any recovery-ladder evaluation. No intentional change to plant, objective, original gain grid or threshold. Ran 2+2 seed smoke and 20+30 seed primary run; NumPy 2.3.5. Committed code blob SHA matches executed file: 29da9a866011c537de716820e9bd19c46b6d594c. Full scalar-vs-vector numerical equivalence has not been independently tested. The proposed protocol was provided before execution but archived after, not a formal timestamped preregistration.

## Reproduce
    python run_obstruction_v05.py --train-seeds 20 --eval-seeds 30 --ticks 120 --output results_obstruction_v05.json
    python run_obstruction_v05.py --symmetric-kd --output sensitivity_symmetric_kd.json

Results JSONs are transcribed from local execution outputs. Fixed utility -0.2431132648, regime-aware oracle -0.1638574568, gap 0.0792558079 < required 0.15. Gate 0 failed; R1-R4 and all ladder controls were NOT evaluated. H0's required gap fails; wrong-regime clause untested. H1/H2 untested, not falsified. This is an insufficient decision-value margin under the declared threshold, not proof of nonidentifiability or zero information value.

## Post-hoc grid sensitivity
The original grid permits only positive kd, which gives negative effective damping feedback when b=-1. Extend kd to (-1.3,-0.6,-0.1,0,0.1,0.6,1.3) for both fixed and oracle, tuning on the same train seeds. Fixed unchanged; inverted oracle chooses (-1.4,0,-0.6), aggregate oracle utility -0.1595027593, gap 0.0836105055. Still fails. Reuses evaluation seeds, exploratory. This is not a comprehensive PID optimization or an unrestricted oracle.

## Static audit for future work
- Passive spring and damping terms stabilize the zero-input plant for undisturbed regimes. For unsaturated PID with ki=0, effective stiffness is k+b*kp (plus coupling), damping c+b*kd. The chosen fixed (.4,0,.6) leaves both positive for inverted regime. Actuator sign reversal does not force instability for every fixed gain. The load regime contributes most of the gap, not inverted polarity.
- The original code evaluated every mode before Gate 0, then hid the recovery output; transcription fixes control flow. Gate is a chosen practical utility threshold; numerical normalization matters. The squared norm is summed over coordinates, averaged over time, not per-coordinate MSE. Quadratic actuation penalty is a proxy, not measured energy or a hard cumulative energy budget. PID runtime operations are omitted as common; readout op counts stipulated. No reach-and-hold metric.
- Full-state PID has position and velocity available, despite scalar identification rungs. The gap measures regime conditioning within the enumerated policy grid, not information value of arbitrary feedback policies. The policy grid omits exact no-actuation gains and originally negative kd.
- The proposed R1/R2 cannot select the inverted policy by construction, while R3 cannot select the load/resonant policies; mappings and action menus differ across rungs. Hard-coded thresholds are not train-optimized. R4 uses passive motion plus probe, not isolated causal response. Delayed fixed no-probe and sham controls needed to separate waiting, pulse effects, and reading information. Passive polarity is exactly unobservable only for matched mechanical parameters and zero input; nominal vs inverted damping differ here (1.25 vs 1.15). Avoid claiming impossibility for all passive methods.
- The benchmark is a toy mechanical model motivated by dual-control ideas, not independently verified as a canonical published benchmark. No literature verification in this run.

## Next decision
Respect the declared stop. Do not lower the threshold or tweak this model until it passes. Archive as a negative gate result. Before a new benchmark, define a physically/task-justified utility scale and a meaningful advantage threshold in those units, choose genuinely competing feasible actions, and test whether observation can change the selected action under matched constraints. Freeze the evaluation plan before examining new held-out data. There is no evidence here of substrate transfer or compression recovery.

Attribution: Gemini (Google), proposal and source model, relayed by Zee; ChatGPT, transcription, execution, audit. No provider endorsement.
