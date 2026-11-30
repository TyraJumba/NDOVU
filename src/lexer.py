import re
from dataclasses import dataclass
from errors import NdovuError

KEYWORDS = {"WEKA", "ONYESHA", "KAMA", "LAKINI", "MWISHO", "RUDIA",
            "WAKATI", "NA", "AU", "SIO", "KWELI", "SIKWELI"}

# Order matters: the regex tries alternatives top to bottom,
# so "==" must come before "=" (longest match wins).
TOKEN_SPEC = [
    ("COMMENT",    r"\#[^\n]*"),
    ("NEWLINE",    r"\n"),
    ("SKIP",       r"[ \t\r]+"),
    ("NUMBER",     r"\d+(?:\.\d+)?"),
    ("STRING",     r'"[^"\n]*"'),
    ("IDENT",      r"[A-Za-z_][A-Za-z0-9_]*"),
    ("EQ",         r"=="),
    ("NEQ",        r"!="),
    ("LTE",        r"<="),
    ("GTE",        r">="),
    ("ASSIGN",     r"="),
    ("LT",         r"<"),
    ("GT",         r">"),
    ("PLUS",       r"\+"),
    ("MINUS",      r"-"),
    ("STAR",       r"\*"),
    ("SLASH",      r"/"),
    ("LPAREN",     r"\("),
    ("RPAREN",     r"\)"),
    ("BAD_STRING", r'"'),   # a quote that never closed
    ("MISMATCH",   r"."),   # anything else = illegal character
]
MASTER = re.compile("|".join(f"(?P<{n}>{p})" for n, p in TOKEN_SPEC))


@dataclass
class Token:
    type: str
    lexeme: str
    line: int
    col: int


def tokenize(source):
    tokens, line, line_start = [], 1, 0
    for m in MASTER.finditer(source):
        kind, text = m.lastgroup, m.group()
        col = m.start() - line_start + 1
        if kind == "NEWLINE":
            line += 1
            line_start = m.end()
        elif kind in ("SKIP", "COMMENT"):
            continue
        elif kind == "NUMBER":
            nxt = source[m.end():m.end() + 1]
            if nxt.isalpha() or nxt == "_":
                raise NdovuError("Lexical", f"Malformed number '{text}{nxt}'", line, col)
            tokens.append(Token("NUMBER", text, line, col))
        elif kind == "IDENT":
            tokens.append(Token(text if text in KEYWORDS else "IDENT", text, line, col))
        elif kind == "BAD_STRING":
            raise NdovuError("Lexical", "Unterminated string (missing closing quote)", line, col)
        elif kind == "MISMATCH":
            raise NdovuError("Lexical", f"Illegal character '{text}'", line, col)
        else:
            tokens.append(Token(kind, text, line, col))
    tokens.append(Token("EOF", "", line, len(source) - line_start + 1))
    return tokens


if __name__ == "__main__":
    import sys
    with open(sys.argv[1], encoding="utf-8") as f:
        src = f.read()
    try:
        for t in tokenize(src):
            print(f"{t.line}:{t.col:<4}{t.type:<12}{t.lexeme!r}")
    except NdovuError as e:
        print(e)
        sys.exit(1)