# Configuración de Credenciales

Inventario de las credenciales que requiere el sistema, su tipo en n8n, los permisos asociados y las variables de configuración que las acompañan.

Ninguna credencial reside en los archivos JSON de los workflows ni en el repositorio. Se cargan una sola vez en la interfaz de n8n (`Settings → Credentials`) y los workflows las referencian por nombre. Las variables listadas en cada apartado son configuración no secreta y viven en el `.env` de la instancia.

**Estado:** ocho credenciales activas sobre la implementación desplegada al 17 de agosto de 2026.

---

## Inventario

| # | Credencial en n8n | Tipo | Servicio | Workflows que la consumen |
|---|---|---|---|---|
| 1 | `Airtable Personal Access Token account` | Airtable PAT | Airtable | WF-01, WF-02, WF-03, WF-04, WF-05, WF-06, WF-07, WF-08 |
| 2 | `Cohere - AI Provider Auth` | Header Auth | Cohere | WF-03, WF-06 |
| 3 | `Supabase_credencial` | Custom Auth | Supabase | WF-03, WF-06 |
| 4 | `Notion - Integration Auth` | Header Auth | Notion | WF-06 |
| 5 | `Slack account` | Slack API (OAuth) | Slack | WF-01, WF-04, WF-05, WF-07, WF-08 |
| 6 | `Gmail OAuth - AI Service Desk` | Gmail OAuth2 | Gmail | WF-01, WF-07 |

---

## 1. Airtable

**Tipo:** `Airtable Personal Access Token`
**Scopes:** `data.records:write`, `schema.bases:write`

El mismo token utilizado por el script de aprovisionamiento `provision_airtable_base.py`. El scope de esquema es necesario únicamente para la creación inicial de la base; la operación en régimen solo requiere escritura de registros.

**Variables asociadas:** `AIRTABLE_BASE_ID` (valor: `app3fY0ICEywIEaEz`)

**Restricción conocida.** El resource mapper de n8n no resuelve expresiones `$env` en tiempo de diseño. El campo *Base* de cada nodo de Airtable debe configurarse en modo `By ID` con el identificador literal, y el campo *Table* en modo `From List` con selección explícita. Con el campo *Table* en estado intermedio —la interfaz muestra `Mode...`— el mapper no carga las columnas y el nodo falla en ejecución con `Could not get parameter "columns.mappingMode"`.

## 2. Cohere — Proveedor de IA y embeddings

**Tipo:** `Header Auth`
**Cabecera:** `Authorization: Bearer <API key>`

Los nodos de IA están implementados como `HTTP Request` genéricos, no como nodos nativos de proveedor. La consecuencia es que un cambio de proveedor requiere modificar URL, cabecera y nombre de modelo, sin alterar la topología del workflow.

**Variables asociadas:**

| Variable | Valor |
|---|---|
| `AI_PROVIDER_API_URL` | Endpoint de chat de Cohere v2 |
| `EMBEDDINGS_API_URL` | Endpoint de embeddings de Cohere |
| `AI_MODEL_TRIAGE` | `command-r7b-12-2024` |
| `AI_MODEL_COMPLEX` | `command-r7b-12-2024` |
| `AI_MAX_TOKENS` | Límite de tokens de salida |
| `EMBEDDINGS_MODEL` | `embed-multilingual-v3.0` |

**Particularidades de la API de Cohere.** La respuesta de chat entrega el contenido en `message.content[0].text`, no en `choices[0].message.content` como en el formato de OpenAI. Los embeddings se leen en `embeddings.float[0]` y la petición requiere el parámetro `input_type`: `search_query` para consultas y `search_document` para indexación. La dimensión de salida es de 1024, lo que condiciona el esquema de la base vectorial.

## 3. Supabase — Base vectorial

**Tipo:** `Custom Auth` con dos cabeceras: `apikey` y `Authorization: Bearer <secret key>`

Debe emplearse la **Secret key** (`sb_secret_...`), no la clave pública. Es la que porta el rol `service_role` con `BYPASSRLS`, requisito de la política de seguridad a nivel de fila definida en el esquema.

**Variables asociadas:** `SUPABASE_URL`

**Permisos requeridos en Postgres.** La política RLS no basta por sí sola; el rol de servicio necesita permisos explícitos sobre el esquema y la tabla:

```sql
grant usage on schema public to service_role;
grant all on table knowledge_vectors to service_role;
```

## 4. Notion

**Tipo:** `Header Auth`
**Cabeceras:** `Authorization: Bearer <Internal Integration Token>` y `Notion-Version: 2022-06-28`

La cabecera de versión es obligatoria; su ausencia produce un error de API sin mensaje descriptivo.

