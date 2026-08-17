# Manual de Estructuras de Datos — AI Service Desk Enterprise

> Documentación de los almacenes de datos, esquemas de tablas, relaciones y contratos JSON que intercambian los ocho workflows del sistema.
>
> **Estado:** implementación desplegada al 17 de agosto de 2026.

---

## 1. Panorama general

El sistema opera sobre **tres almacenes de datos** con responsabilidades separadas:

| Almacén | Rol | Naturaleza |
|---|---|---|
| **Airtable** (`app3fY0ICEywIEaEz`) | Base operacional: tickets, decisiones, aprobaciones, auditoría y catálogos | Relacional · 12 tablas · 10 relaciones |
| **Supabase** (`hgkzetltpkxwspnkadnt`) | Almacén vectorial para recuperación semántica (RAG) | PostgreSQL + pgvector · 1 tabla · 1 función RPC |
| **Notion** | Fuente autoritativa de la base de conocimiento | Base de datos documental |

La separación responde a un criterio funcional: Airtable concentra el estado transaccional consultable por humanos, Supabase resuelve búsqueda por similitud —para la cual una base relacional no es adecuada—, y Notion mantiene el conocimiento en un formato editable por personas no técnicas. Notion nunca se consulta en tiempo de atención: WF-06 lo sincroniza periódicamente hacia Supabase, de modo que la latencia de la API de Notion no afecta el tiempo de respuesta al usuario.

```mermaid
flowchart LR
    N[("NOTION<br/>Base de conocimiento<br/>fuente editable")]
    S[("SUPABASE<br/>knowledge_vectors<br/>vector(1024)")]
    A[("AIRTABLE<br/>12 tablas<br/>estado operacional")]

    N -->|WF-06 · sincronización diaria| S
    S -->|WF-03 · match_documents| A
    A -->|lectura/escritura| A

    classDef data fill:#BEEDD4,stroke:#0F6B3C,stroke-width:2px,color:#1A2332
    class N,S,A data
```

---

## 2. Airtable — Base operacional

**Base ID:** `app3fY0ICEywIEaEz`
**Autenticación:** Personal Access Token (scopes `data.records:write`, `schema.bases:write`)

### 2.1 Modelo entidad-relación

```mermaid
erDiagram
    REQUESTERS ||--o{ TICKETS : "genera"
    CHANNELS ||--o{ TICKETS : "ingresa por"
    CATEGORIES ||--o{ TICKETS : "clasifica"
    PRIORITIES ||--o{ TICKETS : "prioriza"
    AGENTS ||--o{ TICKETS : "atiende"
    KNOWLEDGE_ARTICLES ||--o{ TICKETS : "fundamenta"
    PRIORITIES ||--o{ SLA_POLICIES : "define"
    TICKETS ||--o{ AI_DECISIONS : "produce"
    TICKETS ||--o{ APPROVALS : "requiere"
    TICKETS ||--o{ TICKET_EVENTS : "registra"

    REQUESTERS {
        text Email
        text Nombre
        text Telefono
        select Idioma
    }
    AGENTS {
        text Nombre
        text Email
        select Rol
        text Slack_ID
        checkbox Activo
    }
    CHANNELS {
        text Codigo
        text Nombre
        select Tipo
    }
    CATEGORIES {
        text Codigo_categoria
        text Nombre
        checkbox Requiere_gestion_manual
        longtext Descripcion
    }
    PRIORITIES {
        text Nivel_numerico
        text Nombre
        number SLA_primera_respuesta
        number SLA_resolucion
    }
    SLA_POLICIES {
        text SLA_ID
        number Tiempo_respuesta
        number Tiempo_resolucion
        number Umbral_de_riesgo
    }
    KNOWLEDGE_ARTICLES {
        text Knowledge_ID
        text Titulo
        text Categoria
        select Estado
        text Version
        checkbox Indexado
        datetime Ultima_edicion
    }
    TICKETS {
        text Correlation_ID
        text Source_Message_ID
        text Asunto
        longtext Descripcion_original
        select Estado
        number Nivel_de_confianza_IA
        longtext Respuesta_sugerida_por_IA
        longtext Respuesta_final_enviada
        checkbox Requiere_HITL
        longtext Nota
    }
    AI_DECISIONS {
        text AI_Decision_ID
        text Modelo_usado
        number Confianza
        longtext Fuentes_RAG
        checkbox Requiere_HITL
        number Costo_estimado
    }
    APPROVALS {
        text Approval_ID
        select Estado
        text Token
        datetime Vence
        longtext Contenido_final
        longtext Nota
    }
    TICKET_EVENTS {
        text Event_ID
        text Correlation_ID
        text Evento
        longtext Detalle
        datetime Fecha
    }
    INTEGRATION_LOGS {
        text Log_ID
        text Correlation_ID
        text Workflow
        text Nodo_fallido
        text Tipo_de_error
        select Severidad
        checkbox Reintentable
        datetime Fecha
    }
```

