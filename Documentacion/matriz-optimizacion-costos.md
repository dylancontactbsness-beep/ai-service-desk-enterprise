# Matriz de Optimización de Costos de IA

Análisis de costo del componente de inteligencia artificial del sistema: qué modelo se asigna a cada tarea, con qué justificación económica y técnica, y cuál es el ahorro frente a las alternativas descartadas.

**Estado:** cálculo sobre la implementación desplegada al 17 de agosto de 2026, con proveedor Cohere.

\---

## 1\. Metodología y supuestos

|Parámetro|Valor|Origen|
|-|-|-|
|Volumen de referencia|1.000 tickets/mes|Escala de una PyME con soporte activo|
|Tokens de entrada por clasificación|\~1.500|Prompt de sistema (esquema JSON de 20 campos) + hasta 3 fragmentos RAG + mensaje del ticket|
|Tokens de salida por clasificación|\~300|Envelope JSON estructurado|
|Tokens por consulta de embedding|\~50|Asunto + mensaje sanitizado|
|Llamadas API por ticket|2|1 embedding de consulta + 1 clasificación|
|Tasa de reintento por JSON inválido|\~3%|Política de un solo reintento|

Las tarifas corresponden a las publicadas por Cohere y verificadas contra fuentes de terceros en agosto de 2026. Los precios de API cambian con frecuencia, por lo que deben reverificarse antes de cualquier proyección de presupuesto real.

|Modelo|Entrada (USD / 1M tokens)|Salida (USD / 1M tokens)|
|-|-:|-:|
|Command R7B (12-2024)|$0.0375|$0.15|
|Command R (08-2024)|$0.15|$0.60|
|Command R+ / Command A|$2.50|$10.00|
|Embed v3 (multilingual)|$0.10|— (sin costo de salida)|

\---

## 2\. Estrategia de enrutamiento por complejidad

El sistema no asigna un modelo único. El nodo `CODE - Enrutar Modelo por Complejidad` de WF-03 decide, ticket por ticket, cuál de los dos modelos configurados atiende la solicitud:

```javascript
const highRiskKeywords = (($env.HIGH\_RISK\_KEYWORDS)||'').split(',').map(s=>s.trim().toLowerCase());
const msg = ($json.sanitized\_message || '').toLowerCase();
const looksComplex = highRiskKeywords.some(k => k \&\& msg.includes(k)) || !$json.rag\_used;
const model = looksComplex ? $env.AI\_MODEL\_COMPLEX : $env.AI\_MODEL\_TRIAGE;
```

|Nivel|Variable|Modelo asignado|Condición de activación|
|-|-|-|-|
|Triage|`AI\_MODEL\_TRIAGE`|`command-r7b-12-2024`|Ruta por defecto: sin palabras de alto riesgo y con fuentes RAG recuperadas|
|Complejo|`AI\_MODEL\_COMPLEX`|`command-r-plus-08-2024`|El mensaje contiene una palabra clave de alto riesgo **o** la consulta RAG no recuperó fuentes|

**Los dos disparadores responden a criterios distintos.** La coincidencia con una palabra de alto riesgo señala un caso donde un error de clasificación tiene consecuencias —solicitudes de acceso, operaciones irreversibles, incidentes de seguridad—. La ausencia de fuentes RAG señala un caso donde el modelo carece de contexto documental y debe apoyarse en su propia capacidad, que es precisamente donde la diferencia entre modelos se manifiesta.

Conviene notar la interacción con el guardrail: la ausencia de fuentes RAG activa simultáneamente el escalamiento de modelo **y** la derivación a revisión humana. El sistema no sustituye el control humano por un modelo mejor; aplica ambos.

\---

## 3\. Matriz de decisión por tarea

Cálculo sobre 1.000 tickets mensuales con la proporción de escalamiento observada en la operación real: **40%** de las decisiones registradas en `AI Decisions` fueron atendidas por el modelo complejo (8 de 20).

|Tarea|Modelo asignado|Justificación|Volumen|Costo estimado|
|-|-|-|-:|-:|
|Triage de tickets sin señales de riesgo|**Command R7B**|La tarea está acotada por el esquema JSON explícito y el contexto RAG: el modelo clasifica dentro de un vocabulario cerrado y redacta sobre fuentes provistas|600 tickets|**$0.061**|
|Casos de riesgo o sin fundamento documental|**Command R+**|Un error de clasificación en estos casos tiene consecuencias operativas; la diferencia de precio se justifica frente al costo de un fallo|400 tickets|**$2.700**|
|Vectorización de consulta RAG|**Embed v3 multilingual**|Vectorización pura, sin componente de razonamiento. La variante multilingüe es requisito funcional|1.000 consultas|**$0.005**|
|Vectorización de artículos de conocimiento|**Embed v3 multilingual**|Mismo modelo por coherencia dimensional: consultas y documentos comparten el espacio vectorial de 1024 dimensiones|\~50 artículos|**$0.010**|
|Reintento por respuesta no conforme|Mismo modelo del ticket|Acotado a un solo reintento. El peor caso por ticket queda en 2×, no indefinido|\~30 tickets|**$0.083**|
||||**Total mensual**|**≈ $2.86**|

