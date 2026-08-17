# Mapa de Arquitectura — AI Service Desk Enterprise

> **Ecosistema de Automatización IA Autónomo para Negocios**
> Orquestador: n8n (self-hosted, Docker Compose) · Proveedor IA: Cohere · 8 workflows publicados

---

## 1. Diagrama general del sistema

```mermaid
flowchart TB

subgraph CAPA1["CAPA 1 · CANALES DE ENTRADA (Triggers)"]
    direction LR
    T1(["Webhook<br/>Formulario Web<br/>HTTP POST"])
    T2(["Gmail Trigger<br/>Correo Entrante<br/>polling"])
    T3(["Slack Trigger<br/>Mensaje Entrante<br/>event webhook"])
end

subgraph WF01["WF-01 · INGESTA OMNICANAL"]
    C1["CODE · Normalizar<br/>Contrato de Ticket"]
    R1{"IF · Validar Campos<br/>Obligatorios"}
    E1["RETURN · Recepción OK"]
    E2["AIR · Registrar<br/>Evento Inválido"]
end

subgraph WF02["WF-02 · ORQUESTADOR DE TICKETS IA"]
    A1["AIR · Buscar Ticket<br/>por ID Externo"]
    R2{"IF · Ticket<br/>Ya Existe"}
    X1["RETURN · Duplicado"]
    A2["AIR · Crear<br/>Ticket Preliminar"]
    A3["AIR · Guardar Decisión IA<br/>y Actualizar Ticket"]
    R3{"SWITCH · Evaluar<br/>Ruta de Decisión"}
    A4["AIR · Registrar Evento<br/>en Ticket Events"]
    Z1["RETURN · Fin Orquestador"]
end

subgraph WF03["WF-03 · MOTOR RAG Y ANÁLISIS IA"]
    I1{{"HTTP · Cohere Embed<br/>embed-multilingual-v3.0<br/>vector(1024)"}}
    S1["SUPABASE · RPC<br/>match_documents"]
    I2{{"HTTP · Cohere Chat<br/>command-r7b-12-2024"}}
    V1["CODE · Validar envelope<br/>JSON + guardrails"]
    I1 --> S1 --> I2 --> V1
end

subgraph WF04["WF-04 · HUMAN IN THE LOOP"]
    H1["AIR · Crear<br/>Aprobación Pendiente"]
    H2["SLACK · Solicitud<br/>de Aprobación"]
    H3["WAIT · Respuesta o<br/>Vencimiento SLA"]
    R4{"SWITCH · Evaluar<br/>Resultado"}
    H4["AIR · Aprobado<br/>por Humano"]
    H5["AIR · Rechazo y<br/>Asignar Agente"]
    R5{"IF · Cadena<br/>Agotada"}
    H6["AIR · Escalado<br/>a Dirección"]
    H1 --> H2 --> H3 --> R4
    R4 -->|aprobado| H4
    R4 -->|rechazado| H5
    R4 -->|vencido| R5
    R5 -->|sí| H6
    R5 -->|no| H2
end

subgraph WF07["WF-07 · NOTIFICACIONES MULTICANAL"]
    R6{"SWITCH · Enrutar por<br/>Canal de Origen"}
    O1["GMAIL · Responder<br/>en Hilo Original"]
    O2["SLACK · Responder<br/>en Hilo"]
    O3["GMAIL · Notificar<br/>(fallback)"]
    O4["AIR · Registrar<br/>Respuesta Final"]
    R6 -->|gmail| O1
    R6 -->|slack| O2
    R6 -->|fallback| O3
    O1 --> O4
    O2 --> O4
    O3 --> O4
end

subgraph DATOS["CAPA DE PERSISTENCIA (Destinos de datos)"]
    direction LR
    D1[("AIRTABLE<br/>app3fY0ICEywIEaEz<br/>12 tablas relacionales")]
    D2[("SUPABASE<br/>pgvector · vector(1024)<br/>knowledge_vectors")]
    D3[("NOTION<br/>Base de conocimiento")]
end

T1 --> C1
T2 --> C1
T3 --> C1
C1 --> R1
R1 -->|válido| E1
R1 -->|inválido| E2
E1 -->|Execute Workflow| A1
A1 --> R2
R2 -->|sí| X1
R2 -->|no| A2
A2 -->|Execute Workflow| I1
V1 -->|RETURN| A3
A3 --> R3
R3 -->|Output 0 · confianza alta| R6
R3 -->|Fallback · requiere HITL| H1
H4 -.-> A4
O4 -.-> A4
A4 --> Z1
A4 -.->|escritura| D1
S1 -.->|lectura| D2

classDef trigger fill:#CFE4FB,stroke:#1B4F8C,stroke-width:2px,color:#1A2332
classDef router fill:#FFE2C2,stroke:#B85C00,stroke-width:2px,color:#1A2332
classDef ai fill:#E4D3FA,stroke:#5B21A8,stroke-width:2px,color:#1A2332
classDef data fill:#BEEDD4,stroke:#0F6B3C,stroke-width:2px,color:#1A2332
classDef wait fill:#FFF3C4,stroke:#9C6F00,stroke-width:2px,color:#1A2332

class T1,T2,T3 trigger
class R1,R2,R3,R4,R5,R6 router
class I1,I2 ai
class D1,D2,D3 data
class H3 wait
```

