# AI Service Desk Enterprise

## Documentación técnica

**Versión:** 1.0  
**Estado:** Diseño para implementación  
**Arquitectura:** Automatización omnicanal con IA generativa, RAG y Human in the Loop (HITL)

---

## 1. Resumen ejecutivo

AI Service Desk Enterprise es una solución de automatización empresarial para recibir, clasificar, enrutar y resolver solicitudes de soporte provenientes de Gmail, formularios web, Slack y WhatsApp Business.

La plataforma usa n8n como orquestador, Airtable como base de datos operacional, Notion como base de conocimiento, una base vectorial para RAG y un modelo de IA generativa —OpenAI GPT o Anthropic Claude— para clasificar solicitudes y proponer respuestas sustentadas en documentación corporativa.

El sistema no delega decisiones críticas a la IA. Cuando existe baja confianza, datos sensibles, una solicitud de acceso, una prioridad crítica, ausencia de conocimiento verificable o cualquier operación irreversible, el flujo se detiene y solicita aprobación humana antes de continuar.

### Valor de negocio

- Reduce tiempos de primera respuesta y clasificación de solicitudes.
- Centraliza trazabilidad, SLAs, conversaciones, decisiones de IA y aprobaciones.
- Ofrece atención omnicanal sin perder el contexto de cada caso.
- Evita respuestas no verificadas mediante RAG, reglas de negocio y HITL.
- Genera métricas de volumen, cumplimiento de SLA, precisión de IA, costos y errores operativos.

---

## 2. Objetivos

### Objetivo general

Diseñar e implementar un ecosistema empresarial de mesa de ayuda inteligente que automatice la gestión de solicitudes multicanal mediante IA generativa, RAG, reglas operativas, monitoreo de SLA y validación humana para acciones críticas.

### Objetivos específicos

1. Recibir solicitudes desde Gmail, formularios web, Slack y WhatsApp Business.
2. Normalizar los eventos de cada canal en un contrato de datos único.
3. Crear y gestionar tickets con trazabilidad, asignación, estados y SLA.
4. Clasificar solicitudes usando IA con salida JSON estructurada.
5. Recuperar políticas y procedimientos mediante RAG antes de generar una respuesta.
6. Resolver automáticamente únicamente casos de bajo riesgo y alta confianza.
7. Implementar Human in the Loop para decisiones sensibles o ambiguas.
8. Gestionar errores, reintentos, alertas y recuperación operativa.
9. Mantener evidencia técnica para auditoría, pruebas y demostración académica.

---

## 3. Alcance

### Incluido

- Ingesta omnicanal.
- Gestión de tickets, solicitantes, agentes, SLA y conocimiento.
- Clasificación, extracción de entidades, análisis de urgencia y generación de respuestas asistida por RAG.
- Aprobación humana por Slack, Teams o interfaz de Airtable.
- Notificaciones, seguimiento de SLA y escalamiento.
- Auditoría de decisiones IA, eventos del ticket, mensajes y errores.

### No incluido en la primera versión

- Ejecución autónoma de cambios de infraestructura o permisos.
- Entrenamiento de un modelo propio.
- Sustitución de controles IAM, SIEM, ITSM o DLP corporativos.
- Uso de datos personales reales en entornos de demostración.

---

## 4. Arquitectura general

```mermaid
flowchart LR
    subgraph C[Canales de entrada]
        G[Gmail API]
        W[Formulario Web]
        S[Slack o Teams]
        WA[WhatsApp Business API]
    end

    subgraph O[Orquestación]
        N[n8n]
        R[Motor de reglas y SLA]
        H[Human in the Loop]
    end

    subgraph I[Capa IA]
        L[LLM: OpenAI GPT o Claude]
        E[Embeddings]
        RG[Servicio RAG]
        GR[Guardrails y validaciones]
    end

    subgraph D[Datos]
        A[Airtable: operación]
        NO[Notion: conocimiento]
        V[Supabase pgvector o Pinecone]
        AU[Logs y auditoría]
    end

    G --> N
    W --> N
    S --> N
    WA --> N
    N --> A
    N --> L
    L --> RG
    RG --> E
    E --> V
    NO --> E
    L --> GR
    GR --> R
    R --> H
    H --> N
    R --> A
    N --> AU
    N --> G
    N --> S
    N --> WA
```