`INTEGRATION_LOGS` no mantiene relación formal con `TICKETS`: la trazabilidad se resuelve por el campo de texto `Correlation ID`. Es una decisión deliberada — el registro de errores debe poder escribirse aunque el ticket no exista todavía o haya fallado su creación.

### 2.2 Catálogos

Tablas de referencia, pobladas manualmente y consultadas por el resto del sistema.

#### `Requesters` — Solicitantes

| Campo | Tipo | Notas |
|---|---|---|
| `Email` | Texto | Campo primario |
| `Nombre` | Texto | |
| `Teléfono` | Texto | |
| `Idioma` | Selección | `es` · `en` |

#### `Agents` — Agentes, supervisores y aprobadores

| Campo | Tipo | Notas |
|---|---|---|
| `Nombre` | Texto | Campo primario |
| `Email` | Texto | |
| `Rol` | Selección | `Agente` · `Supervisor` · `Aprobador` |
| `Slack ID` | Texto | Identificador para notificaciones dirigidas |
| `Activo` | Checkbox | Excluye agentes inactivos de la asignación |

#### `Channels` — Canales de entrada y salida

| Campo | Tipo | Notas |
|---|---|---|
| `Código` | Texto | Campo primario · valores en uso: `web`, `gmail`, `slack` |
| `Nombre` | Texto | |
| `Tipo` | Selección | `Entrada` · `Salida` · `Ambos` |

#### `Categories` — Clasificación y reglas de enrutamiento

| Campo | Tipo | Notas |
|---|---|---|
| `Código categoría` | Texto | Campo primario · corresponde a `category_code` del envelope IA |
| `Nombre` | Texto | |
| `Requiere gestión manual` | Checkbox | Fuerza ruta HITL sin importar la confianza |
| `Descripción` | Texto largo | |

#### `Priorities` — Niveles de prioridad

| Campo | Tipo | Notas |
|---|---|---|
| `Nivel numérico` | Texto | Campo primario |
| `Nombre` | Texto | |
| `SLA primera respuesta (min)` | Número | Entero |
| `SLA resolución (min)` | Número | Entero |

#### `SLA Policies` — Políticas de nivel de servicio

| Campo | Tipo | Notas |
|---|---|---|
| `SLA ID` | Texto | Campo primario |
| `Tiempo respuesta (min)` | Número | |
| `Tiempo resolución (min)` | Número | |
| `Umbral de riesgo (min)` | Número | Punto a partir del cual WF-05 alerta antes del vencimiento |
| `Prioridad` | **Relación** → `Priorities` | |

#### `Knowledge Articles` — Índice de conocimiento

Espejo en Airtable del contenido que vive en Notion y se vectoriza en Supabase. Permite auditar qué se indexó y cuándo, sin consultar los otros dos sistemas.

| Campo | Tipo | Notas |
|---|---|---|
| `Knowledge ID` | Texto | Campo primario · clave compartida con `knowledge_vectors.knowledge_id` |
| `Título` | Texto | |
| `Categoría` | Texto | |
| `Estado` | Selección | `Publicado` · `Borrador` · `Obsoleto` |
| `Versión` | Texto | |
| `Indexado` | Checkbox | Marcado por WF-06 al completar la vectorización |
| `Última edición` | Fecha/hora | ISO · UTC |

