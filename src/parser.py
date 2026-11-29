"""NDOVU parser (Week 4): recursive descent, tokens -> AST."""
from lexer import tokenize, LexError  # noqa: F401  (LexError re-exported)


class ParseError(Exception):
    """Syntax error with a Kiswahili message and an English meaning."""
    def __init__(self, line, sw, en):
        super().__init__(sw)
        self.sw = f"Kosa la sarufi (mstari {line}): {sw}"
        self.en = f"Syntax error (line {line}): {en}"
        self.line = line


# ---------------------------------------------------------------- AST nodes
class Program:
    def __init__(self, statements):
        self.statements = statements


class Declare:
    def __init__(self, name, value, line):
        self.name, self.value, self.line = name, value, line


class Assign:
    def __init__(self, name, value, line):
        self.name, self.value, self.line = name, value, line


class Output:
    def __init__(self, values, line):
        self.values, self.line = values, line


class If:
    def __init__(self, condition, then_body, else_body, line):
        self.condition, self.then_body, self.else_body, self.line = condition, then_body, else_body, line


class While:
    def __init__(self, condition, body, line):
        self.condition, self.body, self.line = condition, body, line


class Repeat:
    def __init__(self, count, body, line):
        self.count, self.body, self.line = count, body, line


class For:
    def __init__(self, var, start, end, body, line):
        self.var, self.start, self.end, self.body, self.line = var, start, end, body, line


class BinOp:
    def __init__(self, left, op, right, line):
        self.left, self.op, self.right, self.line = left, op, right, line


class UnaryOp:
    def __init__(self, op, operand, line):
        self.op, self.operand, self.line = op, operand, line


class Number:
    def __init__(self, value, line):
        self.value, self.line = value, line


class String:
    def __init__(self, value, line):
        self.value, self.line = value, line


class Boolean:
    def __init__(self, value, line):
        self.value, self.line = value, line      # "kweli" or "uongo"


class Var:
    def __init__(self, name, line):
        self.name, self.line = name, line


# ------------------------------------------------------------------- parser
def describe(tok):
    if tok.kind == "EOF":
        return "mwisho wa faili", "end of file"
    return f"'{tok.value}'", f"'{tok.value}'"


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # --- helpers ---
    @property
    def tok(self):
        return self.tokens[self.pos]

    def at(self, kind, value=None):
        t = self.tok
        return t.kind == kind and (value is None or t.value == value)

    def next_is(self, kind, offset=1):
        i = self.pos + offset
        return i < len(self.tokens) and self.tokens[i].kind == kind

    def take(self):
        t = self.tok
        self.pos += 1
        return t

    def expect(self, kind, value, what_sw, what_en):
        if not self.at(kind, value):
            sw_f, en_f = describe(self.tok)
            raise ParseError(self.tok.line,
                             f"nilitegemea {what_sw}, lakini nimepata {sw_f}.",
                             f"expected {what_en}, but found {en_f}.")
        return self.take()

    def at_end_of_block(self, stops):
        return self.tok.kind == "KW" and self.tok.value in stops

    # --- program & statements ---
    def parse_program(self):
        statements = []
        while not self.at("EOF"):
            statements.append(self.statement())
        return Program(statements)

    def block(self, stops, opener):
        body = []
        while not self.at_end_of_block(stops):
            if self.at("EOF"):
                raise ParseError(self.tok.line,
                                 f"'{opener}' haijafungwa: 'mwisho' haipo.",
                                 f"'{opener}' is not closed: 'mwisho' is missing.")
            body.append(self.statement())
        return body

    def statement(self):
        t = self.tok
        if t.kind == "KW":
            if t.value == "weka":
                self.take()
                name = self.expect("IDENT", None, "jina la kigeu baada ya 'weka'", "a variable name after 'weka'")
                self.expect("ASSIGN", None, "'='", "'='")
                return Declare(name.value, self.expr(), t.line)
            if t.value == "badilisha":
                self.take()
                name = self.expect("IDENT", None, "jina la kigeu baada ya 'badilisha'", "a variable name after 'badilisha'")
                self.expect("ASSIGN", None, "'='", "'='")
                return Assign(name.value, self.expr(), t.line)
            if t.value == "andika":
                self.take()
                values = [self.expr()]
                while self.at("COMMA"):
                    self.take()
                    values.append(self.expr())
                return Output(values, t.line)
            if t.value == "kama":
                self.take()
                cond = self.expr()
                self.expect("KW", "basi", "'basi' baada ya sharti", "'basi' after the condition")
                then_body = self.block(("vinginevyo", "mwisho"), "kama")
                else_body = None
                if self.at("KW", "vinginevyo"):
                    self.take()
                    else_body = self.block(("mwisho",), "kama")
                self.expect("KW", "mwisho", "'mwisho'", "'mwisho'")
                return If(cond, then_body, else_body, t.line)
            if t.value == "wakati":
                self.take()
                cond = self.expr()
                self.expect("KW", "basi", "'basi' baada ya sharti", "'basi' after the condition")
                body = self.block(("mwisho",), "wakati")
                self.expect("KW", "mwisho", "'mwisho'", "'mwisho'")
                return While(cond, body, t.line)
            if t.value == "rudia":
                self.take()
                count = self.expr()
                self.expect("KW", "mara", "'mara' baada ya idadi", "'mara' after the count")
                body = self.block(("mwisho",), "rudia")
                self.expect("KW", "mwisho", "'mwisho'", "'mwisho'")
                return Repeat(count, body, t.line)
            if t.value == "kwa":
                self.take()
                var = self.expect("IDENT", None, "jina la kigeu baada ya 'kwa'", "a variable name after 'kwa'")
                self.expect("KW", "kutoka", "'kutoka'", "'kutoka'")
                start = self.expr()
                self.expect("KW", "hadi", "'hadi'", "'hadi'")
                end = self.expr()
                self.expect("KW", "basi", "'basi'", "'basi'")
                body = self.block(("mwisho",), "kwa")
                self.expect("KW", "mwisho", "'mwisho'", "'mwisho'")
                return For(var.value, start, end, body, t.line)
        sw_f, en_f = describe(t)
        raise ParseError(t.line,
                         f"{sw_f} haiwezi kuanza amri. Tumia weka, badilisha, andika, kama, wakati, rudia au kwa.",
                         f"{en_f} cannot start a statement. Use weka, badilisha, andika, kama, wakati, rudia or kwa.")

    # --- expressions (lowest precedence first) ---
    def expr(self):
        return self.or_expr()

    def or_expr(self):
        node = self.and_expr()
        while self.at("KW", "au"):
            t = self.take()
            node = BinOp(node, "au", self.and_expr(), t.line)
        return node

    def and_expr(self):
        node = self.not_expr()
        while self.at("KW", "na"):
            t = self.take()
            node = BinOp(node, "na", self.not_expr(), t.line)
        return node

    def not_expr(self):
        if self.at("KW", "si"):
            t = self.take()
            return UnaryOp("si", self.not_expr(), t.line)
        return self.compare()

    def compare(self):
        node = self.add()
        while self.at("OP") and self.tok.value in (">", "<", ">=", "<=", "==", "!="):
            t = self.take()
            node = BinOp(node, t.value, self.add(), t.line)
        return node

    def add(self):
        node = self.mul()
        while self.at("OP") and self.tok.value in ("+", "-"):
            t = self.take()
            node = BinOp(node, t.value, self.mul(), t.line)
        return node

    def mul(self):
        node = self.unary()
        while self.at("OP") and self.tok.value in ("*", "/"):
            t = self.take()
            node = BinOp(node, t.value, self.unary(), t.line)
        return node

    def unary(self):
        if self.at("OP", "-"):
            t = self.take()
            return UnaryOp("-", self.unary(), t.line)
        return self.primary()

    def number_words(self):
        """kumi na tano = 15, ishirini = 20, mia mbili na hamsini = 250."""
        total = 0
        while True:
            w = self.take().value
            if w in (100, 1000) and self.at("NUMWORD") and self.tok.value < 100:
                w *= self.take().value
            total += w
            if self.at("KW", "na") and self.next_is("NUMWORD"):
                self.take()
                continue
            return total

    def primary(self):
        t = self.tok
        if t.kind == "NUMBER":
            self.take()
            return Number(t.value, t.line)
        if t.kind == "NUMWORD":
            return Number(self.number_words(), t.line)
        if t.kind == "STRING":
            self.take()
            return String(t.value, t.line)
        if t.kind == "BOOL":
            self.take()
            return Boolean(t.value, t.line)
        if t.kind == "IDENT":
            self.take()
            return Var(t.value, t.line)
        if t.kind == "LPAREN":
            self.take()
            node = self.expr()
            self.expect("RPAREN", None, "')'", "')'")
            return node
        sw_f, en_f = describe(t)
        raise ParseError(t.line,
                         f"nilitegemea thamani au kigeu, lakini nimepata {sw_f}.",
                         f"expected a value or variable, but found {en_f}.")


