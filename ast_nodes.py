from dataclasses import dataclass, fields, is_dataclass
from typing import Optional


@dataclass
class Program:
    commands: list


@dataclass
class VarDecl:
    var_type: str
    name: str
    expr: Optional[object]
    line: int


@dataclass
class Assign:
    name: str
    expr: object
    line: int


@dataclass
class IfStmt:
    condition: object
    then_body: list
    else_body: Optional[list]
    line: int


@dataclass
class ForStmt:
    init: VarDecl
    condition: object
    update: Assign
    body: list
    line: int


@dataclass
class WhileStmt:
    condition: object
    body: list
    line: int


@dataclass
class RunCmd:
    distance: object
    pace: object
    line: int


@dataclass
class RestCmd:
    minutes: object
    line: int


@dataclass
class ShowCmd:
    expr: object
    line: int


@dataclass
class LogicExpr:
    op: str
    left: object
    right: object
    line: int


@dataclass
class LogicBin:
    op: str  # "&&" ou "||"
    left: object
    right: object
    line: int


@dataclass
class NotExpr:
    operand: object
    line: int


@dataclass
class BinaryExpr:
    op: str
    left: object
    right: object
    line: int


@dataclass
class UnaryExpr:
    op: str
    operand: object
    line: int


@dataclass
class PowExpr:
    base: object
    exponent: object
    line: int


@dataclass
class IntLit:
    value: int
    line: int


@dataclass
class FloatLit:
    value: float
    line: int


@dataclass
class StringLit:
    value: str
    line: int


@dataclass
class VarRef:
    name: str
    line: int


def format_ast(node, indent: int = 0) -> str:
    pad = "  " * indent
    if isinstance(node, list):
        if not node:
            return f"{pad}[]"
        return "\n".join(format_ast(item, indent) for item in node)
    if not is_dataclass(node):
        return f"{pad}{node!r}"
    lines = [f"{pad}{node.__class__.__name__}"]
    for f in fields(node):
        if f.name == "line":
            continue
        val = getattr(node, f.name)
        if is_dataclass(val) or isinstance(val, list):
            lines.append(f"{pad}  {f.name}:")
            lines.append(format_ast(val, indent + 2))
        else:
            lines.append(f"{pad}  {f.name}: {val!r}")
    return "\n".join(lines)
