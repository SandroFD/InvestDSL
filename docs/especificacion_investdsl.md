# InvestDSL

## Especificación del lenguaje

### 1. Descripción general
InvestDSL es un lenguaje específico de dominio orientado a la definición, simulación y comparación de planes de ahorro e inversión. El lenguaje permitirá representar mediante instrucciones sencillas parámetros financieros como el capital inicial, los aportes periódicos, la tasa de rendimiento y la duración de una inversión. Los programas escritos en InvestDSL serán procesados mediante analizadores léxico, sintáctico y semántico antes de realizar las simulaciones correspondientes.

### 2. Problemática
La evaluación de planes de ahorro e inversión requiere considerar diferentes variables, como el capital inicial, los aportes periódicos, la tasa de rendimiento y el tiempo. Cuando se desean analizar diferentes alternativas, estos cálculos deben repetirse modificando sus parámetros, lo que puede dificultar la comparación de escenarios y aumentar la posibilidad de cometer errores durante el proceso.

### 3. Motivación
InvestDSL busca facilitar la definición y comparación de planes de ahorro e inversión mediante un lenguaje especializado. En lugar de modificar manualmente fórmulas o estructuras de cálculo para cada escenario, el usuario podrá describir los parámetros de una inversión utilizando instrucciones definidas por el lenguaje y obtener posteriormente una simulación de sus resultados.

### 4. Objetivos

#### 4.1 Objetivo general
Desarrollar InvestDSL, un lenguaje específico de dominio y su compilador, que permita definir, simular y comparar planes de ahorro e inversión considerando parámetros financieros básicos como capital inicial, aportes periódicos, tasa de rendimiento y duración.

#### 4.2 Objetivos específicos
- Diseñar el léxico y la sintaxis de InvestDSL para representar planes de ahorro e inversión.
- Implementar los analizadores léxico, sintáctico y semántico utilizando ANTLR4.
- Permitir la definición y simulación de planes de inversión utilizando parámetros financieros básicos.
- Permitir la comparación de diferentes escenarios de inversión.

### 5. Alcance

#### 5.1 Funcionalidades incluidas
InvestDSL permitirá:

- Definir planes de ahorro o inversión.
- Establecer un capital inicial.
- Definir aportes mensuales.
- Establecer una tasa anual de rendimiento.
- Definir la duración de la inversión.
- Crear escenarios con diferentes tasas de rendimiento.
- Ejecutar simulaciones de una inversión.
- Comparar diferentes escenarios.

#### 5.2 Funcionalidades fuera del alcance
En su primera versión InvestDSL no considerará:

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
InvestDSL realizará las simulaciones utilizando un modelo de capitalización mensual. Cada plan de inversión tendrá un capital inicial, un aporte mensual, una tasa anual de rendimiento y una duración expresada en años.

Para efectos de la simulación, la tasa anual se considerará nominal.

El analizador semántico almacena el valor porcentual sin el símbolo `%`.
Por ejemplo, `7%` se registra como `Decimal("7")`.

Para calcular el rendimiento mensual, primero se convertirá ese valor
porcentual a una fracción y después se dividirá entre 12:

tasa_mensual = (porcentaje_anual / 100) / 12

Por ejemplo, una tasa nominal anual de 7% corresponde a una tasa
mensual de 0.07 / 12.

La duración total de la inversión se convertirá de años a meses:

meses = años * 12

Durante cada mes se aplicará primero el rendimiento correspondiente al capital acumulado y luego se añadirá el aporte mensual.

El saldo mensual se calculará mediante:

saldo_nuevo = saldo_anterior * (1 + tasa_mensual) + aporte_mensual

El proceso se repetirá durante todos los meses definidos en la inversión.

Al finalizar la simulación se calcularán los siguientes resultados:

- Capital inicial.
- Total de aportes mensuales realizados.
- Capital total aportado.
- Ganancia estimada.
- Capital final acumulado.

El capital total aportado se calculará mediante:

capital_aportado = capital_inicial + (aporte_mensual * meses)

La ganancia estimada será:

ganancia = capital_final - capital_aportado

