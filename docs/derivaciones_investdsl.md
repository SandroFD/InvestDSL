# Derivaciones más a la izquierda de InvestDSL

## 1. Criterio utilizado

Las derivaciones utilizan la gramática BNF documentada en `gramatica_investdsl.md`.

En cada paso se reemplaza el no terminal situado más a la izquierda por el cuerpo de una de sus producciones.

El símbolo `⇒` indica un paso de derivación. Todas las derivaciones de este documento siguen el criterio más a la izquierda.

Los terminales representan tipos de token. Los lexemas concretos se muestran en el código fuente y en una tabla de correspondencia; no se sustituyen mediante producciones del parser.

`EOF` representa el fin de la entrada.

## 2. Declaraciones de inversión

### Ejemplo 1: inversión con montos enteros

#### Código fuente

```investdsl
investment Universidad {
    initial: 5000;
    monthly: 300;
    annual_rate: 7%;
    years: 5;
}
```

#### Secuencia de terminales

```text
INVESTMENT ID LBRACE
INITIAL COLON INTEGER SEMICOLON
MONTHLY COLON INTEGER SEMICOLON
ANNUAL_RATE COLON PERCENTAGE SEMICOLON
YEARS COLON INTEGER SEMICOLON
RBRACE EOF
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ investmentDecl EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON number SEMICOLON
  MONTHLY COLON number SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON INTEGER SEMICOLON
  MONTHLY COLON number SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON INTEGER SEMICOLON
  MONTHLY COLON INTEGER SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF
```

#### Producciones aplicadas

| Paso | No terminal reemplazado | Producción aplicada |
| --- | --- | --- |
| 1 | `program` | `program → statements EOF` |
| 2 | `statements` | `statements → statement` |
| 3 | `statement` | `statement → investmentDecl` |
| 4 | `investmentDecl` | Producción completa de la declaración de inversión |
| 5 | Primer `number`, correspondiente a `initial` | `number → INTEGER` |
| 6 | Segundo `number`, correspondiente a `monthly` | `number → INTEGER` |

#### Correspondencia con los lexemas

| Aparición del token | Lexema |
| --- | --- |
| `ID` de la inversión | `Universidad` |
| `INTEGER` de `initial` | `5000` |
| `INTEGER` de `monthly` | `300` |
| `PERCENTAGE` de `annual_rate` | `7%` |
| `INTEGER` de `years` | `5` |

#### Interpretación

La derivación termina con una cadena formada únicamente por terminales. Esto demuestra que la estructura del ejemplo puede generarse mediante la gramática.

Primero se deriva una declaración de inversión. Después se reemplaza el `number` de `initial` y finalmente el `number` de `monthly`, respetando el orden más a la izquierda.

El valor de `years` no necesita una expansión adicional porque su posición exige directamente el terminal `INTEGER`.


### Ejemplo 2: capital inicial decimal y aporte entero

#### Código fuente

```investdsl
investment Vivienda {
    initial: 10000.50;
    monthly: 500;
    annual_rate: 6%;
    years: 10;
}
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ investmentDecl EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON number SEMICOLON
  MONTHLY COLON number SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON DECIMAL SEMICOLON
  MONTHLY COLON number SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON DECIMAL SEMICOLON
  MONTHLY COLON INTEGER SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF
```

#### Correspondencia con los lexemas

| Aparición del token | Lexema |
| --- | --- |
| `ID` de la inversión | `Vivienda` |
| `DECIMAL` de `initial` | `10000.50` |
| `INTEGER` de `monthly` | `500` |
| `PERCENTAGE` de `annual_rate` | `6%` |
| `INTEGER` de `years` | `10` |

Primero se aplica `number → DECIMAL` para el capital inicial. Después se aplica `number → INTEGER` para el aporte mensual.

### Ejemplo 3: capital inicial entero y aporte decimal

#### Código fuente

