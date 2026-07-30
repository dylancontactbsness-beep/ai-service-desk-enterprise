# Matriz de Pruebas — AI Service Desk Enterprise

Basada en la sección 18 de `DOCUMENTACION_TECNICA.md`. Cubre casos funcionales, fallidos, de carga, recuperación y resiliencia.

## Convenciones

- **Estado:** `Pendiente` · `En ejecución` · `Aprobado` · `Fallido`
- Cada caso debe referenciar el `Correlation ID` de la ejecución de prueba para trazabilidad en `Integration Logs`.

## 1. Casos exitosos

| ID | Caso | Canal / Componente | Resultado esperado | Estado |
|---|---|---|---|---|
| CE-01 | Ticket recibido por Gmail | WF-01 | Ticket creado con `Ticket ID` y `Correlation ID` | Pendiente |
| CE-02 | Ticket recibido por formulario web | WF-01 | Idem CE-01 | Pendiente |
| CE-03 | Ticket recibido por Slack | WF-01 | Idem CE-01 | Pendiente |
| CE-04 | Ticket recibido por WhatsApp | WF-01 | Idem CE-01 | Pendiente |
| CE-05 | Clasificación IA con JSON válido | WF-03 | `AI Decisions` registrado con confianza y fuentes | Pendiente |
| CE-06 | Consulta RAG con fuentes relevantes | WF-03 | ≥1 `Knowledge ID` recuperado y citado | Pendiente |
| CE-07 | Resolución automática (alta confianza) | WF-02 / WF-07 | Respuesta enviada sin HITL | Pendiente |
| CE-08 | HITL aprobado | WF-04 | Registro en `Approvals`, respuesta enviada | Pendiente |

## 2. Datos incompletos

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| DI-01 | Asunto vacío | Validación bloquea o marca campo faltante | Pendiente |
| DI-02 | Mensaje vacío | Idem | Pendiente |
| DI-03 | Correo inválido | Rechazo controlado, sin creación de ticket corrupto | Pendiente |
| DI-04 | Adjunto no permitido | Bloqueo y notificación | Pendiente |
| DI-05 | Variable inexistente en expresión n8n | Error controlado, no caída del workflow | Pendiente |

## 3. IA y RAG

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| IA-01 | JSON inválido devuelto por el LLM | `confidence = 0`, `requires_hitl = true` | Pendiente |
| IA-02 | Respuesta vacía del modelo | Reintento único con prompt reconstruido, luego HITL | Pendiente |
| IA-03 | Timeout del proveedor IA | Reintento con backoff, máx. 3 veces | Pendiente |
| IA-04 | Alucinación (dato no presente en RAG) | Guardrail detecta y fuerza HITL | Pendiente |
| IA-05 | Prompt injection en el mensaje del usuario | `possible_prompt_injection: true`, evento de seguridad | Pendiente |
| IA-06 | RAG sin fuentes disponibles | Bloqueo de resolución automática, deriva a HITL | Pendiente |

## 4. APIs

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| API-01 | Error HTTP 400 | Log en `Integration Logs`, sin reintento | Pendiente |
| API-02 | Error HTTP 401 / 403 | Bloqueo de integración, alerta a administrador | Pendiente |
| API-03 | Error HTTP 429 | Respeta `Retry-After`, reduce concurrencia | Pendiente |
| API-04 | Error HTTP 500 | Backoff y reproceso seguro, máx. 3 veces | Pendiente |
| API-05 | Timeout / caída de conexión | Idem API-04 | Pendiente |
| API-06 | Webhook inválido (firma no coincide) | Rechazo antes de procesar | Pendiente |

## 5. Base de datos

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| BD-01 | Airtable no disponible | Cola/reintento, no se pierde el evento origen | Pendiente |
| BD-02 | Campo obligatorio ausente | Error controlado, log en `Integration Logs` | Pendiente |
| BD-03 | Duplicidad de `source_message_id` | Idempotencia: no se crea ticket duplicado | Pendiente |
| BD-04 | Relación rota (ej. agente inexistente) | Error controlado, no falla silenciosamente | Pendiente |

