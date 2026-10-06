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