### 4.1 Front-end y canales

El front-end se compone de los puntos de entrada del usuario: correo corporativo, formulario web, Slack/Teams y WhatsApp Business. En una evolución futura puede incorporarse un portal de autoservicio.

Cada canal conserva sus identificadores conversacionales: `gmail_thread_id`, `slack_thread_ts` o `whatsapp_message_id`. Esto permite responder en el mismo hilo y conservar el contexto original.

### 4.2 Back-end y orquestación

n8n es el motor de automatización. Recibe eventos, valida datos, llama a las APIs, ejecuta reglas de negocio, inicia procesos HITL, registra auditoría y dirige la respuesta al canal correcto.

n8n no reemplaza la base de datos ni contiene secretos directamente. Su función es orquestar componentes especializados.

### 4.3 Capa de IA

La IA clasifica tickets y redacta respuestas usando información corporativa recuperada con RAG. La decisión final de automatización se toma mediante reglas deterministas en n8n, no mediante texto libre generado por el modelo.

### 4.4 Datos

- **Airtable:** tickets, solicitantes, agentes, SLA, aprobaciones, decisiones IA, historial y logs.
- **Notion:** artículos, políticas, procedimientos y FAQs editables por negocio.
- **Supabase pgvector o Pinecone:** búsqueda semántica de fragmentos de conocimiento.

---

## 5. Tecnologías

| Tecnología | Rol | Justificación |
|---|---|---|
| n8n | Orquestación low-code | Permite integración visual, webhooks, manejo de errores y subworkflows. |
| Airtable | Base operacional MVP | Relaciones, vistas, fórmulas, automatizaciones y evidencia visual. |
| Notion | Gestión de conocimiento | Edición accesible de políticas y procedimientos. |
| OpenAI GPT o Anthropic Claude | IA generativa | Clasificación, extracción estructurada y generación de respuestas. |
| OpenAI Embeddings u otro proveedor | Embeddings | Convierte consultas y documentos en vectores para RAG. |
| Supabase pgvector o Pinecone | Base vectorial | Búsqueda semántica eficiente y metadatos de control. |
| Gmail API | Correo entrante y saliente | Atención formal y trazabilidad por hilo. |
| Slack API / Teams | Colaboración y HITL | Alertas, asignación y aprobaciones rápidas. |
| WhatsApp Business API | Atención conversacional | Canal de clientes para mensajes y actualizaciones breves. |
| Docker, PostgreSQL y Redis | Despliegue productivo | Persistencia, ejecución en cola, workers y escalabilidad. |

---

## 6. Modelo de datos

### 6.1 Tablas Airtable

| Tabla | Propósito | Llave funcional |
|---|---|---|
| `Tickets` | Registro operativo principal de cada solicitud. | `Ticket ID` + `Correlation ID` |
| `Requesters` | Datos y contexto de solicitantes. | `Requester ID` |
| `Agents` | Agentes, supervisores y aprobadores. | `Agent ID` |
| `Channels` | Catálogo de canales de entrada y salida. | `Código` |
| `Categories` | Clasificación y reglas de enrutamiento. | `Código categoría` |
| `Priorities` | Niveles de prioridad e impacto. | `Nivel numérico` |
| `SLA Policies` | Tiempos de respuesta, resolución y escalamiento. | `SLA ID` |
| `Knowledge Articles` | Índice de conocimiento Notion y control RAG. | `Knowledge ID` |
| `AI Decisions` | Resultados, fuentes, costos y validación de IA. | `AI Decision ID` |
| `Approvals` | Solicitudes y decisiones HITL. | `Approval ID` |
| `Ticket Events` | Historial inmutable del caso. | `Event ID` |
| `Integration Logs` | Errores, reintentos y trazabilidad técnica. | `Log ID` |

### 6.2 Campos esenciales de Tickets