#### 6.1 Uso de escenarios
Los escenarios permitirán evaluar una misma inversión utilizando una tasa anual de rendimiento diferente a la definida originalmente.

Un escenario únicamente modificará la tasa de rendimiento de la inversión. El capital inicial, el aporte mensual y la duración se mantendrán sin cambios.

Cuando una inversión se simule sin indicar un escenario, se utilizará su tasa anual original.

Cuando se utilice un escenario, la tasa definida en dicho escenario reemplazará temporalmente la tasa anual de la inversión durante esa simulación.

#### 6.2 Resultado de una simulación
La instrucción `simulate` ejecutará la simulación de una inversión y mostrará como resultado:

- Nombre de la inversión.
- Tasa anual utilizada.
- Duración de la inversión.
- Capital inicial.
- Total de aportes mensuales.
- Capital total aportado.
- Ganancia estimada.
- Capital final acumulado.

Si la simulación utiliza un escenario, también se mostrará el nombre del escenario utilizado.

#### 6.3 Comparación de escenarios
La instrucción `compare` permitirá comparar dos escenarios aplicados sobre una misma inversión.

La comparación utilizará los mismos valores de capital inicial, aporte mensual y duración de la inversión, modificando únicamente la tasa anual correspondiente a cada escenario.

Para cada escenario se calculará:

- Tasa anual utilizada.
- Capital total aportado.
- Ganancia estimada.
- Capital final acumulado.

Esto permitirá observar la diferencia entre los resultados obtenidos bajo diferentes tasas de rendimiento.

### 7. Construcciones del lenguaje
InvestDSL tendrá cuatro construcciones principales en su primera versión: `investment`, `scenario`, `simulate` y `compare`.

Para mantener el lenguaje sencillo y facilitar su análisis léxico y sintáctico, cada construcción tendrá una estructura definida y un conjunto limitado de parámetros.

Los nombres utilizados para inversiones y escenarios serán identificadores. Un identificador debe comenzar con una letra ASCII (`a`–`z` o `A`–`Z`) y puede continuar con letras ASCII, dígitos (`0`–`9`) o guion bajo (`_`). No admite espacios, tildes ni la letra `ñ`.

Ejemplos de identificadores válidos:

- FondoUniversidad
- ahorro2027
- Plan_Auto
- Inversion1
- EscenarioConservador

#### 7.1 investment
La construcción `investment` permite declarar un nuevo plan de ahorro o inversión.

Cada inversión tendrá obligatoriamente los siguientes parámetros:

- `initial`: capital inicial de la inversión.
- `monthly`: aporte realizado cada mes.
- `annual_rate`: tasa anual de rendimiento expresada como porcentaje.
- `years`: duración de la inversión expresada en años.

En la primera versión de InvestDSL, estos parámetros deberán escribirse en el orden establecido.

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

Un escenario tendrá una tasa anual diferente que podrá aplicarse posteriormente a una inversión. En la primera versión de InvestDSL, un escenario únicamente modificará la tasa anual de rendimiento.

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
La construcción `simulate` permite ejecutar la simulación de una inversión previamente declarada.

Puede utilizarse de dos formas: utilizando la tasa anual definida originalmente en la inversión o utilizando la tasa de un escenario previamente declarado.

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

Cuando se utiliza la primera forma, InvestDSL empleará el valor de `annual_rate` definido dentro de la inversión.

Cuando se utiliza la segunda forma, se mantendrán el capital inicial, el aporte mensual y la duración de la inversión, pero la tasa anual será reemplazada temporalmente por la tasa definida en el escenario.

#### 7.4 compare
La construcción `compare` permite comparar dos escenarios diferentes utilizando una misma inversión.

Los dos escenarios modificarán únicamente la tasa anual de rendimiento. El capital inicial, el aporte mensual y la duración de la inversión permanecerán iguales durante ambas simulaciones.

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
El análisis semántico verificará reglas que no pueden determinarse únicamente mediante la estructura sintáctica del programa. Un programa puede cumplir correctamente la gramática de InvestDSL y aun así contener operaciones que no tengan sentido dentro del lenguaje.

Para realizar estas validaciones se mantendrá información sobre las inversiones y escenarios que hayan sido declarados.

