grammar RunDSL;

// ===================== REGRAS SINTÁTICAS =====================

programa
    : comando* EOF
    ;

comando
    : declaracao SEMI
    | atribuicao SEMI
    | condicional
    | lacoFor
    | lacoWhile
    | comandoNativo SEMI
    ;

declaracao
    : tipo ID (ASSIGN expr)?
    ;

atribuicao
    : ID ASSIGN expr
    ;

tipo
    : INT_TYPE
    | FLOAT_TYPE
    | STRING_TYPE
    ;

condicional
    : IF LPAREN exprLogica RPAREN bloco (ELSE bloco)?
    ;

lacoFor
    : FOR LPAREN declaracao SEMI exprLogica SEMI atribuicao RPAREN bloco
    ;

lacoWhile
    : WHILE LPAREN exprLogica RPAREN bloco
    ;

bloco
    : LBRACE comando* RBRACE
    ;

comandoNativo
    : CORRER LPAREN expr COMMA expr RPAREN   # CmdCorrer
    | DESCANSAR LPAREN expr RPAREN           # CmdDescansar
    | MOSTRAR LPAREN expr RPAREN             # CmdMostrar
    ;

// Precedência (maior para menor): ! > && > ||
exprLogica
    : NOT exprLogica                                  # CondNot
    | exprLogica AND exprLogica                       # CondAnd
    | exprLogica OR exprLogica                        # CondOr
    | LPAREN exprLogica RPAREN                        # CondParens
    | expr op=(EQ | NEQ | LT | GT | LE | GE) expr     # CondCmp
    ;

// Precedência (menor para maior): + -  <  * / %  <  unário  <  () e pow()
expr
    : expr op=(PLUS | MINUS) term            # AddSub
    | term                                   # ToTerm
    ;

term
    : term op=(MULT | DIV | MOD) unary       # MulDivMod
    | unary                                  # ToUnary
    ;

unary
    : op=(PLUS | MINUS) unary                # UnaryOp
    | primary                                # ToPrimary
    ;

primary
    : LPAREN expr RPAREN                     # Parens
    | POW LPAREN expr COMMA expr RPAREN      # Pow
    | INT                                    # IntLit
    | FLOAT                                  # FloatLit
    | STRING                                 # StringLit
    | ID                                     # IdRef
    ;

// ===================== TOKENS (REGRAS LÉXICAS) =====================

// Palavras-chave (antes de ID)
INT_TYPE    : 'int';
FLOAT_TYPE  : 'float';
STRING_TYPE : 'string';
IF          : 'if';
ELSE        : 'else';
FOR         : 'for';
WHILE       : 'while';
CORRER      : 'correr';
DESCANSAR   : 'descansar';
MOSTRAR     : 'mostrar';
POW         : 'pow';

// Operadores lógicos
AND : '&&';
OR  : '||';
NOT : '!';

// Operadores relacionais (2 caracteres antes de 1)
EQ  : '==';
NEQ : '!=';
LE  : '<=';
GE  : '>=';
LT  : '<';
GT  : '>';

// Atribuição e aritméticos
ASSIGN : '=';
PLUS   : '+';
MINUS  : '-';
MULT   : '*';
DIV    : '/';
MOD    : '%';

// Pontuação
LPAREN : '(';
RPAREN : ')';
LBRACE : '{';
RBRACE : '}';
SEMI   : ';';
COMMA  : ',';

// Literais e identificadores
FLOAT  : [0-9]+ '.' [0-9]+;
INT    : [0-9]+;
STRING : '"' (~["\r\n])* '"';
ID     : [a-zA-Z_][a-zA-Z0-9_]*;

// Ignorados
COMMENT : '//' ~[\r\n]* -> skip;
WS      : [ \t\r\n]+ -> skip;
