import glob
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from main import run_source
from errors import NdovuError

VALID = {
    "01_variables.kis": ["14", "6", "40", "2.5", "28"],
    "02_conditional.kis": ["PASS"],
    "03_repeat.kis": ["Habari!"] * 3,
    "04_while.kis": ["Jumla ni", "15"],
    "05_strings_logic.kis": ["Habari Amani", "Karibu, mtu mzima"],
    "06_sio.kis": ["Haijaisha"],
}


class ExampleTests(unittest.TestCase):
    def test_valid_programs(self):
        for name, expected in VALID.items():
            with self.subTest(name):
                path = os.path.join(ROOT, "examples", "valid", name)
                with open(path, encoding="utf-8") as f:
                    out = []
                    run_source(f.read(), out=out.append)
                self.assertEqual(out, expected)

    def test_invalid_programs(self):
        pattern = os.path.join(ROOT, "examples", "invalid", "*.kis")
        for path in sorted(glob.glob(pattern)):
            with open(path, encoding="utf-8") as f:
                src = f.read()
            expected = src.splitlines()[0].split(":")[1].strip()
            with self.subTest(os.path.basename(path)):
                with self.assertRaises(NdovuError) as cm:
                    run_source(src, out=lambda s: None)
                self.assertEqual(cm.exception.stage, expected)


if __name__ == "__main__":
    unittest.main()