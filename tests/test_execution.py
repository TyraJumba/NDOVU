import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from main import run_source
from errors import NdovuError, SemanticErrors


def run(src):
    out = []
    run_source(src, out=out.append)
    return out


def failure(src):
    try:
        run_source(src, out=lambda s: None)
    except NdovuError as e:
        return e
    return None


class ExecutionTests(unittest.TestCase):
    def test_arithmetic_precedence(self):
        self.assertEqual(run("WEKA a = 2 + 3 * 4\nONYESHA a"), ["14"])

    def test_division_formatting(self):
        self.assertEqual(run("ONYESHA 10 / 4\nONYESHA 10 / 5"), ["2.5", "2"])

    def test_while_sum(self):
        src = "WEKA i = 1\nWEKA s = 0\nWAKATI i <= 5\n s = s + i\n i = i + 1\nMWISHO\nONYESHA s"
        self.assertEqual(run(src), ["15"])

    def test_repeat(self):
        self.assertEqual(run('RUDIA 2\n ONYESHA "x"\nMWISHO'), ["x", "x"])

    def test_sio_and_booleans(self):
        self.assertEqual(run("ONYESHA SIO KWELI\nONYESHA KWELI NA SIKWELI\nONYESHA KWELI AU SIKWELI"),
                         ["SIKWELI", "SIKWELI", "KWELI"])

    # ---- semantic errors ----
    def test_undeclared_variable(self):
        self.assertEqual(failure("ONYESHA mshahara").stage, "Semantic")

    def test_assign_before_declare(self):
        self.assertEqual(failure("x = 5").stage, "Semantic")

    def test_type_mismatch_on_assign(self):
        self.assertEqual(failure('WEKA a = 1\na = "x"').stage, "Semantic")

    def test_bad_operand_types(self):
        self.assertEqual(failure('ONYESHA "a" * 2').stage, "Semantic")

    def test_redeclaration(self):
        self.assertEqual(failure("WEKA a = 1\nWEKA a = 2").stage, "Semantic")

    def test_condition_must_be_bool(self):
        self.assertEqual(failure("KAMA 5\n ONYESHA 1\nMWISHO").stage, "Semantic")

    def test_block_scope(self):
        src = "KAMA KWELI\n WEKA ndani = 1\nMWISHO\nONYESHA ndani"
        self.assertEqual(failure(src).stage, "Semantic")

    def test_literal_division_by_zero(self):
        self.assertEqual(failure("ONYESHA 5 / 0").stage, "Semantic")

    def test_multiple_semantic_errors_reported(self):
        e = failure("ONYESHA a\nONYESHA b")
        self.assertIsInstance(e, SemanticErrors)
        self.assertEqual(len(e.errors), 2)

    # ---- runtime errors ----
    def test_runtime_division_by_zero(self):
        self.assertEqual(failure("WEKA a = 0\nONYESHA 10 / a").stage, "Runtime")

    def test_runtime_bad_repeat_count(self):
        self.assertEqual(failure("RUDIA 0 - 1\nMWISHO").stage, "Runtime")


if __name__ == "__main__":
    unittest.main()