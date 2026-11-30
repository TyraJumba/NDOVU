import argparse
import sys
from lexer import tokenize
from parser import Parser
from ast_nodes import dump
from semantic import SemanticAnalyzer
from interpreter import Interpreter
from errors import NdovuError, SemanticErrors


def run_source(source, show_tokens=False, show_ast=False, out=print):
    tokens = tokenize(source)                    # 1. characters -> tokens
    if show_tokens:
        print(f"{'LINE':<6}{'COL':<6}{'TOKEN':<12}LEXEME")
        for t in tokens:
            print(f"{t.line:<6}{t.col:<6}{t.type:<12}{t.lexeme}")
    tree = Parser(tokens).parse()                # 2. tokens -> AST
    if show_ast:
        print(dump(tree))
    errors = SemanticAnalyzer().analyze(tree)    # 3. semantic checks
    if errors:
        raise SemanticErrors(errors)
    Interpreter(out).run(tree)                   # 4. execution


def main():
    ap = argparse.ArgumentParser(description="NDOVU language interpreter")
    ap.add_argument("file")
    ap.add_argument("--tokens", action="store_true", help="show token stream")
    ap.add_argument("--ast", action="store_true", help="show the AST")
    args = ap.parse_args()
    with open(args.file, encoding="utf-8-sig") as f:
        source = f.read()
    try:
        run_source(source, args.tokens, args.ast)
    except NdovuError as e:
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main()