# Plan y resultados de validación del compilador InvestDSL

Este documento cubre tanto el **Plan de validación del compilador** (requisito acumulativo del Hito 2) como los **Resultados de la validación** obtenidos sobre el compilador completo (Hito 3).

---

## 1. Plan de validación del compilador

### 1.1 Objetivos de la validación

1. Verificar que el **analizador léxico** reconozca todos los tokens válidos y rechace caracteres no pertenecientes al alfabeto del lenguaje indicando línea y columna.
2. Verificar que el **analizador sintáctico** acepte las cuatro construcciones de la gramática vigente y rechace omisiones de delimitadores, orden incorrecto de parámetros, tipos de literal incompatibles y entradas vacías.
3. Verificar que el **AST**, la **Tabla de símbolos** y el **Analizador semántico** detecten de forma exacta e individual los **9 errores semánticos (`SEM01`–`SEM09`)**, respeten la sensibilidad a mayúsculas y conserven espacios de nombres separados entre inversiones y escenarios.
4. Verificar que el **generador LLVM IR** produzca módulos válidos (`llvm_module.verify()`), bloques básicos correctos y que la optimización `-O2` preserve exactamente la semántica respecto a la ejecución sin optimizar (`--no-opt`).
5. Verificar la **precisión numérica** del código compilado a máquina (IEEE-754 `double` en MCJIT) frente a cálculos manuales, fórmulas matemáticas cerradas y una referencia independiente en aritmética decimal (`Decimal`).

### 1.2 Estrategia y niveles de prueba

| Nivel de validación | Qué valida | Suite automatizada |
| :--- | :--- | :--- |
| **Nivel 1 — Front-end léxico y sintáctico** | Reconocimiento de tokens, rechazo de `@`, ausencia de `;`, orden fijo en `investment`, exigencia de `%` en tasas y entrada vacía. | `tests/test_frontend.py` |
| **Nivel 2 — AST, Tabla de símbolos y Semántica (`SEM01`–`SEM09`)** | Construcción de nodos del AST, orden de operaciones ejecutables, errores duplicados, no declarados, uso antes de declarar, incompatibilidad de categoría (`SEM05`), montos/tasas negativos, `years <= 0`, `compare` consigo mismo y tablas separadas. | `tests/test_frontend.py` |
| **Nivel 3 — Back-end LLVM (tasa base y estructura IR)** | Emisión de `@investdsl_simulate`, `@investdsl_eval_plan`, bloques básicos (`entry`, `loop.cond`, `loop.body`, `loop.end`), eliminación de `alloca` con `-O2`, caso manual a tasa `0%` y programa sin operaciones. | `tests/test_llvm_base.py` |
| **Nivel 4 — Back-end LLVM completo (`using` y `compare`)** | Sustitución de tasa con `using`, generación de `@investdsl_compare_plan`, precisión contra `Decimal` y serie geométrica cerrada (`12%` nominal = `1%` mensual), casos borde (solo inicial, solo aportes, empate, diferencia negativa) y equivalencia `-O2` vs. `--no-opt`. | `tests/test_llvm_full.py` |
| **Nivel 5 — Integración CLI (`src/main.py`)** | Códigos de salida (`0` éxito, `1` error), banderas `--check-only`, `--dump-ast`, `--emit-ir`, `--save-ir` y manejo de archivo inexistente. | `tests/test_frontend.py`, `tests/test_llvm_base.py`, `tests/test_llvm_full.py` |

### 1.3 Criterios de aceptación

* **100 % de pruebas automatizadas aprobadas** mediante `python -m unittest discover -s tests -v`.
* **0 regresiones** sobre los 11 archivos de prueba entregados en el Hito 1.
* **Diferencia numérica < `1e-6`** entre la ejecución JIT optimizada (`-O2`), la ejecución sin optimizar (`--no-opt`) y la referencia independiente en `Decimal` (garantizando exactitud total al formatear montos a 2 decimales).

---

## 2. Resultados de la validación

### 2.1 Ejecución de la suite automatizada

Comando ejecutado desde la raíz del repositorio:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

| Archivo de pruebas | Pruebas ejecutadas | Aprobadas | Fallidas | Estado |
| :--- | :---: | :---: | :---: | :---: |
| `tests/test_frontend.py` | 18 | 18 | 0 | APROBADO |
| `tests/test_llvm_base.py` | 5 | 5 | 0 | APROBADO |
| `tests/test_llvm_full.py` | 6 | 6 | 0 | APROBADO |
| **Total** | **29** | **29** | **0** | **100 % APROBADO** |

### 2.2 Resultados sobre los 16 programas en `examples/`

