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

## Casos de Teste

Todos os arquivos de teste ficam na pasta `tests/`. Abaixo estão os comandos para executá-los e o resultado esperado em cada cenário.

### Resumo dos Arquivos

| Arquivo | Tipo | Fase testada | Objetivo |
| --- | --- | --- | --- |
| `tests/valid_tiros.run` | Válido | Todas | Treino intervalado completo com `for`, `if`/`else` e comandos nativos |
| `tests/valid_longo.run` | Válido | Todas | Precedência aritmética (`pow`, `%`, `/`, `*`, unário `-`) e declaração sem inicialização |
| `tests/invalid_lexico.run` | Inválido | Léxica | Caractere inválido (`@`) com indicação de linha e coluna |
| `tests/invalid_sintatico.run` | Inválido | Sintática | Argumento ausente na chamada de `correr` |
| `tests/invalid_semantico_tipo.run` | Inválido | Semântica | Soma de `int` com `string` e passagem de `string` para `correr` |
| `tests/invalid_semantico_declaracao.run` | Inválido | Semântica | Uso de variável não declarada |
| `tests/invalid_semantico_escopo.run` | Inválido | Semântica | Uso de variável fora do escopo do bloco `if` |

---

### Testes Válidos

#### 1. `tests/valid_tiros.run`

```bash
py main.py tests/valid_tiros.run
```

**Resultado esperado:** executa o laço de 5 tiros com pausa entre eles e trecho de desaceleração ao final, encerrando com:

```text
Resumo do treino: 5.50 km | Tempo total: 33.65 min
```

*(Para visualizar também a Árvore Sintática Abstrata, adicione `--ast` ao final do comando.)*

#### 2. `tests/valid_longo.run`

```bash
py main.py tests/valid_longo.run
```

**Resultado esperado:** avalia as expressões aritméticas respeitando a precedência e associatividade, exibe os valores com `mostrar(...)`, executa as 3 voltas com pausa na volta 2 e imprime o resumo final do treino.

---

### Testes Inválidos

#### 3. Erro Léxico — `tests/invalid_lexico.run`

```bash
py main.py tests/invalid_lexico.run
```

**Resultado esperado:** falha na fase léxica apontando o caractere inválido `@` na linha 2.

#### 4. Erro Sintático — `tests/invalid_sintatico.run`

```bash
py main.py tests/invalid_sintatico.run
```

**Resultado esperado:** falha na fase sintática apontando erro de sintaxe na linha 2 em `correr(1.0, );`.

#### 5. Erro Semântico (Tipos) — `tests/invalid_semantico_tipo.run`

```bash
py main.py tests/invalid_semantico_tipo.run
```

**Resultado esperado:** reporta incompatibilidade de tipos na soma `int + string` e no argumento `distancia` de `correr` (que exige tipo numérico).

#### 6. Erro Semântico (Declaração) — `tests/invalid_semantico_declaracao.run`

```bash
py main.py tests/invalid_semantico_declaracao.run
```

**Resultado esperado:** reporta que a variável `pace_inexistente` não foi declarada.

#### 7. Erro Semântico (Escopo) — `tests/invalid_semantico_escopo.run`

```bash
py main.py tests/invalid_semantico_escopo.run
```

**Resultado esperado:** reporta que a variável `pace_extra` (declarada dentro do bloco `if`) não está declarada no escopo externo.