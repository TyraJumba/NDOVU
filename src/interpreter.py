from ast_nodes import *
from errors import NdovuError

MAX_LOOP = 100_000


def stringify(v):
    if isinstance(v, bool):
        return "KWELI" if v else "SIKWELI"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


class Interpreter:
    def __init__(self, out=print):
        self.out, self.scopes = out, [{}]

    def run(self, program):
        self.block(program.body, new_scope=False)

    def block(self, stmts, new_scope=True):
        if new_scope:
            self.scopes.append({})
        try:
            for s in stmts:
                self.exec(s)
        finally:
            if new_scope:
                self.scopes.pop()

    def lookup(self, name, node):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise NdovuError("Runtime", f"Variable '{name}' has no value", node.line, node.col)

    def assign(self, name, value):
        for scope in reversed(self.scopes):
            if name in scope:
                scope[name] = value
                return

    def exec(self, s):
        if isinstance(s, Declare):
            self.scopes[-1][s.name] = self.eval(s.value)
        elif isinstance(s, Assign):
            self.assign(s.name, self.eval(s.value))
        elif isinstance(s, Show):
            self.out(stringify(self.eval(s.value)))
        elif isinstance(s, If):
            self.block(s.then_body if self.eval(s.cond) else s.else_body)
        elif isinstance(s, Repeat):
            n = self.eval(s.count)
            if n < 0 or int(n) != n:
                raise NdovuError("Runtime", "RUDIA count must be a non-negative whole number", s.line, s.col)
            for _ in range(int(n)):
                self.block(s.body)
        elif isinstance(s, While):
            count = 0
            while self.eval(s.cond):
                count += 1
                if count > MAX_LOOP:
                    raise NdovuError("Runtime", "Loop ran too many times (possible infinite loop)", s.line, s.col)
                self.block(s.body)

    def eval(self, n):
        if isinstance(n, (Number, String, Bool)):
            return n.value
        if isinstance(n, Var):
            return self.lookup(n.name, n)
        if isinstance(n, Unary):
            v = self.eval(n.operand)
            return (not v) if n.op == "SIO" else -v
        op = n.op
        if op == "NA":
            return self.eval(n.left) and self.eval(n.right)   # short-circuit
        if op == "AU":
            return self.eval(n.left) or self.eval(n.right)
        l, r = self.eval(n.left), self.eval(n.right)
        if op == "+":  return l + r
        if op == "-":  return l - r
        if op == "*":  return l * r
        if op == "/":
            if r == 0:
                raise NdovuError("Runtime", "Division by zero", n.line, n.col)
            return l / r
        if op == "<":  return l < r
        if op == ">":  return l > r
        if op == "<=": return l <= r
        if op == ">=": return l >= r
        if op == "==": return l == r
        if op == "!=": return l != r