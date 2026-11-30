from ast_nodes import *
from errors import NdovuError

CMP = {"LT": "<", "GT": ">", "LTE": "<=", "GTE": ">=", "EQ": "==", "NEQ": "!="}


class Parser:
    def __init__(self, tokens):
        self.tokens, self.i = tokens, 0

    # ---- helpers ----
    def peek(self):
        return self.tokens[self.i]

    def advance(self):
        tok = self.tokens[self.i]
        if tok.type != "EOF":
            self.i += 1
        return tok

    def describe(self, tok):
        return "end of file" if tok.type == "EOF" else f"'{tok.lexeme}'"

    def fail(self, message, tok=None):
        tok = tok or self.peek()
        raise NdovuError("Syntax", message, tok.line, tok.col)

    def expect(self, ttype, message):
        if self.peek().type != ttype:
            self.fail(f"{message} but found {self.describe(self.peek())}")
        return self.advance()

    # ---- program / statements ----
    def parse(self):
        return Program(self.block(("EOF",)))

    def block(self, stop):
        stmts = []
        while self.peek().type not in stop:
            stmts.append(self.statement())
        return stmts

    def statement(self):
        tok = self.peek()
        t = tok.type
        if t == "WEKA":
            self.advance()
            name = self.expect("IDENT", "Expected a variable name after WEKA")
            self.expect("ASSIGN", f"Expected '=' after variable name '{name.lexeme}'")
            return Declare(name.lexeme, self.expression(), tok.line, tok.col)
        if t == "IDENT":
            self.advance()
            self.expect("ASSIGN", f"Expected '=' after '{tok.lexeme}'")
            return Assign(tok.lexeme, self.expression(), tok.line, tok.col)
        if t == "ONYESHA":
            self.advance()
            return Show(self.expression(), tok.line, tok.col)
        if t == "KAMA":
            self.advance()
            cond = self.expression()
            then_body = self.block(("LAKINI", "MWISHO"))
            else_body = []
            if self.peek().type == "LAKINI":
                self.advance()
                else_body = self.block(("MWISHO",))
            self.expect("MWISHO", "Expected MWISHO to close KAMA")
            return If(cond, then_body, else_body, tok.line, tok.col)
        if t in ("RUDIA", "WAKATI"):
            self.advance()
            head = self.expression()
            body = self.block(("MWISHO",))
            self.expect("MWISHO", f"Expected MWISHO to close {t}")
            if t == "RUDIA":
                return Repeat(head, body, tok.line, tok.col)
            return While(head, body, tok.line, tok.col)
        if t == "EOF":
            self.fail("Unexpected end of program: a block is missing its MWISHO")
        self.fail(f"Unexpected {self.describe(tok)}; a statement must start with "
                  "WEKA, ONYESHA, KAMA, RUDIA, WAKATI or a variable name")

    # ---- expressions (lowest to highest precedence) ----
    def expression(self):
        return self.or_expr()

    def or_expr(self):
        left = self.and_expr()
        while self.peek().type == "AU":
            tok = self.advance()
            left = Binary("AU", left, self.and_expr(), tok.line, tok.col)
        return left

    def and_expr(self):
        left = self.not_expr()
        while self.peek().type == "NA":
            tok = self.advance()
            left = Binary("NA", left, self.not_expr(), tok.line, tok.col)
        return left

    def not_expr(self):
        if self.peek().type == "SIO":
            tok = self.advance()
            return Unary("SIO", self.not_expr(), tok.line, tok.col)
        return self.comparison()

    def comparison(self):
        left = self.additive()
        if self.peek().type in CMP:
            tok = self.advance()
            left = Binary(CMP[tok.type], left, self.additive(), tok.line, tok.col)
        return left

    def additive(self):
        left = self.term()
        while self.peek().type in ("PLUS", "MINUS"):
            tok = self.advance()
            left = Binary(tok.lexeme, left, self.term(), tok.line, tok.col)
        return left

    def term(self):
        left = self.factor()
        while self.peek().type in ("STAR", "SLASH"):
            tok = self.advance()
            left = Binary(tok.lexeme, left, self.factor(), tok.line, tok.col)
        return left

    def factor(self):
        tok = self.peek()
        t = tok.type
        if t == "NUMBER":
            self.advance()
            val = float(tok.lexeme) if "." in tok.lexeme else int(tok.lexeme)
            return Number(val, tok.line, tok.col)
        if t == "STRING":
            self.advance()
            return String(tok.lexeme[1:-1], tok.line, tok.col)
        if t in ("KWELI", "SIKWELI"):
            self.advance()
            return Bool(t == "KWELI", tok.line, tok.col)
        if t == "IDENT":
            self.advance()
            return Var(tok.lexeme, tok.line, tok.col)
        if t == "LPAREN":
            self.advance()
            inner = self.expression()
            self.expect("RPAREN", "Expected ')' to close the expression")
            return inner
        if t == "MINUS":
            self.advance()
            return Unary("-", self.factor(), tok.line, tok.col)
        self.fail(f"Expected an expression but found {self.describe(tok)}")


if __name__ == "__main__":
    import sys
    from lexer import tokenize
    with open(sys.argv[1], encoding="utf-8") as f:
        src = f.read()
    try:
        print(dump(Parser(tokenize(src)).parse()))
    except NdovuError as e:
        print(e)
        sys.exit(1)