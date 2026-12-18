# RunDSL — Compilador/Interpretador para Treinos de Corrida

Projeto desenvolvido para a disciplina de Compiladores. A **RunDSL** é uma DSL
para descrever e simular planilhas de corrida, gerando o log de execução,
a distância total e o tempo total estimado.

## Pré-requisitos

- Python 3.10+
- Runtime do ANTLR4 para Python:

```bash
python -m venv venv
# Windows (PowerShell): venv\Scripts\Activate.ps1   |   Git Bash: source venv/Scripts/activate
pip install -r requirements.txt
```

## Como executar

Os arquivos do parser já estão versionados em `generated/`, então basta rodar:

```bash
python main.py <arquivo.run> [--ast]
```

`--ast` imprime a Árvore Sintática Abstrata antes da execução.

### Rodar todos os testes automaticamente

```bash
python run_tests.py            # compara cada tests/*.run com tests/expected/*.txt
python run_tests.py --update   # regrava as saídas esperadas (revise antes de commitar)
```

Arquivos `valid_*.run` devem terminar com código 0; `invalid_*.run`, com código 1.

### (Opcional) Regenerar o parser a partir de `RunDSL.g4`

Só é necessário se a gramática for alterada (requer Java ou `antlr4-tools`):

```bash
pip install antlr4-tools
antlr4 -Dlanguage=Python3 -visitor -no-listener -o generated RunDSL.g4
```

## Pipeline do compilador

| Fase | Implementação |
| --- | --- |
| Análise léxica | Lexer ANTLR (`generated/RunDSLLexer.py`); caracteres inválidos são reportados com linha e coluna |
| Análise sintática | Parser ANTLR + `ast_builder.py`, que gera a AST (`ast_nodes.py`) |
| Análise semântica | `semantic_analyzer.py`: Tabela de Símbolos com pilha de escopos, variáveis não declaradas/redeclaradas e checagem de tipos |
| Backend | `interpreter.py`: interpretador que executa a AST e acumula distância e tempo |

## A linguagem RunDSL

DSL para descrever treinos de corrida. Comentários começam com `//`; todo comando simples termina em `;`.

### Exemplo

```text
int series = 3;
float pace = 5.0;
for (int i = 1; i <= series; i = i + 1) {
    correr(1.0, pace);
    if (i < series && pace <= 6.0) { descansar(2.0); } else { mostrar("fim"); }
}

int n = 0;
while (n < 3 && !(pace > 9.0)) { n = n + 1; }
```

Erros são exibidos em português, com o trecho do código e um `^` na coluna (léxico/sintático):

```text
[Erro sintático] Linha 2, coluna 16: token inesperado ')'; esperado: {...}
    2 | while (i < 3 && ) {
      |                 ^
```

### Tipos e valores

| Tipo | Literal | Observação |
| --- | --- | --- |
| `int` | `42` | |
| `float` | `4.5` | aceita receber `int` (coerção implícita) |
| `string` | `"texto"` | sem quebra de linha; `+` concatena duas strings |

Variáveis declaradas sem valor recebem `0`, `0.0` ou `""`. Cada bloco `{ }` cria um novo escopo.

### Comandos nativos do domínio

| Comando | Efeito |
| --- | --- |
| `correr(distancia, pace)` | Corre `distancia` km no ritmo `pace` min/km; soma km e tempo (`distancia * pace`). Ambos numéricos e não negativos |
| `descansar(minutos)` | Soma `minutos` ao tempo total. Numérico e não negativo |
| `mostrar(expr)` | Imprime o valor de uma expressão |

Ao final, é impresso o resumo: distância total (km) e tempo total (min).

### Regras de tipos

- Aritmética (`+ - * / %`, `pow`) apenas entre `int`/`float`; `/` e `pow` sempre resultam em `float`.
- `string + string` é permitido; qualquer outra mistura com `string` é erro.
- `==` e `!=` comparam números com números ou string com string; `< > <= >=` apenas números.
- Atribuição exige tipo compatível com o da variável.
- Condições (`if`, `for`, `while`) combinam comparações com `&&`, `||` e `!` (precedência `!` > `&&` > `||`, com curto-circuito); parênteses agrupam.
- A linguagem não limita o número de iterações: um `while` cuja condição nunca se torna falsa executa indefinidamente.

