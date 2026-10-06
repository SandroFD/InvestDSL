# Análisis semántico de InvestDSL

El análisis semántico comprueba restricciones que no se resuelven
únicamente con los tokens o la estructura del programa.

La implementación utiliza un visitor que recorre el árbol producido
por el parser. Se mantienen dos diccionarios como tabla de símbolos:
uno para las inversiones y otro para los escenarios.

## Reglas implementadas

- No se permiten dos inversiones con el mismo nombre.
- No se permiten dos escenarios con el mismo nombre.
- Las inversiones y los escenarios deben declararse antes de utilizarse.
- initial y monthly deben ser mayores o iguales a cero.
- annual_rate y rate deben ser mayores o iguales a cero.
- years debe ser mayor que cero. El parser ya exige que sea entero.
- compare debe utilizar dos escenarios con nombres diferentes.

Los nombres distinguen mayúsculas y minúsculas. Las inversiones y
los escenarios se registran por separado, por lo que una inversión
y un escenario pueden compartir un nombre.

## Ejemplos de errores semánticos

### Declaración duplicada

Si se declara una segunda inversión llamada Universidad, el programa
es rechazado porque ese nombre ya está registrado como inversión.

La misma comprobación se aplica a los escenarios.

### Referencia no declarada

La instrucción `simulate Inexistente;` tiene una estructura válida,
pero es rechazada si la inversión Inexistente no fue declarada antes.

También se comprueban el escenario de simulate using y las tres
referencias utilizadas en compare.

### Valor fuera del rango permitido

Un valor como `monthly: -300;` es reconocido por el lexer y aceptado
por el parser, pero es rechazado por el analizador semántico.

Los montos y las tasas pueden ser cero. En cambio, years debe ser
estrictamente positivo.

## Pruebas realizadas

Todos estos casos se ejecutaron con src/main.py.

| Archivo en examples/ | Resultado observado |
|---|---|
| 02_programa_completo.invest | Aceptado |
| 03_valores_negativos.invest | Cinco errores semánticos por valores negativos |
| 08_declaraciones_duplicadas.invest | Dos errores por nombres duplicados |
| 09_referencias_no_declaradas.invest | Cinco errores por referencias no declaradas |
| 10_comparacion_y_plazo_invalidos.invest | Dos errores: años en cero y escenarios iguales |
| 11_valores_cero_validos.invest | Aceptado |

Los errores incluyen la línea, la columna y una descripción.
El driver ejecuta el análisis semántico únicamente si las etapas
léxica y sintáctica terminan sin errores.

Esta versión valida el programa y registra sus declaraciones.
La ejecución de simulaciones y la generación de código quedan
para etapas posteriores.