| Campo | Tipo | Propósito |
|---|---|---|
| `Ticket ID` | Fórmula / Autonumber | Identificador legible, por ejemplo `TCK-000145`. |
| `Correlation ID` | Texto | Une ejecución n8n, logs, IA, eventos y aprobación. |
| `Asunto` | Texto | Resumen de solicitud. |
| `Descripción original` | Texto largo | Evidencia del mensaje entrante. |
| `Solicitante` | Relación | Relación con `Requesters`. |
| `Canal de entrada` | Relación | Gmail, formulario, Slack o WhatsApp. |
| `ID externo del mensaje` | Texto | Previene duplicados e implementa idempotencia. |
| `Categoría` | Relación | Clasificación controlada. |
| `Prioridad` | Relación | Nivel de atención y SLA. |
| `Estado` | Single select | Estado del ciclo de vida. |
| `Agente asignado` | Relación | Responsable operativo. |
| `Nivel de confianza IA` | Número | Señal para automatización o HITL. |
| `Respuesta sugerida por IA` | Texto largo | Borrador generado por IA. |
| `Respuesta final enviada` | Texto largo | Evidencia del mensaje real entregado. |
| `Artículos RAG usados` | Relación | Fuentes de conocimiento. |
| `Requiere HITL` | Checkbox | Bloquea acciones críticas. |

---

## 7. Workflows n8n

| ID | Workflow | Responsabilidad |
|---|---|---|
| WF-01 | Ingesta Omnicanal | Recibe, valida y normaliza entradas. |
| WF-02 | Orquestador de Tickets IA | Gestiona el ciclo de vida de cada ticket. |
| WF-03 | Motor RAG y análisis IA | Recupera conocimiento, analiza y genera JSON. |
| WF-04 | Human in the Loop | Solicita, recibe y ejecuta aprobaciones humanas. |
| WF-05 | Gestión SLA y Escalamientos | Monitorea tiempos, alerta y escala. |
| WF-06 | Indexación de Conocimiento | Sincroniza Notion y la base vectorial. |
| WF-07 | Notificaciones Multicanal | Entrega respuestas y conserva identificadores. |
| WF-08 | Manejo Global de Errores | Clasifica errores, registra, reintenta y alerta. |

### 7.1 Flujo principal

```mermaid
sequenceDiagram
    participant U as Usuario
    participant C as Canal
    participant N as n8n
    participant A as Airtable
    participant R as RAG + LLM
    participant H as Aprobador

    U->>C: Envía solicitud
    C->>N: Evento o webhook
    N->>A: Crea ticket preliminar
    N->>R: Clasifica y busca conocimiento
    R-->>N: JSON, confianza y fuentes
    N->>A: Guarda decisión IA y actualiza ticket

    alt Caso seguro
        N->>C: Envía respuesta automatizada
        N->>A: Registra resolución
    else Caso crítico o ambiguo
        N->>H: Solicita aprobación HITL
        H-->>N: Aprueba, edita, rechaza o escala
        N->>C: Envía respuesta autorizada
        N->>A: Registra auditoría
    end
```

### 7.2 Estados del ticket

`Nuevo → En análisis → En aprobación / Asignado → En progreso → Resuelto → Cerrado`

Estados alternos: `Pendiente de solicitante`, `Escalado`, `Reabierto` y `Cancelado`.

---

## 8. Variables y configuración

Las variables se administran como credenciales n8n, variables de entorno o gestor de secretos. Nunca se registran en GitHub ni Airtable.

| Variable | Uso |
|---|---|
| `AIRTABLE_BASE_ID` | Base operacional. |
| `AIRTABLE_TICKETS_TABLE` | Tabla principal. |
| `OPENAI_API_KEY` | Credencial del proveedor IA. |
| `ANTHROPIC_API_KEY` | Alternativa para Claude. |
| `NOTION_API_TOKEN` | Lectura de base de conocimiento. |
| `SUPABASE_URL` | Endpoint de la base vectorial. |
| `SUPABASE_SERVICE_ROLE_KEY` | Acceso de servicio restringido. |
| `SLACK_SUPPORT_CHANNEL` | Canal de alertas y soporte. |
| `SUPPORT_EMAIL` | Buzón corporativo. |
| `WEBHOOK_SECRET` | Validación de eventos entrantes. |
| `CONFIDENCE_AUTO_RESOLVE` | Umbral de resolución automática, sugerido `0.80`. |
| `CONFIDENCE_HITL` | Umbral de revisión humana. |
| `MAX_RETRIES` | Máximo de reintentos técnicos. |

