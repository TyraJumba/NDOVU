"""
NDOVU playground engine (Week 5 add-on).

Runs the same four stages as main.py (lexer, parser, semantic checker,
interpreter) but returns everything as one dictionary, so a web page can show
each stage.  The web server in server.py uses this; so do the tests.
"""
from lexer import tokenize, LexError
from parser import Parser, format_ast, ParseError
from semantic import Checker, SemanticError
from interpreter import Interpreter, RuntimeErr, show

STAGES = ("lexer", "parser", "semantic", "interpreter")
MAX_OUTPUT_LINES = 1000


def run_pipeline(source, max_steps=100_000):
    """Run an NDOVU program and describe what every stage did."""
    result = {
        "ok": False,
        "stages": {name: "skipped" for name in STAGES},   # ok / error / skipped
        "tokens": [],
        "ast": "",
        "symbols": [],        # variables found by the semantic checker
        "variables": [],      # values of the variables after the run
        "output": [],
        "truncated": False,
        "error": None,
    }
    lines = []

    def out(text):
        if len(lines) < MAX_OUTPUT_LINES:
            lines.append(text)
        else:
            result["truncated"] = True

    stage = "lexer"
    interpreter = None
    try:
        tokens = tokenize(source)
        result["tokens"] = [{"line": t.line, "col": t.col, "type": t.type,
                             "lexeme": t.lexeme, "value": t.value} for t in tokens]
        result["stages"]["lexer"] = "ok"

        stage = "parser"
        tree = Parser(tokens).parse_program()
        result["ast"] = "\n".join(format_ast(tree))
        result["stages"]["parser"] = "ok"

        stage = "semantic"
        checker = Checker()
        checker.check(tree)
        result["symbols"] = [{"name": n, "type": t, "line": ln} for n, t, ln in checker.declared]
        result["stages"]["semantic"] = "ok"

        stage = "interpreter"
        interpreter = Interpreter(out, max_steps)
        interpreter.run(tree)
        result["stages"]["interpreter"] = "ok"
        result["ok"] = True
    except (LexError, ParseError, SemanticError, RuntimeErr) as e:
        result["stages"][stage] = "error"
        result["error"] = {"stage": stage, "sw": e.sw, "en": e.en, "line": e.line,
                           "col": getattr(e, "col", None)}
    except RecursionError:
        result["stages"][stage] = "error"
        result["error"] = {"stage": stage,
                           "sw": "Kosa: programu ina viwango vingi mno vilivyoingiliana.",
                           "en": "Error: the program is nested too deeply.",
                           "line": None, "col": None}

    if interpreter is not None and interpreter.scopes:
        result["variables"] = [{"name": k, "value": show(v)}
                               for k, v in interpreter.scopes[0].items()]
    result["output"] = lines
    return result