---

## 2. Procesos transversales

### 2.1 WF-05 · Gestión SLA y Escalamientos

```mermaid
flowchart TB
    L0(["TRG · Schedule Trigger<br/>cron dinámico<br/>$env.SLA_CHECK_INTERVAL_CRON"])
    L1["AIR · Obtener<br/>Tickets Abiertos"]
    L1b["CODE · Calcular Tiempo<br/>Restante vs SLA"]
    LR1{"IF · En Riesgo<br/>o Vencido"}
    LX["RETURN · Sin Acción<br/>(dentro de SLA)"]
    LR2{"SWITCH · Evaluar<br/>Severidad"}
    L2["SLACK · Alertar<br/>Agente Asignado"]
    L3["AIR · Marcar Escalado"]
    L4["SLACK · Alertar<br/>Supervisor"]
    L5["AIR · Registrar<br/>Evento SLA"]

    L0 --> L1 --> L1b --> LR1
    LR1 -->|no| LX
    LR1 -->|sí| LR2
    LR2 -->|riesgo| L2
    LR2 -->|vencido| L3 --> L4
    L2 --> L5
    L4 --> L5

    classDef trigger fill:#CFE4FB,stroke:#1B4F8C,stroke-width:2px,color:#1A2332
    classDef router fill:#FFE2C2,stroke:#B85C00,stroke-width:2px,color:#1A2332
    class L0 trigger
    class LR1,LR2 router
```

### 2.2 WF-06 · Indexación de Conocimiento

```mermaid
flowchart TB
    K0(["TRG · Schedule Trigger<br/>diario<br/>$env.KNOWLEDGE_SYNC_CRON"])
    K1["HTTP · Obtener Páginas<br/>Publicadas de Notion"]
    K1b["CODE · Aplanar<br/>Resultados de Notion"]
    K1c["HTTP · Obtener<br/>Contenido de Página"]
    K2["CODE · Chunking<br/>de Contenido"]
    K3{{"HTTP · Generar Embeddings<br/>por Chunk (Cohere)"}}
    K3b["HTTP · Upsert en<br/>Base Vectorial"]
    K3c["AIR · Actualizar Índice<br/>Knowledge Articles"]
    K3d["RETURN · Fin Indexación"]
    KD[("SUPABASE<br/>knowledge_vectors")]

    K0 --> K1 --> K1b --> K1c --> K2 --> K3 --> K3b --> K3c --> K3d
    K3b -.->|upsert| KD

    classDef trigger fill:#CFE4FB,stroke:#1B4F8C,stroke-width:2px,color:#1A2332
    classDef ai fill:#E4D3FA,stroke:#5B21A8,stroke-width:2px,color:#1A2332
    classDef data fill:#BEEDD4,stroke:#0F6B3C,stroke-width:2px,color:#1A2332
    class K0 trigger
    class K3 ai
    class KD data
```