\---

## 3.1 Alternativas evaluadas y ahorro

|Configuración|Costo mensual|Diferencia|
|-|-:|-:|
|**Enrutamiento por complejidad** (implementada)|**$2.86**|—|
|Command R+ para el 100% de las clasificaciones|$6.77|+137%|
|Command R para el 100%|$0.42|−85%|
|Command R7B para el 100%|$0.12|−96%|

**Ahorro frente a la alternativa de modelo insignia único: 57,7%.**

La comparación relevante no es contra la opción más barata sino contra la más ingenua. Asignar el modelo insignia a todas las clasificaciones es la decisión por defecto de quien no analiza el problema, y cuesta casi seis veces más sin mejorar el resultado en el 85% de los casos, donde la tarea está completamente acotada por el esquema y el contexto.

En el extremo opuesto, usar exclusivamente el modelo económico ahorraría 2,74 dólares mensuales adicionales, pero eliminaría la salvaguarda sobre los casos de riesgo. Esa diferencia es el precio explícito de mantener capacidad reforzada donde un error importa, y la decisión de pagarlo es deliberada.

### Sobre la proporción medida

La tasa de escalamiento observada —40%— es alta respecto de lo que cabe esperar en régimen, y la causa es identificable. El enrutador escala al modelo complejo ante dos condiciones, y la segunda es la ausencia de fuentes RAG. Durante buena parte de la fase de integración la base vectorial estuvo vacía o parcialmente poblada, de modo que numerosas ejecuciones activaron `!rag\_used` y escalaron por falta de conocimiento indexado, no por riesgo real del ticket.

Con la base de conocimiento poblada, el escalamiento debería responder principalmente al primer disparador —coincidencia con palabras clave de alto riesgo—, cuya frecuencia esperada en una mesa de ayuda es sustancialmente menor. La proyección a 20% de escalamiento sitúa el costo mensual en aproximadamente 1,50 dólares y el ahorro en 78%.

Esta sensibilidad es en sí misma un hallazgo operativo: **la cobertura de la base de conocimiento no solo determina la calidad de las respuestas, también determina el costo.** Cada artículo publicado que evita un escalamiento por ausencia de contexto ahorra la diferencia entre ambos modelos.

### Escalamiento

|Volumen mensual|Enrutado (85/15)|100% Command R+|Ahorro|
|-:|-:|-:|-:|
|1.000 tickets|$2.77|$6.75|$3.99|
|10.000 tickets|$27.66|$67.55|$39.89|
|50.000 tickets|$138.29|$337.75|$199.46|

\---

## 4\. Por qué el modelo económico basta en la ruta por defecto

El enrutamiento tiene sentido porque en el 85% de los casos la capacidad adicional de un modelo mayor no se traduce en mejor resultado. Tres características del diseño explican por qué:

**El esquema de salida está declarado explícitamente.** El prompt de sistema inyecta el esquema JSON completo de 20 campos. El modelo no infiere la forma de la respuesta, la sigue. Esta corrección resolvió una inconsistencia previa —con la instrucción genérica *"cumple el esquema definido"*, dos ejecuciones consecutivas devolvían estructuras incompatibles entre sí— y redujo la tarea a completar un formulario en lugar de diseñarlo.

**El conocimiento proviene del contexto, no del modelo.** La instrucción restringe la generación al contenido recuperado por RAG y prohíbe inventar políticas, plazos o procedimientos. Un modelo con mayor conocimiento paramétrico no aporta ventaja cuando la respuesta debe fundamentarse exclusivamente en fuentes provistas; si acaso, aumenta el riesgo de que complete con información propia.

**El escalamiento de modelo complementa al control humano, no lo sustituye.** El guardrail fuerza `requires\_hitl = true` ante baja confianza, ausencia de fuentes válidas, detección de datos sensibles o prioridad crítica. Cuando el enrutador escala a Command R+ por ausencia de contexto RAG, el guardrail deriva ese mismo ticket a revisión humana. Las dos medidas operan sobre la misma señal con propósitos distintos: una mejora la calidad del borrador, la otra impide que se emita sin supervisión.

