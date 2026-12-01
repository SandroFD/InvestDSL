# Análisis semántico de InvestDSL

El análisis semántico comprueba restricciones de alcance, categorías de símbolos y validez de dominio que no pueden resolverse únicamente mediante el analizador léxico o la gramática libre de contexto.

## 1. Implementación (AST + Tabla de símbolos)

El front-end del compilador separa explícitamente la construcción del AST y la verificación semántica:

1. `src/ast_builder.py` convierte el *Parse Tree* de ANTLR4 en un **AST** (`src/ast_nodes.py`) conservando las ubicaciones (`línea`, `columna`) de cada identificador y literal.
2. `src/symbol_table.py` implementa la **Tabla de símbolos** con espacios de nombres separados por categoría (`InvestmentSymbol` y `ScenarioSymbol`).
3. `src/semantic_analyzer.py` recorre las sentencias del AST en orden secuencial, registra las declaraciones, comprueba **9 errores semánticos distintos (`SEM01`–`SEM09`)** y recopila las sentencias `simulate` y `compare` validadas para el back-end.

Los identificadores distinguen mayúsculas y minúsculas. Las inversiones y los escenarios se almacenan en tablas separadas, por lo que una inversión y un escenario pueden compartir nombre siempre que ambos hayan sido declarados en sus respectivas categorías.

---

## 2. Catálogo de errores semánticos verificados (`SEM01`–`SEM09`)

| Código | Categoría del error | Regla verificada | Ejemplo inválido |
| :--- | :--- | :--- | :--- |
| `SEM01` | Declaración duplicada de inversión | No se permiten dos declaraciones `investment` con el mismo nombre. | Dos bloques `investment Universidad { ... }` |
| `SEM02` | Declaración duplicada de escenario | No se permiten dos declaraciones `scenario` con el mismo nombre. | Dos bloques `scenario Conservador { ... }` |
| `SEM03` | Inversión no declarada | Toda inversión referenciada en `simulate` o `compare` debe haberse declarado previamente en el programa. | `simulate Inexistente;` |
| `SEM04` | Escenario no declarado | Todo escenario referenciado en `simulate ... using` o `compare` debe haberse declarado previamente. | `simulate Universidad using Ausente;` |
| `SEM05` | Incompatibilidad de categoría (tipo de símbolo) | Se prohíbe usar un símbolo declarado únicamente como `scenario` donde se exige una `investment`, o viceversa. | `simulate Conservador;` (cuando `Conservador` solo es escenario) o `simulate Universidad using Universidad;` (cuando `Universidad` solo es inversión) |
| `SEM06` | Monto financiero negativo | Los parámetros `initial` y `monthly` deben ser mayores o iguales a `0`. El valor `0` sí está permitido. | `initial: -1000.50;` o `monthly: -300;` |
| `SEM07` | Tasa de rendimiento negativa | Los parámetros `annual_rate` y `rate` deben ser mayores o iguales a `0%`. Una tasa de `0%` sí está permitida. | `annual_rate: -6.5%;` o `rate: -2%;` |
| `SEM08` | Duración fuera de rango | El parámetro `years` debe ser un entero mayor que `0` y no mayor a `1000` (el parser garantiza que sea entero; la cota superior evita desbordamientos y ciclos excesivos en la generación LLVM). | `years: 0;`, `years: -5;` o `years: 1001;` |
| `SEM09` | Comparación de un escenario consigo mismo | La instrucción `compare A vs B for Inv;` exige dos escenarios con nombres distintos (`A != B`). | `compare Conservador vs Conservador for Universidad;` |

---

## 3. Reglas de alcance y precedencia de diagnósticos

* **Declaración previa obligatoria**: las sentencias se analizan de arriba hacia abajo; referenciar una inversión o escenario antes de su declaración dispara `SEM03`/`SEM04`.
* **Resolución de `SEM05` vs. `SEM03`/`SEM04`**: al comprobar una referencia que espera una inversión (o un escenario), primero se busca en la tabla esperada. Si no está allí pero sí existe en la tabla opuesta, se reporta `SEM05` (incompatibilidad de categoría); si no existe en ninguna tabla, se reporta `SEM03` o `SEM04`.
* **Recuperación dentro del análisis semántico**: el analizador reporta todos los errores semánticos encontrados en el archivo (con línea, columna y código `[SEMxx]`) en una sola pasada, y `src/main.py` detiene la compilación antes de la generación de código si existe al menos un error.

---

## 4. Casos de prueba del front-end

Todos los archivos de `examples/` se validan de forma automatizada en `tests/test_frontend.py` y pueden ejecutarse desde consola con `src/main.py`:

| Archivo en `examples/` | Resultado observado | Códigos / Etapa |
| :--- | :--- | :--- |
| `01_inversion_basica.invest` | Aceptado (sin operaciones ejecutables) | Sin errores |
| `02_programa_completo.invest` | Aceptado (2 `simulate`, 1 `compare`) | Sin errores |
| `03_valores_negativos.invest` | Rechazado (5 errores semánticos) | `SEM06` (×2), `SEM07` (×2), `SEM08` |
| `04_error_lexico.invest` | Rechazado (carácter `@`) | Léxico |
| `05_error_sintactico.invest` | Rechazado (falta `;`) | Sintáctico |
| `06_orden_incorrecto.invest` | Rechazado (`monthly` antes de `initial`) | Sintáctico |
| `07_porcentaje_incorrecto.invest` | Rechazado (`rate: 4;` sin `%`) | Sintáctico |
| `08_declaraciones_duplicadas.invest` | Rechazado (2 errores semánticos) | `SEM01`, `SEM02` |
| `09_referencias_no_declaradas.invest` | Rechazado (5 errores semánticos) | `SEM03` (×2), `SEM04` (×3) |
| `10_comparacion_y_plazo_invalidos.invest` | Rechazado (2 errores semánticos) | `SEM08`, `SEM09` |
| `11_valores_cero_validos.invest` | Aceptado (`0` en montos y tasa) | Sin errores |
| `12_incompatibilidad_categoria.invest` | Rechazado (4 errores de tipo de símbolo) | `SEM05` (×4) |
| `13_uso_antes_de_declarar.invest` | Rechazado (uso previo a declaración) | `SEM03`, `SEM04` |
| `14_mismo_nombre_categorias_distintas.invest` | Aceptado (tablas separadas por categoría) | Sin errores |
| `15_simulacion_tasa_cero.invest` | Aceptado (caso base de verificación a tasa `0%`) | Sin errores |
| `16_capitalizacion_mensual_y_comparacion.invest` | Aceptado (tasa positiva `12%`, `using` y `compare`) | Sin errores |
