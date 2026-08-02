# Matriz de Optimización de Costos de IA

Criterio de evaluación 3 de la rúbrica (20%): *"un cuadro comparativo / matriz de decisión que justifique qué modelo usás por tarea... y el ahorro estimado"*. Este documento es ese entregable — no es solo "limitar tokens", es una decisión de arquitectura con matemática detrás.

## Metodología y supuestos

- **Volumen asumido:** 1.000 tickets/mes (escala típica de una PyME con soporte activo; ajustar proporcionalmente si el volumen real difiere).
- **Tarifas de referencia usadas:** aproximadas a los niveles "mini/económico" vs. "avanzado" que ofrecen tanto OpenAI como Anthropic en sus líneas de producto. **Son tarifas de referencia para el cálculo, no una cotización — deben verificarse contra el pricing vigente del proveedor elegido al momento de implementar**, ya que cambian con frecuencia.
- **Tokens promedio por clasificación de ticket:** ~1.500 de entrada (system prompt + hasta 3 fragmentos RAG + mensaje del ticket) + ~300 de salida (JSON estructurado).

| Nivel de modelo | Costo aprox. (por 1M tokens) | Ejemplos de esa categoría |
|---|---:|---|
| Económico / *mini* | $0.15 entrada / $0.60 salida | GPT-4o-mini, Claude Haiku |
| Avanzado / *flagship* | $2.50 entrada / $10.00 salida | GPT-4o, Claude Sonnet |
| Embeddings | $0.02 | text-embedding-3-small y equivalentes |

## Matriz de decisión por tarea

| Tarea | Modelo/método asignado | Justificación | Volumen mensual | Costo mensual estimado |
|---|---|---|---:|---:|
| Triage inicial de tickets (WF-03, ~80% de casos: confianza esperada alta, sin señales de riesgo) | **Modelo económico** | La clasificación inicial es un problema acotado (categoría, prioridad, confianza) — no requiere razonamiento profundo | 800 tickets | ~$0.32 |
| Casos complejos o de riesgo (WF-03, ~20%: sin fuente RAG clara o con palabra clave de alto riesgo) | **Modelo avanzado** | Estos casos alimentan directamente la decisión de HITL; un error de clasificación aquí es más costoso que la diferencia de precio del modelo | 200 tickets | ~$1.35 |
| Reintento por JSON inválido (~3% de los casos, política de **un solo reintento**, sección 15 de la doc. técnica) | Mismo modelo ya asignado al ticket | Acotado por diseño — nunca reintentos ilimitados (ver `WF-03`, nodo `OPENAI - Reintentar Clasificación (1x)`) | ~30 tickets | ~$0.05 |
| Embeddings de consulta RAG (por ticket, WF-03) | Modelo de embeddings económico | Tarea de vectorización pura, no de razonamiento — el modelo más barato es funcionalmente idéntico al más caro para este propósito | 1.000 consultas | < $0.01 |
| Indexación masiva de conocimiento (WF-06, corre en batch nocturno, **no es tiempo real**) | **Batch API** del proveedor (~50% de descuento vs. llamada síncrona) | Es exactamente el caso de uso que la Batch API está diseñada para resolver: proceso masivo, sin restricción de latencia | ~50 artículos/mes (recarga incremental) | < $0.01 |
| **Total con enrutamiento (nuestra arquitectura)** | | | | **≈ $1.72/mes** |

## Alternativa descartada y ahorro estimado

| Escenario | Costo mensual | Diferencia |
|---|---:|---:|
| **Sin enrutamiento** — usar el modelo avanzado para el 100% de las clasificaciones (enfoque ingenuo) | ≈ $6.75/mes | — |
| **Con enrutamiento** — nuestra arquitectura (económico por defecto, avanzado solo cuando hay señal de riesgo) | ≈ $1.72/mes | **≈ 75% de ahorro** |

A 1.000 tickets/mes esta diferencia parece pequeña en términos absolutos, pero **escala linealmente con el volumen**: a 50.000 tickets/mes (una operación mediana), el mismo enrutamiento representa la diferencia entre ≈ $337/mes y ≈ $86/mes — más de $250/mes de ahorro solo por la estrategia de enrutamiento, sin sacrificar calidad en los casos que realmente lo requieren.

## Otras palancas de costo ya implementadas (complementan el ahorro anterior)

- **Límite de tokens de salida** (`AI_MAX_TOKENS`): evita respuestas abiertas que inflarían el costo de salida, el componente más caro por token.
- **Límite de fragmentos RAG enviados al prompt** (`RAG_MAX_FRAGMENTS_PROMPT`, máx. 3–5): controla directamente el tamaño de entrada, que es la variable con mayor efecto en el costo total dado el volumen de tickets.
- **Un solo reintento ante JSON inválido**: acota el peor caso de costo por ticket a 2x en vez de indefinido.
- **Registro de costo por ticket** (`AI Decisions.Costo estimado` en Airtable): permite auditar el gasto real contra esta proyección una vez el sistema esté en producción, y recalibrar el enrutamiento si el % de casos complejos difiere del supuesto (80/20) usado aquí.

## Próxima validación

Esta matriz usa supuestos razonables pero no datos reales de producción todavía. Una vez el sistema esté desplegado y haya corrido con tráfico real (aunque sea de prueba), el campo `Costo estimado` de `AI Decisions` permite comparar el gasto real contra esta proyección y ajustar el umbral `CONFIDENCE_AUTO_RESOLVE` o el criterio de enrutamiento si el ahorro real difiere del estimado aquí.