```investdsl
investment Retiro {
    initial: 2000;
    monthly: 150.75;
    annual_rate: 8.5%;
    years: 20;
}
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ investmentDecl EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON number SEMICOLON
  MONTHLY COLON number SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON INTEGER SEMICOLON
  MONTHLY COLON number SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON INTEGER SEMICOLON
  MONTHLY COLON DECIMAL SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF
```

#### Correspondencia con los lexemas

| Aparición del token | Lexema |
| --- | --- |
| `ID` de la inversión | `Retiro` |
| `INTEGER` de `initial` | `2000` |
| `DECIMAL` de `monthly` | `150.75` |
| `PERCENTAGE` de `annual_rate` | `8.5%` |
| `INTEGER` de `years` | `20` |

Se desarrolla primero el monto inicial como entero y luego el aporte mensual como decimal. `8.5%` se reconoce como un solo token `PERCENTAGE`.

### Ejemplo 4: ambos montos decimales

#### Código fuente

```investdsl
investment Negocio {
    initial: 7500.25;
    monthly: 450.50;
    annual_rate: 9.25%;
    years: 8;
}
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ investmentDecl EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON number SEMICOLON
  MONTHLY COLON number SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON DECIMAL SEMICOLON
  MONTHLY COLON number SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF

⇒ INVESTMENT ID LBRACE
  INITIAL COLON DECIMAL SEMICOLON
  MONTHLY COLON DECIMAL SEMICOLON
  ANNUAL_RATE COLON PERCENTAGE SEMICOLON
  YEARS COLON INTEGER SEMICOLON
  RBRACE EOF
```

#### Correspondencia con los lexemas

| Aparición del token | Lexema |
| --- | --- |
| `ID` de la inversión | `Negocio` |
| Primer `DECIMAL`, de `initial` | `7500.25` |
| Segundo `DECIMAL`, de `monthly` | `450.50` |
| `PERCENTAGE` de `annual_rate` | `9.25%` |
| `INTEGER` de `years` | `8` |

Se aplica `number → DECIMAL` dos veces, primero para `initial` y después para `monthly`.

Los cuatro ejemplos de inversión cubren todas las combinaciones de INTEGER y DECIMAL en los dos parámetros que utilizan la regla `number`.

## 3. Declaraciones de escenario

Los escenarios tienen una estructura fija. Sus ejemplos cambian los nombres y porcentajes, pero producen la misma secuencia de tipos de token.

### Ejemplo 1: escenario conservador

#### Código fuente

```investdsl
scenario Conservador {
    rate: 4%;
}
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ scenarioDecl EOF

⇒ SCENARIO ID LBRACE
  RATE COLON PERCENTAGE SEMICOLON
  RBRACE EOF
```

#### Correspondencia con los lexemas

| Token | Lexema |
| --- | --- |
| `ID` | `Conservador` |
| `PERCENTAGE` | `4%` |

### Ejemplo 2: escenario moderado

#### Código fuente

```investdsl
scenario Moderado {
    rate: 6.5%;
}
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ scenarioDecl EOF

⇒ SCENARIO ID LBRACE
  RATE COLON PERCENTAGE SEMICOLON
  RBRACE EOF
```

#### Correspondencia con los lexemas

| Token | Lexema |
| --- | --- |
| `ID` | `Moderado` |
| `PERCENTAGE` | `6.5%` |

### Ejemplo 3: escenario optimista

#### Código fuente

```investdsl
scenario Optimista {
    rate: 10.5%;
}
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ scenarioDecl EOF

⇒ SCENARIO ID LBRACE
  RATE COLON PERCENTAGE SEMICOLON
  RBRACE EOF
```

#### Correspondencia con los lexemas

| Token | Lexema |
| --- | --- |
| `ID` | `Optimista` |
| `PERCENTAGE` | `10.5%` |

### Ejemplo 4: escenario sin rendimiento

#### Código fuente

```investdsl
scenario SinRendimiento {
    rate: 0%;
}
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ scenarioDecl EOF

⇒ SCENARIO ID LBRACE
  RATE COLON PERCENTAGE SEMICOLON
  RBRACE EOF
```

