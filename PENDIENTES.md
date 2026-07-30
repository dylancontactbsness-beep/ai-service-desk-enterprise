# Estado del Proyecto y Próximas Tareas

Este archivo se mantiene actualizado a medida que avanza el proyecto por tareas.

## ✅ Completado — Tarea 1 (estructura del repositorio)

- Estructura completa de carpetas del repositorio.
- `README.md` profesional (descripción, tecnologías, instalación, configuración, ejecución, arquitectura, resultados, licencia).
- Documentación técnica completa integrada (`Documentacion/DOCUMENTACION_TECNICA.md`).
- Prompts versionados (`Documentacion/prompts/`).
- Matriz de pruebas completa (`Documentacion/matriz-pruebas.md`).
- Esquema y vistas de Airtable documentados (`BaseDatos/`).
- Diagramas fuente en Mermaid (`Diagramas/`), renderizables nativamente en GitHub.
- 8 workflows n8n como scaffolds válidos e importables (`n8n/`) + manifiesto raíz `flujo_n8n.json`.
- Plantilla `.env.example` sin valores reales.
- `LICENSE` (MIT).

## ✅ Completado — Tarea 2 (auditoría + cierre de brechas de diseño)

- Lógica interna completa de los 8 workflows n8n (`n8n/WF-01` a `WF-08`): triggers correctos, validación, idempotencia, condicionales de negocio, llamadas a Airtable/HTTP/Slack/Gmail, manejo de errores con backoff, reintento único de IA ante JSON inválido. Validado estructuralmente (JSON válido, sin conexiones rotas, sin nodos huérfanos).
- `Arquitectura.pdf` generado: 15 secciones, tabla de contenido paginada, 3 diagramas exportados y registro de decisiones de arquitectura (ADR) con alternativas y trade-offs.
- Auditoría honesta de requisitos con tabla `Requisito | Cumple | Evidencia | Observaciones`.

## ✅ Completado — Tareas 3 a 7 (artefactos ejecutables, no la infraestructura en sí)

Ninguna de estas 5 tareas se podía "hacer" literalmente en este entorno (requieren tus cuentas reales y no hay salida de red hacia Airtable/Notion/Supabase/Slack/Docker Hub desde el sandbox). En su lugar, se cerró cada una al máximo nivel posible:

- **Tarea 3 (Airtable real):** `Recursos/scripts/provision_airtable_base.py` — script real que, al correrlo tú con tu PAT, crea las 12 tablas y sus 10 relaciones vía API. Validado estáticamente (consistencia de esquema, sin issues).
- **Tarea 4 (Despliegue n8n):** `Recursos/docker-compose.yml` productivo (queue + Postgres + Redis). Se corrigieron los 2 defectos de la auditoría anterior (workflow_id real en WF-08; estado terminal `Vencida_Final` en WF-04 para no ciclar infinito). Se intentó instalar n8n real en el sandbox para validar el import — falló por una dependencia externa (`cdn.sheetjs.com`) fuera de la lista blanca de red; intento documentado en la conversación.
- **Tarea 5 (Notion + Supabase/Pinecone):** `Documentacion/guia-notion-knowledge-base.md`, `Recursos/supabase_schema.sql` (pgvector + función `match_documents`), `Recursos/scripts/sync_notion_to_vectorstore.py` (réplica standalone de WF-06). Su función de *chunking* se probó de verdad (8 casos, ver `tests/unit/test_wf06_chunking.py`).
- **Tarea 6 (credenciales + pruebas):** `Documentacion/guia-configuracion-credenciales.md`, `Documentacion/runbook-ejecucion-pruebas.md`. Se automatizó y **ejecutó de verdad** el subconjunto de la matriz que no depende de infraestructura externa: 31/31 pruebas unitarias pasando (`tests/unit/`), cubriendo validación de JSON de IA, clasificación de errores HTTP, cálculo de SLA, enmascarado de PII y enrutamiento de costo.
- **Tarea 7 (evidencias + video):** `Documentacion/guion-video-sustentacion.md` con estructura minuto a minuto. Las 16 capturas reales y la grabación siguen sin poder fabricarse — requieren el sistema realmente desplegado y a ti operándolo.

## ⬜ Pendiente — requiere que TÚ ejecutes con tus propias cuentas

| Tarea | Entregable | Artefacto ya listo | Por qué sigue pendiente |
|---|---|---|---|
| Base Airtable real | Base creada, enlace real en `BaseDatos/enlaces-bases-datos.md` | `Recursos/scripts/provision_airtable_base.py` | Requiere que corras el script con tu propio PAT |
| Notion + Supabase/Pinecone reales | Workspace y proyecto creados, `WF-06` ejecutado | Guía + SQL + script de sync | Requiere tus propias cuentas |
| n8n desplegado | Instancia corriendo, 8 workflows importados | `Recursos/docker-compose.yml` | Requiere tu servidor/máquina con Docker |
| Credenciales reales en n8n | 8 credenciales configuradas, IDs de workflow reemplazados | `Documentacion/guia-configuracion-credenciales.md` | Solo existen al importar en tu instancia |
| Ejecución de la matriz de pruebas (extremo a extremo) | Estados reales en `Documentacion/matriz-pruebas.md` | Runbook + 31 pruebas unitarias ya pasando | El resto requiere el sistema desplegado |
| Captura de evidencias reales | 16 capturas en `Evidencias/Capturas/` | Checklist exacto | Requiere un sistema realmente en ejecución |
| Dashboard ejecutivo | Vista de métricas con datos reales | — | Depende de datos acumulados en Airtable |
| Video de sustentación | Enlace en `Recursos/enlaces-recursos.md` | Guion minuto a minuto | Acción de grabación del usuario |

> Puedo acompañar paso a paso el aprovisionamiento real (p. ej. guion exacto de creación de la base Airtable campo por campo) en cuanto abras las cuentas correspondientes. Indícame cuál sigue.