### Contrato interno de ticket

```json
{
  "correlation_id": "uuid",
  "ticket_id": "TCK-000145",
  "source_channel": "gmail",
  "source_message_id": "external-message-id",
  "requester_email": "usuario@empresa.com",
  "raw_subject": "No puedo ingresar al VPN",
  "raw_message": "Detalle original",
  "received_at": "2026-07-25T10:30:00Z"
}
```

---

## 9. Implementación de IA y prompt

### 9.1 Estrategia

La IA usa RAG, salida JSON estructurada, validación de esquema y guardrails. No se utiliza un agente autónomo para acciones operativas en la primera versión, debido a los riesgos de seguridad y auditabilidad.

### 9.2 Prompt del sistema

```text
Eres el motor de análisis de un Service Desk empresarial.

Analiza solicitudes de soporte y produce exclusivamente un objeto JSON válido que cumpla el esquema definido. No escribas explicaciones, Markdown ni texto fuera del JSON.

Usa únicamente las categorías permitidas y el conocimiento incluido en el CONTEXTO RAG. No inventes políticas, acciones realizadas, causas raíz, permisos, plazos ni procedimientos.

Marca requires_hitl como true ante baja confianza, ausencia de fuentes válidas, datos sensibles, prioridad crítica, riesgo de seguridad, solicitudes de acceso o acciones irreversibles.

No reveles razonamientos internos. Incluye un decision_summary operativo y verificable de máximo 280 caracteres.
```

### 9.3 Prompt del usuario

```text
<ticket_metadata>
ticket_id: {{ticket_id}}
source_channel: {{source_channel}}
requester_language: {{requester_language}}
</ticket_metadata>

<ticket_subject>{{ticket_subject}}</ticket_subject>
<ticket_message>{{normalized_message}}</ticket_message>
<relevant_history>{{ticket_history_summary}}</relevant_history>
<allowed_categories>{{category_catalog}}</allowed_categories>
<priority_rules>{{priority_rules}}</priority_rules>
<rag_context>{{rag_context}}</rag_context>
<rag_sources>{{rag_sources}}</rag_sources>

Genera el JSON requerido.
```

### 9.4 Salida JSON esperada

```json
{
  "schema_version": "1.0",
  "category_code": "ACCESS",
  "subcategory": "VPN",
  "ticket_type": "Incidente",
  "impact": "Individual",
  "urgency": "Media",
  "priority": "Media",
  "sentiment": "Frustración",
  "summary": "El solicitante no puede acceder al VPN corporativo.",
  "rag_used": true,
  "rag_article_ids": ["KB-000021"],
  "rag_relevance_score": 0.87,
  "suggested_response": "Respuesta propuesta basada en procedimiento vigente.",
  "confidence": 0.87,
  "sensitive_data_detected": false,
  "possible_prompt_injection": false,
  "requires_hitl": false,
  "hitl_reason": null,
  "decision_summary": "Caso estándar respaldado por conocimiento vigente.",
  "guardrail_flags": ["rag_verified", "no_sensitive_data"]
}
```

### 9.5 Validaciones IA

- JSON válido y compatible con `schema_version`.
- Categoría y prioridad existentes en los catálogos Airtable.
- Confianza entre `0` y `1`.
- Fuentes RAG existentes, publicadas, vigentes y autorizadas.
- HITL obligatorio si hay datos sensibles, prioridad crítica, solicitud de acceso o salida incompleta.
- Prohibición de automatizar cuando no existe fuente RAG relevante.

---

## 10. RAG y memoria

### RAG

1. El ticket se limpia y anonimiza.
2. Se genera un embedding de la consulta.
3. Se recuperan hasta cinco fragmentos semánticamente relevantes.
4. Se excluyen artículos obsoletos, no publicados o restringidos.
5. Se envían al LLM máximo tres a cinco fragmentos aprobados.
6. La IA devuelve los `Knowledge ID` utilizados.