### 2.3 Tablas transaccionales

#### `Tickets` — Registro operativo principal

| Campo | Tipo | Escrito por | Notas |
|---|---|---|---|
| `Correlation ID` | Texto | WF-02 | **Clave de correlación transversal.** Campo primario |
| `Source Message ID` | Texto | WF-02 | **Clave de idempotencia** · ver §5.2 |
| `Asunto` | Texto | WF-02 | |
| `Descripción original` | Texto largo | WF-02 | Mensaje sin sanitizar del solicitante |
| `Estado` | Selección | WF-02, WF-04, WF-05, WF-07 | Ver vocabulario abajo |
| `Nivel de confianza IA` | Número (2 dec.) | WF-02 | Rango 0.00–1.00 · alimenta el Switch de decisión |
| `Respuesta sugerida por IA` | Texto largo | — | Ver §7 (gap conocido) |
| `Respuesta final enviada` | Texto largo | WF-07 | |
| `Requiere HITL` | Checkbox | WF-02 | Resultado de los guardrails de WF-03 |
| `Nota` | Texto largo | WF-04 | Comentario del aprobador humano |
| `Solicitante` | **Relación** → `Requesters` | | |
| `Canal de entrada` | **Relación** → `Channels` | | |
| `Categoría` | **Relación** → `Categories` | | |
| `Prioridad` | **Relación** → `Priorities` | | |
| `Agente asignado` | **Relación** → `Agents` | WF-04 | Al rechazar la respuesta IA |
| `Artículos RAG usados` | **Relación** → `Knowledge Articles` | | |

**Vocabulario del campo `Estado`** (10 valores):

`Nuevo` → `En análisis` → `Asignado` → `En progreso` → `Resuelto` → `Cerrado`

Estados alternos: `Pendiente de solicitante`, `Escalado`, `Reabierto`, `Cancelado`.

En la implementación desplegada, WF-02 escribe `Procesado por IA`, WF-04 escribe `Pendiente Aprobación Humana`, `Aprobado por Humano`, `Asignado` y `Escalado`. Esta divergencia respecto del vocabulario original está documentada en §7.

#### `AI Decisions` — Trazabilidad de cada llamada al modelo

| Campo | Tipo | Notas |
|---|---|---|
| `AI Decision ID` | Texto | Campo primario |
| `Modelo usado` | Texto | Ej. `command-r7b-12-2024` |
| `Confianza` | Número (2 dec.) | |
| `Fuentes RAG` | Texto largo | Array JSON serializado · ej. `["KB-003","KB-004","KB-001"]` |
| `Requiere HITL` | Checkbox | |
| `Costo estimado` | Número (4 dec.) | En USD · ver matriz de costos |
| `Ticket` | **Relación** → `Tickets` | |

#### `Approvals` — Ciclo Human in the Loop

| Campo | Tipo | Escrito por | Notas |
|---|---|---|---|
| `Approval ID` | Texto | WF-04 | Campo primario · formato `APR-{epoch_ms}` |
| `Estado` | Selección | WF-04 | `Pendiente` · `Aprobada` · `Editada` · `Rechazada` · `Vencida` · `Vencida_Final` |
| `Token` | Texto | WF-04 | Identificador único de la solicitud de aprobación |
| `Vence` | Fecha/hora | WF-04 | ISO · calculado como `$now + SLA_HITL_TIMEOUT_HOURS` |
| `Contenido final` | Texto largo | WF-04 | Respuesta editada por el aprobador, si aplica |
| `Nota` | Texto largo | WF-04 | |
| `Ticket` | **Relación** → `Tickets` | WF-04 | |

#### `Ticket Events` — Historial inmutable

Bitácora append-only del ciclo de vida de cada ticket. No se actualiza ni se borra.

| Campo | Tipo | Notas |
|---|---|---|
| `Event ID` | Texto | Campo primario · formato `EVT-{epoch_ms}` |
| `Correlation ID` | Texto | |
| `Evento` | Texto | Ej. `Ruta de decisión evaluada` |
| `Detalle` | Texto largo | Descripción legible con métricas de la decisión |
| `Fecha` | Fecha/hora | ISO |
| `Ticket` | **Relación** → `Tickets` | |