**Variables asociadas:** `NOTION_KNOWLEDGE_DB_ID` (valor: `3ab92d0c91b080d6bbd7cfaf99ac0445`)

La integración debe conectarse explícitamente a la base de datos desde el menú `••• → Connections` de Notion. Sin ese paso el token es válido pero no tiene visibilidad sobre el contenido. El identificador requerido es el de la **base de datos**, no el de la página que la contiene.

## 5. Slack

**Tipo:** `Slack API` (OAuth)
**Scopes:** `chat:write`, `chat:write.public`, `channels:read`

Aplicación registrada como *AI Service Desk Bot* en el workspace *AI Service Desk*.

**Variables asociadas:** `SLACK_SUPPORT_CHANNEL`, `SLACK_SUPERVISOR_CHANNEL`, `SLACK_ADMIN_CHANNEL`, `SLACK_DIRECTION_CHANNEL`, `HITL_APPROVAL_CHAIN`

**Restricción conocida.** El selector de canales de n8n consulta `conversations.list` en tiempo de diseño y devuelve una lista vacía cuando el bot no es miembro de ningún canal, aun teniendo `chat:write.public`. El campo *Channel* se configura en modo `By ID` con el identificador literal del canal (`C0BMEUF5D2A` para `#errores-sistema`), lo que evita la dependencia del selector.

## 6. Gmail

**Tipo:** `Gmail OAuth2`
**Proyecto Google Cloud:** `ai-service-desk-505720`

**Variables asociadas:** `GMAIL_SUPPORT_LABEL_ID`, `SUPPORT_EMAIL`

**Secuencia de aprovisionamiento en Google Cloud Console:**

1. Creación del proyecto y habilitación de la Gmail API.
2. Configuración de la pantalla de consentimiento OAuth en tipo **Externo**, modo *Testing*.
3. Registro de la cuenta de soporte como **usuario de prueba**. Sin este paso la autorización se rechaza con error de acceso bloqueado.
4. Creación de un cliente OAuth de tipo *Aplicación web* con el URI de redirección `http://localhost:5678/rest/oauth2-credential/callback`, que debe coincidir carácter por carácter con el que expone n8n.
5. Autorización desde n8n mediante *Sign in with Google*. La advertencia de aplicación no verificada es esperada en modo *Testing* y no requiere el proceso de verificación de Google para uso propio.

Desde julio de 2026 Google Cloud exige verificación en dos pasos activa en la cuenta para acceder a la consola.

---

## Orden de configuración previsto

El orden responde a dependencias funcionales: cada bloque requiere que el anterior esté operativo.

| Orden | Credencial | Habilita |
|---|---|---|
| 1 | Airtable | Toda escritura de estado del sistema |
| 2 | Cohere + Supabase | WF-03 (clasificación y RAG) |
| 3 | Notion | WF-06 (indexación de conocimiento) |
| 4 | Slack | WF-04 (HITL), alertas de WF-05 y WF-08 |
| 5 | Gmail | WF-01 y WF-07 (canal de correo) |

Configuración complementaria, posterior a las credenciales:

- Sustitución de las variables `WORKFLOW_ID_WF02`, `WORKFLOW_ID_WF03`, `WORKFLOW_ID_WF04` y `WORKFLOW_ID_WF07` por los identificadores que n8n asigna a cada workflow al importarlo.
- Asignación de WF-08 como Error Workflow global en la configuración de cada uno de los siete workflows restantes.
- Activación de *Save execution progress* para conservar evidencia de ejecución.

---

## Verificación

| Control | Criterio de conformidad |
|---|---|
| Credenciales creadas y asignadas | Las seis credenciales existen y ningún nodo muestra advertencia de credencial faltante |
| Variables de entorno | El `.env` de la instancia contiene todas las variables de `Recursos/.env.example` con valores reales |
| Consistencia de configuración | `python3 Recursos/scripts/check_env_consistency.py` retorna código de salida 0 |
| Identificadores de workflow | Las cuatro variables `WORKFLOW_ID_WFxx` contienen identificadores reales |
| Manejo de errores | WF-08 figura como Error Workflow en los siete workflows restantes |
| Publicación | Los ocho workflows figuran en estado *Published* sin nodos con incidencias pendientes |

---

## Nota sobre rotación

Durante el desarrollo se produjeron dos exposiciones accidentales de credenciales en capturas de pantalla, correspondientes a Notion y a la clave de servicio de Supabase. Ambas fueron rotadas de inmediato. El procedimiento aplicado consiste en revocar la credencial en el proveedor de origen, generar una nueva y actualizarla en n8n; no requiere modificar los workflows, dado que la referencia es por nombre de credencial y no por valor.
