# Generación de código y optimización con LLVM en InvestDSL

## 1. Propósito del back-end

El back-end de **InvestDSL** traduce el AST validado y la tabla de símbolos en un módulo de **LLVM IR** (representación intermedia lineal en forma SSA), verifica su validez estructural y de tipos, aplica pases de optimización independientes de la máquina con LLVM `-O2` y compila el código resultante a **código máquina nativo x86-64** mediante el motor **MCJIT** de `llvmlite`.

Todos los cálculos financieros del modelo de capitalización mensual —tasa mensual, iteración mes a mes, total de aportes, capital aportado, ganancia y diferencias de comparación— son ejecutados por código compilado por LLVM, y no por un intérprete en Python.

* **Herramienta utilizada**: `llvmlite 0.50.0` (backend **LLVM 22.1.0**, *New Pass Manager* y *MCJIT*).
* **Módulos responsables**: `src/llvm_codegen.py` (emisión de IR) y `src/llvm_runner.py` (verificación, optimización y ejecución nativa).

---

## 2. Estructura del módulo LLVM IR generado

Para cada programa `.invest` válido, `LLVMCodeGenerator` construye el módulo `investdsl_module` con el `target datalayout` y el `target triple` nativos del equipo (p. ej. `x86_64-pc-windows-msvc`) y las siguientes funciones:

| Función LLVM IR | Firma | Rol en el compilador |
| :--- | :--- | :--- |
| `@investdsl_simulate` | `(double %initial, double %monthly, double %annual_rate, i64 %years) -> double` | Ejecuta la capitalización mensual mediante un bucle explícito con bloques básicos y devuelve el saldo final acumulado. |
| `@investdsl_eval_plan` | `(double %initial, double %monthly, double %annual_rate, i64 %years, ptr %out_metrics) -> void` | Invoca `@investdsl_simulate` y calcula en LLVM IR las 4 métricas de una simulación (`total_monthly`, `contributed`, `profit`, `final_balance`), almacenándolas en `%out_metrics[0..3]`. |
| `@investdsl_compare_plan` | `(double %initial, double %monthly, double %left_rate, double %right_rate, i64 %years, ptr %out_metrics) -> void` | Emitida cuando el programa contiene sentencias `compare`. Invoca dos veces `@investdsl_eval_plan` sobre la misma inversión y calcula en LLVM IR (`fsub`) las diferencias de capital final y ganancia (`%out_metrics[8..9]`). |
| `@investdsl_op_k` | `(ptr %out_metrics) -> void` | Función compilada correspondiente a la operación `k`-ésima (`simulate` o `compare`) del programa fuente, pasando los literales resueltos desde la tabla de símbolos. |

Se emplea `double` (IEEE-754 de 64 bits) para montos y tasas y `i64` para años y meses, evitando desbordamiento de enteros de 32 bits en `years * 12`.

---

## 3. Bloques básicos y grafo de flujo de control (CFG)

La función `@investdsl_simulate` se emite con **4 bloques básicos** explícitos que reflejan directamente el modelo financiero:

```mermaid
flowchart TD
    E["entry\nmonths = years * 12\nmonthly_rate = (annual_rate / 100.0) / 12.0\ngrowth_factor = 1.0 + monthly_rate\nalloca balance_ptr = initial, month_ptr = 0"] --> C["loop.cond\nmonth_idx = load month_ptr\nhas_more = icmp slt month_idx, months"]
    C -->|"true"| B["loop.body\ncur = load balance_ptr\nnext = cur * growth_factor + monthly\nstore next -> balance_ptr\nstore (month_idx + 1) -> month_ptr"]
    B --> C
    C -->|"false"| END["loop.end\nfinal_balance = load balance_ptr\nret double final_balance"]
```

Nota de diseño: el cálculo de `months`, `monthly_rate` y `growth_factor = 1.0 + monthly_rate` se coloca deliberadamente en `entry` (fuera del ciclo), evitando recalcular constantes invariantes del bucle en cada iteración mensual.

---

## 4. Comparación: LLVM IR sin optimizar vs. optimizado (`-O2`)

Al ejecutar:

```powershell
.\.venv\Scripts\python.exe .\src\main.py .\examples\15_simulacion_tasa_cero.invest --emit-ir
```

se puede observar la transformación real que ejecuta el optimizador de LLVM (`create_pipeline_tuning_options(speed_level=2)` + `ModulePassManager`):

### 4.1 `@investdsl_simulate` sin optimizar (variables en *stack-frame* con `alloca`)

