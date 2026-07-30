# Esquema de Base de Datos — Airtable (Base Operacional)

Fuente: `DOCUMENTACION_TECNICA.md`, sección 6. Este archivo documenta el modelo relacional que debe crearse en Airtable antes de conectar los workflows de n8n.

## Tablas

| Tabla | Propósito | Llave funcional |
|---|---|---|
| `Tickets` | Registro operativo principal de cada solicitud | `Ticket ID` + `Correlation ID` |
| `Requesters` | Datos y contexto de solicitantes | `Requester ID` |
| `Agents` | Agentes, supervisores y aprobadores | `Agent ID` |
| `Channels` | Catálogo de canales de entrada y salida | `Código` |
| `Categories` | Clasificación y reglas de enrutamiento | `Código categoría` |
| `Priorities` | Niveles de prioridad e impacto | `Nivel numérico` |
| `SLA Policies` | Tiempos de respuesta, resolución y escalamiento | `SLA ID` |
| `Knowledge Articles` | Índice de conocimiento Notion y control RAG | `Knowledge ID` |
| `AI Decisions` | Resultados, fuentes, costos y validación de IA | `AI Decision ID` |
| `Approvals` | Solicitudes y decisiones HITL | `Approval ID` |
| `Ticket Events` | Historial inmutable del caso | `Event ID` |
| `Integration Logs` | Errores, reintentos y trazabilidad técnica | `Log ID` |

## Campos esenciales — `Tickets`

| Campo | Tipo | Propósito |
|---|---|---|
| `Ticket ID` | Fórmula / Autonumber | Identificador legible, ej. `TCK-000145` |
| `Correlation ID` | Texto | Une ejecución n8n, logs, IA, eventos y aprobación |
| `Asunto` | Texto | Resumen de la solicitud |
| `Descripción original` | Texto largo | Evidencia del mensaje entrante |
| `Solicitante` | Relación → `Requesters` | Quién generó el caso |
| `Canal de entrada` | Relación → `Channels` | Gmail, formulario, Slack o WhatsApp |
| `ID externo del mensaje` | Texto | Previene duplicados (idempotencia) |
| `Categoría` | Relación → `Categories` | Clasificación controlada |
| `Prioridad` | Relación → `Priorities` | Nivel de atención y SLA |
| `Estado` | Single select | Estado del ciclo de vida |
| `Agente asignado` | Relación → `Agents` | Responsable operativo |
| `Nivel de confianza IA` | Número | Señal para automatización o HITL |
| `Respuesta sugerida por IA` | Texto largo | Borrador generado por IA |
| `Respuesta final enviada` | Texto largo | Evidencia del mensaje real entregado |
| `Artículos RAG usados` | Relación → `Knowledge Articles` | Fuentes de conocimiento citadas |
| `Requiere HITL` | Checkbox | Bloquea acciones críticas |

## Estados del ticket

Los 3 checkpoints obligatorios de la rúbrica (`Pendiente` → `Procesado por IA` → `Aprobado por Humano`) están integrados como estados reales dentro del ciclo de vida completo del ticket, no como un campo aparte:

```
Pendiente → Procesado por IA → Pendiente Aprobación Humana → Aprobado por Humano → Resuelto → Cerrado
```

Estados alternos: `Rechazado` (HITL rechaza), `Asignado` (ruta directa a agente, sin pasar por HITL), `En progreso`, `Pendiente de solicitante`, `Escalado`, `Reabierto`, `Cancelado`.

> Nota: la ruta 100% automática (alta confianza, sin HITL) salta directo de `Procesado por IA` a `Resuelto` — el checkpoint `Aprobado por Humano` solo aplica a los casos que pasaron por WF-04.

## Contrato interno de ticket (usado entre workflows)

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

> **Nota:** el resto de las tablas (`Requesters`, `Agents`, `Channels`, `Categories`, `Priorities`, `SLA Policies`, `Knowledge Articles`, `AI Decisions`, `Approvals`, `Ticket Events`, `Integration Logs`) se detallan con su set completo de campos en la siguiente tarea del proyecto, cuando se construya la base Airtable real y se generen sus vistas.
