import sys
from antlr4 import CommonTokenStream, FileStream
from antlr4.error.ErrorListener import ErrorListener

from generated.RunDSLLexer import RunDSLLexer
from generated.RunDSLParser import RunDSLParser
from ast_builder import ASTBuilder
from ast_nodes import format_ast
from interpreter import Interpreter
from semantic_analyzer import SemanticAnalyzer


class CollectingErrorListener(ErrorListener):
    def __init__(self, stage: str):
        super().__init__()
        self.stage = stage
        self.errors: list[str] = []

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        if "token recognition error at:" in msg:
            msg = msg.replace("token recognition error at:", "token/caractere inválido:")
        self.errors.append(f"[Erro {self.stage}] Linha {line}, coluna {column}: {msg}")


def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py <arquivo.run> [--ast]")
        sys.exit(1)

    filepath = sys.argv[1]
    show_ast = "--ast" in sys.argv[2:]

    input_stream = FileStream(filepath, encoding="utf-8")

    # 1. Análise Léxica
    lex_errors = CollectingErrorListener("léxico")
    lexer = RunDSLLexer(input_stream)
    lexer.removeErrorListeners()
    lexer.addErrorListener(lex_errors)
    tokens = CommonTokenStream(lexer)
    tokens.fill()
    if lex_errors.errors:
        print("\n".join(lex_errors.errors))
        sys.exit(1)

    # 2. Análise Sintática + construção da AST
    syn_errors = CollectingErrorListener("sintático")
    parser = RunDSLParser(tokens)
    parser.removeErrorListeners()
    parser.addErrorListener(syn_errors)
    tree = parser.programa()
    if syn_errors.errors:
        print("\n".join(syn_errors.errors))
        sys.exit(1)

    ast = ASTBuilder().visit(tree)
    if show_ast:
        print("=== AST ===")
        print(format_ast(ast))
        print("===========\n")

    # 3. Análise Semântica
    sem_errors = SemanticAnalyzer().analyze(ast)
    if sem_errors:
        print("\n".join(sem_errors))
        sys.exit(1)

    # 4. Backend (Interpretador)
    try:
        Interpreter().execute(ast)
    except RuntimeError as exc:
        print(exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