def parse(source):
    return Parser(tokenize(source)).parse_program()


# ------------------------------------------------------------ AST printing
def format_ast(node, depth=0):
    """Return the AST as a list of indented text lines."""
    pad = "  " * depth
    name = type(node).__name__
    if isinstance(node, Program):
        out = [pad + "Program"]
        for s in node.statements:
            out += format_ast(s, depth + 1)
        return out
    if isinstance(node, (Declare, Assign)):
        return [pad + f"{name} {node.name}"] + format_ast(node.value, depth + 1)
    if isinstance(node, Output):
        out = [pad + "Output"]
        for v in node.values:
            out += format_ast(v, depth + 1)
        return out
    if isinstance(node, If):
        out = [pad + "If", pad + "  Condition:"] + format_ast(node.condition, depth + 2)
        out.append(pad + "  Then:")
        for s in node.then_body:
            out += format_ast(s, depth + 2)
        if node.else_body is not None:
            out.append(pad + "  Else:")
            for s in node.else_body:
                out += format_ast(s, depth + 2)
        return out
    if isinstance(node, While):
        out = [pad + "While", pad + "  Condition:"] + format_ast(node.condition, depth + 2)
        out.append(pad + "  Body:")
        for s in node.body:
            out += format_ast(s, depth + 2)
        return out
    if isinstance(node, Repeat):
        out = [pad + "Repeat", pad + "  Count:"] + format_ast(node.count, depth + 2)
        out.append(pad + "  Body:")
        for s in node.body:
            out += format_ast(s, depth + 2)
        return out
    if isinstance(node, For):
        out = [pad + f"For {node.var}", pad + "  From:"] + format_ast(node.start, depth + 2)
        out += [pad + "  To:"] + format_ast(node.end, depth + 2)
        out.append(pad + "  Body:")
        for s in node.body:
            out += format_ast(s, depth + 2)
        return out
    if isinstance(node, BinOp):
        return [pad + f"BinOp ({node.op})"] + format_ast(node.left, depth + 1) + format_ast(node.right, depth + 1)
    if isinstance(node, UnaryOp):
        return [pad + f"UnaryOp ({node.op})"] + format_ast(node.operand, depth + 1)
    if isinstance(node, (Number, String, Boolean)):
        return [pad + f"{name}({node.value!r})"]
    if isinstance(node, Var):
        return [pad + f"Var({node.name})"]
    return [pad + name]