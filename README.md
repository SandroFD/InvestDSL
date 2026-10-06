# InvestDSL

InvestDSL es un lenguaje específico de dominio orientado a la definición, simulación y comparación de planes de ahorro e inversión.

Proyecto desarrollado para el curso de Teoría de Compiladores.

## Estado del proyecto

Actualmente se encuentra en desarrollo el Hito 1, correspondiente al diseño inicial del lenguaje y la implementación de los analizadores léxico, sintáctico y semántico.

## Analizador léxico

El lexer de InvestDSL está implementado con ANTLR 4.13.2 y genera
código Python. Reconoce palabras reservadas, identificadores, números,
porcentajes y símbolos, e informa caracteres no reconocidos.

### Preparación en Windows / PowerShell

Desde la raíz del repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

El entorno se probó con Python 3.13.7.

### Ejecución

```powershell
.\.venv\Scripts\python.exe ".\src\lexer_driver.py" ".\examples\01_inversion_basica.invest"
```

El programa muestra el tipo de token, su lexema, línea y columna.

### Casos de prueba

- `01_inversion_basica.invest`: inversión con enteros, decimales y porcentaje.
- `02_programa_completo.invest`: ejemplos de investment, scenario, simulate y compare.
- `03_valores_negativos.invest`: números y porcentajes negativos. Se reconocen léxicamente; su rechazo corresponde al análisis semántico.
- `04_error_lexico.invest`: contiene `@` y debe mostrar un error léxico.

Para ejecutar otro caso, cambia el nombre del archivo en el comando.
El driver actual continúa mostrando los tokens después de detectar
un error léxico. Esta etapa todavía no valida la sintaxis ni la semántica.

### Regeneración del lexer

Los archivos generados están incluidos en `src/generated/`.
Si se modifica la gramática, deben regenerarse; no deben editarse manualmente.

Se necesita Java y el archivo `antlr-4.13.2-complete.jar`, disponible en:
https://www.antlr.org/download/antlr-4.13.2-complete.jar

Coloca el JAR en `tools/` y ejecuta:

```powershell
java -jar ".\tools\antlr-4.13.2-complete.jar" -Dlanguage=Python3 -Xexact-output-dir -o ".\src\generated" ".\grammar\InvestDSLLexer.g4"
```

## Analizador sintáctico

El parser comprueba la estructura de las cuatro construcciones de
InvestDSL utilizando los tokens del lexer.

### Ejecución

Desde la raíz del repositorio:

```powershell
.\.venv\Scripts\python.exe ".\src\parser_driver.py" ".\examples\02_programa_completo.invest"
```

El driver primero realiza el análisis léxico. Si detecta errores,
detiene el proceso antes de ejecutar el parser.

Si ambas etapas terminan sin errores, muestra un mensaje de éxito
y el árbol de análisis. Todavía no realiza validaciones semánticas
ni ejecuta las simulaciones.

### Pruebas realizadas con el parser

| Archivo en examples/ | Resultado observado |
|---|---|
| 02_programa_completo.invest | Aceptado; reconoce las cuatro construcciones |
| 03_valores_negativos.invest | Aceptado léxica y sintácticamente; requiere validación semántica |
| 04_error_lexico.invest | Rechazado por el carácter @ |
| 05_error_sintactico.invest | Rechazado por faltar el punto y coma |
| 06_orden_incorrecto.invest | Rechazado por comenzar con monthly en lugar de initial |
| 07_porcentaje_incorrecto.invest | Rechazado por usar un entero donde se exige un porcentaje |

### Regeneración del parser

Después de generar el lexer, ejecuta:

```powershell
java -jar ".\tools\antlr-4.13.2-complete.jar" -Dlanguage=Python3 -visitor -no-listener -Xexact-output-dir -lib ".\src\generated" -o ".\src\generated" ".\grammar\InvestDSLParser.g4"
```

La opción -visitor genera la clase base para recorrer el árbol
durante el análisis semántico.

## Driver integrado y análisis semántico

Para ejecutar las tres etapas de análisis:

```powershell
.\.venv\Scripts\python.exe ".\src\main.py" ".\examples\02_programa_completo.invest"
```

El driver realiza el análisis léxico, sintáctico y semántico.
Si una etapa detecta errores, detiene el proceso antes de continuar
con la siguiente.

Cuando el programa es aceptado, muestra los nombres de las inversiones
y los escenarios registrados.

Las reglas y los resultados de las pruebas están documentados en
[Análisis semántico](docs/semantica_investdsl.md).

## Gramática y derivaciones

La documentación de la sintaxis de InvestDSL se encuentra en:

- [Gramática libre de contexto](docs/gramatica_investdsl.md): definición formal, producciones en BNF y relación con la gramática implementada en ANTLR.
- [Derivaciones más a la izquierda](docs/derivaciones_investdsl.md): cuatro ejemplos por construcción y un ejemplo adicional de un programa con varias sentencias.

Las derivaciones utilizan tipos de token como terminales. Los lexemas concretos se presentan por separado.

Las reglas auxiliares de la representación BNF son equivalentes a las repeticiones y opciones del parser actual; no requieren modificar los archivos `.g4`.