### 2.3 WF-08 · Manejo Global de Errores

```mermaid
flowchart TB
    G0(["ERROR TRIGGER<br/>asignado a WF-01…WF-07"])
    G1["CODE · Clasificar<br/>Tipo y Severidad"]
    G2{"IF · Es Reintentable"}
    G3["SLACK · Alertar<br/>#errores-sistema"]
    G4[("AIRTABLE<br/>Integration Logs")]

    G0 --> G1 --> G2 --> G3
    G1 -.-> G4

    classDef trigger fill:#CFE4FB,stroke:#1B4F8C,stroke-width:2px,color:#1A2332
    classDef router fill:#FFE2C2,stroke:#B85C00,stroke-width:2px,color:#1A2332
    classDef data fill:#BEEDD4,stroke:#0F6B3C,stroke-width:2px,color:#1A2332
    class G0 trigger
    class G2 router
    class G4 data
```

---

## 3. Inventario de componentes

### 3.1 Triggers (puntos de entrada)

| Workflow | Trigger | Tipo | Configuración |
|---|---|---|---|
| WF-01 | Webhook Formulario Web | Webhook HTTP POST | Endpoint público n8n |
| WF-01 | Gmail Trigger Correo Entrante | Polling | Credencial OAuth2 · Gmail API |
| WF-01 | Slack Trigger Mensaje Entrante | Event webhook | Slack App · workspace AI Service Desk |
| WF-02 | Execute Workflow Trigger | Invocación interna | Llamado desde WF-01 |
| WF-03 | Execute Workflow Trigger | Invocación interna | Llamado desde WF-02 |
| WF-04 | Execute Workflow Trigger | Invocación interna | Llamado desde WF-02 (rama HITL) |
| WF-07 | Execute Workflow Trigger | Invocación interna | Llamado desde WF-02 (rama automática) |
| WF-05 | Schedule Trigger (cron dinámico) | Programado | Expresión cron en `$env.SLA_CHECK_INTERVAL_CRON` |
| WF-06 | Schedule Trigger (diario) | Programado | Expresión cron en `$env.KNOWLEDGE_SYNC_CRON` |
| WF-08 | Error Trigger | Global | Asignado como Error Workflow de WF-01…WF-07 |

### 3.2 Routers (nodos de decisión)

| Workflow | Nodo | Tipo | Criterio de enrutamiento |
|---|---|---|---|
| WF-01 | IF · Validar Campos Obligatorios | IF | Presencia de campos del contrato de ticket |
| WF-02 | IF · Ticket Ya Existe | IF | Idempotencia por `Source Message ID` |
| WF-02 | SWITCH · Evaluar Ruta de Decisión | Switch (Rules) | `Nivel de confianza IA` ≥ umbral → automático; Fallback → HITL |
| WF-04 | SWITCH · Evaluar Resultado de Aprobación | Switch (Rules) | Aprobado / Rechazado / Vencido |
| WF-04 | IF · Cadena de Aprobadores Agotada | IF | Nivel de escalamiento alcanzado |
| WF-07 | SWITCH · Enrutar por Canal de Origen | Switch (Rules) | `source_channel` = gmail / slack / Fallback |
| WF-05 | IF · En Riesgo o Vencido | IF | Tiempo restante calculado contra la SLA Policy |
| WF-05 | SWITCH · Evaluar Severidad | Switch (Rules) | Riesgo → alerta al agente; Vencido → escalamiento a supervisor |
| WF-08 | IF · Es Reintentable | IF | Clasificación de severidad del error |

### 3.3 Nodos de IA

