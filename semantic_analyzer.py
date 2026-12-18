from typing import Optional
from ast_nodes import (
    Assign,
    BinaryExpr,
    FloatLit,
    ForStmt,
    IfStmt,
    IntLit,
    LogicBin,
    LogicExpr,
    NotExpr,
    WhileStmt,
    PowExpr,
    Program,
    RestCmd,
    RunCmd,
    ShowCmd,
    StringLit,
    UnaryExpr,
    VarDecl,
    VarRef,
)

NUMERIC_TYPES = {"int", "float"}


class SymbolTable:
    def __init__(self):
        self.scopes: list[dict[str, str]] = [{}]

    def push_scope(self):
        self.scopes.append({})

    def pop_scope(self):
        self.scopes.pop()

    def declare(self, name: str, var_type: str) -> bool:
        if name in self.scopes[-1]:
            return False
        self.scopes[-1][name] = var_type
        return True

    def lookup(self, name: str) -> Optional[str]:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None


class SemanticAnalyzer:
    def __init__(self):
        self.symtab = SymbolTable()
        self.errors: list[str] = []

    def analyze(self, program: Program) -> list[str]:
        for stmt in program.commands:
            self._check_stmt(stmt)
        return self.errors

    def _error(self, line: int, msg: str):
        self.errors.append(f"[Erro semântico] Linha {line}: {msg}")

    def _is_compatible(self, target: str, source: str) -> bool:
        return target == source or (target == "float" and source == "int")

    def _check_stmt(self, node):
        if isinstance(node, VarDecl):
            expr_type = self._check_expr(node.expr) if node.expr is not None else None
            if not self.symtab.declare(node.name, node.var_type):
                self._error(node.line, f"variável '{node.name}' já declarada neste escopo.")
                return
            if expr_type is not None and not self._is_compatible(node.var_type, expr_type):
                self._error(
                    node.line,
                    f"tipo incompatível na declaração de '{node.name}': esperado '{node.var_type}', recebeu '{expr_type}'.",
                )

        elif isinstance(node, Assign):
            var_type = self.symtab.lookup(node.name)
            expr_type = self._check_expr(node.expr)
            if var_type is None:
                self._error(node.line, f"variável '{node.name}' não declarada.")
                return
            if expr_type is not None and not self._is_compatible(var_type, expr_type):
                self._error(
                    node.line,
                    f"atribuição inválida para '{node.name}': esperado '{var_type}', recebeu '{expr_type}'.",
                )

        elif isinstance(node, IfStmt):
            self._check_logic(node.condition)
            self.symtab.push_scope()
            for stmt in node.then_body:
                self._check_stmt(stmt)
            self.symtab.pop_scope()
            if node.else_body is not None:
                self.symtab.push_scope()
                for stmt in node.else_body:
                    self._check_stmt(stmt)
                self.symtab.pop_scope()

        elif isinstance(node, ForStmt):
            self.symtab.push_scope()
            self._check_stmt(node.init)
            self._check_logic(node.condition)
            self._check_stmt(node.update)
            self.symtab.push_scope()
            for stmt in node.body:
                self._check_stmt(stmt)
            self.symtab.pop_scope()
            self.symtab.pop_scope()

        elif isinstance(node, WhileStmt):
            self._check_logic(node.condition)
            self.symtab.push_scope()
            for stmt in node.body:
                self._check_stmt(stmt)
            self.symtab.pop_scope()

        elif isinstance(node, RunCmd):
            dt = self._check_expr(node.distance)
            pt = self._check_expr(node.pace)
            if dt is not None and dt not in NUMERIC_TYPES:
                self._error(node.line, f"argumento 'distancia' de 'correr' deve ser numérico, mas recebeu '{dt}'.")
            if pt is not None and pt not in NUMERIC_TYPES:
                self._error(node.line, f"argumento 'pace' de 'correr' deve ser numérico, mas recebeu '{pt}'.")

        elif isinstance(node, RestCmd):
            mt = self._check_expr(node.minutes)
            if mt is not None and mt not in NUMERIC_TYPES:
                self._error(node.line, f"argumento 'minutos' de 'descansar' deve ser numérico, mas recebeu '{mt}'.")

        elif isinstance(node, ShowCmd):
            self._check_expr(node.expr)

    def _check_logic(self, node):
        if isinstance(node, LogicBin):
            self._check_logic(node.left)
            self._check_logic(node.right)
            return
        if isinstance(node, NotExpr):
            self._check_logic(node.operand)
            return
        lt = self._check_expr(node.left)
        rt = self._check_expr(node.right)
        if lt is None or rt is None:
            return
        if node.op in ("==", "!="):
            valid = (lt in NUMERIC_TYPES and rt in NUMERIC_TYPES) or (lt == "string" and rt == "string")
        else:
            valid = lt in NUMERIC_TYPES and rt in NUMERIC_TYPES
        if not valid:
            self._error(node.line, f"comparação '{node.op}' inválida entre '{lt}' e '{rt}'.")

    def _check_expr(self, node) -> Optional[str]:
        if isinstance(node, IntLit):
            return "int"
        if isinstance(node, FloatLit):
            return "float"
        if isinstance(node, StringLit):
            return "string"
        if isinstance(node, VarRef):
            var_type = self.symtab.lookup(node.name)
            if var_type is None:
                self._error(node.line, f"variável '{node.name}' não declarada.")
                return None
            return var_type
        if isinstance(node, UnaryExpr):
            ot = self._check_expr(node.operand)
            if ot is None:
                return None
            if ot not in NUMERIC_TYPES:
                self._error(node.line, f"operador unário '{node.op}' inválido para '{ot}'.")
                return None
            return ot
        if isinstance(node, PowExpr):
            bt = self._check_expr(node.base)
            et = self._check_expr(node.exponent)
            if bt is None or et is None:
                return None
            if bt not in NUMERIC_TYPES or et not in NUMERIC_TYPES:
                self._error(node.line, f"'pow' requer argumentos numéricos, recebeu '{bt}' e '{et}'.")
                return None
            return "float"
        if isinstance(node, BinaryExpr):
            lt = self._check_expr(node.left)
            rt = self._check_expr(node.right)
            if lt is None or rt is None:
                return None
            if node.op == "+" and lt == "string" and rt == "string":
                return "string"
            if lt in NUMERIC_TYPES and rt in NUMERIC_TYPES:
                if node.op == "/":
                    return "float"
                return "int" if (lt == "int" and rt == "int") else "float"
            self._error(node.line, f"operação '{node.op}' inválida entre '{lt}' e '{rt}'.")
            return None
        return None
