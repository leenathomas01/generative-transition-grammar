#!/usr/bin/env python3
"""
THE LOOM OF TURNS — The Obstruction Programme (obstruction-v0.1)

Self-contained, reproducible numerical harness with:
- Fixed objective & shared external evaluation metrics
- Independent native baselines
- Experiment A: Residual geometry on magnitude-matched obstructions & held-out intervention selection
- Experiment B: Information-sufficiency ladder (L0..L5) with full cost & return-channel accounting
- Experiment C: Complementary dynamics vs. 7 controls + adapter-correspondence ablation
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

import numpy as np


OBSTRUCTION_TYPES = ("stagnation", "oscillation", "drift", "lockout")
LADDER_RUNGS = ("L0_none", "L1_mag", "L2_temporal", "L3_probe", "L4_temp_probe", "L5_rich_state")


@dataclass
class CostLedger:
    acquire: float = 0.0
    encode: float = 0.0
    transmit: float = 0.0
    interpret: float = 0.0
    return_incorporate: float = 0.0
    native_step: float = 0.0

    @property
    def total(self) -> float:
        return (
            self.acquire
            + self.encode
            + self.transmit
            + self.interpret
            + self.return_incorporate
            + self.native_step
        )

    def add_packet_cost(self, rung: str, packet_bytes: int) -> None:
        if rung == "L0_none":
            return
        self.acquire += 0.015
        self.encode += 0.010 + 0.0005 * packet_bytes
        self.transmit += 0.010 + 0.0010 * packet_bytes
        self.interpret += 0.015


@dataclass
class StepRecord:
    tick: int
    residual: float
    action_norm: float
    obstruction_true: str
    cost: float


class ContinuousOscillatorSubstrate:
    """
    Smooth 6-node coupled damped-oscillator chain.
    Objective: drive state vector x toward target vector x_target (residual = ||x - x_target||_2).
    """

    name = "continuous_oscillator"

    def __init__(self, seed: int, obstruction: str, mag_scale: float = 1.0, ablate_mapping: bool = False):
        self.rng = np.random.default_rng(seed)
        self.obstruction = obstruction
        self.mag_scale = mag_scale
        self.ablate_mapping = ablate_mapping
        self.dim = 6
        self.target = np.zeros(self.dim, dtype=float)
        self.x = np.zeros(self.dim, dtype=float)
        self.v = np.zeros(self.dim, dtype=float)
        self.damping = np.full(self.dim, 0.25, dtype=float)
        self.coupling = 0.18
        self.reset()

    def reset(self) -> None:
        base = self.rng.normal(0.0, 0.45, size=self.dim)
        # Normalize initial residual magnitude so magnitude-matched comparisons are fair
        norm = float(np.linalg.norm(base - self.target)) + 1e-8
        self.x = self.target + (base - self.target) * ((1.6 * self.mag_scale) / norm)
        self.v = np.zeros(self.dim, dtype=float)
        self.damping = np.full(self.dim, 0.25, dtype=float)
        self.coupling = 0.18

    def residual(self) -> float:
        return float(np.linalg.norm(self.x - self.target))

    def rich_state_summary(self) -> np.ndarray:
        return np.concatenate([self.x, self.v, np.array([self.coupling, float(np.mean(self.damping))])])

    def _apply_obstruction_physics(self, tick: int) -> None:
        if self.obstruction == "stagnation":
            # Dead-zone high damping on middle nodes stalls relaxation
            self.damping[2:4] = 1.45
        elif self.obstruction == "oscillation":
            # Anti-phase / underdamped coupling induces persistent swing
            self.damping[:] = 0.03
            self.coupling = 0.42
            if tick % 4 == 0:
                self.v += 0.22 * np.sin(np.arange(self.dim) * math.pi + tick * 0.5)
        elif self.obstruction == "drift":
            # External drift pushes state away from target
            drift_vec = 0.055 * np.cos(np.arange(self.dim) * 0.7 + tick * 0.08)
            self.x += drift_vec
        elif self.obstruction == "lockout":
            # Hard clamp on half the coordinates blocks direct gradient descent
            self.x[3:] = 0.85 * self.x[3:] + 0.15 * self.target[3:] * 0.1
            self.damping[3:] = 2.0

    def step(self, tick: int, control_vec: np.ndarray | None = None, probe_amp: float = 0.0) -> Tuple[float, float]:
        dt = 0.08
        err = self.target - self.x
        laplacian = np.roll(self.x, 1) - 2.0 * self.x + np.roll(self.x, -1)
        u = np.zeros(self.dim, dtype=float)
        if control_vec is not None:
            u = np.clip(control_vec, -1.5, 1.5)
        if probe_amp != 0.0:
            probe = np.zeros(self.dim, dtype=float)
            probe[tick % self.dim] = probe_amp
            u = u + probe

        accel = 1.35 * err + self.coupling * laplacian - self.damping * self.v + u
        self.v = self.v + accel * dt
        self.x = self.x + self.v * dt
        self._apply_obstruction_physics(tick)
        cost = 0.02 + 0.015 * float(np.sum(u ** 2)) + 0.01 * abs(probe_amp)
        return self.residual(), cost

    def probe_delta_residual(self, tick: int, amp: float = 0.12) -> Tuple[float, float]:
        """Non-destructive-style bounded probe: measures delta residual and reverts state."""
        x_save, v_save, d_save, c_save = self.x.copy(), self.v.copy(), self.damping.copy(), self.coupling
        r0 = self.residual()
        r1, p_cost = self.step(tick, control_vec=None, probe_amp=amp)
        self.x, self.v, self.damping, self.coupling = x_save, v_save, d_save, c_save
        return r1 - r0, p_cost

    def apply_external_suggestion(self, suggestion_code: int, strength: float = 0.45) -> Tuple[bool, float]:
        """
        Return-channel incorporation on continuous substrate.
        Returns (accepted, incorporation_cost).
        """
        inc_cost = 0.04
        if self.ablate_mapping:
            # Ablated adapter has no correspondence mapping; applies generic small nudge
            self.x -= strength * 0.15 * (self.x - self.target)
            return True, inc_cost

        if suggestion_code == 0:  # unstick / release damping bottleneck
            self.damping[:] = 0.25
            self.v += 0.35 * (self.target - self.x)
        elif suggestion_code == 1:  # damp / stabilize oscillation
            self.damping[:] = 0.65
            self.v *= 0.35
        elif suggestion_code == 2:  # counter-drift / bias toward target
            self.x += strength * (self.target - self.x)
        elif suggestion_code == 3:  # unlock / redistribute across blocked dims
            self.damping[3:] = 0.25
            self.x[3:] += strength * 0.7 * (self.target[3:] - self.x[3:])
        else:
            return False, inc_cost

        # Reject if incorporation causes severe instability spike
        if not np.all(np.isfinite(self.x)) or np.linalg.norm(self.x) > 10.0:
            self.x = np.clip(self.x, -3.0, 3.0)
            return False, inc_cost + 0.05
        return True, inc_cost


class DiscreteConstraintSubstrate:
    """
    6-channel discrete flow/allocation state with capacity & gate constraints.
    Shares the exact same fixed target vector x_target and residual metric ||x - x_target||_2.
    """

    name = "discrete_constraint"
    QUANTUM = 0.15

    def __init__(self, seed: int, obstruction: str, mag_scale: float = 1.0, ablate_mapping: bool = False):
        self.rng = np.random.default_rng(seed + 1000)
        self.obstruction = obstruction
        self.mag_scale = mag_scale
        self.ablate_mapping = ablate_mapping
        self.dim = 6
        self.target = np.zeros(self.dim, dtype=float)
        self.x = np.zeros(self.dim, dtype=float)
        self.gate_open = np.ones(self.dim, dtype=bool)
        self.reset()

    def _quantize(self, arr: np.ndarray) -> np.ndarray:
        return np.round(arr / self.QUANTUM) * self.QUANTUM

    def reset(self) -> None:
        raw = self.rng.normal(0.0, 0.45, size=self.dim)
        norm = float(np.linalg.norm(raw - self.target)) + 1e-8
        scaled = (raw - self.target) * ((1.6 * self.mag_scale) / norm)
        self.x = self._quantize(scaled)
        self.gate_open = np.ones(self.dim, dtype=bool)

    def residual(self) -> float:
        return float(np.linalg.norm(self.x - self.target))

    def rich_state_summary(self) -> np.ndarray:
        return np.concatenate([self.x, self.gate_open.astype(float)])

    def _apply_obstruction_physics(self, tick: int) -> None:
        if self.obstruction == "stagnation":
            # Mid channels have zero net step capacity unless re-routed
            self.gate_open[2:4] = False
        elif self.obstruction == "oscillation":
            # Alternating over-shoot / flip-flop on paired channels
            if tick % 2 == 0:
                self.x[0:2] = self._quantize(self.x[0:2] + 0.30 * np.sign(-self.x[0:2] + 1e-6))
            else:
                self.x[0:2] = self._quantize(self.x[0:2] - 0.30 * np.sign(-self.x[0:2] + 1e-6))
        elif self.obstruction == "drift":
            if tick % 3 == 0:
                self.x = self._quantize(self.x + 0.15 * np.array([1, -1, 0, 1, -1, 0]))
        elif self.obstruction == "lockout":
            # Only one channel in [3,4,5] can move per tick
            active = 3 + (tick % 3)
            self.gate_open[3:] = False
            self.gate_open[active] = True

    def step(self, tick: int, discrete_moves: np.ndarray | None = None, probe_amp: float = 0.0) -> Tuple[float, float]:
        moves = np.zeros(self.dim, dtype=int)
        if discrete_moves is not None:
            moves = np.clip(np.round(discrete_moves).astype(int), -2, 2)
        if probe_amp != 0.0:
            idx = tick % self.dim
            moves[idx] += int(np.sign(probe_amp)) * max(1, int(round(abs(probe_amp) * 8)))

        delta = np.zeros(self.dim, dtype=float)
        for i in range(self.dim):
            if self.gate_open[i]:
                # Move toward target when sign matches error, quantized
                err_i = self.target[i] - self.x[i]
                step_i = moves[i] * self.QUANTUM
                if abs(err_i) > 0.05 and np.sign(moves[i]) == np.sign(err_i):
                    delta[i] = np.clip(step_i, -abs(err_i), abs(err_i))
                else:
                    delta[i] = step_i

        self.x = self._quantize(self.x + delta)
        self._apply_obstruction_physics(tick)
        cost = 0.02 + 0.015 * float(np.sum(np.abs(moves))) + 0.01 * abs(probe_amp)
        return self.residual(), cost

    def probe_delta_residual(self, tick: int, amp: float = 0.15) -> Tuple[float, float]:
        x_save, g_save = self.x.copy(), self.gate_open.copy()
        r0 = self.residual()
        r1, p_cost = self.step(tick, discrete_moves=None, probe_amp=amp)
        self.x, self.gate_open = x_save, g_save
        return r1 - r0, p_cost

    def apply_external_suggestion(self, suggestion_code: int, strength: float = 0.45) -> Tuple[bool, float]:
        inc_cost = 0.04
        if self.ablate_mapping:
            step = np.sign(self.target - self.x) * self.QUANTUM * 0.5
            self.x = self._quantize(self.x + step)
            return True, inc_cost

        if suggestion_code == 0:  # unstick: open gates & nudge stalled channels
            self.gate_open[:] = True
            self.x[2:4] = self._quantize(self.x[2:4] + 0.45 * (self.target[2:4] - self.x[2:4]))
        elif suggestion_code == 1:  # damp oscillation: average out parity flip
            self.x[0:2] = self._quantize(0.5 * (self.x[0:2] + self.target[0:2]))
        elif suggestion_code == 2:  # counter-drift: step toward target
            self.x = self._quantize(self.x + strength * (self.target - self.x))
        elif suggestion_code == 3:  # unlock constrained set
            self.gate_open[3:] = True
            self.x[3:] = self._quantize(self.x[3:] + strength * (self.target[3:] - self.x[3:]))
        else:
            return False, inc_cost

        if not np.all(np.isfinite(self.x)) or np.linalg.norm(self.x) > 10.0:
            self.x = np.clip(self.x, -3.0, 3.0)
            return False, inc_cost + 0.05
        return True, inc_cost


def build_packet(
    rung: str,
    residual_hist: List[float],
    probe_delta: float,
    rich_state: np.ndarray,
    rng: np.random.Generator,
) -> Tuple[Dict[str, object], int]:
    r_now = residual_hist[-1]
    if rung == "L0_none":
        return {"objective": "minimize_residual_to_zero"}, 8
    if rung == "L1_mag":
        return {"r_now": round(r_now, 4)}, 8
    if rung == "L2_temporal":
        win = np.array(residual_hist[-6:], dtype=float)
        slope = float((win[-1] - win[0]) / max(1, len(win) - 1))
        var = float(np.var(win))
        sign_changes = int(np.sum(np.diff(np.sign(np.diff(win))) != 0)) if len(win) >= 3 else 0
        return {"r_now": round(r_now, 4), "slope": round(slope, 4), "var": round(var, 4), "osc_count": sign_changes}, 24
    if rung == "L3_probe":
        return {"r_now": round(r_now, 4), "probe_delta": round(probe_delta, 4)}, 16
    if rung == "L4_temp_probe":
        win = np.array(residual_hist[-6:], dtype=float)
        slope = float((win[-1] - win[0]) / max(1, len(win) - 1))
        var = float(np.var(win))
        sign_changes = int(np.sum(np.diff(np.sign(np.diff(win))) != 0)) if len(win) >= 3 else 0
        return {
            "r_now": round(r_now, 4),
            "slope": round(slope, 4),
            "var": round(var, 4),
            "osc_count": sign_changes,
            "probe_delta": round(probe_delta, 4),
        }, 32
    if rung == "L5_rich_state":
        return {"rich_state": [round(float(v), 4) for v in rich_state]}, 96
    raise ValueError(f"Unknown rung: {rung}")


def infer_suggestion_code(packet: Dict[str, object], rung: str, rng: np.random.Generator) -> int:
    """
    Lightweight receiver heuristic mapping obstruction signatures to candidate intervention code:
      0: stagnation / unstick
      1: oscillation / damp
      2: drift / re-anchor
      3: lockout / unlock
    Note: L0/L1 lack dynamic signature, so they fall back to noisy guess.
    """
    if rung in ("L0_none", "L1_mag"):
        return int(rng.integers(0, 4))
    if rung == "L5_rich_state":
        st = np.asarray(packet.get("rich_state", []), dtype=float)
        if st.size >= 8:
            # High tail damping/lock indicator -> code 3; else code 0/2
            if float(np.mean(st[-2:])) > 1.0:
                return 3
        return int(rng.integers(0, 4))

    osc = int(packet.get("osc_count", 0))
    slope = float(packet.get("slope", 0.0))
    var = float(packet.get("var", 0.0))
    p_delta = float(packet.get("probe_delta", 0.0))

    if osc >= 2 or var > 0.04:
        return 1
    if slope > 0.015:
        return 2
    if abs(slope) < 0.005 and abs(p_delta) < 0.01:
        return 0
    return 3


def run_experiment_a(seeds: List[int], ticks: int) -> Dict[str, object]:
    """
    Experiment A: Residual geometry on magnitude-matched obstructions.
    Compares magnitude-only vs temporal+probe features for intervention selection on held-out seeds.
    """
    split = max(1, len(seeds) // 2)
    train_seeds, test_seeds = seeds[:split], seeds[split:]

    # Fit simple nearest-centroid prototypes in feature space on train_seeds
    def extract_feats(r_hist: List[float], p_delta: float, mode: str) -> np.ndarray:
        r_now = r_hist[-1]
        if mode == "mag_only":
            return np.array([r_now], dtype=float)
        win = np.array(r_hist[-6:], dtype=float)
        slope = float((win[-1] - win[0]) / max(1, len(win) - 1))
        var = float(np.var(win))
        osc = float(np.sum(np.diff(np.sign(np.diff(win))) != 0)) if len(win) >= 3 else 0.0
        if mode == "temporal_only":
            return np.array([r_now, slope, var, osc], dtype=float)
        return np.array([r_now, slope, var, osc, p_delta], dtype=float)

    best_code_for_obs = {"stagnation": 0, "oscillation": 1, "drift": 2, "lockout": 3}
    prototypes: Dict[str, Dict[str, np.ndarray]] = {
        m: {obs: [] for obs in OBSTRUCTION_TYPES} for m in ("mag_only", "temporal_only", "temp_probe")
    }

    for s in train_seeds:
        for obs in OBSTRUCTION_TYPES:
            sub = ContinuousOscillatorSubstrate(seed=s, obstruction=obs, mag_scale=1.0)
            r_hist = [sub.residual()]
            for t in range(1, 25):
                r, _ = sub.step(t, control_vec=0.25 * (sub.target - sub.x))
                r_hist.append(r)
            p_delta, _ = sub.probe_delta_residual(25, amp=0.12)
            for m in prototypes:
                prototypes[m][obs].append(extract_feats(r_hist, p_delta, m))

    means: Dict[str, Dict[str, np.ndarray]] = {
        m: {obs: np.mean(np.vstack(prototypes[m][obs]), axis=0) for obs in OBSTRUCTION_TYPES}
        for m in prototypes
    }

    # Evaluate intervention utility on held-out test_seeds
    results_by_mode: Dict[str, List[float]] = {m: [] for m in prototypes}
    confusion_pairs: List[Tuple[str, str]] = []

    for s in test_seeds:
        for obs in OBSTRUCTION_TYPES:
            for m in prototypes:
                sub = ContinuousOscillatorSubstrate(seed=s, obstruction=obs, mag_scale=1.0)
                r_hist = [sub.residual()]
                for t in range(1, 25):
                    r, _ = sub.step(t, control_vec=0.25 * (sub.target - sub.x))
                    r_hist.append(r)
                p_delta, p_cost = sub.probe_delta_residual(25, amp=0.12)
                feat = extract_feats(r_hist, p_delta, m)
                pred_obs = min(OBSTRUCTION_TYPES, key=lambda o: float(np.linalg.norm(feat - means[m][o])))
                if m == "temp_probe":
                    confusion_pairs.append((obs, pred_obs))

                r_before = sub.residual()
                _, inc_cost = sub.apply_external_suggestion(best_code_for_obs[pred_obs])
                for t in range(26, min(ticks, 60)):
                    sub.step(t, control_vec=0.25 * (sub.target - sub.x))
                r_after = sub.residual()
                net_reduction = (r_before - r_after) - (p_cost if m == "temp_probe" else 0.0) - inc_cost
                results_by_mode[m].append(net_reduction)

    # Non-uniqueness check: how often did temp_probe confuse distinct obstructions?
    non_unique_rate = float(np.mean([1.0 if true_o != pred_o else 0.0 for true_o, pred_o in confusion_pairs]))

    return {
        "mean_net_reduction_by_mode": {m: round(float(np.mean(vals)), 5) for m, vals in results_by_mode.items()},
        "temp_probe_regime_confusion_rate": round(non_unique_rate, 4),
    }


def run_single_trajectory(
    seed: int,
    obstruction: str,
    rung: str,
    control_mode: str,
    ticks: int,
    ablate_mapping: bool = False,
) -> Dict[str, float]:
    """
    Runs a joint two-substrate episode where ContinuousOscillatorSubstrate is primary
    and DiscreteConstraintSubstrate acts as helper when obstruction packets are provided.
    """
    rng = np.random.default_rng(seed + 42)
    source = ContinuousOscillatorSubstrate(seed=seed, obstruction=obstruction, mag_scale=1.0, ablate_mapping=ablate_mapping)
    helper = DiscreteConstraintSubstrate(seed=seed, obstruction=obstruction, mag_scale=1.0, ablate_mapping=ablate_mapping)

    ledger = CostLedger()
    r_init = source.residual()
    r_hist = [r_init]
    auc = r_init
    stale_packet: Dict[str, object] | None = None

    for t in range(1, ticks + 1):
        extra_steps = 1 if control_mode == "ctrl_source_extra_compute" else 0
        for _ in range(1 + extra_steps):
            u = 0.30 * (source.target - source.x)
            r_now, step_c = source.step(t, control_vec=u)
            ledger.native_step += step_c

        r_hist.append(r_now)
        auc += r_now

        # Periodic cross-substrate consultation every 15 ticks when enabled
        if control_mode in ("assisted", "ctrl_random_packet", "ctrl_stale_packet", "ctrl_wrong_obstruction", "ctrl_conventional_controller") and (t % 15 == 0):
            probe_delta = 0.0
            if rung in ("L3_probe", "L4_temp_probe"):
                probe_delta, p_cost = source.probe_delta_residual(t, amp=0.12)
                ledger.acquire += p_cost

            pkt, pkt_bytes = build_packet(rung, r_hist, probe_delta, source.rich_state_summary(), rng)
            ledger.add_packet_cost(rung, pkt_bytes)

            if control_mode == "ctrl_random_packet":
                code = int(rng.integers(0, 4))
            elif control_mode == "ctrl_stale_packet":
                if stale_packet is None:
                    stale_packet = pkt
                code = infer_suggestion_code(stale_packet, rung, rng)
            elif control_mode == "ctrl_wrong_obstruction":
                # Mismatched obstruction label injected into packet features
                wrong_obs = OBSTRUCTION_TYPES[(OBSTRUCTION_TYPES.index(obstruction) + 1) % len(OBSTRUCTION_TYPES)]
                wrong_code = {"stagnation": 0, "oscillation": 1, "drift": 2, "lockout": 3}[wrong_obs]
                code = wrong_code
            elif control_mode == "ctrl_conventional_controller":
                # Simple proportional-derivative-like scalar rule ignoring obstruction class
                code = 1 if r_now > r_hist[-2] else 2
            else:
                # Helper substrate evaluates candidate move
                _ = helper.step(t, discrete_moves=np.sign(helper.target - helper.x))
                code = infer_suggestion_code(pkt, rung, rng)

            _, inc_c = source.apply_external_suggestion(code)
            ledger.return_incorporate += inc_c

    r_final = source.residual()
    net_gain = (r_init - r_final) - ledger.total
    return {
        "r_init": round(r_init, 5),
        "r_final": round(r_final, 5),
        "residual_auc": round(auc / ticks, 5),
        "total_cost": round(ledger.total, 5),
        "net_objective_gain": round(net_gain, 5),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run THE LOOM OF TURNS — Obstruction Programme (obstruction-v0.1)")
    parser.add_argument("--seeds", type=int, default=16, help="Number of random seeds")
    parser.add_argument("--ticks", type=int, default=200, help="Ticks per episode")
    parser.add_argument("--output", type=str, default="results_obstruction.json", help="Output JSON path")
    args = parser.parse_args()

    seeds = list(range(100, 100 + args.seeds))

    # Experiment A: Residual Geometry
    exp_a = run_experiment_a(seeds=seeds, ticks=args.ticks)

    # Experiment B: Information-Sufficiency Ladder across obstructions
    exp_b: Dict[str, Dict[str, float]] = {}
    for rung in LADDER_RUNGS:
        metrics: List[Dict[str, float]] = []
        for s in seeds:
            for obs in OBSTRUCTION_TYPES:
                metrics.append(run_single_trajectory(s, obs, rung=rung, control_mode="assisted", ticks=args.ticks))
        exp_b[rung] = {
            k: round(float(np.mean([m[k] for m in metrics])), 5) for k in metrics[0]
        }

    # Experiment C: Complementary Dynamics vs Controls & Ablation (using L4_temp_probe)
    modes = [
        ("ctrl_source_only", False),
        ("ctrl_source_extra_compute", False),
        ("ctrl_random_packet", False),
        ("ctrl_stale_packet", False),
        ("ctrl_wrong_obstruction", False),
        ("ctrl_conventional_controller", False),
        ("assisted_L4", False),
        ("ablation_no_correspondence_L4", True),
    ]
    exp_c: Dict[str, Dict[str, float]] = {}
    for label, ablate in modes:
        mode_arg = "assisted" if label.startswith("assisted") or label.startswith("ablation") else label
        metrics = []
        for s in seeds:
            for obs in OBSTRUCTION_TYPES:
                metrics.append(
                    run_single_trajectory(
                        s, obs, rung="L4_temp_probe", control_mode=mode_arg, ticks=args.ticks, ablate_mapping=ablate
                    )
                )
        exp_c[label] = {
            k: round(float(np.mean([m[k] for m in metrics])), 5) for k in metrics[0]
        }

    report = {
        "programme": "THE LOOM OF TURNS — The Obstruction Programme (obstruction-v0.1)",
        "config": {"seeds": args.seeds, "ticks": args.ticks, "seed_range": [seeds[0], seeds[-1]]},
        "experiment_A_residual_geometry": exp_a,
        "experiment_B_information_ladder": exp_b,
        "experiment_C_complementary_vs_controls": exp_c,
    }

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