#### `Integration Logs` — Errores y trazabilidad técnica

Escrita por WF-08 (manejo global de errores) y WF-01 (validación de entrada fallida).

| Campo | Tipo | Notas |
|---|---|---|
| `Log ID` | Texto | Campo primario · formato `LOG-{epoch_ms}` |
| `Correlation ID` | Texto | Sin relación formal · ver §2.1 |
| `Workflow` | Texto | Workflow donde se originó el fallo |
| `Nodo fallido` | Texto | Nombre del nodo n8n |
| `Tipo de error` | Texto | |
| `Severidad` | Selección | `WARNING` · `ERROR` · `CRITICAL` |
| `Reintentable` | Checkbox | Determina si WF-08 activa el reintento |
| `Fecha` | Fecha/hora | ISO |

---

## 3. Supabase — Almacén vectorial

**Proyecto:** `hgkzetltpkxwspnkadnt`
**Autenticación:** Custom Auth en n8n (cabeceras `apikey` + `Authorization: Bearer`)

### 3.1 Tabla `knowledge_vectors`

```sql
create table knowledge_vectors (
    id            bigserial primary key,
    knowledge_id  text not null,
    chunk_index   int  not null,
    content       text not null,
    embedding     vector(1024) not null,
    published     boolean default true,
    deprecated    boolean default false,
    created_at    timestamptz default now(),
    unique (knowledge_id, chunk_index)
);

create index on knowledge_vectors
    using ivfflat (embedding vector_cosine_ops);
```

La dimensión **1024** corresponde a la salida de `embed-multilingual-v3.0` de Cohere. El esquema original usaba `vector(1536)` para OpenAI; la migración requirió `TRUNCATE`, `DROP INDEX`, `ALTER COLUMN`, recreación del índice y de la función RPC.

La restricción `unique (knowledge_id, chunk_index)` es la que habilita el upsert idempotente de WF-06: reindexar un artículo actualiza sus chunks en lugar de duplicarlos.

### 3.2 Función `match_documents`

```sql
create or replace function match_documents(
    query_embedding vector(1024),
    match_count     int default 5,
    only_published  boolean default true
)
returns table (
    knowledge_id text,
    content      text,
    similarity   float
)
language sql stable
as $$
    select
        kv.knowledge_id,
        kv.content,
        1 - (kv.embedding <=> query_embedding) as similarity
    from knowledge_vectors kv
    where (not only_published or (kv.published and not kv.deprecated))
    order by kv.embedding <=> query_embedding
    limit match_count;
$$;
```

Devuelve los `match_count` fragmentos más similares por distancia coseno, filtrando artículos no vigentes. **Nota de implementación:** la función no retorna las columnas `published` ni `deprecated`, por lo que el filtrado de vigencia debe ocurrir dentro de la consulta SQL y no en el código posterior de n8n.

### 3.3 Seguridad a nivel de fila

```sql
alter table knowledge_vectors enable row level security;

create policy "service_role_full_access"
    on knowledge_vectors
    for all
    using (auth.role() = 'service_role')
    with check (auth.role() = 'service_role');
```

RLS activo bloquea el acceso público directo. Solo el rol de servicio usado por n8n puede leer y escribir. Se requirió además otorgar permisos explícitos:

```sql
grant usage on schema public to service_role;
grant all on table knowledge_vectors to service_role;
```

### 3.4 Cabeceras del upsert

WF-06 escribe con estas cabeceras, indispensables para el comportamiento idempotente:

```
?on_conflict=knowledge_id,chunk_index
Prefer: resolution=merge-duplicates
```

---

## 4. Notion — Base de conocimiento

Fuente editable por personas no técnicas. Consumida por WF-06 vía nodos HTTP Request contra la API oficial (`Notion-Version: 2022-06-28`).

**Database ID:** `3ab92d0c91b080d6bbd7cfaf99ac0445`

