lexer grammar InvestDSLLexer;

// Palabras reservadas
INVESTMENT  : 'investment';
SCENARIO    : 'scenario';
INITIAL     : 'initial';
MONTHLY     : 'monthly';
ANNUAL_RATE : 'annual_rate';
YEARS       : 'years';
RATE        : 'rate';
SIMULATE    : 'simulate';
USING       : 'using';
COMPARE     : 'compare';
VS          : 'vs';
FOR         : 'for';

// Simbolos
LBRACE    : '{';
RBRACE    : '}';
COLON     : ':';
SEMICOLON : ';';

// Porcentajes enteros o decimales, con signo negativo opcional
PERCENTAGE : '-'? [0-9]+ ('.' [0-9]+)? '%';

// Numeros decimales y enteros, con signo negativo opcional
DECIMAL : '-'? [0-9]+ '.' [0-9]+;
INTEGER : '-'? [0-9]+;

// Identificadores: deben comenzar con una letra
ID : [a-zA-Z] [a-zA-Z0-9_]*;

// Ignorar espacios, tabulaciones y saltos de linea
WS : [ \t\r\n]+ -> skip;