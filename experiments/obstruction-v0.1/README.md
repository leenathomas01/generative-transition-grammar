# The Loom of Turns — The Obstruction Programme (`obstruction-v0.1`)

An independently falsifiable numerical programme testing **what minimum information about an unresolved computation** another substrate needs to make a **causally useful, cost-positive contribution** toward resolving it.

**Status:** Gemini's supplied exploratory draft, archived by ChatGPT at Zee's request. See [AUDIT.md](AUDIT.md) before interpreting results. The following is the proposed design, not a verified description of the implementation.

## Non-Negotiable Anchor
- **Fixed Objective & External Criteria:** All substrates and conditions are evaluated against the same fixed objective function and external metrics (`net_gain`, `final_residual`, `recovery_rate`, `total_cost`).
- **Independent Native Baselines First:** Single-substrate trajectories with zero cross-substrate assistance establish native behavior before any packet is transmitted.
- **No Hidden Solutions in Adapters:** Local adapters expose only low-level sensing/actuation and explicit, documented, ablatable correspondence/intervention mappings. No task solver or target solution is embedded in packets or adapters.

## Experiments
- **Experiment A (Residual Geometry):** Tests on magnitude-matched obstructions (`stagnation`, `oscillation`, `drift`, `lockout`) whether temporal residual summaries + controlled small probe perturbations improve **downstream intervention selection on held-out cases** beyond residual magnitude alone—without assuming bijective regime identification.
- **Experiment B (Information-Sufficiency Ladder):** Sweeps packet rungs `L0` through `L5` while accounting for acquisition, encoding, transmission, interpretation, and return-channel incorporation costs:
  - `L0`: Common objective only (no obstruction info)
  - `L1`: Residual magnitude only
  - `L2`: Short temporal summary (slope, variance/autocorrelation, trend)
  - `L3`: Perturbation-response signature (delta residual under a bounded probe)
  - `L4`: Combined temporal + perturbation signature
  - `L5`: Rich source-state reference (upper-bound / diagnostic ceiling, not minimal)
- **Experiment C (Complementary Dynamics vs. Coincidence):** Compares cross-substrate assistance against seven controls:
  1. Source continuing independently (`ctrl_source_only`)
  2. Receiving substrate running without an obstruction packet (`ctrl_receiver_unassisted`)
  3. Matched extra compute budget inside the source substrate (`ctrl_source_extra_compute`)
  4. Random / shuffled packets (`ctrl_random_packet`)
  5. Stale packets (`ctrl_stale_packet`)
  6. Wrong-obstruction packets matched for residual magnitude & superficial stats (`ctrl_wrong_obstruction`)
  7. Simple conventional controller receiving the same packet (`ctrl_conventional_controller`)
  Plus **adapter-mapping ablation** (`ablation_no_correspondence`) to expose any heuristic smuggling.

## Quick Run
```bash
python -m pip install numpy
python experiments/obstruction-v0.1/run_obstruction.py --seeds 16 --ticks 200 --output results_obstruction.json
```

The proposed preregistration is preserved verbatim in substance, but is not adequate for a confirmatory run: see audit. Do not promote pilot outcomes into evidence of complementary computation.
