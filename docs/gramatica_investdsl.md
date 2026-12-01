# Gramática libre de contexto de InvestDSL

## 1. Propósito

La gramática define cómo deben organizarse los tokens para formar un programa de InvestDSL.

Permite declarar inversiones y escenarios, solicitar simulaciones y comparar dos escenarios para una inversión.

Esta documentación corresponde a las reglas implementadas en `grammar/InvestDSLParser.g4`.

## 2. Definición formal

La gramática se representa como:

G = (N, T, P, S)

Donde:

- N es el conjunto de símbolos no terminales.
- T es el conjunto de símbolos terminales.
- P es el conjunto de producciones.
- S es el símbolo inicial.

### No terminales

N = {
    program,
    statements,
    statement,
    investmentDecl,
    scenarioDecl,
    simulateStmt,
    usingClause,
    compareStmt,
    number
}

Los nombres de los no terminales se escriben en minúsculas o camelCase. Los nombres de los tokens terminales se escriben en mayúsculas.

### Terminales

T = {
    INVESTMENT, SCENARIO,
    INITIAL, MONTHLY, ANNUAL_RATE, YEARS, RATE,
    SIMULATE, USING, COMPARE, VS, FOR,
    LBRACE, RBRACE, COLON, SEMICOLON,
    PERCENTAGE, DECIMAL, INTEGER, ID,
    EOF
}

`EOF` es el marcador de fin de entrada utilizado por ANTLR. No es una palabra que deba escribir el usuario.

Los espacios, tabulaciones y saltos de línea no aparecen en este conjunto porque el lexer los omite mediante la regla `WS`.

### Símbolo inicial

S = program

## 3. Producciones en BNF

En las siguientes reglas:

- `→` indica una producción.
- `|` separa alternativas.
- `ε` representa la cadena vacía.

```text
program → statements EOF

statements → statement statements | statement

statement → investmentDecl
          | scenarioDecl
          | simulateStmt
          | compareStmt

investmentDecl → INVESTMENT ID LBRACE
                 INITIAL COLON number SEMICOLON
                 MONTHLY COLON number SEMICOLON
                 ANNUAL_RATE COLON PERCENTAGE SEMICOLON
                 YEARS COLON INTEGER SEMICOLON
                 RBRACE

scenarioDecl → SCENARIO ID LBRACE
               RATE COLON PERCENTAGE SEMICOLON
               RBRACE

simulateStmt → SIMULATE ID usingClause SEMICOLON

usingClause → USING ID | ε

compareStmt → COMPARE ID VS ID FOR ID SEMICOLON

number → INTEGER | DECIMAL
```

Los saltos de línea dentro de una producción se utilizan únicamente para facilitar su lectura. No son requisitos del lenguaje.

## 4. Relación con la gramática de ANTLR

La versión BNF expresa las mismas estructuras que el parser actual.

| Regla implementada en ANTLR | Representación equivalente en BNF |
| --- | --- |
| `program: statement+ EOF;` | `program → statements EOF`, con `statements → statement statements \| statement` |
| `simulateStmt: SIMULATE ID (USING ID)? SEMICOLON;` | `simulateStmt → SIMULATE ID usingClause SEMICOLON`, con `usingClause → USING ID \| ε` |
| `number: INTEGER \| DECIMAL;` | `number → INTEGER \| DECIMAL` |

`statement+` exige una o más sentencias. Por eso, `statements` no tiene una alternativa vacía.

La parte `(USING ID)?` permite incluir o excluir el escenario. En BNF, la alternativa `ε` representa su ausencia.

`statements` y `usingClause` son reglas auxiliares de esta documentación. No es necesario añadirlas al archivo `.g4`.

## 5. Terminales y lexemas

El parser trabaja con tipos de token. El lexer reconoce los textos concretos, llamados lexemas, y determina a qué token pertenecen.

