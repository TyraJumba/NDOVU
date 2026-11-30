"""
NDOVU step-by-step walkthrough (Weeks 2 to 5).

Shows what each stage built in the project does to ONE program, in the same
order as the weekly work.   python src/walkthrough.py examples/valid/07_maneno_ya_namba.ndovu
Add --no-pause to print every step without waiting for Enter.
"""
import sys

from lexer import tokenize, format_tokens, LexError
from parser import Parser, format_ast, ParseError
from semantic import Checker, SemanticError
from interpreter import Interpreter, RuntimeErr, show

LINE = "=" * 64


def step(number, week, title, idea):
    print(f"\n{LINE}\nSTEP {number}  (Week {week}): {title}\n{LINE}\n{idea}\n")


def pause(wait):
    if wait and sys.stdin.isatty():
        input("\n[Press Enter for the next step] ")


def stop(number, week, name, error):
    print(error.sw)
    print(error.en)
    print(f"\nStopped at Step {number} (Week {week}): the {name} rejected this program,")
    print("so the steps after it do not run.")
    sys.exit(1)


def main(path, wait=True):
    try:
        with open(path, encoding="utf-8") as f:
            source = f.read()
    except OSError:
        print(f"Faili '{path}' haipatikani.")
        print(f"The file '{path}' could not be opened.")
        sys.exit(2)

    print(f"{LINE}\nNDOVU walkthrough: {path}\n{LINE}")
    print("The program, as plain characters:\n")
    for number, text in enumerate(source.splitlines(), 1):
        print(f"  {number:>2} | {text}")
    pause(wait)

    # ---- Week 2: lexer ----
    step(1, 2, "Lexer", "Characters -> lexemes -> tokens. The lexer groups the characters\n"
         "and gives each group a token type.")
    try:
        tokens = tokenize(source)
    except LexError as e:
        stop(1, 2, "lexer", e)
    print(format_tokens(tokens))
    print(f"\n{len(tokens) - 1} tokens, plus EOF to mark the end.")
    pause(wait)

    # ---- Week 3: parser ----
    step(2, 3, "Parser", "Tokens -> AST. The parser checks the tokens against the grammar\n"
         "and builds a tree that shows the structure of the program.")
    try:
        tree = Parser(tokens).parse_program()
    except ParseError as e:
        stop(2, 3, "parser", e)
    print("\n".join(format_ast(tree)))
    pause(wait)

    # ---- Week 4: semantic checks ----
    step(3, 4, "Semantic checks", "The checker walks the AST. It makes sure every variable is declared\n"
         "and that the types fit, before anything runs.")
    checker = Checker()
    try:
        checker.check(tree)
    except SemanticError as e:
        stop(3, 4, "semantic checker", e)
    if checker.declared:
        print(f"{'Variable':<14}{'Type':<10}Line")
        for name, tp, line in checker.declared:
            print(f"{name:<14}{tp:<10}{line}")
    else:
        print("This program declares no variables.")
    print("\nAll checks passed.")
    pause(wait)

    # ---- Week 4: interpreter ----
    step(4, 4, "Interpreter", "The interpreter walks the same AST, stores values in variables\n"
         "and produces the output.")
    print("Program output:")
    interpreter = Interpreter(lambda text: print("  " + text))
    try:
        interpreter.run(tree)
    except RuntimeErr as e:
        print()
        stop(4, 4, "interpreter", e)
    if interpreter.scopes[0]:
        print("\nVariables after the run:")
        for name, value in interpreter.scopes[0].items():
            print(f"  {name} = {show(value)}")
    pause(wait)

    # ---- Week 5: integration ----
    step(5, 5, "Integration", "main.py joins all four stages into one command, so the program\n"
         "above runs from start to finish with:")
    print(f"  python src/main.py {path}")
    print("\nDone: characters -> tokens -> AST -> checked -> executed.")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print("Usage: python src/walkthrough.py <file.ndovu> [--no-pause]")
        sys.exit(2)
    main(args[0], wait="--no-pause" not in sys.argv)
