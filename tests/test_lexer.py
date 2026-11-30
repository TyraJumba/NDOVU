import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from lexer import tokenize
from errors import NdovuError


def types(src):
    return [t.type for t in tokenize(src)]


class LexerTests(unittest.TestCase):
    def test_keywords(self):
        self.assertEqual(types("WEKA KAMA LAKINI MWISHO"),
                         ["WEKA", "KAMA", "LAKINI", "MWISHO", "EOF"])

    def test_identifier_is_not_keyword(self):
        self.assertEqual(types("wekaa WEKAA"), ["IDENT", "IDENT", "EOF"])

    def test_longest_match(self):
        self.assertEqual(types("a >= 1 == 2"),
                         ["IDENT", "GTE", "NUMBER", "EQ", "NUMBER", "EOF"])

    def test_number_and_string_lexemes(self):
        self.assertEqual(tokenize("3.14")[0].lexeme, "3.14")
        tok = tokenize('"Habari"')[0]
        self.assertEqual((tok.type, tok.lexeme), ("STRING", '"Habari"'))

    def test_comments_ignored(self):
        self.assertEqual(types("# maelezo\nWEKA"), ["WEKA", "EOF"])

    def test_line_and_column(self):
        tok = tokenize("WEKA\n  x")[1]
        self.assertEqual((tok.line, tok.col), (2, 3))

    def test_illegal_character(self):
        with self.assertRaises(NdovuError) as cm:
            tokenize("WEKA\nONYESHA @")
        e = cm.exception
        self.assertEqual((e.stage, e.line, e.col), ("Lexical", 2, 9))

    def test_unterminated_string(self):
        with self.assertRaises(NdovuError) as cm:
            tokenize('ONYESHA "Habari')
        self.assertEqual(cm.exception.stage, "Lexical")

    def test_malformed_number(self):
        with self.assertRaises(NdovuError):
            tokenize("WEKA x = 12abc")


if __name__ == "__main__":
    unittest.main()