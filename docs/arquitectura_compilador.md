# Arquitectura del compilador InvestDSL

## 1. Visión general

El compilador de **InvestDSL** sigue la arquitectura clásica de dos grandes etapas estudiada en el curso:

1. **Front-end (análisis)**: transforma el archivo fuente `.invest` en un flujo de tokens, valida su estructura gramatical, construye un **Árbol de Sintaxis Abstracta (AST)**, gestiona la **Tabla de símbolos** y comprueba las reglas del **Análisis semántico**.
2. **Back-end (generación de código y optimización)**: recibe el AST validado y la tabla de símbolos para generar **LLVM IR (`.ll`)** (representación intermedia lineal en forma SSA organizada en bloques básicos), aplicar pases de optimización de LLVM (`-O2`) y compilar a código máquina nativo mediante el motor MCJIT de `llvmlite` para ejecutar las simulaciones y comparaciones financieras.

```mermaid
flowchart TD
    A["Programa fuente (.invest)"] --> B["Analizador léxico\n(ANTLR4: InvestDSLLexer.g4)"]
    B -->|"Flujo de tokens"| C["Analizador sintáctico\n(ANTLR4: InvestDSLParser.g4)"]
    C -->|"Árbol de análisis (Parse Tree)"| D["Constructor de AST\n(src/ast_builder.py)"]
    D -->|"AST (src/ast_nodes.py)"| E["Analizador semántico\n(src/semantic_analyzer.py)"]
    E <--> F["Tabla de símbolos\n(src/symbol_table.py)"]
    E -->|"AST validado + Operaciones"| G["Generador LLVM IR\n(src/llvm_codegen.py)"]
    G -->|"IR lineal + Bloques básicos (.ll)"| H["Optimizador LLVM -O2\n(src/llvm_runner.py)"]
    H -->|"LLVM IR optimizado"| I["Compilación JIT a código nativo\n(llvmlite MCJIT)"]
    I --> J["Resultados de simulate y compare"]

    B -.->|"Errores léxicos"| ERR["Reporte con línea y columna\n(detiene compilación)"]
    C -.->|"Errores sintácticos"| ERR
    E -.->|"Errores semánticos (SEM01-SEM09)"| ERR
```

---

## 2. Módulos implementados (Front-end y Back-end)

| Módulo | Responsabilidad | Concepto del curso asociado |
| :--- | :--- | :--- |
| `grammar/InvestDSLLexer.g4` | Definición de tokens y expresiones regulares (palabras reservadas, identificadores, enteros, decimales, porcentajes y espacios ignorados). | Análisis léxico, expresiones regulares y autómatas. |
| `grammar/InvestDSLParser.g4` | Gramática libre de contexto `LL(1)` para las 4 construcciones del lenguaje (`investment`, `scenario`, `simulate`, `compare`). Se mantiene estable respecto al Hito 1. | Análisis sintáctico y gramáticas libres de contexto. |
| `src/generated/` | Código Python generado automáticamente por ANTLR `4.13.2` (`-visitor -no-listener`). | Herramientas generadoras de analizadores. |
| `src/ast_nodes.py` | Definición de nodos inmutables del AST (`Program`, `InvestmentDecl`, `ScenarioDecl`, `SimulateStmt`, `CompareStmt`) y ubicaciones `SourceLocation`. | Árbol de Sintaxis Abstracta (AST). |
| `src/ast_builder.py` | Visitor sobre el árbol de análisis de ANTLR que transforma el *Parse Tree* en un AST limpio, eliminando símbolos sintácticos auxiliares (`{`, `}`, `:`, `;`). | Traducción dirigida por sintaxis / construcción de AST. |
| `src/symbol_table.py` | Tabla de símbolos tipada (`InvestmentSymbol`, `ScenarioSymbol`) con espacios de nombres separados por categoría y consultas para verificación de alcance y tipo. | Tabla de símbolos y manejo de alcance. |
| `src/semantic_analyzer.py` | Recorre el AST en orden secuencial, registra declaraciones, valida 9 errores semánticos (`SEM01`–`SEM09`) y recopila las sentencias ejecutables (`simulate`, `compare`). | Análisis semántico, alcance y verificación de tipos. |
| `src/diagnostics.py` | Recolección y formato de diagnósticos de errores léxicos, sintácticos y semánticos (`ErrorCollector`, `mostrar_errores`). | Manejo y reporte de errores del compilador. |
| `src/frontend.py` | Orquesta el pipeline completo del front-end (`analyze_file`, `analyze_source`) y detiene la compilación ante el primer bloque con errores. | Integración de fases del front-end. |
| `src/main.py` | Interfaz de línea de comandos del compilador (`python src/main.py archivo.invest`, con `--dump-ast`, `--check-only`, `--emit-ir`, `--save-ir` y `--no-opt`). | Driver del compilador. |
| `src/llvm_codegen.py` | Genera el módulo LLVM IR (`@investdsl_simulate`, `@investdsl_eval_plan`, `@investdsl_compare_plan`, `@investdsl_op_k`) con bloques básicos explícitos. | Generación de código e IR lineal con bloques básicos. |
| `src/llvm_runner.py` | Verifica el LLVM IR, ejecuta los pases de optimización `-O2` (New Pass Manager) y compila/ejecuta a código nativo vía MCJIT. | Optimización independiente de máquina y generación de código nativo. |
| `src/lexer_driver.py` y `src/parser_driver.py` | Drivers independientes heredados del Hito 1 para inspección aislada de tokens y árbol sintáctico. | Pruebas unitarias por fase. |

