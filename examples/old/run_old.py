import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer import Lexer, LexerError
from parser import Parser, NdovuSyntaxError
from interpreter import Interpreter, NdovuRuntimeError


DEMO_PROGRAM = """
WEKA jina = "Ndovu"
WEKA alama = 85

ONYESHA "Karibu " + jina

KAMA alama >= 50
    ONYESHA "Umefaulu"
LAKINI
    ONYESHA "Jaribu tena"
MWISHO

WEKA hesabu = 1
WAKATI hesabu <= 3
    ONYESHA hesabu
    hesabu = hesabu + 1
MWISHO

RUDIA 2
    ONYESHA "Inafanya kazi"
MWISHO
"""


def run_source(source, show_ast=False):
    tokens = Lexer(source).make_tokens()
    ast = Parser(tokens).parse()
    if show_ast:
        print("=== AST ===")
        print(ast.tree())
        print("=== OUTPUT ===")
    Interpreter().interpret(ast)


def main():
    parser = argparse.ArgumentParser(description="Ndovu Language Runner")
    parser.add_argument("file", nargs="?", help="Path to a .ndovu source file")
    parser.add_argument("--demo", action="store_true", help="Run the built-in Ndovu demo program")
    parser.add_argument("--ast", action="store_true", help="Print the AST before executing")
    args = parser.parse_args()

    try:
        if args.file:
            with open(args.file, "r", encoding="utf-8-sig") as f:
                source = f.read()
            run_source(source, show_ast=args.ast)
        else:
            run_source(DEMO_PROGRAM, show_ast=args.ast or args.demo)
    except (LexerError, NdovuSyntaxError, NdovuRuntimeError) as err:
        print(err, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()