```llvm
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-windows-msvc"

define double @investdsl_simulate(double %initial, double %monthly, double %annual_rate, i64 %years) {
entry:
  %months = mul i64 %years, 12
  %rate_fraction = fdiv double %annual_rate, 1.000000e+02
  %monthly_rate = fdiv double %rate_fraction, 1.200000e+01
  %growth_factor = fadd double 1.000000e+00, %monthly_rate
  %balance_ptr = alloca double, align 8
  %month_ptr = alloca i64, align 8
  store double %initial, ptr %balance_ptr, align 8
  store i64 0, ptr %month_ptr, align 8
  br label %loop.cond

loop.cond:
  %month_idx = load i64, ptr %month_ptr, align 8
  %has_more = icmp slt i64 %month_idx, %months
  br i1 %has_more, label %loop.body, label %loop.end

loop.body:
  %cur_balance = load double, ptr %balance_ptr, align 8
  %grown_balance = fmul double %cur_balance, %growth_factor
  %next_balance = fadd double %grown_balance, %monthly
  store double %next_balance, ptr %balance_ptr, align 8
  %cur_idx = load i64, ptr %month_ptr, align 8
  %next_idx = add i64 %cur_idx, 1
  store i64 %next_idx, ptr %month_ptr, align 8
  br label %loop.cond

loop.end:
  %final_balance = load double, ptr %balance_ptr, align 8
  ret double %final_balance
}
```

### 4.2 `@investdsl_simulate` optimizado (`-O2`, forma SSA con nodos `phi`)

```llvm
define double @investdsl_simulate(double %initial, double %monthly, double %annual_rate, i64 %years) local_unnamed_addr #0 {
entry:
  %months = mul i64 %years, 12
  %rate_fraction = fdiv double %annual_rate, 1.000000e+02
  %monthly_rate = fdiv double %rate_fraction, 1.200000e+01
  %growth_factor = fadd double %monthly_rate, 1.000000e+00
  %has_more2 = icmp sgt i64 %months, 0
  br i1 %has_more2, label %loop.body, label %loop.end

loop.body:
  %month_ptr.04 = phi i64 [ %next_idx, %loop.body ], [ 0, %entry ]
  %balance_ptr.03 = phi double [ %next_balance, %loop.body ], [ %initial, %entry ]
  %grown_balance = fmul double %growth_factor, %balance_ptr.03
  %next_balance = fadd double %monthly, %grown_balance
  %next_idx = add nuw nsw i64 %month_ptr.04, 1
  %exitcond.not = icmp eq i64 %next_idx, %months
  br i1 %exitcond.not, label %loop.end, label %loop.body

loop.end:
  %balance_ptr.0.lcssa = phi double [ %initial, %entry ], [ %next_balance, %loop.body ]
  ret double %balance_ptr.0.lcssa
}
```

### 4.3 `@investdsl_op_0` en `15_simulacion_tasa_cero.invest` optimizado (`-O2`)

```llvm
define void @investdsl_op_0(ptr writeonly captures(none) initializes((0, 32)) %out_metrics) local_unnamed_addr #2 {
entry:
  store double 1.200000e+03, ptr %out_metrics, align 8
  %out_slot_1.i = getelementptr i8, ptr %out_metrics, i64 8
  store double 2.200000e+03, ptr %out_slot_1.i, align 8
  %out_slot_2.i = getelementptr i8, ptr %out_metrics, i64 16
  store double 0.000000e+00, ptr %out_slot_2.i, align 8
  %out_slot_3.i = getelementptr i8, ptr %out_metrics, i64 24
  store double 2.200000e+03, ptr %out_slot_3.i, align 8
  ret void
}
```

### 4.4 Optimizaciones observadas (alineadas con la Unidad 2)

1. **Promoción de memoria a registros (`mem2reg` / SSA)**: elimina los `alloca`, `load` y `store` del *stack-frame* dentro del bucle y mantiene el saldo y el contador en registros virtuales mediante instrucciones `phi`.
2. **Rotación de bucle (*loop rotation*)**: reduce el ciclo de 4 bloques básicos a 3, evaluando la guarda inicial en `entry` y dejando un solo salto condicional al final de `loop.body`.
3. **Expansión en línea (*inlining*)**: integra `@investdsl_simulate` dentro de `@investdsl_eval_plan` y de las operaciones `@investdsl_op_k`.
4. **Propagación y plegado de constantes (*constant propagation & folding*)**: cuando los argumentos del plan son constantes conocidas en compilación (como en `AhorroBase`), LLVM resuelve el bucle en tiempo de compilación y reduce `@investdsl_op_0` a cuatro escrituras directas (`1200.0`, `2200.0`, `0.0`, `2200.0`), manteniendo exactamente el mismo resultado que con `--no-opt`.

---

## 5. Inspección y exportación de archivos `.ll`

El driver `src/main.py` expone banderas específicas para auditar la generación de código:

* `--emit-ir`: imprime en consola el LLVM IR antes y después de optimizar.
* `--save-ir ruta.ll`: guarda el módulo LLVM IR en disco para revisión o compilación externa.
* `--no-opt`: ejecuta el módulo vía MCJIT sin aplicar `-O2`, permitiendo comprobar la equivalencia semántica entre el código sin optimizar y el optimizado.
