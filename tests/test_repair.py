import subprocess
import unittest
from scripts.repair_loop import loop


class Repair(unittest.TestCase):
    def test_fix_then_rerun(self):
        results = iter([1, 0])
        prompts = []

        def repair(prompt):
            prompts.append(prompt)
            return 0

        self.assertEqual(
            loop(
                lambda: subprocess.CompletedProcess(
                    [], next(results), "example failure"
                ),
                repair,
                2,
            ),
            0,
        )
        self.assertEqual(len(prompts), 1)
        self.assertIn("example failure", prompts[0])

    def test_stops_after_budget(self):
        prompts = []

        def repair(prompt):
            prompts.append(prompt)
            return 0

        self.assertEqual(
            loop(lambda: subprocess.CompletedProcess([], 1, "fixture"), repair, 2), 1
        )
        self.assertEqual(len(prompts), 2)
