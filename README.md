# AI Service Desk Enterprise

**Automatización omnicanal de mesa de ayuda con IA generativa, RAG y Human in the Loop (HITL)**

![n8n](https://img.shields.io/badge/orquestador-n8n-EA4B71?logo=n8n&logoColor=white)
![Airtable](https://img.shields.io/badge/base%20operacional-Airtable-18BFFF?logo=airtable&logoColor=white)
![Notion](https://img.shields.io/badge/conocimiento-Notion-000000?logo=notion&logoColor=white)
![OpenAI](https://img.shields.io/badge/IA-OpenAI%20%7C%20Claude-412991)
![Status](https://img.shields.io/badge/estado-MVP%20acad%C3%A9mico%20en%20construcci%C3%B3n-yellow)
![License](https://img.shields.io/badge/licencia-MIT-blue)

> Proyecto final — Ecosistema de automatización empresarial con IA. Ver estado de avance y próximas tareas en [`PENDIENTES.md`](./PENDIENTES.md).

---

## Tabla de contenido

1. [Descripción](#descripción)
2. [Objetivos](#objetivos)
3. [Alcance](#alcance)
4. [Arquitectura](#arquitectura)
5. [Tecnologías](#tecnologías)
6. [Estructura del repositorio](#estructura-del-repositorio)
7. [Modelo de datos](#modelo-de-datos)
8. [Workflows n8n](#workflows-n8n)
9. [Instalación](#instalación)
10. [Configuración](#configuración)
11. [Ejecución](#ejecución)
12. [Imágenes y evidencias](#imágenes-y-evidencias)
13. [Seguridad](#seguridad)
14. [Resultados y métricas de éxito](#resultados-y-métricas-de-éxito)
15. [Pruebas](#pruebas)
16. [Roadmap](#roadmap)
17. [Licencia](#licencia)
18. [Autor / Contacto](#autor--contacto)

---

## Descripción

**AI Service Desk Enterprise** es una solución de automatización empresarial para **recibir, clasificar, enrutar y resolver** solicitudes de soporte provenientes de **Gmail, formularios web, Slack y WhatsApp Business**.

La plataforma usa **n8n** como orquestador, **Airtable** como base de datos operacional, **Notion** como base de conocimiento, una **base vectorial** (Supabase pgvector o Pinecone) para RAG, y un modelo de **IA generativa** (OpenAI GPT o Anthropic Claude) para clasificar solicitudes y proponer respuestas sustentadas en documentación corporativa.

El sistema **no delega decisiones críticas a la IA**. Ante baja confianza, datos sensibles, solicitudes de acceso, prioridad crítica, ausencia de conocimiento verificable o cualquier operación irreversible, el flujo se detiene y solicita **aprobación humana (HITL)** antes de continuar.

### Valor de negocio

- Reduce tiempos de primera respuesta y clasificación de solicitudes.
- Centraliza trazabilidad, SLAs, conversaciones, decisiones de IA y aprobaciones.
- Ofrece atención omnicanal sin perder el contexto de cada caso.
- Evita respuestas no verificadas mediante RAG, reglas de negocio y HITL.
- Genera métricas de volumen, cumplimiento de SLA, precisión de IA, costos y errores operativos.

## Objetivos

**Objetivo general:** diseñar e implementar un ecosistema empresarial de mesa de ayuda inteligente que automatice la gestión de solicitudes multicanal mediante IA generativa, RAG, reglas operativas, monitoreo de SLA y validación humana para acciones críticas.

**Objetivos específicos:**

1. Recibir solicitudes desde Gmail, formularios web, Slack y WhatsApp Business.
2. Normalizar los eventos de cada canal en un contrato de datos único.
3. Crear y gestionar tickets con trazabilidad, asignación, estados y SLA.
4. Clasificar solicitudes usando IA con salida JSON estructurada.
5. Recuperar políticas y procedimientos mediante RAG antes de generar una respuesta.
6. Resolver automáticamente únicamente casos de bajo riesgo y alta confianza.
7. Implementar Human in the Loop para decisiones sensibles o ambiguas.
8. Gestionar errores, reintentos, alertas y recuperación operativa.
9. Mantener evidencia técnica para auditoría, pruebas y demostración académica.

## Alcance

**Incluido:** ingesta omnicanal · gestión de tickets, solicitantes, agentes, SLA y conocimiento · clasificación, extracción de entidades, análisis de urgencia y generación de respuestas asistida por RAG · aprobación humana por Slack/Teams o Airtable · notificaciones, seguimiento de SLA y escalamiento · auditoría de decisiones IA, eventos y errores.

**No incluido en esta versión:** ejecución autónoma de cambios de infraestructura o permisos · entrenamiento de un modelo propio · sustitución de controles IAM/SIEM/ITSM/DLP corporativos · uso de datos personales reales en el entorno de demostración.

## Arquitectura

```mermaid
flowchart LR
    subgraph C[Canales de entrada]
        G[Gmail API]
        W[Formulario Web]
        S[Slack o Teams]
        WA[WhatsApp Business API]
    end

    subgraph O[Orquestación]
        N[n8n]
        R[Motor de reglas y SLA]
        H[Human in the Loop]
    end

    subgraph I[Capa IA]
        L[LLM: OpenAI GPT o Claude]
        E[Embeddings]
        RG[Servicio RAG]
        GR[Guardrails y validaciones]
    end

    subgraph D[Datos]
        A[Airtable: operación]
        NO[Notion: conocimiento]
        V[Supabase pgvector o Pinecone]
        AU[Logs y auditoría]
    end

    G --> N
    W --> N
    S --> N
    WA --> N
    N --> A
    N --> L
    L --> RG
    RG --> E
    E --> V
    NO --> E
    L --> GR
    GR --> R
    R --> H
    H --> N
    R --> A
    N --> AU
    N --> G
    N --> S
    N --> WA
```

- **Front-end / canales:** correo corporativo, formulario web, Slack/Teams y WhatsApp Business. Cada canal conserva su identificador conversacional (`gmail_thread_id`, `slack_thread_ts`, `whatsapp_message_id`) para responder en el mismo hilo.
- **Back-end / orquestación:** n8n recibe eventos, valida datos, llama APIs, ejecuta reglas de negocio, inicia HITL, registra auditoría y dirige la respuesta al canal correcto. No reemplaza la base de datos ni contiene secretos directamente.
- **Capa IA:** clasifica tickets y redacta respuestas usando conocimiento recuperado por RAG. La decisión final de automatización la toman **reglas deterministas en n8n**, no el texto libre del modelo.
- **Datos:** Airtable (tickets, solicitantes, SLA, decisiones IA, logs) · Notion (políticas y FAQs editables) · base vectorial (búsqueda semántica).

<details>
<summary><b>Ver flujo principal (diagrama de secuencia)</b></summary>

```mermaid
sequenceDiagram
    participant U as Usuario
    participant C as Canal
    participant N as n8n
    participant A as Airtable
    participant R as RAG + LLM
    participant H as Aprobador

    U->>C: Envía solicitud
    C->>N: Evento o webhook
    N->>A: Crea ticket preliminar
    N->>R: Clasifica y busca conocimiento
    R-->>N: JSON, confianza y fuentes
    N->>A: Guarda decisión IA y actualiza ticket

    alt Caso seguro
        N->>C: Envía respuesta automatizada
        N->>A: Registra resolución
    else Caso crítico o ambiguo
        N->>H: Solicita aprobación HITL
        H-->>N: Aprueba, edita, rechaza o escala
        N->>C: Envía respuesta autorizada
        N->>A: Registra auditoría
    end
```

</details>

<details>
<summary><b>Ver ciclo de aprobación HITL (diagrama de estados)</b></summary>

```mermaid
stateDiagram-v2
    [*] --> Pendiente
    Pendiente --> Aprobada: Aprobar
    Pendiente --> Editada: Editar
    Pendiente --> Rechazada: Rechazar
    Pendiente --> Vencida: Sin respuesta
    Vencida --> Escalada
    Escalada --> Pendiente
    Aprobada --> Ejecutada
    Editada --> Ejecutada
    Rechazada --> Asignado_a_agente
```

</details>

Fuentes editables de estos diagramas: [`Diagramas/`](./Diagramas) (versión exportada a imagen en `Diagramas/exportados/`). El documento formal [`Arquitectura.pdf`](./Arquitectura.pdf) incluye estas mismas vistas junto con el registro de decisiones de arquitectura (ADR).

## Tecnologías

| Tecnología | Rol | Justificación |
|---|---|---|
| **n8n** | Orquestación low-code | Integración visual, webhooks, manejo de errores y subworkflows |
| **Airtable** | Base operacional MVP | Relaciones, vistas, fórmulas, automatizaciones y evidencia visual |
| **Notion** | Gestión de conocimiento | Edición accesible de políticas y procedimientos |
| **OpenAI GPT / Anthropic Claude** | IA generativa | Clasificación, extracción estructurada y generación de respuestas |
| **OpenAI Embeddings** (u otro proveedor) | Embeddings | Convierte consultas y documentos en vectores para RAG |
| **Supabase pgvector / Pinecone** | Base vectorial | Búsqueda semántica eficiente y metadatos de control |
| **Gmail API** | Correo entrante/saliente | Atención formal y trazabilidad por hilo |
| **Slack API / Teams** | Colaboración y HITL | Alertas, asignación y aprobaciones rápidas |
| **WhatsApp Business API** | Atención conversacional | Canal de clientes para mensajes y actualizaciones breves |
| **Docker, PostgreSQL, Redis** | Despliegue productivo | Persistencia, ejecución en cola, workers y escalabilidad |

## Estructura del repositorio

```text
Proyecto-Automatizacion-IA/
├── README.md                          # Este archivo
├── PENDIENTES.md                       # Estado del proyecto y próximas tareas
├── LICENSE                             # Licencia MIT
├── flujo_n8n.json                      # Manifiesto raíz del ecosistema n8n (indexa n8n/)
├── Arquitectura.pdf                    # Documento formal de arquitectura (15 secciones + ADR)
│
├── n8n/                                 # Workflows n8n (WF-01 a WF-08)
│   ├── WF-01-ingesta-omnicanal.json
│   ├── WF-02-orquestador-de-tickets-ia.json
│   ├── WF-03-motor-rag-y-analisis-ia.json
│   ├── WF-04-human-in-the-loop.json
│   ├── WF-05-gestion-sla-y-escalamientos.json
│   ├── WF-06-indexacion-de-conocimiento.json
│   ├── WF-07-notificaciones-multicanal.json
│   ├── WF-08-manejo-global-de-errores.json
│   └── README.md
│
├── Diagramas/                          # Diagramas fuente en Mermaid
│   ├── arquitectura-general.mmd
│   ├── flujo-principal-secuencia.mmd
│   ├── ciclo-aprobacion-hitl.mmd
│   ├── exportados/                     # PNG usados en Arquitectura.pdf
│   └── README.md
│
├── BaseDatos/                          # Modelo de datos
│   ├── airtable-schema.md
│   ├── airtable-vistas.md
│   └── enlaces-bases-datos.md
│
├── Documentacion/
│   ├── DOCUMENTACION_TECNICA.md        # Documento técnico completo (fuente de verdad)
│   ├── matriz-pruebas.md               # 43 casos + cobertura real por pruebas unitarias
│   ├── auditoria-tarea-2.md
│   ├── guia-notion-knowledge-base.md   # Tarea 5
│   ├── guia-configuracion-credenciales.md  # Tarea 6
│   ├── runbook-ejecucion-pruebas.md    # Tarea 6
│   ├── guion-video-sustentacion.md     # Tarea 7
│   └── prompts/
│       ├── system-prompt.md
│       └── user-prompt-template.md
│
├── tests/unit/                         # Pruebas reales, ejecutables: pytest tests/unit/ -v
│   ├── test_business_logic.py          # 23 casos (validación JSON IA, errores, SLA, costo, PII)
│   └── test_wf06_chunking.py           # 8 casos (chunking de conocimiento)
│
├── Evidencias/
│   ├── Capturas/                       # 16 capturas requeridas (checklist en README.md)
│   ├── Logs-Ejecucion-Sanitizados/
│   └── Escenarios-Demo/
│
└── Recursos/
    ├── .env.example                    # Variables reconciliadas contra los 8 workflows
    ├── docker-compose.yml               # Despliegue productivo n8n (queue mode) + Postgres + Redis
    ├── supabase_schema.sql              # pgvector + función match_documents (RAG)
    ├── enlaces-recursos.md
    └── scripts/
        ├── provision_airtable_base.py   # Crea las 12 tablas reales vía API (Tarea 3)
        ├── check_env_consistency.py     # Verifica .env.example vs variables usadas
        ├── sync_notion_to_vectorstore.py # Réplica standalone de WF-06 (Tarea 5)
        └── business_logic.py            # Lógica portada y probada por unidad
```

## Scripts y validación real

Este repositorio no se queda en documentación: incluye scripts ejecutables y pruebas que corren de verdad.

| Comando | Qué hace |
|---|---|
| `python3 Recursos/scripts/provision_airtable_base.py` | Crea la base Airtable completa (12 tablas, relaciones) vía API — requiere tu propio `AIRTABLE_PAT` |
| `python3 Recursos/scripts/check_env_consistency.py` | Verifica que ninguna variable usada en los workflows falte en `.env.example` |
| `python3 -m pytest tests/unit/ -v` | Ejecuta 31 pruebas reales sobre la lógica de negocio (validación IA, clasificación de errores, SLA, chunking, PII) — **no requiere credenciales ni red externa** |
| `docker compose -f Recursos/docker-compose.yml up -d` | Despliega n8n en modo productivo (queue + Postgres + Redis) |

## Modelo de datos

Base operacional en Airtable con 12 tablas: `Tickets`, `Requesters`, `Agents`, `Channels`, `Categories`, `Priorities`, `SLA Policies`, `Knowledge Articles`, `AI Decisions`, `Approvals`, `Ticket Events`, `Integration Logs`.

Detalle completo de campos, llaves funcionales, vistas propuestas y contrato interno de ticket: [`BaseDatos/airtable-schema.md`](./BaseDatos/airtable-schema.md) y [`BaseDatos/airtable-vistas.md`](./BaseDatos/airtable-vistas.md).

## Workflows n8n

| ID | Workflow | Responsabilidad | Estado |
|---|---|---|---|
| `WF-01` | Ingesta Omnicanal | Recibe, valida y normaliza entradas | 🟢 Lógica completa |
| `WF-02` | Orquestador de Tickets IA | Gestiona el ciclo de vida de cada ticket | 🟢 Lógica completa |
| `WF-03` | Motor RAG y análisis IA | Recupera conocimiento, analiza y genera JSON | 🟢 Lógica completa |
| `WF-04` | Human in the Loop | Solicita, recibe y ejecuta aprobaciones humanas | 🟢 Lógica completa |
| `WF-05` | Gestión SLA y Escalamientos | Monitorea tiempos, alerta y escala | 🟢 Lógica completa |
| `WF-06` | Indexación de Conocimiento | Sincroniza Notion y la base vectorial | 🟢 Lógica completa |
| `WF-07` | Notificaciones Multicanal | Entrega respuestas y conserva identificadores | 🟢 Lógica completa |
| `WF-08` | Manejo Global de Errores | Clasifica errores, registra, reintenta y alerta (Error Workflow global) | 🟢 Lógica completa |

🟢 *Lógica completa* = grafo de nodos, condiciones de negocio, expresiones dinámicas y manejo de errores completamente diseñados y validados estructuralmente (JSON válido, sin conexiones rotas). Pendiente de credenciales reales y ejecución contra servicios en vivo — ver [`n8n/README.md`](./n8n/README.md) y [`PENDIENTES.md`](./PENDIENTES.md).

## Instalación

### Prerrequisitos

- Cuenta de **n8n** (self-hosted vía Docker o n8n Cloud).
- Cuenta de **Airtable** con permisos para crear una base.
- Workspace de **Notion** con acceso de integración.
- API key de **OpenAI** y/o **Anthropic**.
- Proyecto en **Supabase** (pgvector) o cuenta de **Pinecone**.
- Workspace de **Slack** (o Teams) para alertas y HITL.
- (Opcional) Acceso a **WhatsApp Business API** vía Meta.

### Paso a paso

```bash
# 1. Clonar el repositorio
git clone https://github.com/<tu-usuario>/Proyecto-Automatizacion-IA.git
cd Proyecto-Automatizacion-IA

# 2. Levantar n8n localmente (opción self-hosted)
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n

# 3. Alternativa: usar n8n Cloud y omitir el paso anterior
```

Para un despliegue productivo (colas, workers, alta disponibilidad), usa **`Recursos/docker-compose.yml`** (n8n en modo *queue* + PostgreSQL + Redis), ya incluido en este repositorio:

```bash
cp Recursos/.env.example .env   # completar con valores reales
docker compose -f Recursos/docker-compose.yml up -d
```

### Importar los workflows

1. En n8n, ir a **Workflows → Import from File**.
2. Importar cada archivo de la carpeta [`n8n/`](./n8n), del `WF-01` al `WF-08`.
3. En la configuración de la instancia (**Settings → Workflows**), asignar `WF-08` como **Error Workflow** global.

## Configuración

1. Copiar la plantilla de variables:
   ```bash
   cp Recursos/.env.example .env
   ```
2. Completar `.env` **solo en el entorno local/servidor**, nunca en el repositorio (ver `.gitignore` recomendado más abajo).
3. En n8n, crear las **credenciales** (Airtable, OpenAI/Anthropic, Notion, Slack, HTTP genérico para Supabase/Pinecone) desde la UI — n8n las almacena cifradas y las referencia desde los nodos, no se guardan en el JSON exportado.
4. Ajustar los umbrales de decisión según el negocio:

   | Variable | Uso | Valor sugerido |
   |---|---|---|
   | `CONFIDENCE_AUTO_RESOLVE` | Umbral mínimo para resolución 100% automática | `0.80` |
   | `CONFIDENCE_HITL` | Umbral bajo el cual se exige revisión humana | `0.80` |
   | `MAX_RETRIES` | Reintentos técnicos máximos ante error transitorio | `3` |

5. Crear un `.gitignore` con al menos:
   ```
   .env
   *.log
   node_modules/
   ```

Detalle completo de variables: [`Recursos/.env.example`](./Recursos/.env.example).

## Ejecución

1. Verificar que los 8 workflows estén **activos** en n8n.
2. Enviar una solicitud de prueba por cualquier canal (ej. completar el formulario web o enviar un correo al buzón de soporte configurado en `SUPPORT_EMAIL`).
3. Confirmar en Airtable que se creó el ticket con `Ticket ID` y `Correlation ID`.
4. Revisar en `AI Decisions` la clasificación generada (confianza, fuentes RAG, `requires_hitl`).
5. Si el caso requiere aprobación, validar el mensaje HITL en Slack/Teams y aprobar/editar/rechazar.
6. Confirmar la entrega de la respuesta final en el canal de origen (mismo hilo/thread).
7. Revisar `Integration Logs` ante cualquier error simulado (ver [`Documentacion/matriz-pruebas.md`](./Documentacion/matriz-pruebas.md) para casos de prueba guiados).

## Imágenes y evidencias

Checklist de las 16 capturas requeridas para la entrega académica (workflows, ticket creado, clasificación IA, RAG, HITL, respuestas por canal, SLA, errores, dashboard ejecutivo): [`Evidencias/Capturas/README.md`](./Evidencias/Capturas/README.md).

> Todas las capturas deben ocultar claves API, correos reales, teléfonos reales, tokens, secretos y datos personales sensibles antes de subirse a este repositorio.

*(Las imágenes reales se agregan en la tarea de captura de evidencias — ver [Roadmap](#roadmap)).*

## Seguridad

- OAuth 2.0 para Gmail, Slack, Teams y Notion donde sea posible.
- Secretos únicamente en credenciales de n8n o gestor de secretos — nunca en workflows exportados ni en GitHub.
- HTTPS obligatorio en todos los webhooks y APIs; validación de firma para webhooks externos.
- Principio de mínimo privilegio para cuentas de servicio; enmascaramiento de PII y tokens en logs.
- Tokens de aprobación HITL de un solo uso y con vencimiento; URLs de adjuntos firmadas y temporales.
- Protección contra IA no confiable: contexto RAG solo con documentos vigentes, validación de fuentes, detección de *prompt injection*, JSON Schema estricto, reglas deterministas fuera del LLM.

Detalle completo: sección 14 de [`Documentacion/DOCUMENTACION_TECNICA.md`](./Documentacion/DOCUMENTACION_TECNICA.md).

## Resultados y métricas de éxito

- Tiempo medio de primera respuesta.
- Cumplimiento de SLA.
- Porcentaje de tickets resueltos automáticamente.
- Tasa de aprobación, edición y rechazo de IA (HITL).
- Precisión de clasificación.
- Tasa de recuperación de errores.
- Costo de IA por ticket.
- Satisfacción del usuario final.

*(Los resultados medidos se agregan una vez ejecutado el plan de pruebas sobre la implementación real — ver [Roadmap](#roadmap)).*

## Pruebas

Estrategia completa (casos exitosos, datos incompletos, fallos de IA/RAG, errores de API, base de datos, canales, carga, recuperación y resiliencia) con criterios de aprobación Go/No-Go: [`Documentacion/matriz-pruebas.md`](./Documentacion/matriz-pruebas.md).

## Roadmap

Ver [`PENDIENTES.md`](./PENDIENTES.md) para el detalle completo de lo entregado en esta tarea y lo que sigue (lógica interna de los workflows, bases de datos reales, `Arquitectura.pdf`, evidencias, dashboard ejecutivo).

## Licencia

Distribuido bajo licencia **MIT**. Ver [`LICENSE`](./LICENSE) para el texto completo.

> Proyecto con fines académicos: los datos, credenciales y evidencias de este repositorio son ficticios o están sanitizados.

## Autor / Contacto

**Dylan Mathiw Jiménez González**
International Business · Automatización empresarial e IA aplicada
📧 mathiwjimenez@outlook.com
