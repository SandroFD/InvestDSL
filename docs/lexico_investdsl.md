# InvestDSL
## Especificación léxica

### 1. Descripción

El analizador léxico de InvestDSL es responsable de reconocer los elementos básicos que forman los programas escritos en el lenguaje y convertirlos en tokens que posteriormente utiliza el analizador sintáctico.

InvestDSL es sensible a mayúsculas y minúsculas. Por lo tanto, las palabras reservadas deben escribirse exactamente como están definidas. Por ejemplo, `investment` es válido, mientras que `Investment` no se reconoce como palabra reservada sino como identificador.

### 2. Palabras reservadas

Las palabras reservadas representan las construcciones y propiedades definidas por InvestDSL.

- `INVESTMENT`: `investment`
- `SCENARIO`: `scenario`
- `INITIAL`: `initial`
- `MONTHLY`: `monthly`
- `ANNUAL_RATE`: `annual_rate`
- `YEARS`: `years`
- `RATE`: `rate`
- `SIMULATE`: `simulate`
- `USING`: `using`
- `COMPARE`: `compare`
- `VS`: `vs`
- `FOR`: `for`

### 3. Símbolos

InvestDSL utiliza los siguientes símbolos para delimitar las construcciones del lenguaje:

- `LBRACE`: `{`
- `RBRACE`: `}`
- `COLON`: `:`
- `SEMICOLON`: `;`

### 4. Identificadores

El token `ID` representa los nombres definidos por el usuario para inversiones y escenarios.

Un identificador debe comenzar con una letra ASCII (`a`–`z` o `A`–`Z`) y puede continuar con letras ASCII, dígitos (`0`–`9`) o guion bajo (`_`). No admite espacios, tildes ni la letra `ñ`.

Patrón conceptual:

```text
LETRA (LETRA | DIGITO | _)*
```

Ejemplos válidos:

```text
Universidad
Fondo2027
Plan_Auto
Conservador
Escenario1
```

Ejemplos inválidos:

```text
2Plan
_Fondo
Plan Auto
```

### 5. Valores numéricos

InvestDSL distingue números enteros y números decimales.

#### 5.1 INTEGER

El token `INTEGER` representa números enteros.

Ejemplos:

```text
0
5
1000
20
-5
```

El analizador léxico reconoce valores negativos para que el analizador semántico determine si son válidos según el contexto.

Patrón conceptual:

```text
-?[0-9]+
```

#### 5.2 DECIMAL

El token `DECIMAL` representa números con una parte decimal.

Ejemplos:

```text
5.5
1000.50
2.75
-3.5
```

Patrón conceptual:

```text
-?[0-9]+\.[0-9]+
```

### 6. Porcentajes

El token `PERCENTAGE` representa una tasa porcentual y está compuesto por un número entero o decimal seguido del símbolo `%`.

Ejemplos:

```text
7%
6.5%
10%
2.75%
-5%
```

El analizador léxico reconoce tasas negativas para que el analizador semántico las reporte como inválidas (`SEM07`).

Patrón conceptual:

```text
-?[0-9]+(\.[0-9]+)?%
```

### 7. Espacios en blanco

Los espacios, tabulaciones y saltos de línea no tienen significado dentro de InvestDSL y son ignorados por el analizador léxico (`WS -> skip`).

Esto permite escribir un programa utilizando diferentes niveles de indentación sin modificar su significado.

### 8. Resumen de tokens

| Token | Lexema o patrón |
|---|---|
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
| PERCENTAGE | `-?[0-9]+(\.[0-9]+)?%` |
| DECIMAL | `-?[0-9]+\.[0-9]+` |
| INTEGER | `-?[0-9]+` |
| ID | `[a-zA-Z][a-zA-Z0-9_]*` |
| WS | `[ \t\r\n]+` (descartados) |

### 9. Ejemplo de tokenización

Para la entrada:

```text
investment Universidad {
    initial: 5000;
    monthly: 300;
    annual_rate: 7%;
    years: 5;
}
```

El analizador léxico produce la siguiente secuencia:

```text
INVESTMENT
ID(Universidad)
LBRACE
INITIAL
COLON
INTEGER(5000)
SEMICOLON
MONTHLY
COLON
INTEGER(300)
SEMICOLON
ANNUAL_RATE
COLON
PERCENTAGE(7%)
SEMICOLON
YEARS
COLON
INTEGER(5)
SEMICOLON
RBRACE
```

Los espacios y saltos de línea son reconocidos y descartados antes de enviar los tokens al analizador sintáctico.
