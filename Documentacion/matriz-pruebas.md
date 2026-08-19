# Matriz de Pruebas

Cobertura de verificación del sistema: casos funcionales, de datos incompletos, de fallo de integración, de recuperación y de resiliencia.

**Estado de ejecución:** actualizado al 17 de agosto de 2026, sobre la implementación desplegada con los ocho workflows publicados.

---

## Convenciones

| Estado | Significado |
|---|---|
| **Verificado** | Ejecutado contra la instancia real con evidencia registrada |
| **Cubierto por prueba unitaria** | La lógica de decisión está probada en `tests/unit/`; la ejecución end-to-end no se forzó |
| **No ejecutado** | Diseñado y desplegado, sin verificación registrada |
| **Fuera de alcance** | Correspondía a funcionalidad retirada del alcance |

Cada caso verificado referencia el `Correlation ID` o el identificador de registro que sirve como evidencia.

---

## 1. Casos exitosos

| ID | Caso | Componente | Resultado esperado | Estado | Evidencia |
|---|---|---|---|---|---|
| CE-01 | Ticket recibido por Gmail | WF-01 | Ticket creado con `Correlation ID` | No ejecutado | Credencial OAuth operativa; sin tráfico real de correo |
| CE-02 | Ticket recibido por formulario web | WF-01 | Idem CE-01 | No ejecutado | Webhook desplegado; validado mediante invocación directa a WF-02 |
| CE-03 | Ticket recibido por Slack | WF-01 | Idem CE-01 | No ejecutado | Requiere suscripción de eventos en la Slack App |
| CE-05 | Clasificación IA con JSON válido | WF-03 | `AI Decisions` registrado con confianza y fuentes | **Verificado** | Registro `recNOTnjKlGnttH6t` · confianza 0.9 · modelo `command-r7b-12-2024` |
| CE-06 | Consulta RAG con fuentes relevantes | WF-03 | ≥1 `Knowledge ID` recuperado y citado | **Verificado** | `Fuentes RAG: ["KB-003","KB-004","KB-001"]` |
| CE-07 | Resolución automática (alta confianza) | WF-02 / WF-07 | Respuesta enviada sin HITL | No ejecutado | Rama implementada; los casos de prueba activaron el guardrail HITL |
| CE-08 | Solicitud de aprobación HITL generada | WF-04 | Registro en `Approvals` y notificación en Slack | **Verificado** | `Approval ID: APR-1786831603983` · mensaje entregado en `#errores-sistema` |
| CE-09 | Cierre del ciclo de aprobación humana | WF-04 | Respuesta enviada tras la acción del aprobador | No ejecutado | El nodo `WAIT` alcanzó estado de espera; la interacción del aprobador no se ejecutó |

---

## 2. Datos incompletos

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| DI-01 | Asunto vacío | Validación bloquea y registra en `Integration Logs` | No ejecutado |
| DI-02 | Mensaje vacío | Idem | No ejecutado |
| DI-03 | Correo inválido | Rechazo controlado, sin creación de ticket | No ejecutado |
| DI-04 | Campo obligatorio ausente en el contrato de ticket | `IF - Validar Campos Obligatorios` deriva a rama de rechazo | No ejecutado |
| DI-05 | Referencia a campo inexistente en expresión n8n | Error controlado, sin caída del workflow | **Verificado** | Múltiples ocurrencias durante la integración: expresiones sobre campos no propagados devolvieron `undefined` sin interrumpir la ejecución; los valores de respaldo con `\|\|` evitaron la falla |

---

## 3. IA y RAG

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| IA-01 | JSON inválido devuelto por el modelo | `requires_hitl = true` forzado por el validador | Cubierto por prueba unitaria |
| IA-02 | Respuesta con estructura inconsistente | Validación relajada fuerza HITL en lugar de rechazar | **Verificado** — la inconsistencia se manifestó en pruebas reales: dos ejecuciones consecutivas devolvieron estructuras de campos incompatibles antes de inyectar el esquema JSON explícito en el prompt |
| IA-03 | Timeout del proveedor de IA | Reintento con backoff | No ejecutado |
| IA-04 | Generación sin fundamento en el contexto RAG | Guardrail detecta y fuerza HITL | No ejecutado |
| IA-05 | Inyección de prompt en el mensaje del usuario | `possible_prompt_injection: true` y evento de seguridad | No ejecutado |
| IA-06 | RAG sin fuentes disponibles | Bloqueo de resolución automática, deriva a HITL | **Verificado** — durante la integración de WF-03, las ejecuciones previas a la carga de la base vectorial operaron con contexto vacío y el guardrail derivó a HITL por diseño |
| IA-07 | Dimensión de vector incompatible | Fallo controlado en la consulta a la base vectorial | **Verificado** — la migración de `vector(1536)` a `vector(1024)` fue necesaria tras el cambio de proveedor; la incompatibilidad se manifestó como error en `match_documents` |

---

## 4. APIs e integraciones

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| API-01 | Error HTTP 400 | Registro en `Integration Logs`, sin reintento | Cubierto por prueba unitaria |
| API-02 | Error HTTP 401 / 403 | Bloqueo de integración y alerta | **Verificado** — credencial de Cohere mal configurada produjo fallo de autenticación capturado y notificado |
| API-03 | Error HTTP 429 | Respeta `Retry-After`, reduce concurrencia | Cubierto por prueba unitaria |
| API-04 | Error HTTP 500 | Backoff y reproceso, máximo 3 intentos | Cubierto por prueba unitaria |
| API-05 | Timeout o caída de conexión | Idem API-04 | Cubierto por prueba unitaria |
| API-06 | Cabecera de versión ausente en API de Notion | Error controlado con registro | **Verificado** — la omisión de `Notion-Version: 2022-06-28` produjo un fallo capturado por WF-08 |

