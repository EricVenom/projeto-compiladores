# Generated from RunDSL.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .RunDSLParser import RunDSLParser
else:
    from RunDSLParser import RunDSLParser

# This class defines a complete generic visitor for a parse tree produced by RunDSLParser.

class RunDSLVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by RunDSLParser#programa.
    def visitPrograma(self, ctx:RunDSLParser.ProgramaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#comando.
    def visitComando(self, ctx:RunDSLParser.ComandoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#declaracao.
    def visitDeclaracao(self, ctx:RunDSLParser.DeclaracaoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#atribuicao.
    def visitAtribuicao(self, ctx:RunDSLParser.AtribuicaoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#tipo.
    def visitTipo(self, ctx:RunDSLParser.TipoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#condicional.
    def visitCondicional(self, ctx:RunDSLParser.CondicionalContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#lacoFor.
    def visitLacoFor(self, ctx:RunDSLParser.LacoForContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#lacoWhile.
    def visitLacoWhile(self, ctx:RunDSLParser.LacoWhileContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#bloco.
    def visitBloco(self, ctx:RunDSLParser.BlocoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#CmdCorrer.
    def visitCmdCorrer(self, ctx:RunDSLParser.CmdCorrerContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#CmdDescansar.
    def visitCmdDescansar(self, ctx:RunDSLParser.CmdDescansarContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#CmdMostrar.
    def visitCmdMostrar(self, ctx:RunDSLParser.CmdMostrarContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#CondOr.
    def visitCondOr(self, ctx:RunDSLParser.CondOrContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#CondAnd.
    def visitCondAnd(self, ctx:RunDSLParser.CondAndContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#CondNot.
    def visitCondNot(self, ctx:RunDSLParser.CondNotContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#CondCmp.
    def visitCondCmp(self, ctx:RunDSLParser.CondCmpContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#CondParens.
    def visitCondParens(self, ctx:RunDSLParser.CondParensContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#AddSub.
    def visitAddSub(self, ctx:RunDSLParser.AddSubContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#ToTerm.
    def visitToTerm(self, ctx:RunDSLParser.ToTermContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#ToUnary.
    def visitToUnary(self, ctx:RunDSLParser.ToUnaryContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#MulDivMod.
    def visitMulDivMod(self, ctx:RunDSLParser.MulDivModContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#UnaryOp.
    def visitUnaryOp(self, ctx:RunDSLParser.UnaryOpContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#ToPrimary.
    def visitToPrimary(self, ctx:RunDSLParser.ToPrimaryContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#Parens.
    def visitParens(self, ctx:RunDSLParser.ParensContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#Pow.
    def visitPow(self, ctx:RunDSLParser.PowContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#IntLit.
    def visitIntLit(self, ctx:RunDSLParser.IntLitContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#FloatLit.
    def visitFloatLit(self, ctx:RunDSLParser.FloatLitContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#StringLit.
    def visitStringLit(self, ctx:RunDSLParser.StringLitContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by RunDSLParser#IdRef.
    def visitIdRef(self, ctx:RunDSLParser.IdRefContext):
        return self.visitChildren(ctx)



del RunDSLParser