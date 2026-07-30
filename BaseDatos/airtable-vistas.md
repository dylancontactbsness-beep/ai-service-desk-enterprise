# Vistas Recomendadas — Airtable

Vistas operativas propuestas sobre la tabla `Tickets` y tablas relacionadas. Se implementan al construir la base real (tarea de configuración de base de datos).

| Vista | Tabla | Filtro / Agrupación | Uso |
|---|---|---|---|
| Kanban por Estado | `Tickets` | Agrupado por `Estado` | Operación diaria del equipo de soporte |
| SLA en riesgo | `Tickets` | `Estado` ≠ `Cerrado` AND tiempo restante < umbral | Prevención de incumplimiento de SLA |
| Pendientes de HITL | `Tickets` / `Approvals` | `Requiere HITL = true` AND `Estado Approval = Pendiente` | Cola de aprobadores |
| Decisiones IA de baja confianza | `AI Decisions` | `confidence < CONFIDENCE_HITL` | Auditoría y mejora de prompts |
| Errores activos | `Integration Logs` | `severity = ERROR` AND `status ≠ resuelto` | Soporte técnico / on-call |
| Dashboard ejecutivo | `Tickets` (rollups) | Agrupado por `Canal`, `Categoría`, `Prioridad` | Métricas de volumen, automatización y cumplimiento (ver sección 16 de la documentación técnica) |
| Auditoría por Correlation ID | `Ticket Events` | Agrupado por `Correlation ID` | Trazabilidad completa de un caso puntual |

> Las vistas exactas (fórmulas de filtro, colores condicionales, campos visibles) se configuran directamente en Airtable una vez creada la base; este archivo sirve como especificación funcional previa a esa implementación.
