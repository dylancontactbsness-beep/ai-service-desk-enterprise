# Workflows n8n

Ecosistema modular de 8 workflows (ver sección 7 y 15 de `Documentacion/DOCUMENTACION_TECNICA.md`: *"Diseñar workflows pequeños y reutilizables, no un flujo monolítico"*).

| Archivo | Workflow | Responsabilidad |
|---|---|---|
| `WF-01-ingesta-omnicanal.json` | Ingesta Omnicanal | Recibe, valida y normaliza entradas |
| `WF-02-orquestador-de-tickets-ia.json` | Orquestador de Tickets IA | Gestiona el ciclo de vida de cada ticket |
| `WF-03-motor-rag-y-analisis-ia.json` | Motor RAG y análisis IA | Recupera conocimiento, analiza y genera JSON |
| `WF-04-human-in-the-loop.json` | Human in the Loop | Solicita, recibe y ejecuta aprobaciones humanas |
| `WF-05-gestion-sla-y-escalamientos.json` | Gestión SLA y Escalamientos | Monitorea tiempos, alerta y escala |
| `WF-06-indexacion-de-conocimiento.json` | Indexación de Conocimiento | Sincroniza Notion y la base vectorial |
| `WF-07-notificaciones-multicanal.json` | Notificaciones Multicanal | Entrega respuestas y conserva identificadores |
| `WF-08-manejo-global-de-errores.json` | Manejo Global de Errores | Clasifica errores, registra, reintenta y alerta (configurado como *Error Workflow* global) |

## Estado actual

Los 8 workflows tienen **lógica interna completa y validada estructuralmente** (JSON válido, sin conexiones a nodos inexistentes, sin nodos huérfanos): triggers correctos, validación de datos, idempotencia, llamadas a Airtable/HTTP/Slack/Gmail, condicionales de negocio (IF/Switch), manejo de errores con backoff y reintento único de IA ante JSON inválido. Ningún valor sensible está hardcodeado — todo se referencia vía `{{ $env.* }}` (ver `Recursos/.env.example`) o vía datos de ejecución.

**Lo que falta para producción real** (no depende de diseño, depende de aprovisionar servicios reales):
1. Crear las credenciales reales en la instancia de n8n (Airtable, OpenAI/Anthropic, Slack, Gmail, Notion, Supabase/Pinecone, WhatsApp) — nunca se guardan en estos JSON.
2. Validar la sintaxis exacta de los nodos `IF`/`Switch`/`HTTP Request` contra la versión de n8n instalada (el motor de condiciones cambió entre versiones; aquí se documenta la lógica de negocio exacta que deben ejecutar).
3. Reemplazar los `workflowId` de los nodos `Execute Workflow` (hoy expresiones `{{ $env.WORKFLOW_ID_WFxx }}`) por el ID real que asigna n8n al importar cada workflow.
4. Ejecutar la matriz de pruebas (`Documentacion/matriz-pruebas.md`) contra la instancia real.

Este es el estado honesto: **diseño y lógica completos, ejecución real pendiente de infraestructura que solo el propietario del proyecto puede aprovisionar** (cuentas, API keys, instancia n8n).

## Cómo importar en n8n

1. Abrir n8n → **Workflows** → **Import from File**.
2. Seleccionar el `.json` deseado.
3. Configurar las credenciales referenciadas en `Recursos/.env.example` (Airtable, OpenAI/Anthropic, Notion, Slack, etc.) dentro de n8n — nunca en el JSON exportado.
4. En `WF-08`, marcarlo como **Error Workflow** en la configuración global de la instancia n8n (Settings → Workflows → Error Workflow), tal como indica la sección 13 de la documentación técnica.

## Convención de nombres de nodo (sección 15 de la documentación técnica)

`TRG` (trigger) · `SET` (asignación de datos) · `CODE` (JavaScript/Python) · `IF` / `SWITCH` (condicionales) · `AIR` (Airtable) · `OPENAI` (llamada LLM) · `HTTP` (peticiones externas) · `EXEC` (Execute Workflow) · `RETURN` (respuesta/salida)
