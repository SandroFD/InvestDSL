# InvestDSL

**InvestDSL** es un lenguaje específico de dominio (DSL) y su compilador completo orientado a la definición, simulación y comparación de planes de ahorro e inversión con capitalización mensual.

Proyecto desarrollado para el curso de **Teoría de Compiladores** (UPC).

---

## Estado del proyecto (Trabajo Final — Hito 3)

El compilador implementa de extremo a extremo el **front-end** y el **back-end**:

1. **Analizador léxico y sintáctico** con **ANTLR 4.13.2** (destino Python 3).
2. **Árbol de Sintaxis Abstracta (AST)** y **Tabla de símbolos** con espacios de nombres separados por categoría (`investment` y `scenario`).
3. **Analizador semántico completo** que verifica **9 errores semánticos diferenciados (`SEM01`–`SEM09`)**, incluyendo alcance, duplicados, incompatibilidad de categoría/tipo de símbolo y restricciones de dominio.
4. **Generación de código y optimización con LLVM** mediante **`llvmlite 0.50.0` (LLVM 22.1.0)**: emite LLVM IR (`.ll`) con bloques básicos explícitos, aplica optimizaciones `-O2` y compila a código máquina nativo mediante **MCJIT** para ejecutar `simulate`, `simulate ... using ...` y `compare`.
5. **Validación automatizada**: 29 pruebas en `tests/` cubriendo los 16 ejemplos de `examples/`, casos borde y verificación numérica contra `Decimal` y fórmula matemática cerrada.

---

## Preparación del entorno (Windows / PowerShell)

Desde la raíz del repositorio (probado con **Python 3.13.7**):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Dependencias instaladas (`requirements.txt`):
* `antlr4-python3-runtime==4.13.2`
* `llvmlite==0.50.0`

---

## Uso del compilador

### Ejecución completa (front-end + LLVM IR + optimización `-O2` + MCJIT)

```powershell
.\.venv\Scripts\python.exe .\src\main.py .\examples\02_programa_completo.invest
```

### Opciones de línea de comandos (`src/main.py`)

| Opción | Descripción |
| :--- | :--- |
| `--dump-ast` | Muestra el Árbol de Sintaxis Abstracta (AST) construido. |
| `--check-only` | Ejecuta únicamente el front-end (léxico, sintáctico, AST y semántico). |
| `--emit-ir` | Imprime el código LLVM IR generado (sin optimizar y optimizado `-O2`). |
| `--save-ir RUTA` | Guarda el módulo LLVM IR generado en un archivo `.ll`. |
| `--no-opt` | Desactiva los pases de optimización `-O2` de LLVM antes de ejecutar. |

Ejemplo inspeccionando el LLVM IR sin optimizar y optimizado:

```powershell
.\.venv\Scripts\python.exe .\src\main.py .\examples\15_simulacion_tasa_cero.invest --emit-ir
```

### Drivers independientes por etapa (Hito 1)

```powershell
.\.venv\Scripts\python.exe .\src\lexer_driver.py .\examples\01_inversion_basica.invest
.\.venv\Scripts\python.exe .\src\parser_driver.py .\examples\02_programa_completo.invest
```

---

## Ejecución de pruebas automatizadas

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

La suite ejecuta **29 pruebas**:
* `tests/test_frontend.py` (18 pruebas): léxico, sintáctico, AST, tabla de símbolos, `SEM01`–`SEM09` y CLI.
* `tests/test_llvm_base.py` (5 pruebas): bloques básicos en LLVM IR, `target datalayout`, optimización `mem2reg`/`-O2`, caso manual `0%`, formateo y exportación `.ll`.
* `tests/test_llvm_full.py` (6 pruebas): `simulate ... using ...`, `compare`, precisión contra `Decimal` y serie geométrica (`12%` nominal = `1%` mensual).

---

## Estructura del repositorio

```text
grammar/
  InvestDSLLexer.g4          # Reglas léxicas en ANTLR4
  InvestDSLParser.g4         # Gramática libre de contexto en ANTLR4
src/
  generated/                 # Lexer, Parser y Visitor generados por ANTLR 4.13.2
  diagnostics.py             # Recolector y formateo de errores (ANTLR4 y semántico)
  ast_nodes.py               # Nodos del Árbol de Sintaxis Abstracta (AST)
  ast_builder.py             # Construcción del AST desde el Parse Tree
  symbol_table.py            # Tabla de símbolos por categoría
  semantic_analyzer.py       # Analizador semántico (SEM01-SEM09)
  frontend.py                # Orquestador del front-end
  llvm_codegen.py            # Generador de LLVM IR (bloques básicos y funciones)
  llvm_runner.py             # Verificación, optimización -O2 y ejecución MCJIT
  main.py                    # Driver principal del compilador
  lexer_driver.py            # Driver aislado del analizador léxico
  parser_driver.py           # Driver aislado del analizador sintáctico
examples/                    # 16 programas .invest (válidos y con errores)
tests/                       # Suite automatizada de 29 pruebas unitarias y de integración
docs/                        # Especificación, gramática, derivaciones, semántica, arquitectura, LLVM y validación
```

---

## Documentación técnica

* [Especificación del lenguaje](docs/especificacion_investdsl.md)
* [Especificación léxica](docs/lexico_investdsl.md)
* [Gramática libre de contexto](docs/gramatica_investdsl.md)
* [Derivaciones más a la izquierda](docs/derivaciones_investdsl.md)
* [Análisis semántico (`SEM01`–`SEM09`)](docs/semantica_investdsl.md)
* [Arquitectura del compilador](docs/arquitectura_compilador.md)
* [Generación de código y optimización con LLVM](docs/generacion_llvm.md)
* [Plan y resultados de validación](docs/validacion_investdsl.md)

---

## Regeneración de los archivos de ANTLR (solo si se editan los `.g4`)

Los archivos generados ya están incluidos en `src/generated/` y no deben editarse manualmente. Si se modifica alguna gramática, se requiere Java y `antlr-4.13.2-complete.jar` en `tools/`:

```powershell
java -jar ".\tools\antlr-4.13.2-complete.jar" -Dlanguage=Python3 -Xexact-output-dir -o ".\src\generated" ".\grammar\InvestDSLLexer.g4"
java -jar ".\tools\antlr-4.13.2-complete.jar" -Dlanguage=Python3 -visitor -no-listener -Xexact-output-dir -lib ".\src\generated" -o ".\src\generated" ".\grammar\InvestDSLParser.g4"
```
