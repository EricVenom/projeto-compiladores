from generated.RunDSLVisitor import RunDSLVisitor
from ast_nodes import (
    Assign,
    BinaryExpr,
    FloatLit,
    ForStmt,
    IfStmt,
    IntLit,
    LogicExpr,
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


class ASTBuilder(RunDSLVisitor):
    def visitPrograma(self, ctx):
        return Program(commands=[self.visit(c) for c in ctx.comando()])

    def visitComando(self, ctx):
        return self.visit(ctx.getChild(0))

    def visitDeclaracao(self, ctx):
        expr = self.visit(ctx.expr()) if ctx.expr() else None
        return VarDecl(
            var_type=ctx.tipo().getText(),
            name=ctx.ID().getText(),
            expr=expr,
            line=ctx.start.line,
        )

    def visitAtribuicao(self, ctx):
        return Assign(
            name=ctx.ID().getText(),
            expr=self.visit(ctx.expr()),
            line=ctx.start.line,
        )

    def visitCondicional(self, ctx):
        then_body = self.visit(ctx.bloco(0))
        else_body = self.visit(ctx.bloco(1)) if len(ctx.bloco()) > 1 else None
        return IfStmt(
            condition=self.visit(ctx.exprLogica()),
            then_body=then_body,
            else_body=else_body,
            line=ctx.start.line,
        )

    def visitLacoFor(self, ctx):
        return ForStmt(
            init=self.visit(ctx.declaracao()),
            condition=self.visit(ctx.exprLogica()),
            update=self.visit(ctx.atribuicao()),
            body=self.visit(ctx.bloco()),
            line=ctx.start.line,
        )

    def visitBloco(self, ctx):
        return [self.visit(c) for c in ctx.comando()]

    def visitCmdCorrer(self, ctx):
        return RunCmd(
            distance=self.visit(ctx.expr(0)),
            pace=self.visit(ctx.expr(1)),
            line=ctx.start.line,
        )

    def visitCmdDescansar(self, ctx):
        return RestCmd(minutes=self.visit(ctx.expr()), line=ctx.start.line)

    def visitCmdMostrar(self, ctx):
        return ShowCmd(expr=self.visit(ctx.expr()), line=ctx.start.line)

    def visitExprLogica(self, ctx):
        return LogicExpr(
            op=ctx.op.text,
            left=self.visit(ctx.expr(0)),
            right=self.visit(ctx.expr(1)),
            line=ctx.start.line,
        )

    def visitAddSub(self, ctx):
        return BinaryExpr(
            op=ctx.op.text,
            left=self.visit(ctx.expr()),
            right=self.visit(ctx.term()),
            line=ctx.start.line,
        )

    def visitToTerm(self, ctx):
        return self.visit(ctx.term())

    def visitMulDivMod(self, ctx):
        return BinaryExpr(
            op=ctx.op.text,
            left=self.visit(ctx.term()),
            right=self.visit(ctx.unary()),
            line=ctx.start.line,
        )

    def visitToUnary(self, ctx):
        return self.visit(ctx.unary())

    def visitUnaryOp(self, ctx):
        return UnaryExpr(
            op=ctx.op.text,
            operand=self.visit(ctx.unary()),
            line=ctx.start.line,
        )

    def visitToPrimary(self, ctx):
        return self.visit(ctx.primary())

    def visitParens(self, ctx):
        return self.visit(ctx.expr())

    def visitPow(self, ctx):
        return PowExpr(
            base=self.visit(ctx.expr(0)),
            exponent=self.visit(ctx.expr(1)),
            line=ctx.start.line,
        )

    def visitIntLit(self, ctx):
        return IntLit(value=int(ctx.INT().getText()), line=ctx.start.line)

    def visitFloatLit(self, ctx):
        return FloatLit(value=float(ctx.FLOAT().getText()), line=ctx.start.line)

    def visitStringLit(self, ctx):
        return StringLit(value=ctx.STRING().getText()[1:-1], line=ctx.start.line)

    def visitIdRef(self, ctx):
        return VarRef(name=ctx.ID().getText(), line=ctx.start.line)
