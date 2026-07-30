# Guía: Configurar Credenciales Reales en n8n

Las credenciales **nunca** van en los archivos JSON ni en `.env` del repositorio. Se cargan una sola vez en la UI de n8n (`Settings → Credentials`) y los workflows las referencian por nombre. Esta guía mapea cada credencial a las variables de `Recursos/.env.example` que sigue usando el workflow como configuración (no secreta).

## 1. Airtable

- **Tipo de credencial en n8n:** `Airtable Personal Access Token`.
- **Token:** el mismo PAT que usaste en `provision_airtable_base.py` (scopes `data.records:write`, `schema.bases:write`).
- **Variable de configuración asociada:** `AIRTABLE_BASE_ID` (no es secreta, va en `.env` de la instancia n8n).
- Nodos que la usan: todos los `n8n-nodes-base.airtable` en los 8 workflows.

## 2. Proveedor de IA (OpenAI y/o Anthropic)

- **Tipo de credencial:** `Header Auth` genérico (los nodos `OPENAI - *` están implementados como `HTTP Request` con `genericCredentialType: httpHeaderAuth` para poder alternar de proveedor sin cambiar de nodo).
- **Header:** `Authorization: Bearer <tu API key>`.
- **Variables asociadas:** `AI_PROVIDER_API_URL`, `AI_MODEL_TRIAGE`, `AI_MODEL_COMPLEX`, `AI_MAX_TOKENS`.
- Si usas Anthropic en vez de OpenAI, cambia el header a `x-api-key` y `AI_PROVIDER_API_URL` al endpoint de Anthropic — el resto de la lógica no cambia.

## 3. Embeddings

- **Tipo de credencial:** `Header Auth` genérico (mismo patrón).
- **Variables asociadas:** `EMBEDDINGS_API_URL`, `EMBEDDINGS_MODEL`.

## 4. Supabase (base vectorial)

- **Tipo de credencial:** `Header Auth` genérico con headers `apikey` y `Authorization: Bearer <service_role_key>`.
- **Nunca uses la `anon key` / `Publishable key`** para las llamadas de n8n — usa la `service_role key` / **`Secret key`** (bypassa RLS, que es justo lo que la política del Paso 6 de `Recursos/supabase_schema.sql` espera).
- **Nota (2026):** Supabase renovó su sistema de claves — la nueva **Secret key** (`sb_secret_...`) es el reemplazo funcional directo de la antigua `service_role key`: sigue llevando el rol `service_role` con `BYPASSRLS`, por lo que sigue saltándose la política RLS igual que antes. Úsala sin cambiar nada del esquema SQL.
- **Variables asociadas:** `SUPABASE_URL`.

## 5. Notion

- **Tipo de credencial:** `Header Auth` genérico, header `Authorization: Bearer <NOTION_API_TOKEN>` + header fijo `Notion-Version: 2022-06-28`.
- **Variables asociadas:** `NOTION_KNOWLEDGE_DB_ID`.

## 6. Slack

- **Tipo de credencial:** `Slack API` (OAuth) — crear una Slack App en https://api.slack.com/apps con scopes `chat:write`, `channels:read`, `users:read`.
- **Variables asociadas:** `SLACK_SUPPORT_CHANNEL`, `SLACK_SUPERVISOR_CHANNEL`, `SLACK_ADMIN_CHANNEL`, `SLACK_DIRECTION_CHANNEL`, `HITL_APPROVAL_CHAIN`.

## 7. Gmail

- **Tipo de credencial:** `Gmail OAuth2` — habilitar Gmail API en Google Cloud Console, configurar pantalla de consentimiento OAuth, autorizar la cuenta de soporte.
- **Variables asociadas:** `GMAIL_SUPPORT_LABEL_ID`, `SUPPORT_EMAIL`.

## 8. WhatsApp Business

- **Tipo de credencial:** `Header Auth` genérico con el token de Meta.
- **Variables asociadas:** `WHATSAPP_API_URL`, `WHATSAPP_TEMPLATE_NAME`.

## Orden recomendado de configuración

1. Airtable (todo depende de esto).
2. Proveedor de IA + Embeddings + Supabase (para que `WF-03` funcione).
3. Notion (para `WF-06`).
4. Slack (para `WF-04` y alertas de `WF-05`/`WF-08`).
5. Gmail y WhatsApp (canales de entrada/salida).
6. Reemplazar `WORKFLOW_ID_WF02/03/04/07` en tu `.env` real con los IDs que n8n asigna a cada workflow al importarlo (`Settings` de cada workflow → `Workflow ID` en la URL).
7. Marcar `WF-08` como Error Workflow global: `Settings → Workflows → Error Workflow → WF-08 - Manejo Global de Errores`.

## Checklist final antes de ejecutar pruebas

- [ ] Las 8 credenciales de arriba están creadas y asignadas a sus nodos correspondientes.
- [ ] `.env` real de la instancia n8n tiene todas las variables de `Recursos/.env.example` con valores reales.
- [ ] `python3 Recursos/scripts/check_env_consistency.py` sigue devolviendo código de salida 0.
- [ ] Los 4 `WORKFLOW_ID_WFxx` fueron reemplazados por IDs reales.
- [ ] `WF-08` está configurado como Error Workflow global.
- [ ] Ejecutaste manualmente una vez cada workflow desde el botón "Execute Workflow" de n8n para descartar errores de credenciales antes de probar el flujo completo.
