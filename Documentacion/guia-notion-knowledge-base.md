# Base de Conocimiento en Notion

Notion es la fuente autoritativa del conocimiento que alimenta el motor RAG. WF-06 la sincroniza periódicamente hacia la base vectorial de Supabase, de modo que la latencia de la API de Notion no interviene en el tiempo de respuesta al usuario final.

**Database ID:** `3ab92d0c91b080d6bbd7cfaf99ac0445`

---

## Esquema de propiedades

El esquema es un contrato: WF-06 filtra por la propiedad `Estado` y utiliza `Knowledge ID` como clave de correlación hacia Supabase y Airtable. Una discrepancia en los nombres impide la sincronización.

| Propiedad | Tipo Notion | Función |
|---|---|---|
| `Name` | Title | Título del artículo |
| `Estado` | Select | `Publicado` · `Borrador` · `Obsoleto` — solo se sincroniza `Publicado` |
| `Categoría` | Select o Text | Alineada con la tabla `Categories` de Airtable |
| `Knowledge ID` | Text | Identificador estable (formato `KB-nnn`) · clave compartida con `knowledge_vectors.knowledge_id` y con la tabla `Knowledge Articles` |
| `Última edición` | Last edited time | Automática de Notion |

**El contenido indexado es el cuerpo de la página**, no sus propiedades. El procedimiento o política debe redactarse dentro de la página; las propiedades son únicamente metadatos de control.

El campo `Estado` opera como control de vigencia sin pérdida de historial: `Borrador` mantiene el artículo fuera del índice mientras se edita, y `Obsoleto` lo retira del RAG conservando el registro.

---

## Integración

La integración `ai-service-desk-sync` se registra en Notion y se conecta explícitamente a la base de datos desde el menú `••• → Connections`. Sin esa conexión el token es válido pero carece de visibilidad sobre el contenido, y la consulta devuelve resultados vacíos sin error.

El identificador requerido es el de la **base de datos**, obtenido de la URL, no el de la página que la contiene. La confusión entre ambos produce un error de recurso no encontrado.

**Verificación independiente de n8n:**

```bash
curl -s -X POST "https://api.notion.com/v1/databases/$NOTION_KNOWLEDGE_DB_ID/query" \
  -H "Authorization: Bearer $NOTION_API_TOKEN" \
  -H "Notion-Version: 2022-06-28" \
  -H "Content-Type: application/json" \
  -d '{"filter": {"property": "Estado", "select": {"equals": "Publicado"}}}'
```

Una respuesta con `"results"` no vacío y al menos un artículo en estado `Publicado` confirma que la conexión está operativa. La cabecera `Notion-Version` es obligatoria.

---

## Contenido de la base

El sistema opera con cuatro artículos publicados, correspondientes a los procedimientos de mayor frecuencia en una mesa de ayuda:

| Identificador | Contenido |
|---|---|
| `KB-001` | Política de restablecimiento de contraseña |
| `KB-002` | Procedimiento de solicitud de acceso a sistemas |
| `KB-003` | Política de reembolsos y disputas de facturación |
| `KB-004` | Preguntas frecuentes de incorporación |

---

## Efecto de una base vacía

Sin contenido publicado, WF-06 se ejecuta sin error pero no indexa nada. La consecuencia aguas abajo es que WF-03 registra `rag_used: false` en todas las decisiones y el guardrail deriva la totalidad de los tickets a revisión humana.

Este comportamiento es intencional y no constituye un fallo: el diseño impide emitir respuestas automáticas sin fundamento documental. Durante la fase de integración, previa a la carga de la base vectorial, este mecanismo se manifestó de forma consistente y sirvió como verificación del guardrail.

---

## Sincronización

WF-06 ejecuta según la expresión cron definida en `KNOWLEDGE_SYNC_CRON`. La secuencia consulta las páginas publicadas, aplana los resultados, extrae el contenido de cada página, lo fragmenta, genera embeddings por fragmento y escribe en Supabase mediante upsert idempotente.

La restricción `unique(knowledge_id, chunk_index)` combinada con la cabecera `Prefer: resolution=merge-duplicates` permite reindexar un artículo modificado sin duplicar sus fragmentos ni acumular versiones obsoletas en el índice vectorial.