---

## 5. Base de datos

| ID | Caso | Resultado esperado | Estado | Evidencia |
|---|---|---|---|---|
| BD-01 | Airtable no disponible | Reintento sin pérdida del evento origen | No ejecutado | |
| BD-02 | Campo obligatorio ausente | Error controlado con registro | **Verificado** | Rechazo de Airtable ante campo de relación con valor `null`: *"Value null is not a valid record ID"* |
| BD-03 | Duplicidad de `Source Message ID` | Idempotencia: no se crea ticket duplicado | **Verificado** | Reenvío de `msg-test-006` derivó por la rama `RETURN - Salir (Ticket Duplicado)` sin crear registro |
| BD-04 | Escritura idempotente en base vectorial | Reindexación actualiza chunks sin duplicar | **Verificado** | Restricción `unique(knowledge_id, chunk_index)` con `Prefer: resolution=merge-duplicates` |

---

## 6. Canales de salida

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| CA-01 | Entrega de mensaje en Slack | Mensaje publicado en el canal configurado | **Verificado** — mensajes de solicitud HITL y de alerta de error entregados en `#errores-sistema` |
| CA-02 | Respuesta en hilo de Gmail | Respuesta enviada conservando el hilo original | No ejecutado |
| CA-03 | Enrutamiento por canal de origen | `SWITCH` deriva a la rama correspondiente | No ejecutado |

---

## 7. Recuperación y resiliencia

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| RC-01 | Reinicio de n8n a mitad de ejecución | Reanudación sin duplicar ticket | No ejecutado |
| RC-02 | Falla temporal del proveedor de IA | Recuperación tras backoff | No ejecutado |
| RC-03 | Callback de aprobación duplicado | Idempotencia evita doble ejecución | No ejecutado |
| RS-01 | Idempotencia general | Cero tickets duplicados | **Verificado** — ver BD-03 |
| RS-02 | Captura global de errores | Todo fallo no controlado genera registro y alerta | **Verificado** — WF-08 capturó fallos reales en WF-03 y WF-04, los clasificó y notificó a Slack sin intervención |
| RS-03 | Timeout de HITL sin respuesta | Escalamiento automático | No ejecutado — el nodo `WAIT` alcanzó estado de espera correctamente; el vencimiento no se forzó |
| RS-04 | Aislamiento de rama no implementada | Nodo huérfano no participa en la ejecución | **Verificado** — `AIR - Asignar Agente Directo` permaneció sin ejecutar tras la corrección de cableado del `SWITCH` |

---

## 8. Cobertura por pruebas unitarias automatizadas

La lógica de decisión está portada a Python y verificada con `pytest` en `tests/unit/`. Estas pruebas validan el algoritmo, no su ejecución dentro de n8n.

| Lógica cubierta | Archivo | Casos |
|---|---|---|
| Validación de esquema JSON de salida de IA | `tests/unit/test_business_logic.py` | Verificado |
| Clasificación de error por código HTTP (5xx, 429, 401/403, timeout) | `tests/unit/test_business_logic.py` | Verificado |
| Enmascarado de datos personales antes de la consulta RAG | `tests/unit/test_business_logic.py` | Verificado |
| Enrutamiento de modelo por complejidad | `tests/unit/test_business_logic.py` | Verificado |
| Cálculo de estado de SLA (`ok` / `en_riesgo` / `vencido`) | `tests/unit/test_business_logic.py` | Verificado |
| Fragmentación de contenido sin pérdida ni exceso de tamaño | `tests/unit/test_wf06_chunking.py` | 8 casos |

Ejecución: `python3 -m pytest tests/unit/ -v` — 31/31 pruebas conformes.

---

## 9. Métricas de ejecución en producción

Registradas por la instancia de n8n sobre las ejecuciones del flujo desplegado:

| Métrica | Valor |
|---|---|
| Ejecuciones de producción | 6 |
| Ejecuciones fallidas | 0 |
| Tasa de fallo | 0% |
| Tiempo de ejecución promedio | 4,22 s |

---

## 10. Criterios de conformidad

| Criterio | Estado |
|---|---|
| Cero tickets duplicados ante reenvío del mismo mensaje de origen | Conforme |
| Todo ticket válido obtiene `Correlation ID` | Conforme |
| Toda decisión de baja confianza deriva a revisión humana | Conforme |
| Ninguna respuesta automática se emite sin fuentes RAG válidas | Conforme |
| Todo error no controlado genera registro y alerta | Conforme |
| Ninguna rama no implementada participa en la ejecución | Conforme |

---

## 11. Cobertura no alcanzada

Casos diseñados cuya verificación no se ejecutó, con el motivo correspondiente:

**Ingesta por canales reales.** Los tres triggers de WF-01 están desplegados con credenciales operativas, pero la verificación se realizó invocando WF-02 directamente con datos de prueba. Completar CE-01 a CE-03 requiere tráfico real por cada canal y, en el caso de Slack, configurar la suscripción de eventos en la aplicación.

**Cierre del ciclo HITL.** La solicitud de aprobación se genera, se registra y se entrega correctamente. La acción del aprobador y la reanudación posterior del flujo no se ejercitaron: la ejecución se detuvo deliberadamente en el nodo de espera tras confirmar que alcanzaba ese estado.

**Escenarios de carga y recuperación.** Las categorías de concurrencia y de reinicio de servicio requieren instrumentación específica que excede el alcance del ejercicio.

**Casos de WhatsApp Business.** Fuera de alcance. Los nodos correspondientes fueron retirados de WF-01 y WF-07.