### Memoria controlada

| Tipo | Fuente | Uso |
|---|---|---|
| Episódica | `Ticket Events` | Últimos eventos y conversación del caso. |
| Perfil | `Requesters` | Idioma, tipo de usuario y SLA aplicable. |
| Semántica | Notion + pgvector | Políticas y procedimientos. |
| Calidad | `AI Decisions` + `Approvals` | Mejorar prompts y medir decisiones rechazadas. |

No se envía el historial completo al modelo. Se usan los últimos eventos relevantes y un resumen de longitud controlada.

---

## 11. Human in the Loop

### Activadores HITL

- Confianza IA inferior a `0.80`.
- Prioridad crítica.
- Solicitud de creación, modificación o revocación de accesos.
- Datos sensibles o riesgo de seguridad.
- Ausencia de fuentes RAG confiables.
- Operaciones financieras, excepciones o cierres críticos.
- Detección de prompt injection.

### Ciclo de aprobación

```mermaid
stateDiagram-v2
    [*] --> Pendiente
    Pendiente --> Aprobada: Aprobar
    Pendiente --> Editada: Editar
    Pendiente --> Rechazada: Rechazar
    Pendiente --> Vencida: Sin respuesta
    Vencida --> Escalada
    Escalada --> Pendiente
    Aprobada --> Ejecutada
    Editada --> Ejecutada
    Rechazada --> Asignado_a_agente
```

Toda aprobación registra: aprobador asignado, aprobador final, fecha, decisión, comentario, acción propuesta, contenido final y evidencia.

---

## 12. Salida multicanal

### Gmail

- Mantiene `gmail_thread_id` para responder en el mismo hilo.
- Conserva `message_id`, asunto, adjuntos y estado de entrega.
- Es el canal preferido para comunicaciones formales, extensas o con documentos.

**Asunto:** `[{{ticket_id}}] Actualización de su solicitud: {{ticket_subject}}`

### Slack / Teams

- Usa `slack_channel_id` y `slack_thread_ts` para mantener la conversación interna.
- Se usa para alertas operativas, asignaciones y HITL.
- Los mensajes internos pueden incluir confianza IA, fuente RAG y motivo de bloqueo.

### WhatsApp Business

- Usa `recipient_phone`, `whatsapp_message_id` y `context.message_id`.
- Mensaje libre solo dentro de la ventana de 24 horas.
- Si la ventana vence, usa plantilla Meta aprobada.
- No se utiliza para divulgar información sensible ni para aprobar acciones críticas por defecto.

---

## 13. Gestión de errores

### Modelo de error

```json
{
  "correlation_id": "uuid",
  "ticket_id": "TCK-000145",
  "workflow_name": "WF-03 - Motor RAG",
  "execution_id": "n8n-execution-id",
  "failed_node": "OPENAI - Classify and Draft Response",
  "error_type": "RATE_LIMIT",
  "error_code": "429",
  "severity": "WARNING",
  "retryable": true,
  "retry_count": 1,
  "status": "retrying",
  "sanitized_message": "Límite temporal del proveedor de IA."
}
```

### Políticas de recuperación

| Error | Acción | Reintento |
|---|---|---|
| HTTP `5xx`, timeout o conexión | Backoff y reproceso seguro. | Hasta 3 veces. |
| HTTP `429` | Respetar `Retry-After`; reducir concurrencia. | Hasta 3 veces. |
| HTTP `401` o `403` | Bloquear integración y alertar administrador. | No automático. |
| JSON IA inválido | Confianza 0 y HITL. | Máximo 1 si se reconstruye prompt. |
| RAG no disponible | Bloquear resolución automática. | Derivar a HITL. |
| Error de entrega | Mantener ticket abierto y crear tarea manual. | Solo con idempotencia. |
| Error inesperado | Capturar en Error Trigger, registrar y escalar. | Solo si la operación es idempotente. |

El workflow `WF-08` se configura como **Error Workflow global** de n8n.

---

## 14. Seguridad

### Controles técnicos

