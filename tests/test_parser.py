import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from lexer import tokenize
from parser import Parser
from ast_nodes import *
from errors import NdovuError


def parse(src):
    return Parser(tokenize(src)).parse()


def syntax_error(src):
    with_ctx = unittest.TestCase().assertRaises(NdovuError)
    with with_ctx as cm:
        parse(src)
    assert cm.exception.stage == "Syntax"
    return cm.exception.message


class ParserTests(unittest.TestCase):
    def test_declaration_and_output(self):
        tree = parse('WEKA x = 5\nONYESHA x')
        self.assertIsInstance(tree.body[0], Declare)
        self.assertIsInstance(tree.body[1], Show)

    def test_precedence(self):
        show = parse("ONYESHA 1 + 2 * 3").body[0]
        self.assertEqual(show.value.op, "+")
        self.assertEqual(show.value.right.op, "*")

    def test_if_else(self):
        node = parse("KAMA KWELI\n ONYESHA 1\nLAKINI\n ONYESHA 2\n ONYESHA 3\nMWISHO").body[0]
        self.assertEqual((len(node.then_body), len(node.else_body)), (1, 2))

    def test_loops(self):
        self.assertIsInstance(parse("RUDIA 2\nMWISHO").body[0], Repeat)
        self.assertIsInstance(parse("WAKATI KWELI\nMWISHO").body[0], While)

    def test_missing_assign(self):
        self.assertIn("Expected '='", syntax_error("WEKA umri 20"))

    def test_missing_end(self):
        self.assertIn("missing its MWISHO", syntax_error("KAMA KWELI\n ONYESHA 1"))

    def test_stray_end(self):
        self.assertIn("Unexpected 'MWISHO'", syntax_error("MWISHO"))

    def test_stray_else(self):
        self.assertIn("Unexpected 'LAKINI'", syntax_error("LAKINI"))

    def test_missing_expression(self):
        self.assertIn("Expected an expression", syntax_error("WEKA x ="))

    def test_unclosed_paren(self):
        self.assertIn("Expected ')'", syntax_error("ONYESHA (1 + 2"))


if __name__ == "__main__":
    unittest.main()