| Propiedad | Tipo Notion | Uso |
|---|---|---|
| `Name` | Title | Título del artículo |
| `Estado` | Select | `Publicado` · `Borrador` · `Obsoleto` — WF-06 filtra por `Publicado` |
| `Categoría` | Select / Text | Alineada con `Categories` de Airtable |
| `Knowledge ID` | Text | Identificador estable (ej. `KB-001`) · clave hacia Supabase y Airtable |
| `Última edición` | Last edited time | Automática de Notion |

El **cuerpo de la página** —no sus propiedades— es lo que se extrae, fragmenta y vectoriza.

---

## 5. Contratos JSON entre workflows

### 5.1 Contrato de ticket normalizado (WF-01 → WF-02)

`CODE - Normalizar Contrato de Ticket` unifica las tres formas de entrada (webhook de formulario, correo de Gmail, mensaje de Slack) en una única estructura:

```json
{
  "correlation_id":     "string",
  "source_message_id":  "string",
  "source_channel":     "web | gmail | slack",
  "raw_subject":        "string",
  "sanitized_message":  "string",
  "requester_email":    "string",
  "received_at":        "string (ISO 8601)"
}
```

`IF - Validar Campos Obligatorios` verifica la presencia de estos campos. Los mensajes que no cumplen se registran en `Integration Logs` con severidad `WARNING` y no generan ticket.

### 5.2 Clave de idempotencia

`AIR - Buscar Ticket por ID Externo` deduplica por **`Source Message ID`**, no por `Correlation ID`. La distinción importa:

- **`Source Message ID`** — identificador del mensaje en el sistema de origen (ID de Gmail, timestamp de Slack, UUID del formulario). Es la clave de deduplicación: un reintento del canal o una reentrega del webhook traen el mismo valor y no generan un ticket nuevo.
- **`Correlation ID`** — identificador interno del caso, usado para correlacionar registros entre `Tickets`, `Ticket Events`, `Approvals` e `Integration Logs`.

### 5.3 Envelope de decisión IA (WF-03)

Contrato de salida del motor de análisis. El esquema completo se inyecta explícitamente en el mensaje `system` del prompt, lo que resolvió una inconsistencia observada: con la instrucción genérica *"cumple el esquema definido"* el modelo improvisaba una forma distinta en cada llamada.

```json
{
  "schema_version":             "1.0",
  "category_code":              "string",
  "subcategory":                "string",
  "ticket_type":                "string",
  "impact":                     "string",
  "urgency":                    "string",
  "priority":                   "string",
  "sentiment":                  "string",
  "summary":                    "string",
  "rag_used":                   "boolean",
  "rag_article_ids":            "string[]",
  "rag_relevance_score":        "number",
  "suggested_response":         "string",
  "confidence":                 "number",
  "sensitive_data_detected":    "boolean",
  "possible_prompt_injection":  "boolean",
  "requires_hitl":              "boolean",
  "hitl_reason":                "string | null",
  "decision_summary":           "string",
  "guardrail_flags":            "string[]"
}
```

**Campos de guardrail.** `sensitive_data_detected`, `possible_prompt_injection`, `requires_hitl`, `hitl_reason` y `guardrail_flags` no describen el ticket sino el nivel de confianza del sistema sobre su propia respuesta. `CODE - Validar envelope` fuerza `requires_hitl = true` ante baja confianza, ausencia de fuentes RAG válidas, detección de datos sensibles, prioridad crítica o solicitudes de acceso y acciones irreversibles.

**Validación relajada.** Si `category_code` o `priority` están ausentes, el nodo de validación fuerza `requires_hitl = true` en lugar de rechazar la respuesta completa. El criterio: una respuesta parcial que pasa por revisión humana es preferible a un fallo duro que interrumpe el flujo.

### 5.4 Contrato de invocación a sub-workflows

WF-02 invoca a WF-03, WF-04 y WF-07 mediante nodos *Execute Workflow*. Los triggers de los sub-workflows están configurados en modo **"Accept all data"**, lo que propaga el ítem completo sin filtrar campos.

