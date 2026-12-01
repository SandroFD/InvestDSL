# InvestDSL

## Especificación del lenguaje

### 1. Descripción general
InvestDSL es un lenguaje específico de dominio orientado a la definición, simulación y comparación de planes de ahorro e inversión. El lenguaje permite representar mediante instrucciones sencillas parámetros financieros como el capital inicial, los aportes periódicos, la tasa de rendimiento y la duración de una inversión. Los programas escritos en InvestDSL son procesados mediante analizadores léxico, sintáctico y semántico antes de generar código LLVM IR y ejecutar las simulaciones correspondientes.

### 2. Problemática
La evaluación de planes de ahorro e inversión requiere considerar diferentes variables, como el capital inicial, los aportes periódicos, la tasa de rendimiento y el tiempo. Cuando se desean analizar diferentes alternativas, estos cálculos deben repetirse modificando sus parámetros, lo que puede dificultar la comparación de escenarios y aumentar la posibilidad de cometer errores durante el proceso.

### 3. Motivación
InvestDSL busca facilitar la definición y comparación de planes de ahorro e inversión mediante un lenguaje especializado. En lugar de modificar manualmente fórmulas o estructuras de cálculo para cada escenario, el usuario describe los parámetros de una inversión utilizando instrucciones definidas por el lenguaje y obtiene mediante compilación la simulación de sus resultados.

### 4. Objetivos

#### 4.1 Objetivo general
Desarrollar InvestDSL, un lenguaje específico de dominio y su compilador, que permita definir, simular y comparar planes de ahorro e inversión considerando parámetros financieros básicos como capital inicial, aportes periódicos, tasa de rendimiento y duración.

#### 4.2 Objetivos específicos
- Diseñar el léxico y la sintaxis de InvestDSL para representar planes de ahorro e inversión.
- Implementar los analizadores léxico, sintáctico y semántico utilizando ANTLR4, AST explícito y tabla de símbolos.
- Generar y optimizar código LLVM IR para ejecutar simulaciones de planes de inversión y comparaciones de escenarios.
- Validar el compilador mediante pruebas automatizadas cubriendo todas sus fases.

### 5. Alcance

#### 5.1 Funcionalidades incluidas
InvestDSL permite:

- Definir planes de ahorro o inversión.
- Establecer un capital inicial.
- Definir aportes mensuales.
- Establecer una tasa anual de rendimiento.
- Definir la duración de la inversión.
- Crear escenarios con diferentes tasas de rendimiento.
- Ejecutar simulaciones de una inversión (con tasa base o con escenario).
- Comparar diferentes escenarios sobre una misma inversión.

#### 5.2 Funcionalidades fuera del alcance
En su versión actual, InvestDSL no considera:

- Inflación.
- Impuestos.
- Comisiones bancarias.
- Tasas variables durante una misma simulación.
- Acciones, criptomonedas u otros activos financieros reales.
- Información financiera obtenida desde Internet.
- Predicción del comportamiento futuro del mercado.
- Evaluación de riesgo financiero.
- Conversión entre monedas.
- Préstamos o créditos.


### 6. Modelo de simulación financiera
InvestDSL realiza las simulaciones utilizando un modelo de capitalización mensual. Cada plan de inversión tiene un capital inicial, un aporte mensual, una tasa anual de rendimiento y una duración expresada en años.

Para efectos de la simulación, la tasa anual se considera nominal.

El front-end almacena en el AST y en la tabla de símbolos el valor porcentual sin el símbolo `%`. Por ejemplo, `7%` se registra como `Decimal("7")`.

Para calcular el rendimiento mensual en el código LLVM generado, el valor porcentual se convierte a fracción y se divide entre 12:

```text
tasa_mensual = (porcentaje_anual / 100) / 12
```

Por ejemplo, una tasa nominal anual de 7% corresponde a una tasa mensual de `0.07 / 12`.

La duración total de la inversión se convierte de años a meses:

```text
meses = años * 12
```

Durante cada mes se aplica primero el rendimiento correspondiente al capital acumulado y luego se añade el aporte mensual.

El saldo mensual se calcula mediante:

```text
saldo_nuevo = saldo_anterior * (1 + tasa_mensual) + aporte_mensual
```

El proceso se repite durante todos los meses definidos en la inversión.

Al finalizar la simulación se obtienen los siguientes resultados:

- Capital inicial.
- Total de aportes mensuales realizados.
- Capital total aportado.
- Ganancia estimada.
- Capital final acumulado.

El capital total aportado se calcula mediante:

