parser grammar InvestDSLParser;

options {
    tokenVocab = InvestDSLLexer;
}

// Un programa contiene una o mas instrucciones
program
    : statement+ EOF
    ;

statement
    : investmentDecl
    | scenarioDecl
    | simulateStmt
    | compareStmt
    ;

// Los parametros son obligatorios y mantienen este orden
investmentDecl
    : INVESTMENT ID LBRACE
        INITIAL COLON number SEMICOLON
        MONTHLY COLON number SEMICOLON
        ANNUAL_RATE COLON PERCENTAGE SEMICOLON
        YEARS COLON INTEGER SEMICOLON
      RBRACE
    ;

scenarioDecl
    : SCENARIO ID LBRACE
        RATE COLON PERCENTAGE SEMICOLON
      RBRACE
    ;

simulateStmt
    : SIMULATE ID (USING ID)? SEMICOLON
    ;

compareStmt
    : COMPARE ID VS ID FOR ID SEMICOLON
    ;

number
    : INTEGER
    | DECIMAL
    ;