La decisión fue deliberada. El modo alternativo, *"Define using fields below"*, filtra la entrada dejando únicamente los campos declarados en el esquema: cualquier campo no listado se pierde silenciosamente, y el fallo se manifiesta aguas abajo como un valor `undefined` difícil de rastrear.

---

## 6. Matriz de flujo de datos

Qué escribe y qué lee cada workflow.

| Workflow | Lee de | Escribe en |
|---|---|---|
| **WF-01** Ingesta Omnicanal | — | Airtable · `Integration Logs` (solo entradas inválidas) |
| **WF-02** Orquestador | Airtable · `Tickets` (idempotencia) | Airtable · `Tickets`, `Ticket Events` |
| **WF-03** Motor RAG | Supabase · `match_documents` | Airtable · `AI Decisions` |
| **WF-04** Human in the Loop | Airtable · `Tickets` | Airtable · `Approvals`, `Tickets` |
| **WF-05** Gestión SLA | Airtable · `Tickets`, `SLA Policies` | Airtable · `Tickets`, `Ticket Events` |
| **WF-06** Indexación KB | Notion · API de páginas | Supabase · `knowledge_vectors` · Airtable · `Knowledge Articles` |
| **WF-07** Notificaciones | Airtable · `Tickets` | Airtable · `Tickets` |
| **WF-08** Manejo de errores | — | Airtable · `Integration Logs` |

---

## 7. Convenciones de identificadores

| Prefijo | Tabla | Formato | Generado por |
|---|---|---|---|
| `APR-` | `Approvals` | `APR-{epoch_ms}` | WF-04 |
| `EVT-` | `Ticket Events` | `EVT-{epoch_ms}` | WF-02 |
| `LOG-` | `Integration Logs` | `LOG-{epoch_ms}` | WF-01, WF-08 |
| `KB-` | `Knowledge Articles` | `KB-{nnn}` | Asignado manualmente en Notion |

Todos los campos de fecha usan formato **ISO 8601 en UTC**.

---

## 8. Limitaciones conocidas

Documentadas de forma explícita por transparencia técnica; ninguna impide la operación del flujo principal.

**Propagación incompleta desde WF-03.** El nodo `RETURN - Retornar Resultado a WF-02` reenvía únicamente el último objeto que procesó —la respuesta de la API de Airtable— en lugar del envelope completo. En consecuencia, `suggested_response`, `category_code`, `subcategory` y los demás campos generados por el modelo no llegan a WF-02. El efecto observable: el campo `Respuesta sugerida por IA` de `Tickets` queda vacío, y la regla del Switch que enruta por categorías de gestión manual no puede evaluarse. La trazabilidad de la decisión se mantiene por la tabla `AI Decisions`, que sí registra modelo, confianza, fuentes RAG y costo.

**Divergencia en el vocabulario de `Estado`.** El esquema original define diez estados. La implementación introdujo `Procesado por IA`, `Pendiente Aprobación Humana` y `Aprobado por Humano`, alineados con la terminología de la rúbrica. Ambos conjuntos coexisten en el campo de selección.

**Conteo de campos del envelope.** El archivo `Documentacion/prompts/system-prompt.md` refiere "19 campos"; el esquema efectivamente declarado en el prompt contiene **20**. La discrepancia es de la nota descriptiva, no del contrato: el esquema inyectado en el mensaje `system` es el que gobierna la salida del modelo.

**Vínculo relacional en `Integration Logs`.** No existe campo de relación hacia `Tickets`. La correlación se resuelve por coincidencia de texto en `Correlation ID`, decisión tomada para permitir el registro de errores anteriores a la creación del ticket.

---

## 9. Reproducibilidad

El esquema de Airtable es reproducible mediante el script de aprovisionamiento incluido en el repositorio:

```
Recursos/scripts/provision_airtable_base.py
```

Opera en dos fases: crea las 12 tablas con sus campos no relacionales, y luego agrega las 10 relaciones `multipleRecordLinks`, que requieren los IDs reales de las tablas destino.

El esquema de Supabase es reproducible ejecutando `Recursos/supabase_schema.sql` en el editor SQL del proyecto.