#### Correspondencia con los lexemas

| Token | Lexema |
| --- | --- |
| `ID` | `SinRendimiento` |
| `PERCENTAGE` | `0%` |

El porcentaje cero cumple también la regla semántica que permite tasas mayores o iguales a cero.

## 4. Solicitudes de simulación

Los siguientes ejemplos muestran la estructura sintáctica de las solicitudes.

Para que cada solicitud sea aceptada por el análisis semántico, las inversiones y los escenarios utilizados deben declararse antes de ella en el mismo programa.

### Ejemplo 1: simulación simple de Universidad

#### Código fuente

```investdsl
simulate Universidad;
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ simulateStmt EOF

⇒ SIMULATE ID usingClause SEMICOLON EOF

⇒ SIMULATE ID SEMICOLON EOF
```

#### Correspondencia con los lexemas

| Token | Lexema |
| --- | --- |
| `ID` de la inversión | `Universidad` |

La última producción aplicada es `usingClause → ε`. Por eso, la sentencia no incluye un escenario.

### Ejemplo 2: simulación simple de Vivienda

#### Código fuente

```investdsl
simulate Vivienda;
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ simulateStmt EOF

⇒ SIMULATE ID usingClause SEMICOLON EOF

⇒ SIMULATE ID SEMICOLON EOF
```

#### Correspondencia con los lexemas

| Token | Lexema |
| --- | --- |
| `ID` de la inversión | `Vivienda` |

También se aplica `usingClause → ε`. La secuencia de tipos de token coincide con la del ejemplo anterior, aunque el identificador tiene otro lexema.

### Ejemplo 3: simulación con escenario conservador

#### Código fuente

```investdsl
simulate Universidad using Conservador;
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ simulateStmt EOF

⇒ SIMULATE ID usingClause SEMICOLON EOF

⇒ SIMULATE ID USING ID SEMICOLON EOF
```

#### Correspondencia con los lexemas

| Aparición del token | Lexema |
| --- | --- |
| Primer `ID`, de la inversión | `Universidad` |
| Segundo `ID`, del escenario | `Conservador` |

La última producción aplicada es `usingClause → USING ID`.

### Ejemplo 4: simulación con escenario optimista

#### Código fuente

```investdsl
simulate Retiro using Optimista;
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ simulateStmt EOF

⇒ SIMULATE ID usingClause SEMICOLON EOF

⇒ SIMULATE ID USING ID SEMICOLON EOF
```

#### Correspondencia con los lexemas

| Aparición del token | Lexema |
| --- | --- |
| Primer `ID`, de la inversión | `Retiro` |
| Segundo `ID`, del escenario | `Optimista` |

También se aplica `usingClause → USING ID`.

Estos cuatro ejemplos cubren las dos alternativas de `usingClause`: incluir un escenario o utilizar la cadena vacía.

## 5. Solicitudes de comparación

La comparación tiene una estructura fija:

COMPARE ID VS ID FOR ID SEMICOLON

Los dos primeros identificadores corresponden a escenarios y el tercero a una inversión.

Para superar el análisis semántico, las declaraciones deben aparecer antes de la comparación y los dos nombres de escenarios deben ser diferentes.

### Ejemplo 1: Conservador frente a Optimista para Universidad

#### Código fuente

```investdsl
compare Conservador vs Optimista for Universidad;
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ compareStmt EOF

⇒ COMPARE ID VS ID FOR ID SEMICOLON EOF
```

#### Correspondencia con los lexemas

| Aparición del token | Lexema |
| --- | --- |
| Primer `ID`, del primer escenario | `Conservador` |
| Segundo `ID`, del segundo escenario | `Optimista` |
| Tercer `ID`, de la inversión | `Universidad` |

### Ejemplo 2: Conservador frente a Moderado para Vivienda

#### Código fuente

```investdsl
compare Conservador vs Moderado for Vivienda;
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ compareStmt EOF

⇒ COMPARE ID VS ID FOR ID SEMICOLON EOF
```