| Workflow | Nodo | Modelo | Función |
|---|---|---|---|
| WF-03 | HTTP · Cohere Embed | `embed-multilingual-v3.0` | Vectorización de consulta · 1024 dimensiones |
| WF-03 | HTTP · Cohere Chat | `command-r7b-12-2024` | Clasificación estructurada + generación de respuesta |
| WF-06 | HTTP · Generar Embeddings por Chunk | `embed-multilingual-v3.0` | Vectorización de chunks de artículos KB |

### 3.4 APIs y servicios externos

| Servicio | Uso | Autenticación |
|---|---|---|
| Airtable REST API | Base operacional (12 tablas) | Personal Access Token |
| Supabase (PostgREST + pgvector) | Almacén vectorial y RPC `match_documents` | Custom Auth (apikey + Bearer) |
| Notion API | Fuente de la base de conocimiento (consumida vía nodos HTTP Request) | Header Auth (Integration Token) |
| Cohere API | Clasificación IA y embeddings | Header Auth (Bearer) |
| Slack Web API | HITL, alertas y respuestas en hilo | Slack App OAuth (`chat:write`, `chat:write.public`, `channels:read`) |
| Gmail API | Ingesta y respuesta por correo | OAuth2 (proyecto GCP `ai-service-desk-505720`) |

### 3.5 Destinos de datos

| Destino | Contenido | Escrito por |
|---|---|---|
| Airtable `app3fY0ICEywIEaEz` | Tickets, Approvals, Ticket Events, AI Decisions, Integration Logs y catálogos | WF-01, WF-02, WF-04, WF-05, WF-07, WF-08 |
| Supabase `knowledge_vectors` | Chunks vectorizados `vector(1024)` | WF-06 (upsert) · leído por WF-03 |
| Notion | Artículos fuente de la base de conocimiento | Fuente externa (lectura por WF-06) |

---

## 4. Decisiones de arquitectura relevantes al diagrama

**Proveedor de IA único (Cohere).** El sistema se diseñó originalmente con abstracción dual OpenAI/Anthropic. Se consolidó en Cohere como proveedor único siguiendo la recomendación del docente sobre alternativas sin costo, manteniendo la invocación mediante nodos HTTP Request genéricos, lo que preserva la portabilidad: un cambio de proveedor requiere modificar URL, cabeceras y nombre de modelo, sin alterar la topología del workflow.

**Alcance de canales.** WhatsApp Business y Microsoft Teams fueron retirados del alcance. Los nodos correspondientes se eliminaron de WF-01 y WF-07 para que el diagrama refleje exactamente lo implementado y desplegado.

**Idempotencia en la ingesta.** WF-02 deduplica por `Source Message ID` antes de crear el ticket, de modo que reintentos del canal de origen o reentregas del webhook no generan registros duplicados.

**Programación por variable de entorno.** Los triggers de WF-05 y WF-06 toman su expresión cron de `$env.SLA_CHECK_INTERVAL_CRON` y `$env.KNOWLEDGE_SYNC_CRON` respectivamente, lo que permite ajustar la frecuencia de verificación de SLA y de sincronización de la base de conocimiento sin editar los workflows. El editor de n8n no evalúa `$env` en tiempo de diseño y muestra un aviso en el campo, pero la expresión sí resuelve correctamente en ejecución.

**Aislamiento de fallos.** WF-08 está asignado como Error Workflow de los siete workflows restantes, lo que centraliza clasificación, registro en `Integration Logs` y notificación a `#errores-sistema` sin duplicar lógica de manejo de errores en cada flujo.

---

## 5. Archivos de este entregable

| Archivo | Uso |
|---|---|
| `ARQUITECTURA-SISTEMA.md` | Este documento · diagramas Mermaid renderizados por GitHub |
| `arquitectura-sistema.png` | Imagen de alta resolución para embeber en `Arquitectura.pdf` |
| `arquitectura-sistema.svg` | Versión vectorial escalable |
| `arquitectura-sistema.pdf` | Versión imprimible en una página |
| `arquitectura.dot` | Código fuente Graphviz (editable) |