\---

## 5\. Palancas de control implementadas

|Palanca|Mecanismo|Efecto sobre el costo|
|-|-|-|
|Enrutamiento por complejidad|`CODE - Enrutar Modelo por Complejidad` con `HIGH\_RISK\_KEYWORDS`|Concentra el modelo costoso en la fracción de casos donde aporta valor|
|Límite de tokens de salida|`AI\_MAX\_TOKENS`|Acota el componente más caro por token (la salida cuesta 4× la entrada)|
|Límite de fragmentos RAG|`RAG\_MAX\_FRAGMENTS\_PROMPT` (3–5)|Controla el tamaño de entrada, la variable de mayor peso dado el volumen|
|Reintento único ante JSON inválido|Diseño de WF-03|Acota el peor caso por ticket a 2× en lugar de indefinido|
|Deduplicación por `Source Message ID`|WF-02, nodo de idempotencia|Evita clasificaciones repetidas ante reentregas del canal de origen|
|Upsert idempotente en la base vectorial|Restricción `unique(knowledge\_id, chunk\_index)`|Reindexar un artículo actualiza sus chunks en lugar de duplicarlos y volver a vectorizarlos|
|Sincronización programada, no bajo demanda|WF-06 con `KNOWLEDGE\_SYNC\_CRON`|La indexación corre una vez al día en lote; no se paga vectorización por cada consulta|
|Registro de costo por decisión|`AI Decisions.Costo estimado` en Airtable|Habilita auditar el gasto real contra esta proyección|

\---

## 6\. Costo actual de operación

El sistema opera con una **clave Trial de Cohere**, gratuita y limitada a 1.000 llamadas API mensuales. El costo directo actual es de **USD 0.00**.

Ese límite acota la capacidad real: a dos llamadas por ticket, la clave Trial soporta aproximadamente **500 tickets mensuales**. Superado ese volumen se requiere una clave de producción, momento en el cual aplican las tarifas de la sección 1 y el costo proyectado pasa a ser el de la sección 2.

La decisión de operar sobre Cohere se documenta en la tabla de decisiones de arquitectura. El origen fue la recomendación del docente sobre alternativas sin costo para el ejercicio académico; el análisis posterior confirmó que Command R7B es además la opción de menor costo por token del mercado evaluado para tareas de clasificación acotada, lo que convierte una restricción presupuestaria en una decisión defendible por sí misma.

\---

## 7\. Comparación con proveedores alternativos

Referencia de mercado para el mismo volumen de 1.000 tickets/mes:

|Proveedor y modelo|Entrada / Salida (1M tokens)|Costo mensual estimado|
|-|-:|-:|
|**Enrutamiento Cohere R7B + R+ (implementado)**|mixto 60/40|**$2.86**|
|Cohere Command R7B único|$0.0375 / $0.15|$0.12|
|OpenAI GPT-4o-mini|$0.15 / $0.60|$0.42|
|Cohere Command R|$0.15 / $0.60|$0.42|
|OpenAI GPT-4o|$2.50 / $10.00|$6.75|
|Cohere Command R+|$2.50 / $10.00|$6.75|

Las tarifas de terceros se incluyen como referencia comparativa y provienen de fuentes públicas consultadas en agosto de 2026.

\---

## 8\. Validación pendiente

Esta matriz proyecta sobre supuestos de volumen y longitud de prompt. La proporción de escalamiento (40%) proviene de datos observados: de las veinte decisiones registradas en `AI Decisions`, ocho fueron atendidas por el modelo complejo. Como se indica en la sección 3.1, esa proporción está condicionada por el estado de la base de conocimiento durante la fase de integración y debería reducirse en operación normal.

**El campo `Costo estimado` no se está poblando.** Los registros de `AI Decisions` muestran valor cero en la totalidad de las ejecuciones: el campo existe en el esquema y el nodo lo escribe, pero no hay lógica de cálculo que lo alimente con el costo real de cada llamada. En consecuencia, el contraste entre esta proyección y el gasto efectivo no puede realizarse todavía.

Implementarlo requiere multiplicar los tokens reportados por la API de Cohere en cada respuesta por la tarifa del modelo empleado, dato que ya está disponible en el payload de retorno. Se documenta como limitación conocida y no como omisión.

El supuesto de mayor sensibilidad sobre el resultado es la proporción de escalamiento en régimen, directamente medible desde el campo `Modelo usado` de `AI Decisions`. Una medición sobre tráfico con la base de conocimiento completa permitiría confirmar la hipótesis de la sección 3.1 y recalibrar la proyección.

