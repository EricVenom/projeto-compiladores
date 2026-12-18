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

DEFAULT_VALUES = {"int": 0, "float": 0.0, "string": ""}


class Environment:
    def __init__(self):
        self.scopes: list[dict[str, object]] = [{}]

    def push_scope(self):
        self.scopes.append({})

    def pop_scope(self):
        self.scopes.pop()

    def declare(self, name: str, value: object):
        self.scopes[-1][name] = value

    def assign(self, name: str, value: object):
        for scope in reversed(self.scopes):
            if name in scope:
                scope[name] = value
                return
        raise RuntimeError(f"Variável '{name}' não declarada.")

    def get(self, name: str) -> object:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise RuntimeError(f"Variável '{name}' não declarada.")


class Interpreter:
    def __init__(self):
        self.env = Environment()
        self.total_km = 0.0
        self.total_min = 0.0

    def execute(self, program: Program):
        for stmt in program.commands:
            self._exec_stmt(stmt)
        if self.total_km > 0 or self.total_min > 0:
            print("-" * 46)
            print(f"Resumo do treino: {self.total_km:.2f} km | Tempo total: {self.total_min:.2f} min")
            print("-" * 46)

    def _exec_stmt(self, node):
        if isinstance(node, VarDecl):
            value = self._eval_expr(node.expr) if node.expr is not None else DEFAULT_VALUES[node.var_type]
            if node.var_type == "float":
                value = float(value)
            self.env.declare(node.name, value)

        elif isinstance(node, Assign):
            self.env.assign(node.name, self._eval_expr(node.expr))

        elif isinstance(node, IfStmt):
            if self._eval_logic(node.condition):
                self.env.push_scope()
                for stmt in node.then_body:
                    self._exec_stmt(stmt)
                self.env.pop_scope()
            elif node.else_body is not None:
                self.env.push_scope()
                for stmt in node.else_body:
                    self._exec_stmt(stmt)
                self.env.pop_scope()

        elif isinstance(node, ForStmt):
            self.env.push_scope()
            self._exec_stmt(node.init)
            while self._eval_logic(node.condition):
                self.env.push_scope()
                for stmt in node.body:
                    self._exec_stmt(stmt)
                self.env.pop_scope()
                self._exec_stmt(node.update)
            self.env.pop_scope()

        elif isinstance(node, WhileStmt):
            while self._eval_logic(node.condition):
                self.env.push_scope()
                for stmt in node.body:
                    self._exec_stmt(stmt)
                self.env.pop_scope()

        elif isinstance(node, RunCmd):
            dist = float(self._eval_expr(node.distance))
            pace = float(self._eval_expr(node.pace))
            if dist < 0 or pace < 0:
                raise RuntimeError(f"[Erro em execução] Linha {node.line}: distância e pace não podem ser negativos.")
            tempo = dist * pace
            self.total_km += dist
            self.total_min += tempo
            print(f"[CORRER]    {dist:.2f} km @ {pace:.2f} min/km (tempo: {tempo:.2f} min)")

        elif isinstance(node, RestCmd):
            mins = float(self._eval_expr(node.minutes))
            if mins < 0:
                raise RuntimeError(f"[Erro em execução] Linha {node.line}: descanso não pode ser negativo.")
            self.total_min += mins
            print(f"[DESCANSAR] {mins:.2f} min")

        elif isinstance(node, ShowCmd):
            print(f"[INFO]      {self._eval_expr(node.expr)}")

    def _eval_logic(self, node) -> bool:
        if isinstance(node, LogicBin):
            if node.op == "&&":  # curto-circuito
                return self._eval_logic(node.left) and self._eval_logic(node.right)
            return self._eval_logic(node.left) or self._eval_logic(node.right)
        if isinstance(node, NotExpr):
            return not self._eval_logic(node.operand)
        left = self._eval_expr(node.left)
        right = self._eval_expr(node.right)
        ops = {
            "==": left == right,
            "!=": left != right,
            "<": left < right,
            ">": left > right,
            "<=": left <= right,
            ">=": left >= right,
        }
        return ops[node.op]

    def _eval_expr(self, node):
        if isinstance(node, (IntLit, FloatLit, StringLit)):
            return node.value
        if isinstance(node, VarRef):
            return self.env.get(node.name)
        if isinstance(node, UnaryExpr):
            val = self._eval_expr(node.operand)
            return val if node.op == "+" else -val
        if isinstance(node, PowExpr):
            base = self._eval_expr(node.base)
            exp = self._eval_expr(node.exponent)
            if base == 0 and exp < 0:
                raise RuntimeError(f"[Erro em execução] Linha {node.line}: 0 elevado a expoente negativo.")
            if base < 0 and not float(exp).is_integer():
                raise RuntimeError(f"[Erro em execução] Linha {node.line}: potência complexa não suportada.")
            return float(base ** exp)
        if isinstance(node, BinaryExpr):
            left = self._eval_expr(node.left)
            right = self._eval_expr(node.right)
            if node.op == "+":
                return left + right
            if node.op == "-":
                return left - right
            if node.op == "*":
                return left * right
            if node.op == "/":
                if right == 0:
                    raise RuntimeError(f"[Erro em execução] Linha {node.line}: divisão por zero.")
                return left / right
            if node.op == "%":
                if right == 0:
                    raise RuntimeError(f"[Erro em execução] Linha {node.line}: módulo por zero.")
                return left % right