### Gramática (EBNF)

A gramática completa, em ANTLR4, está em [RunDSL.g4](RunDSL.g4).

```ebnf
programa     = { comando } EOF ;
comando      = declaracao ";" | atribuicao ";" | condicional | lacoFor | lacoWhile | comandoNativo ";" ;
declaracao   = tipo ID [ "=" expr ] ;
atribuicao   = ID "=" expr ;
tipo         = "int" | "float" | "string" ;
condicional  = "if" "(" exprLogica ")" bloco [ "else" bloco ] ;
lacoWhile    = "while" "(" exprLogica ")" bloco ;
lacoFor      = "for" "(" declaracao ";" exprLogica ";" atribuicao ")" bloco ;
bloco        = "{" { comando } "}" ;
comandoNativo= "correr" "(" expr "," expr ")"
             | "descansar" "(" expr ")"
             | "mostrar" "(" expr ")" ;
exprLogica   = "!" exprLogica | exprLogica "&&" exprLogica | exprLogica "||" exprLogica
             | "(" exprLogica ")" | expr ( "==" | "!=" | "<" | ">" | "<=" | ">=" ) expr ;
expr         = term { ( "+" | "-" ) term } ;
term         = unary { ( "*" | "/" | "%" ) unary } ;
unary        = ( "+" | "-" ) unary | primary ;
primary      = "(" expr ")" | "pow" "(" expr "," expr ")"
             | INT | FLOAT | STRING | ID ;
```

Tokens: `INT = [0-9]+`, `FLOAT = [0-9]+ "." [0-9]+`, `STRING = '"' [^"\r\n]* '"'`, `ID = [a-zA-Z_][a-zA-Z0-9_]*`.
Palavras reservadas: `int float string if else for while correr descansar mostrar pow`.

**Limitações:** não há tipo `bool` nem funções definidas pelo usuário.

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
| `tests/invalid_semantico_atribuicao.run` | Inválido | Semântica | Atribuição/declaração com tipo incompatível |
| `tests/invalid_semantico_redeclaracao.run` | Inválido | Semântica | Variável declarada duas vezes no mesmo escopo |
| `tests/valid_while.run` | Válido | Todas | `while` com `&&`, `||` e `!` |
| `tests/invalid_sintatico_while.run` | Inválido | Sintática | Operando ausente após `&&` |
| `tests/invalid_semantico_logico.run` | Inválido | Semântica | Comparação `string > int` dentro de condição composta |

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

#### 8. Erro Semântico (Atribuição) — `tests/invalid_semantico_atribuicao.run`

```bash
py main.py tests/invalid_semantico_atribuicao.run
```

**Resultado esperado:** erro na linha 3 (`voltas = "tres"`, esperado `int`, recebeu `string`) e na linha 4 (`int total = "dez"`).

#### 9. Erro Semântico (Redeclaração) — `tests/invalid_semantico_redeclaracao.run`

```bash
py main.py tests/invalid_semantico_redeclaracao.run
```

**Resultado esperado:** reporta na linha 3 que `pace` já foi declarada neste escopo.

#### 10. Válido com `while` e lógica — `tests/valid_while.run`

```bash
py main.py tests/valid_while.run
```

**Resultado esperado:** 3 voltas; resumo `3.00 km | 16.50 min`.

#### 11. Erro Sintático (`while`) — `tests/invalid_sintatico_while.run`

**Resultado esperado:** erro na linha 2, coluna 16, com `^` apontando o `)` após `&&`.

#### 12. Erro Semântico (condição composta) — `tests/invalid_semantico_logico.run`

**Resultado esperado:** `comparação '>' inválida entre 'string' e 'int'` na linha 4.