## 6. Canales

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| CA-01 | Fallo de envío Gmail | Ticket permanece abierto, tarea manual creada | Pendiente |
| CA-02 | Rate limit de Slack | Reintento con backoff | Pendiente |
| CA-03 | WhatsApp fuera de ventana de 24h | Uso de plantilla Meta aprobada | Pendiente |

## 7. Carga

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| CG-01 | Pico de tickets simultáneos | Sin pérdida de eventos, colas estables | Pendiente |
| CG-02 | Análisis IA concurrentes | Sin mezcla de contexto entre tickets | Pendiente |
| CG-03 | Monitor de SLA sobre múltiples tickets | Escalamientos correctos y oportunos | Pendiente |

## 8. Recuperación

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| RC-01 | Reinicio de n8n a mitad de ejecución | Reanudación o reproceso sin duplicar ticket | Pendiente |
| RC-02 | Falla temporal del proveedor IA | Recuperación automática tras backoff | Pendiente |
| RC-03 | Callback HITL duplicado | Idempotencia evita doble aprobación/ejecución | Pendiente |
| RC-04 | Caída del servicio RAG | Bloqueo de auto-resolución, deriva a HITL | Pendiente |

## 9. Resiliencia

| ID | Caso | Resultado esperado | Estado |
|---|---|---|---|
| RS-01 | Prueba de idempotencia general | Cero tickets duplicados | Pendiente |
| RS-02 | Fallback de canal | Canal alterno si el principal falla | Pendiente |
| RS-03 | Timeout de HITL sin respuesta | Escalamiento automático (`Vencida → Escalada`) | Pendiente |
| RS-04 | Exclusión de conocimiento obsoleto | Artículos no publicados no se usan en RAG | Pendiente |

## Cobertura real por pruebas unitarias automatizadas

A diferencia del resto de esta matriz (que requiere el sistema desplegado), los siguientes casos tienen su **lógica de decisión** portada a Python y probada de verdad con `pytest` en `tests/unit/` — 31/31 pruebas pasando. Esto valida el *algoritmo*, no la ejecución end-to-end dentro de n8n (que sigue pendiente de infraestructura real).

| ID relacionado | Lógica cubierta | Archivo de prueba | Estado |
|---|---|---|---|
| IA-01 | Validación de esquema JSON de salida de IA | `tests/unit/test_business_logic.py` | ✅ Lógica probada |
| API-01 a API-05 | Clasificación de error por código HTTP (5xx, 429, 401/403, timeout) | `tests/unit/test_business_logic.py` | ✅ Lógica probada |
| — (soporta M. Seguridad) | Enmascarado de PII (email/teléfono) antes de RAG | `tests/unit/test_business_logic.py` | ✅ Lógica probada |
| — (soporta N. Costos IA) | Enrutamiento de modelo por complejidad | `tests/unit/test_business_logic.py` | ✅ Lógica probada |
| — (soporta WF-05) | Cálculo de estado de SLA (ok/en_riesgo/vencido) | `tests/unit/test_business_logic.py` | ✅ Lógica probada |
| — (soporta WF-06) | Chunking de contenido sin pérdida ni excesos de tamaño | `tests/unit/test_wf06_chunking.py` | ✅ Lógica probada (8 casos) |

Ejecutar: `cd Proyecto-Automatizacion-IA && python3 -m pytest tests/unit/ -v`



- Cero tickets duplicados en pruebas de idempotencia.
- Todo ticket válido obtiene `Ticket ID` y `Correlation ID`.
- Toda acción crítica pasa por HITL.
- Ninguna respuesta automática se envía con JSON inválido, RAG ausente o datos sensibles.
- Todo error crítico genera log y alerta.
- Ningún ticket se marca como resuelto si el mensaje final falla.
