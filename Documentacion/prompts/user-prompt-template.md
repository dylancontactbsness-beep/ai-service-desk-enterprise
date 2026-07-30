# User Prompt Template — Motor de clasificación IA (WF-03)

**Se usa junto a:** `system-prompt.md`
**Variables:** inyectadas por n8n (Expression `{{ }}`) desde el contrato interno de ticket y el resultado de la consulta RAG.

## Plantilla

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

## Origen de cada variable

| Variable | Origen en el flujo |
|---|---|
| `ticket_id`, `source_channel` | Contrato interno de ticket (WF-01 → WF-02) |
| `requester_language` | Tabla `Requesters` (Airtable) |
| `ticket_subject`, `normalized_message` | Payload normalizado del canal de entrada |
| `ticket_history_summary` | Resumen acotado de `Ticket Events` (memoria episódica) |
| `category_catalog`, `priority_rules` | Tablas `Categories` / `Priorities` (Airtable), cacheadas |
| `rag_context`, `rag_sources` | Salida del servicio RAG (`WF-03`, hasta 5 fragmentos, máx. 3-5 enviados al LLM) |

## Reglas de armado

- Nunca concatenar HTML/Markdown sin escapar dentro de `ticket_message`: riesgo de prompt injection.
- Si `rag_context` viene vacío, el flujo debe fijar `rag_used: false` y forzar evaluación de `requires_hitl` (ver sección 9.5 y 11 de la documentación técnica).
- Longitud máxima recomendada del bloque completo: controlada para minimizar costo y latencia (ver sección 15, buenas prácticas).