---

## 3. Evolución desde el Hito 1

En el Hito 1, el análisis semántico recorría directamente el *Parse Tree* de ANTLR (`src/semantic_visitor.py`) usando diccionarios simples y descartando las sentencias `simulate` y `compare` tras validarlas.

Para los Hitos 2 y 3 se introdujeron tres mejoras arquitectónicas clave sin alterar la gramática aprobada:

1. **Separación entre *Parse Tree* y AST**: desacopla la sintaxis concreta de ANTLR de la lógica semántica y de la generación de código.
2. **Tabla de símbolos formal y verificación de categoría (`SEM05`)**: permite distinguir entre un identificador inexistente (`SEM03`/`SEM04`) y un identificador declarado con categoría/tipo incompatible (`SEM05`).
3. **Captura ordenada de operaciones ejecutables**: `SemanticResult.operations` entrega al back-end la lista validada de `SimulateStmt` y `CompareStmt` en el orden exacto del programa fuente.

---

## 4. Back-end LLVM implementado (`src/llvm_codegen.py` y `src/llvm_runner.py`)

A partir de `SemanticResult` (AST + Tabla de símbolos + Operaciones), el back-end con **`llvmlite 0.50.0` (LLVM 22.1.0)** genera y ejecuta el módulo LLVM IR:

* **`@investdsl_simulate(double %initial, double %monthly, double %annual_rate, i64 %years) -> double`**: implementa la capitalización mensual con 4 bloques básicos explícitos (`entry`, `loop.cond`, `loop.body`, `loop.end`), manteniendo `months`, `monthly_rate` y `growth_factor = 1.0 + monthly_rate` como invariantes fuera del ciclo.
* **`@investdsl_eval_plan(...)`**: invoca `@investdsl_simulate` y calcula en LLVM IR `total_monthly`, `contributed`, `profit` y `final_balance`.
* **`@investdsl_compare_plan(...)`**: emitido cuando existen sentencias `compare`; invoca `@investdsl_eval_plan` para cada escenario sobre la misma inversión y calcula las diferencias (`fsub`) en LLVM IR.
* **`@investdsl_op_k(ptr %out_metrics)`**: función compilada para cada `simulate` o `compare` en el orden del programa fuente.
* **Optimización y ejecución (`LLVMRunner`)**: verifica el IR, aplica pases `-O2` (promoción `mem2reg` a SSA con nodos `phi`, *loop rotation*, *inlining* y *constant folding*) y compila a código máquina nativo x86-64 mediante **MCJIT**. Más detalles en `docs/generacion_llvm.md`.