- OAuth 2.0 para Gmail, Slack, Teams y Notion donde sea posible.
- Secretos en credenciales n8n o gestor de secretos; nunca en workflows exportados ni GitHub.
- HTTPS para todos los webhooks y APIs.
- Validación de firma para webhooks de WhatsApp, Slack y formularios externos.
- Principio de mínimo privilegio para cuentas de servicio.
- Enmascaramiento de PII, tokens, contraseñas y datos confidenciales en logs.
- Control de acceso por rol para aprobadores HITL.
- Tokens de aprobación de un solo uso y con vencimiento.
- URLs de adjuntos firmadas y de duración limitada.

### Protección contra IA no confiable

- Contexto RAG con documentos publicados y vigentes.
- Validación de fuentes antes y después de la generación.
- Prompt injection detectado como evento de seguridad.
- JSON Schema y catálogos controlados.
- Reglas deterministas externas al LLM.
- HITL para casos críticos, ambiguos o sensibles.

---

## 15. Buenas prácticas

- Diseñar workflows pequeños y reutilizables, no un flujo monolítico.
- Usar contratos JSON entre subworkflows.
- Mantener nombres consistentes: `TRG`, `SET`, `CODE`, `IF`, `SWITCH`, `AIR`, `OPENAI`, `HTTP`, `EXEC` y `RETURN`.
- Aplicar idempotencia mediante `source_message_id`, `Ticket ID` y `Correlation ID`.
- Crear ticket antes de ejecutar IA para no perder solicitudes.
- No cerrar tickets hasta confirmar persistencia y entrega del mensaje final.
- Registrar decisiones IA, fuentes RAG, costos, latencia y resultado HITL.
- Limitar prompts, chunks y respuestas para reducir costo y mejorar consistencia.
- Ejecutar reintentos únicamente en operaciones idempotentes.
- Separar datos de demo de los datos reales de operación.

---

## 16. Escalabilidad y evolución

### MVP académico

- n8n con Airtable, Notion y proveedor IA.
- Vector store administrado o Supabase.
- Gmail y Slack como canales obligatorios; WhatsApp opcional.
- Procesamiento de bajo o medio volumen.

### Producción empresarial

| Componente | Evolución recomendada |
|---|---|
| n8n | Docker, PostgreSQL, Redis, modo queue y workers horizontales. |
| Datos | Migración de operación crítica a PostgreSQL o ITSM corporativo. |
| RAG | pgvector con control de versiones, permisos y observabilidad. |
| Observabilidad | Logs centralizados, métricas, alertas y trazas distribuidas. |
| Seguridad | Gestor de secretos, SSO, RBAC, DLP y auditoría centralizada. |
| IA | Enrutamiento por costo, caché semántica, evaluación continua y prompts versionados. |
| Canales | API Gateway, rate limiting, colas y mecanismos de dead-letter queue. |

### Métricas de éxito

- Tiempo medio de primera respuesta.
- Cumplimiento de SLA.
- Porcentaje de tickets resueltos automáticamente.
- Tasa de aprobación, edición y rechazo de IA.
- Precisión de clasificación.
- Tasa de recuperación de errores.
- Costo de IA por ticket.
- Satisfacción del usuario final.

---

## 17. Capturas requeridas para la entrega

| # | Captura requerida | Evidencia esperada |
|---:|---|---|
| 1 | Vista general de workflows n8n | Los ocho workflows organizados y nombrados. |
| 2 | Trigger Gmail o formulario | Evento de entrada recibido. |
| 3 | Ticket creado en Airtable | `Ticket ID`, canal y estado inicial. |
| 4 | Nodo de clasificación IA | Prompt, configuración segura y salida JSON. |
| 5 | Consulta RAG | Fuentes recuperadas y relevancia. |
| 6 | Registro `AI Decisions` | Modelo, confianza, fuentes y decisión. |
| 7 | Regla de decisión | Nodo Switch hacia automático, HITL o agente. |
| 8 | Solicitud HITL en Slack/Teams | Mensaje de aprobación con Ticket ID. |
| 9 | Registro `Approvals` | Aprobador, decisión, comentario y fecha. |
| 10 | Respuesta Gmail en hilo | Mismo Thread ID y mensaje final. |
| 11 | Respuesta Slack en hilo | `thread_ts` y actualización del ticket. |
| 12 | Respuesta WhatsApp | Mensaje o plantilla entregada, si se implementa. |
| 13 | Vista SLA en Airtable | Ticket en riesgo o escalado. |
| 14 | `Integration Logs` | Error controlado y reintento registrado. |
| 15 | Error Trigger n8n | Ruta de manejo de fallo técnico. |
| 16 | Dashboard o vista ejecutiva | Volumen, SLA, automatización y errores. |