```text
capital_aportado = capital_inicial + (aporte_mensual * meses)
```

La ganancia estimada es:

```text
ganancia = capital_final - capital_aportado
```

#### 6.1 Uso de escenarios
Los escenarios permiten evaluar una misma inversión utilizando una tasa anual de rendimiento diferente a la definida originalmente.

Un escenario únicamente modifica la tasa de rendimiento de la inversión. El capital inicial, el aporte mensual y la duración se mantienen sin cambios.

Cuando una inversión se simula sin indicar un escenario, se utiliza su tasa anual original.

Cuando se utiliza un escenario, la tasa definida en dicho escenario reemplaza temporalmente la tasa anual de la inversión durante esa simulación.

#### 6.2 Resultado de una simulación
La instrucción `simulate` ejecuta la simulación compilada de una inversión y muestra como resultado:

- Nombre de la inversión.
- Nombre del escenario utilizado (cuando incluye `using`).
- Tasa anual utilizada.
- Duración de la inversión (años y meses).
- Capital inicial.
- Total de aportes mensuales.
- Capital total aportado.
- Ganancia estimada.
- Capital final acumulado.

#### 6.3 Comparación de escenarios
La instrucción `compare` compara dos escenarios aplicados sobre una misma inversión.

La comparación utiliza los mismos valores de capital inicial, aporte mensual y duración de la inversión, modificando únicamente la tasa anual correspondiente a cada escenario.

Para cada escenario se muestra:

- Tasa anual utilizada.
- Capital total aportado (común a ambos escenarios).
- Ganancia estimada.
- Capital final acumulado.

Adicionalmente se reporta la diferencia de capital final y ganancia entre ambos escenarios.

### 7. Construcciones del lenguaje
InvestDSL cuenta con cuatro construcciones principales: `investment`, `scenario`, `simulate` y `compare`.

Para mantener el lenguaje sencillo y facilitar su análisis léxico y sintáctico, cada construcción tiene una estructura definida y un conjunto limitado de parámetros.

Los nombres utilizados para inversiones y escenarios son identificadores. Un identificador debe comenzar con una letra ASCII (`a`–`z` o `A`–`Z`) y puede continuar con letras ASCII, dígitos (`0`–`9`) o guion bajo (`_`). No admite espacios, tildes ni la letra `ñ`.

Ejemplos de identificadores válidos:

- FondoUniversidad
- ahorro2027
- Plan_Auto
- Inversion1
- EscenarioConservador

#### 7.1 investment
La construcción `investment` permite declarar un nuevo plan de ahorro o inversión.

Cada inversión requiere obligatoriamente los siguientes parámetros:

- `initial`: capital inicial de la inversión.
- `monthly`: aporte realizado cada mes.
- `annual_rate`: tasa anual de rendimiento expresada como porcentaje.
- `years`: duración de la inversión expresada en años.

Estos parámetros deben escribirse en el orden establecido.

Sintaxis general:

```text
investment IDENTIFICADOR {
    initial: NUMERO;
    monthly: NUMERO;
    annual_rate: PORCENTAJE;
    years: ENTERO;
}
```

Ejemplo 1:

```text
investment Universidad {
    initial: 5000;
    monthly: 300;
    annual_rate: 7%;
    years: 5;
}
```

Ejemplo 2:

```text
investment AutoNuevo {
    initial: 10000;
    monthly: 500;
    annual_rate: 6.5%;
    years: 4;
}
```

Ejemplo 3:

```text
investment FondoEmergencia {
    initial: 2000;
    monthly: 250;
    annual_rate: 4%;
    years: 3;
}
```

Ejemplo 4:

```text
investment Vivienda {
    initial: 15000;
    monthly: 800;
    annual_rate: 8%;
    years: 10;
}
```

Ejemplo 5:

```text
investment Jubilacion {
    initial: 30000;
    monthly: 1000;
    annual_rate: 5.5%;
    years: 20;
}
```

#### 7.2 scenario
La construcción `scenario` permite declarar un escenario alternativo de rendimiento.

Un escenario define una tasa anual diferente que puede aplicarse posteriormente a una inversión, modificando únicamente su tasa anual de rendimiento.

Sintaxis general:

```text
scenario IDENTIFICADOR {
    rate: PORCENTAJE;
}
```

Ejemplo 1:

```text
scenario Conservador {
    rate: 3%;
}
```

Ejemplo 2:

```text
scenario Moderado {
    rate: 5%;
}
```

Ejemplo 3:

```text
scenario Optimista {
    rate: 9%;
}
```

