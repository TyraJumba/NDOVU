"""Tests for the step-by-step walkthrough (Week 5 add-on)."""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "src", "walkthrough.py")


def walk(*args):
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True,
                          text=True, encoding="utf-8")


def example(folder, name):
    return os.path.join(ROOT, "examples", folder, name + ".ndovu")


class Walkthrough(unittest.TestCase):
    def test_valid_program_shows_every_step_in_week_order(self):
        r = walk(example("valid", "07_maneno_ya_namba"), "--no-pause")
        self.assertEqual(r.returncode, 0)
        text = r.stdout
        positions = [text.index(f"STEP {n}") for n in range(1, 6)]
        self.assertEqual(positions, sorted(positions))
        for week in ("Week 2", "Week 3", "Week 4", "Week 5"):
            self.assertIn(week, text)

    def test_valid_program_shows_tokens_ast_variables_and_output(self):
        text = walk(example("valid", "07_maneno_ya_namba"), "--no-pause").stdout
        self.assertIn("NUMBER_WORD", text)
        self.assertIn("Declare umri", text)
        self.assertIn("umri", text.split("STEP 3")[1].split("STEP 4")[0])
        self.assertIn("Jumla: 36", text)
        self.assertIn("umri = 15", text)

    def test_each_invalid_stage_stops_at_the_right_step(self):
        cases = [("lexical_01_herufi_haramu", 1, 2), ("syntax_01_hakuna_sawa", 2, 3),
                 ("semantic_01_kigeu_hakijatangazwa", 3, 4), ("runtime_01_gawanya_sifuri", 4, 4)]
        for name, step, week in cases:
            with self.subTest(program=name):
                r = walk(example("invalid", name), "--no-pause")
                self.assertEqual(r.returncode, 1)
                self.assertIn(f"Stopped at Step {step} (Week {week})", r.stdout)
                self.assertNotIn(f"STEP {step + 1}", r.stdout)

    def test_all_valid_examples_complete(self):
        folder = os.path.join(ROOT, "examples", "valid")
        for name in sorted(os.listdir(folder)):
            with self.subTest(program=name):
                self.assertEqual(walk(os.path.join(folder, name), "--no-pause").returncode, 0)

    def test_usage_and_missing_file(self):
        self.assertEqual(walk().returncode, 2)
        r = walk("hakuna_faili.ndovu")
        self.assertEqual(r.returncode, 2)
        self.assertIn("haipatikani", r.stdout)


if __name__ == "__main__":
    unittest.main()
