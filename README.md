# RunDSL — Compilador/Interpretador para Treinos de Corrida

Projeto desenvolvido para a disciplina de Compiladores. A **RunDSL** é uma DSL
para descrever e simular planilhas de corrida, gerando o log de execução,
a distância total e o tempo total estimado.

## Pré-requisitos

- Python 3.10+
- Dependências:

```bash
python -m venv venv 

source venv/Scripts/activate

pip install antlr4-python3-runtime antlr4-tools
```

- Gerar arquivos do ANTLR4 e rodar:
```bash
set ANTLR4_TOOLS_ANTLR_VERSION=4.13.2

py -c "import sys, antlr4_tool_runner; sys.argv = ['antlr4', '-Dlanguage=Python3', '-visitor', '-no-listener', '-o', 'generated', 'RunDSL.g4']; antlr4_tool_runner.tool()"
```