Ejemplo 4:

```text
scenario AltoRendimiento {
    rate: 12%;
}
```

Ejemplo 5:

```text
scenario BajoRendimiento {
    rate: 2.5%;
}
```

#### 7.3 simulate
La construcción `simulate` ejecuta la simulación de una inversión previamente declarada.

Puede utilizarse de dos formas: con la tasa anual definida originalmente en la inversión o con la tasa de un escenario previamente declarado.

Sintaxis sin escenario:

```text
simulate IDENTIFICADOR;
```

Sintaxis con escenario:

```text
simulate IDENTIFICADOR using IDENTIFICADOR;
```

Ejemplo 1:

```text
simulate Universidad;
```

Ejemplo 2:

```text
simulate AutoNuevo;
```

Ejemplo 3:

```text
simulate Universidad using Conservador;
```

Ejemplo 4:

```text
simulate Vivienda using Optimista;
```

Ejemplo 5:

```text
simulate Jubilacion using Moderado;
```

Cuando se utiliza la primera forma, InvestDSL emplea el valor de `annual_rate` definido dentro de la inversión.

Cuando se utiliza la segunda forma, se mantienen el capital inicial, el aporte mensual y la duración de la inversión, pero la tasa anual es reemplazada temporalmente por la tasa definida en el escenario.

#### 7.4 compare
La construcción `compare` permite comparar dos escenarios diferentes utilizando una misma inversión.

Los dos escenarios modifican únicamente la tasa anual de rendimiento. El capital inicial, el aporte mensual y la duración de la inversión permanecen iguales durante ambas simulaciones.

Sintaxis general:

```text
compare ESCENARIO1 vs ESCENARIO2 for INVERSION;
```

Ejemplo 1:

```text
compare Conservador vs Optimista for Universidad;
```

Ejemplo 2:

```text
compare Moderado vs AltoRendimiento for AutoNuevo;
```

Ejemplo 3:

```text
compare BajoRendimiento vs Moderado for Vivienda;
```

Ejemplo 4:

```text
compare Conservador vs AltoRendimiento for Jubilacion;
```

Ejemplo 5:

```text
compare Moderado vs Optimista for FondoEmergencia;
```

### 8. Reglas semánticas
El análisis semántico verifica reglas que no pueden determinarse únicamente mediante la estructura sintáctica del programa. Un programa puede cumplir correctamente la gramática de InvestDSL y aun así contener operaciones que no tengan sentido dentro del lenguaje.

Para realizar estas validaciones se mantiene una tabla de símbolos con las inversiones y escenarios declarados.

#### 8.1 Identificadores duplicados (`SEM01`, `SEM02`)
No se permite declarar dos inversiones con el mismo nombre (`SEM01`).

Ejemplo inválido:

```text
investment Universidad {
    initial: 5000;
    monthly: 300;
    annual_rate: 7%;
    years: 5;
}

investment Universidad {
    initial: 8000;
    monthly: 400;
    annual_rate: 6%;
    years: 4;
}
```

El analizador semántico reporta que `Universidad` ya está declarada. Del mismo modo, no se permite declarar dos escenarios con el mismo nombre (`SEM02`).

#### 8.2 Uso de inversiones no declaradas (`SEM03`)
Las instrucciones `simulate` y `compare` solamente pueden utilizar inversiones que hayan sido declaradas previamente.

Ejemplo inválido:

```text
simulate FondoViaje;
```

Si `FondoViaje` no ha sido declarado mediante una construcción `investment`, el analizador semántico reporta `SEM03`.

#### 8.3 Uso de escenarios no declarados (`SEM04`)
Cuando una instrucción `simulate` o `compare` utiliza un escenario, este debe haber sido declarado previamente.

Ejemplo inválido:

```text
simulate Universidad using Pesimista;
```

Si `Pesimista` no ha sido declarado mediante una construcción `scenario`, se reporta `SEM04`.

#### 8.4 Duración válida (`SEM08`)
El valor de `years` debe ser un número entero mayor que cero y no mayor a `1000`.

Ejemplo inválido:

```text
investment Meta {
    initial: 5000;
    monthly: 300;
    annual_rate: 7%;
    years: 0;
}
```

Aunque la instrucción cumple la estructura sintáctica de una inversión, una duración no positiva o fuera de rango es rechazada con `SEM08`.

#### 8.5 Capital inicial válido (`SEM06`)
El valor de `initial` no puede ser negativo.

El valor cero sí está permitido, ya que un usuario puede iniciar un plan únicamente mediante aportes mensuales.

