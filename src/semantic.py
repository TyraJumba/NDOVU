from ast_nodes import *
from errors import NdovuError


class SemanticAnalyzer:
    def analyze(self, program):
        self.scopes, self.errors = [{}], []
        self.block(program.body, new_scope=False)
        return self.errors

    def err(self, msg, node):
        self.errors.append(NdovuError("Semantic", msg, node.line, node.col))

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return True, scope[name]
        return False, None

    def need(self, t, expected, node, what):
        if t is not None and t != expected:
            self.err(f"{what} must be {expected}, but found {t}", node)

    def block(self, stmts, new_scope=True):
        if new_scope:
            self.scopes.append({})
        for s in stmts:
            self.stmt(s)
        if new_scope:
            self.scopes.pop()

    def stmt(self, s):
        if isinstance(s, Declare):
            t = self.expr(s.value)          # evaluate first: WEKA x = x is an error
            if s.name in self.scopes[-1]:
                self.err(f"Variable '{s.name}' is already declared in this scope", s)
            else:
                self.scopes[-1][s.name] = t
        elif isinstance(s, Assign):
            found, declared = self.lookup(s.name)
            t = self.expr(s.value)
            if not found:
                self.err(f"Variable '{s.name}' assigned before declaration "
                         f"(use WEKA {s.name} = ...)", s)
            elif t and declared and t != declared:
                self.err(f"Cannot assign {t} to variable '{s.name}' of type {declared}", s)
        elif isinstance(s, Show):
            self.expr(s.value)
        elif isinstance(s, If):
            self.need(self.expr(s.cond), "bool", s, "KAMA condition")
            self.block(s.then_body)
            self.block(s.else_body)
        elif isinstance(s, Repeat):
            self.need(self.expr(s.count), "number", s, "RUDIA count")
            self.block(s.body)
        elif isinstance(s, While):
            self.need(self.expr(s.cond), "bool", s, "WAKATI condition")
            self.block(s.body)

    def expr(self, n):
        if isinstance(n, Number): return "number"
        if isinstance(n, String): return "string"
        if isinstance(n, Bool):   return "bool"
        if isinstance(n, Var):
            found, t = self.lookup(n.name)
            if not found:
                self.err(f"Variable '{n.name}' used before declaration", n)
                return None
            return t
        if isinstance(n, Unary):
            t = self.expr(n.operand)
            if n.op == "SIO":
                self.need(t, "bool", n, "Operand of SIO")
                return "bool"
            self.need(t, "number", n, "Operand of '-'")
            return "number"
        if isinstance(n, Binary):
            l, r, op = self.expr(n.left), self.expr(n.right), n.op
            if op in ("NA", "AU"):
                self.need(l, "bool", n, f"Left side of {op}")
                self.need(r, "bool", n, f"Right side of {op}")
                return "bool"
            if op in ("<", ">", "<=", ">="):
                self.need(l, "number", n, f"Left side of '{op}'")
                self.need(r, "number", n, f"Right side of '{op}'")
                return "bool"
            if op in ("==", "!="):
                if l and r and l != r:
                    self.err(f"Cannot compare {l} with {r}", n)
                return "bool"
            if op == "+":
                if l is None or r is None:
                    return l or r
                if l == r and l in ("number", "string"):
                    return l
                self.err(f"Cannot add {l} and {r}", n)
                return None
            # - * /
            self.need(l, "number", n, f"Left side of '{op}'")
            self.need(r, "number", n, f"Right side of '{op}'")
            if op == "/" and isinstance(n.right, Number) and n.right.value == 0:
                self.err("Division by zero", n)
            return "number"