> Todas las capturas deben ocultar claves API, correos reales, teléfonos reales, tokens, secretos y datos personales sensibles.

---

## 18. Estrategia de pruebas

Las pruebas cubren casos funcionales, fallidos, carga, recuperación y resiliencia.

| Categoría | Ejemplos |
|---|---|
| Casos exitosos | Ticket Gmail, Slack, formulario, WhatsApp, clasificación IA, RAG, resolución automática y HITL aprobado. |
| Datos incompletos | Asunto vacío, mensaje vacío, correo inválido, adjunto no permitido y variable inexistente. |
| IA y RAG | JSON inválido, respuesta vacía, timeout, alucinación, prompt injection y RAG sin fuentes. |
| APIs | Error `400`, `401`, `403`, `429`, `500`, conexión y webhook inválido. |
| Base de datos | Airtable no disponible, campo obligatorio ausente, duplicidad y relación rota. |
| Canales | Fallo Gmail, Slack rate limit, WhatsApp fuera de ventana de 24 horas. |
| Carga | Picos de tickets, análisis IA concurrentes, SLA monitor sobre múltiples tickets. |
| Recuperación | Reinicio n8n, falla temporal de IA, callback HITL duplicado y caída de RAG. |
| Resiliencia | Idempotencia, fallback de canal, timeout HITL y exclusión de conocimiento obsoleto. |

### Criterios de aprobación

- Cero tickets duplicados en pruebas de idempotencia.
- Todo ticket válido obtiene `Ticket ID` y `Correlation ID`.
- Toda acción crítica pasa por HITL.
- Ninguna respuesta automática se envía con JSON inválido, RAG ausente o datos sensibles.
- Todo error crítico genera log y alerta.
- Ningún ticket se marca como resuelto si el mensaje final falla.

---

## 19. Estructura recomendada del repositorio

```text
ai-service-desk-enterprise/
├── README.md
├── docs/
│   ├── DOCUMENTACION_TECNICA.md
│   ├── arquitectura.pdf
│   ├── matriz-pruebas.md
│   └── prompts/
│       ├── system-prompt.md
│       └── user-prompt-template.md
├── n8n/
│   ├── WF-01-ingesta-omnicanal.json
│   ├── WF-02-orquestador-tickets.json
│   ├── WF-03-rag-ia.json
│   ├── WF-04-hitl.json
│   ├── WF-05-sla.json
│   ├── WF-06-indexacion-rag.json
│   ├── WF-07-notificaciones.json
│   └── WF-08-error-handler.json
├── evidence/
│   ├── screenshots/
│   ├── execution-logs-sanitized/
│   └── demo-scenarios/
├── database/
│   ├── airtable-schema.md
│   └── airtable-views.md
└── .env.example
```

El archivo `.env.example` debe incluir solo nombres de variables, nunca valores reales.

---

## 20. Conclusiones

AI Service Desk Enterprise presenta una arquitectura empresarial completa para automatizar la atención de solicitudes sin sacrificar seguridad ni control.

La combinación de n8n, Airtable, Notion, RAG, IA generativa y Human in the Loop permite demostrar capacidades avanzadas de automatización: integración de APIs, arquitectura modular, base de datos relacional, recuperación de conocimiento, decisiones explicables, trazabilidad, manejo de errores, operación multicanal y escalabilidad.

El sistema está diseñado para iniciar como un MVP demostrable y evolucionar a una implementación real de nivel corporativo. Su principio rector es que la automatización debe acelerar los casos seguros, mientras que las decisiones críticas permanecen protegidas por reglas verificables y supervisión humana.