| Archivo en `examples/` | Etapa evaluada | Resultado esperado y observado | Código salida |
| :--- | :--- | :--- | :---: |
| `01_inversion_basica.invest` | Front-end + LLVM | Aceptado; compila sin operaciones ejecutables | `0` |
| `02_programa_completo.invest` | Front-end + LLVM completo | Aceptado; ejecuta 2 `simulate` y 1 `compare` | `0` |
| `03_valores_negativos.invest` | Semántico | 5 errores: `SEM06` (×2), `SEM07` (×2), `SEM08` | `1` |
| `04_error_lexico.invest` | Léxico | 1 error por carácter `@` (L1, C21) | `1` |
| `05_error_sintactico.invest` | Sintáctico | 1 error por ausencia de `;` (L1, C21) | `1` |
| `06_orden_incorrecto.invest` | Sintáctico | 1 error: `monthly` antes de `initial` (L2, C5) | `1` |
| `07_porcentaje_incorrecto.invest` | Sintáctico | 1 error: `4` en lugar de `PERCENTAGE` (L2, C11) | `1` |
| `08_declaraciones_duplicadas.invest` | Semántico | 2 errores: `SEM01` y `SEM02` | `1` |
| `09_referencias_no_declaradas.invest` | Semántico | 5 errores: `SEM03` (×2) y `SEM04` (×3) | `1` |
| `10_comparacion_y_plazo_invalidos.invest` | Semántico | 2 errores: `SEM08` (`years=0`) y `SEM09` (escenarios iguales) | `1` |
| `11_valores_cero_validos.invest` | Front-end + LLVM | Aceptado; saldo final `0.00`, ganancia `0.00` | `0` |
| `12_incompatibilidad_categoria.invest` | Semántico | 4 errores `SEM05` (inversión/escenario cruzados) | `1` |
| `13_uso_antes_de_declarar.invest` | Semántico | 2 errores: `SEM03` y `SEM04` por referencia previa a declaración | `1` |
| `14_mismo_nombre_categorias_distintas.invest` | Front-end + LLVM | Aceptado; `Base` usa `5%` y `Base using Base` usa `8%` | `0` |
| `15_simulacion_tasa_cero.invest` | Front-end + LLVM | Aceptado; saldo `2200.00`, ganancia `0.00` (caso manual `0%`) | `0` |
| `16_capitalizacion_mensual_y_comparacion.invest` | Front-end + LLVM | Aceptado; `12%` (`1%` mensual) da `2395.08`, diff `+195.08` | `0` |

### 2.3 Verificación de precisión numérica (LLVM MCJIT `-O2` vs. `--no-opt` vs. referencia)

| Caso / Operación | Parámetros | LLVM MCJIT (`-O2`) | LLVM MCJIT (`--no-opt`) | Referencia (`Decimal` / fórmula cerrada) | Error absoluto | Salida formateada |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `15` — `simulate AhorroBase` | `1000`, `100/mes`, `0%`, `1a` | `2200.000000` | `2200.000000` | `2200.000000` | `0.00e+00` | `2200.00` (gan. `0.00`) |
| `16` — `simulate PlanAnual` | `1000`, `100/mes`, `12%`, `1a` | `2395.075331` | `2395.075331` | `2395.075331` | `0.00e+00` | `2395.08` (gan. `195.08`) |
| `16` — `compare SinInteres vs MensualUnoPorCiento` | `0%` vs `12%` | `diff = +195.075331` | `diff = +195.075331` | `+195.075331` | `0.00e+00` | `+195.08` |
| `02` — `simulate Universidad` | `5000.50`, `300/mes`, `7%`, `5a` | `28566.705605` | `28566.705605` | `28566.705605` | `2.91e-11` | `28566.71` (gan. `5566.21`) |
| `02` — `simulate Universidad using Conservador` | `5000.50`, `300/mes`, `4%`, `5a` | `25995.286923` | `25995.286923` | `25995.286923` | `6.91e-11` | `25995.29` (gan. `2994.79`) |
| `02` — `compare Conservador vs Optimista` | `4%` vs `10.5%` (`5a`) | `diff = +5979.244951` | `diff = +5979.244951` | `+5979.244951` | `< 1.0e-10` | `+5979.24` (`Optimista` mayor) |

### 2.4 Conclusiones de la validación

* Las **29 pruebas automatizadas** cubren de forma sistemática todas las fases del compilador (léxico, sintáctico, AST, tabla de símbolos, 9 errores semánticos, generación LLVM IR, optimización `-O2` y ejecución nativa MCJIT).
* La ejecución optimizada con LLVM `-O2` produce resultados idénticos a la ejecución sin optimizar (`--no-opt`), confirmando que los pases de optimización (`mem2reg`, *loop rotation*, *inlining* y *constant folding*) preservan la semántica del programa.
* La precisión en `double` (IEEE-754 de 64 bits) dentro de LLVM IR presenta un error máximo de orden `10^-11` frente a aritmética `Decimal`, ocho órdenes de magnitud menor que el redondeo a centavos (`0.01`), por lo que es totalmente adecuada para el alcance del lenguaje.