#### Correspondencia con los lexemas

| Aparición del token | Lexema |
| --- | --- |
| Primer `ID`, del primer escenario | `Conservador` |
| Segundo `ID`, del segundo escenario | `Moderado` |
| Tercer `ID`, de la inversión | `Vivienda` |

### Ejemplo 3: Moderado frente a Optimista para Retiro

#### Código fuente

```investdsl
compare Moderado vs Optimista for Retiro;
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ compareStmt EOF

⇒ COMPARE ID VS ID FOR ID SEMICOLON EOF
```

#### Correspondencia con los lexemas

| Aparición del token | Lexema |
| --- | --- |
| Primer `ID`, del primer escenario | `Moderado` |
| Segundo `ID`, del segundo escenario | `Optimista` |
| Tercer `ID`, de la inversión | `Retiro` |

### Ejemplo 4: SinRendimiento frente a Conservador para Negocio

#### Código fuente

```investdsl
compare SinRendimiento vs Conservador for Negocio;
```

#### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement EOF

⇒ compareStmt EOF

⇒ COMPARE ID VS ID FOR ID SEMICOLON EOF
```

#### Correspondencia con los lexemas

| Aparición del token | Lexema |
| --- | --- |
| Primer `ID`, del primer escenario | `SinRendimiento` |
| Segundo `ID`, del segundo escenario | `Conservador` |
| Tercer `ID`, de la inversión | `Negocio` |

Los cuatro ejemplos comparten la misma derivación a nivel de tipos de token. Las diferencias se encuentran en los lexemas de sus identificadores.

## 6. Derivación de un programa con varias sentencias

Este ejemplo adicional muestra cómo se utiliza la producción recursiva de `statements`.

### Código fuente

```investdsl
scenario Conservador {
    rate: 4%;
}

scenario Optimista {
    rate: 10.5%;
}
```

### Derivación más a la izquierda

```text
program

⇒ statements EOF

⇒ statement statements EOF

⇒ scenarioDecl statements EOF

⇒ SCENARIO ID LBRACE RATE COLON PERCENTAGE SEMICOLON RBRACE
  statements EOF

⇒ SCENARIO ID LBRACE RATE COLON PERCENTAGE SEMICOLON RBRACE
  statement EOF

⇒ SCENARIO ID LBRACE RATE COLON PERCENTAGE SEMICOLON RBRACE
  scenarioDecl EOF

⇒ SCENARIO ID LBRACE RATE COLON PERCENTAGE SEMICOLON RBRACE
  SCENARIO ID LBRACE RATE COLON PERCENTAGE SEMICOLON RBRACE EOF
```

### Correspondencia con los lexemas

| Aparición del token | Lexema |
| --- | --- |
| Primer `ID` | `Conservador` |
| Primer `PERCENTAGE` | `4%` |
| Segundo `ID` | `Optimista` |
| Segundo `PERCENTAGE` | `10.5%` |

Primero se aplica `statements → statement statements` para permitir otra sentencia.

Se desarrolla completamente la primera sentencia antes de reemplazar el no terminal `statements` que queda a su derecha. Después se aplica `statements → statement` para generar la última sentencia.

`EOF` aparece una sola vez, al final de todo el programa.

## 7. Resumen de cobertura

| Construcción | Ejemplos documentados | Variaciones mostradas |
| --- | --- | --- |
| Declaración de inversión | 4 | Las cuatro combinaciones de montos enteros y decimales |
| Declaración de escenario | 4 | Porcentajes con parte entera, con parte decimal y con valor cero |
| Solicitud de simulación | 4 | Dos solicitudes simples y dos con escenario |
| Solicitud de comparación | 4 | Diferentes pares de escenarios e inversiones |
| Programa con varias sentencias | 1 adicional | Uso de la producción recursiva de `statements` |

Las derivaciones demuestran que las estructuras pueden generarse mediante la gramática. No representan resultados de ejecución ni sustituyen las pruebas del lexer, parser o analizador semántico.