#### 8.1 Identificadores duplicados
No se permitirá declarar dos inversiones con el mismo nombre.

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

El analizador semántico deberá reportar que `Universidad` ya fue declarada.

Del mismo modo, no se permitirá declarar dos escenarios con el mismo nombre.

#### 8.2 Uso de inversiones no declaradas
Las instrucciones `simulate` y `compare` solamente podrán utilizar inversiones que hayan sido declaradas previamente.

Ejemplo inválido:

```text
simulate FondoViaje;
```

Si `FondoViaje` no ha sido declarado mediante una construcción `investment`, el analizador semántico deberá reportar un error.

#### 8.3 Uso de escenarios no declarados
Cuando una instrucción `simulate` utilice un escenario, este deberá haber sido declarado previamente.

Ejemplo inválido:

```text
simulate Universidad using Pesimista;
```

Si `Pesimista` no ha sido declarado mediante una construcción `scenario`, se deberá reportar un error semántico.

La misma regla se aplicará a los escenarios utilizados mediante `compare`.

#### 8.4 Duración válida
El valor de `years` deberá ser un número entero mayor que cero.

Ejemplo inválido:

```text
investment Meta {
    initial: 5000;
    monthly: 300;
    annual_rate: 7%;
    years: 0;
}
```

Aunque la instrucción puede cumplir la estructura sintáctica de una inversión, una duración de cero años no representa una simulación válida.

#### 8.5 Capital inicial válido
El valor de `initial` no podrá ser negativo.

El valor cero sí será permitido, ya que un usuario puede iniciar un plan únicamente mediante aportes mensuales.

#### 8.6 Aporte mensual válido
El valor de `monthly` no podrá ser negativo.

El valor cero sí será permitido, ya que una inversión puede realizarse únicamente con el capital inicial.

#### 8.7 Tasa de rendimiento válida
Los valores de `annual_rate` y `rate` no podrán ser negativos.

Una tasa igual a cero será válida y representará un escenario sin crecimiento del capital.

#### 8.8 Comparación de escenarios distintos
La construcción `compare` deberá utilizar dos escenarios diferentes.

Ejemplo inválido:

```text
compare Conservador vs Conservador for Universidad;
```

Comparar un escenario consigo mismo no tendrá utilidad dentro de InvestDSL, por lo que se considerará un error semántico.

#### 8.9 Validaciones implementadas para el Hito 1

La implementación actual comprueba todas las reglas descritas
en las secciones 8.1 a 8.8:

- Declaraciones duplicadas de inversiones y escenarios.
- Referencias a inversiones o escenarios no declarados previamente.
- Duración entera mayor que cero.
- Capital inicial y aporte mensual no negativos.
- Tasas de rendimiento no negativas.
- Comparación de escenarios con nombres diferentes.

Las inversiones y los escenarios tienen tablas de símbolos separadas,
por lo que pueden compartir nombre entre categorías.

La condición de que years sea entero se comprueba en el parser.
La condición de que sea mayor que cero se comprueba en el visitor
semántico.

### 9. Ejemplo general de un programa InvestDSL
El siguiente programa muestra el uso conjunto de las principales construcciones definidas para la primera versión de InvestDSL.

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

Posteriormente se declaran dos escenarios alternativos: `Conservador`, con una tasa anual de 4%, y `Optimista`, con una tasa anual de 10%.

La primera instrucción `simulate` utiliza la tasa original de la inversión. La segunda simulación utiliza el escenario `Conservador`, sustituyendo temporalmente la tasa original por 4%.

Finalmente, la instrucción `compare` ejecuta la inversión utilizando los escenarios `Conservador` y `Optimista`, permitiendo comparar los resultados obtenidos bajo ambas tasas.

### 10. Estado de implementación

Para el Hito 1 están implementados los analizadores léxico, sintáctico
y semántico, junto con un driver integrado que informa errores
y registra las declaraciones válidas.

Las descripciones de simulación y comparación financiera de este
documento corresponden al comportamiento previsto para etapas
posteriores. La versión actual no calcula resultados financieros
ni genera código de destino.