| Terminal | Lexema o ejemplos de lexemas |
| --- | --- |
| INVESTMENT | `investment` |
| SCENARIO | `scenario` |
| INITIAL | `initial` |
| MONTHLY | `monthly` |
| ANNUAL_RATE | `annual_rate` |
| YEARS | `years` |
| RATE | `rate` |
| SIMULATE | `simulate` |
| USING | `using` |
| COMPARE | `compare` |
| VS | `vs` |
| FOR | `for` |
| LBRACE | `{` |
| RBRACE | `}` |
| COLON | `:` |
| SEMICOLON | `;` |
| ID | `Universidad`, `Conservador`, `Plan_2026` |
| INTEGER | `5000`, `5`, `-2` |
| DECIMAL | `5000.50`, `300.75`, `-1000.50` |
| PERCENTAGE | `7%`, `10.5%`, `-2%` |
| EOF | Fin de la entrada |

Por ejemplo, el código:

```investdsl
simulate Universidad using Conservador;
```

produce la siguiente secuencia de tipos de token:

```text
SIMULATE ID USING ID SEMICOLON
```

Si esa sentencia constituye todo el archivo, la entrada también termina con `EOF`.

`Universidad` y `Conservador` son lexemas del token `ID`. No existen producciones del parser como `ID → Universidad`.

Las derivaciones sintácticas se realizarán usando los terminales de la gramática. Los lexemas concretos se mostrarán por separado en el código de cada ejemplo.

## 6. Estructuras admitidas

### Declaración de inversión

Una inversión contiene un identificador y cuatro parámetros obligatorios, exactamente en este orden:

1. `initial`: monto inicial entero o decimal.
2. `monthly`: aporte mensual entero o decimal.
3. `annual_rate`: porcentaje anual.
4. `years`: cantidad entera de años.

Cada parámetro termina con punto y coma. El bloque se delimita con llaves.

### Declaración de escenario

Un escenario contiene un identificador y un único parámetro: `rate`.

Su valor debe ser un token `PERCENTAGE` y terminar con punto y coma.

### Solicitud de simulación

La sentencia admite dos formas:

```investdsl
simulate Universidad;
```

```investdsl
simulate Universidad using Conservador;
```

En ambas formas, el punto y coma es obligatorio.

### Solicitud de comparación

La sentencia tiene la siguiente estructura:

```investdsl
compare Conservador vs Optimista for Universidad;
```

Los dos primeros identificadores representan escenarios y el tercero representa una inversión. Comprobar esas referencias corresponde al análisis semántico.

## 7. Separación entre sintaxis y semántica

La gramática comprueba la estructura de las sentencias y se mantuvo estable entre el Hito 1 y el Trabajo Final (Hito 3), conservando intactas las cuatro construcciones aprobadas. El analizador semántico (`src/semantic_analyzer.py`) opera sobre el AST y la tabla de símbolos para comprobar las restricciones adicionales.

| Restricción | Etapa que la comprueba |
| --- | --- |
| Orden obligatorio de los parámetros | Análisis sintáctico |
| Presencia de llaves, dos puntos y punto y coma | Análisis sintáctico |
| Uso de porcentajes en `annual_rate` y `rate` | Análisis sintáctico |
| Uso de un entero en `years` | Análisis sintáctico |
| Montos y tasas no negativos (`SEM06`, `SEM07`) | Análisis semántico |
| Cantidad de años mayor que cero (`SEM08`) | Análisis semántico |
| Ausencia de declaraciones duplicadas dentro de cada categoría (`SEM01`, `SEM02`) | Análisis semántico |
| Existencia de las declaraciones antes de su uso (`SEM03`, `SEM04`) | Análisis semántico |
| Compatibilidad de categoría/tipo de símbolo entre inversión y escenario (`SEM05`) | Análisis semántico |
| Uso de dos escenarios diferentes en una comparación (`SEM09`) | Análisis semántico |

Los tokens numéricos admiten valores negativos. Por ello, una declaración puede ser sintácticamente correcta y ser rechazada posteriormente por el análisis semántico.

La gramática también admite una sentencia que haga referencia a un nombre inexistente o perteneciente a la categoría opuesta. Esa referencia será rechazada por el analizador semántico.