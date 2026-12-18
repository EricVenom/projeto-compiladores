import re
import sys
from antlr4 import CommonTokenStream, FileStream
from antlr4.error.ErrorListener import ErrorListener

from generated.RunDSLLexer import RunDSLLexer
from generated.RunDSLParser import RunDSLParser
from ast_builder import ASTBuilder
from ast_nodes import format_ast
from interpreter import Interpreter
from semantic_analyzer import SemanticAnalyzer


def traduzir_mensagem(msg: str) -> str:
    """Traduz as mensagens padrão do ANTLR para português."""
    msg = msg.replace("<EOF>", "fim do arquivo")
    if "token recognition error at:" in msg:
        return msg.replace("token recognition error at:", "caractere inválido:")
    m = re.match(r"mismatched input (.+) expecting (.+)", msg)
    if m:
        return f"token inesperado {m.group(1)}; esperado: {m.group(2)}"
    m = re.match(r"extraneous input (.+) expecting (.+)", msg)
    if m:
        return f"token inesperado {m.group(1)} (sobrando); esperado: {m.group(2)}"
    m = re.match(r"missing (.+) at (.+)", msg)
    if m:
        return f"faltando {m.group(1)} antes de {m.group(2)}"
    m = re.match(r"no viable alternative at input (.+)", msg)
    if m:
        return f"construção inválida perto de {m.group(1)}"
    return msg


def trecho_fonte(lines: list[str], line: int, column: int | None = None) -> str:
    """Mostra a linha do código-fonte (com ^ na coluna, se conhecida)."""
    if not 1 <= line <= len(lines):
        return ""
    text = lines[line - 1].rstrip("\r\n")
    out = f"    {line} | {text}"
    if column is not None:
        out += f"\n    {' ' * len(str(line))} | {' ' * column}^"
    return out


class CollectingErrorListener(ErrorListener):
    def __init__(self, stage: str, lines: list[str]):
        super().__init__()
        self.stage = stage
        self.lines = lines
        self.errors: list[str] = []

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        texto = f"[Erro {self.stage}] Linha {line}, coluna {column}: {traduzir_mensagem(msg)}"
        trecho = trecho_fonte(self.lines, line, column)
        self.errors.append(texto + ("\n" + trecho if trecho else ""))


def anexar_trecho(erro: str, lines: list[str]) -> str:
    m = re.search(r"Linha (\d+)", erro)
    trecho = trecho_fonte(lines, int(m.group(1))) if m else ""
    return erro + ("\n" + trecho if trecho else "")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        print("Uso: python main.py <arquivo.run> [--ast]")
        sys.exit(1)

    filepath = sys.argv[1]
    show_ast = "--ast" in sys.argv[2:]

    try:
        with open(filepath, encoding="utf-8") as fh:
            lines = fh.readlines()
    except OSError as exc:
        print(f"Erro ao abrir '{filepath}': {exc.strerror}")
        sys.exit(2)
    input_stream = FileStream(filepath, encoding="utf-8")

    # 1. Análise Léxica
    lex_errors = CollectingErrorListener("léxico", lines)
    lexer = RunDSLLexer(input_stream)
    lexer.removeErrorListeners()
    lexer.addErrorListener(lex_errors)
    tokens = CommonTokenStream(lexer)
    tokens.fill()
    if lex_errors.errors:
        print("\n".join(lex_errors.errors))
        sys.exit(1)

    # 2. Análise Sintática + construção da AST
    syn_errors = CollectingErrorListener("sintático", lines)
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
        print("\n".join(anexar_trecho(e, lines) for e in sem_errors))
        sys.exit(1)

    # 4. Backend (Interpretador)
    try:
        Interpreter().execute(ast)
    except RuntimeError as exc:
        print(exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
