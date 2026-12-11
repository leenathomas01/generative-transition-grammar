"""Structural negative controls for Gemini's unmodified obstruction draft.
Run: python experiments/obstruction-v0.1/test_structural_controls.py
Added by ChatGPT; not executed in the archiving session.
"""
import unittest
from unittest.mock import patch
import run_obstruction as loom


class StructuralControls(unittest.TestCase):
    def test_helper_deletion_invariance(self):
        for seed in (100, 101):
            for obs in loom.OBSTRUCTION_TYPES:
                for rung in loom.LADDER_RUNGS:
                    with self.subTest(seed=seed, obstruction=obs, rung=rung):
                        args = dict(seed=seed, obstruction=obs, rung=rung,
                                    control_mode="assisted", ticks=60)
                        expected = loom.run_single_trajectory(**args)
                        with patch.object(loom.DiscreteConstraintSubstrate, "step",
                                          return_value=(float("nan"), float("inf"))) as step:
                            observed = loom.run_single_trajectory(**args)
                            self.assertEqual(step.call_count, 4)
                        self.assertEqual(expected, observed)

    def test_magnitude_is_ignored(self):
        # Same return RNG, different magnitude, same chosen codes.
        import numpy as np
        a = np.random.default_rng(10)
        b = np.random.default_rng(10)
        for _ in range(50):
            self.assertEqual(
                loom.infer_suggestion_code({"r_now": 0.01}, "L1_mag", a),
                loom.infer_suggestion_code({"r_now": 99.0}, "L1_mag", b),
            )


if __name__ == "__main__":
    unittest.main()