#### 8.6 Aporte mensual válido (`SEM06`)
El valor de `monthly` no puede ser negativo.

El valor cero sí está permitido, ya que una inversión puede realizarse únicamente con el capital inicial.

#### 8.7 Tasa de rendimiento válida (`SEM07`)
Los valores de `annual_rate` y `rate` no pueden ser negativos.

Una tasa igual a cero es válida y representa un escenario sin crecimiento del capital.

#### 8.8 Comparación de escenarios distintos (`SEM09`)
La construcción `compare` exige dos escenarios con nombres diferentes.

Ejemplo inválido:

```text
compare Conservador vs Conservador for Universidad;
```

Comparar un escenario consigo mismo no tiene utilidad dentro de InvestDSL, por lo que se reporta `SEM09`.

#### 8.9 Incompatibilidad de categoría / tipo de símbolo (`SEM05`)
Las inversiones y los escenarios se registran en tablas de símbolos separadas. Cuando una instrucción `simulate` o `compare` referencia un nombre que no existe en la categoría esperada, pero sí existe en la categoría opuesta, el analizador semántico reporta un error de incompatibilidad de categoría (`SEM05`).

Ejemplo inválido:

```text
scenario Conservador {
    rate: 4%;
}

simulate Conservador;
```

En este caso, `Conservador` está declarado como escenario, pero `simulate` requiere una inversión.

#### 8.10 Resumen de validaciones implementadas

La implementación final (`src/semantic_analyzer.py` sobre el AST de `src/ast_nodes.py` y la tabla `src/symbol_table.py`) comprueba los **9 errores semánticos (`SEM01`–`SEM09`)** descritos en las secciones 8.1 a 8.9:

- `SEM01` / `SEM02`: declaraciones duplicadas de inversiones y de escenarios.
- `SEM03` / `SEM04`: referencias a inversiones o escenarios no declarados previamente.
- `SEM05`: incompatibilidad de categoría/tipo de símbolo entre inversión y escenario.
- `SEM06`: capital inicial o aporte mensual negativos.
- `SEM07`: tasas de rendimiento (`annual_rate`, `rate`) negativas.
- `SEM08`: duración fuera de rango (`years <= 0` o `years > 1000`; la condición de entero se comprueba en el parser).
- `SEM09`: comparación de un escenario consigo mismo.

Las inversiones y los escenarios mantienen espacios de nombres separados, por lo que pueden compartir nombre siempre que ambos estén declarados en sus respectivas categorías.

### 9. Ejemplo general de un programa InvestDSL
El siguiente programa muestra el uso conjunto de las cuatro construcciones de InvestDSL:

```text
investment Universidad {
    initial: 5000;
    monthly: 300;
    annual_rate: 7%;
    years: 5;
}

scenario Conservador {
    rate: 4%;
}

scenario Optimista {
    rate: 10%;
}

simulate Universidad;

simulate Universidad using Conservador;

compare Conservador vs Optimista for Universidad;
```

El programa declara una inversión denominada `Universidad`, cuyo capital inicial es 5000, con aportes mensuales de 300, una tasa anual base de 7% y una duración de 5 años.

Luego declara dos escenarios alternativos: `Conservador`, con una tasa anual de 4%, y `Optimista`, con una tasa anual de 10%.

La primera instrucción `simulate` utiliza la tasa original de la inversión. La segunda simulación utiliza el escenario `Conservador`, sustituyendo temporalmente la tasa original por 4%.

Finalmente, la instrucción `compare` evalúa la inversión utilizando los escenarios `Conservador` y `Optimista`, mostrando ambos resultados y su diferencia.

### 10. Estado de implementación

El compilador completo de InvestDSL está implementado para el Trabajo Final (Hito 3):

- **Front-end**: analizadores léxico y sintáctico con ANTLR `4.13.2`, construcción de AST explícito (`src/ast_builder.py`), tabla de símbolos (`src/symbol_table.py`) y analizador semántico con 9 errores diferenciados (`src/semantic_analyzer.py`).
- **Back-end**: generador de LLVM IR con bloques básicos (`src/llvm_codegen.py`), optimización `-O2` y ejecución nativa mediante LLVM MCJIT (`src/llvm_runner.py` con `llvmlite 0.50.0`), soportando `simulate`, `simulate ... using ...` y `compare`.
- **Validación**: 16 casos de ejemplo en `examples/` y suite automatizada en `tests/`. Detalles en `docs/arquitectura_compilador.md`, `docs/generacion_llvm.md` y `docs/validacion_investdsl.md`.
