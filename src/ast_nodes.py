from dataclasses import dataclass, fields
from typing import Any, List


class Node:
    pass

@dataclass
class Number(Node):
    value: Any; line: int = 0; col: int = 0
@dataclass
class String(Node):
    value: str; line: int = 0; col: int = 0
@dataclass
class Bool(Node):
    value: bool; line: int = 0; col: int = 0
@dataclass
class Var(Node):
    name: str; line: int = 0; col: int = 0
@dataclass
class Unary(Node):
    op: str; operand: Node; line: int = 0; col: int = 0
@dataclass
class Binary(Node):
    op: str; left: Node; right: Node; line: int = 0; col: int = 0
@dataclass
class Declare(Node):
    name: str; value: Node; line: int = 0; col: int = 0
@dataclass
class Assign(Node):
    name: str; value: Node; line: int = 0; col: int = 0
@dataclass
class Show(Node):
    value: Node; line: int = 0; col: int = 0
@dataclass
class If(Node):
    cond: Node; then_body: List[Node]; else_body: List[Node]; line: int = 0; col: int = 0
@dataclass
class Repeat(Node):
    count: Node; body: List[Node]; line: int = 0; col: int = 0
@dataclass
class While(Node):
    cond: Node; body: List[Node]; line: int = 0; col: int = 0
@dataclass
class Program(Node):
    body: List[Node]; line: int = 0; col: int = 0


def dump(node, indent=0):
    """Pretty-print an AST as an indented tree."""
    pad = "  " * indent
    if isinstance(node, list):
        return "".join(dump(n, indent) for n in node)
    simple = [f"{f.name}={getattr(node, f.name)!r}" for f in fields(node)
              if f.name not in ("line", "col")
              and not isinstance(getattr(node, f.name), (Node, list))]
    out = f"{pad}{type(node).__name__}({', '.join(simple)})\n"
    for f in fields(node):
        v = getattr(node, f.name)
        if isinstance(v, Node) or (isinstance(v, list) and v):
            out += f"{pad}  {f.name}:\n" + dump(v, indent + 2)
    return out