# Guía: Crear la Base de Conocimiento en Notion

Esta base es la fuente que `WF-06 - Indexación de Conocimiento` sincroniza hacia Supabase. El esquema de propiedades debe coincidir exactamente con lo que el workflow espera, porque `HTTP - Obtener Páginas Publicadas de Notion` filtra por la propiedad `Estado`.

## Paso a paso

1. En Notion, crea una nueva página → **+ New database - Full page**. Nómbrala `AI Service Desk — Base de Conocimiento`.
2. Configura estas propiedades (Notion las llama "Properties"):

   | Propiedad | Tipo Notion | Valores / notas |
   |---|---|---|
   | `Name` (ya existe por defecto) | Title | Título del artículo |
   | `Estado` | Select | Opciones: `Publicado`, `Borrador`, `Obsoleto` |
   | `Categoría` | Select o Text | Debe alinearse con `Categories` de Airtable |
   | `Knowledge ID` | Text | Identificador único estable (ej. `KB-001`); lo usa `knowledge_vectors.knowledge_id` en Supabase |
   | `Última edición` | Last edited time | Automática de Notion |

3. El **contenido de cada página** (el cuerpo, no las propiedades) es lo que se indexa. Escribe el procedimiento/política completo dentro de la página, no solo en las propiedades.
4. Solo las páginas con `Estado = Publicado` se sincronizan; usa `Borrador` mientras editas y `Obsoleto` para retirar contenido del RAG sin borrar el historial.

## Conectar la integración

1. Ve a https://www.notion.so/my-integrations → **New integration** → nómbrala `ai-service-desk-sync` → copia el **Internal Integration Token** (esto es tu `NOTION_API_TOKEN`).
2. Abre la base de datos creada → botón `•••` → **Connections** → conecta la integración `ai-service-desk-sync`.
3. Copia el ID de la base de datos desde la URL (`https://notion.so/<workspace>/<DATABASE_ID>?v=...`) → esto es tu `NOTION_KNOWLEDGE_DB_ID`.

## Verificación rápida (sin n8n)

```bash
curl -s -X POST "https://api.notion.com/v1/databases/$NOTION_KNOWLEDGE_DB_ID/query" \
  -H "Authorization: Bearer $NOTION_API_TOKEN" \
  -H "Notion-Version: 2022-06-28" \
  -H "Content-Type: application/json" \
  -d '{"filter": {"property": "Estado", "select": {"equals": "Publicado"}}}'
```

Si devuelve un JSON con `"results": [...]` y al menos un artículo en estado `Publicado`, la conexión está lista para que `WF-06` la use.

## Contenido inicial sugerido (para tener algo que indexar en la primera corrida)

Crea al menos 3–5 páginas reales antes de ejecutar `WF-06` por primera vez, por ejemplo:
- Política de restablecimiento de contraseña.
- Procedimiento de solicitud de acceso a sistemas.
- Política de reembolsos / disputas de facturación.
- Preguntas frecuentes de onboarding.

Sin contenido publicado, `WF-06` se ejecuta sin error pero no indexa nada, y `WF-03` marcará `rag_used: false` en todos los tickets (forzando HITL por diseño — ver `Documentacion/prompts/`).
