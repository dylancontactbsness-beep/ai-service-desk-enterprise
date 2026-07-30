# Guion — Video de Sustentación

Duración objetivo: 8–12 minutos. Graba pantalla completa con audio; ten Airtable, n8n y Slack ya abiertos en pestañas antes de empezar para no perder tiempo navegando en vivo.

## Estructura

### 1. Introducción (0:00–0:45)
Preséntate, nombra el proyecto (*AI Service Desk Enterprise*) y el problema que resuelve en una frase: automatizar la mesa de ayuda omnicanal con IA generativa, RAG y aprobación humana para casos críticos.

### 2. Arquitectura (0:45–2:30)
Comparte pantalla con `Arquitectura.pdf` abierto. Muestra la Figura 1 (arquitectura de 4 capas) y explica en tus palabras el principio central: **la IA nunca decide sola sobre acciones críticas**, las reglas deterministas en n8n sí. Menciona brevemente 1–2 decisiones de la tabla ADR (§10) y por qué se descartaron las alternativas.

### 3. Modelo de datos (2:30–3:15)
Cambia a Airtable. Muestra las 12 tablas ya creadas (con `provision_airtable_base.py`) y navega rápido por `Tickets`, `AI Decisions` y `Approvals` para mostrar que existen y tienen las relaciones esperadas.

### 4. Demo en vivo — caso automático (3:15–5:30)
Envía una solicitud real por el canal que prefieras (recomendado: formulario web, es el más predecible) con un mensaje que sepas que tiene conocimiento publicado en Notion. En vivo:
1. Muestra el ticket apareciendo en Airtable.
2. Abre la ejecución en n8n y recorre WF-01 → WF-02 → WF-03, mostrando el JSON de salida de la IA (categoría, confianza, fuentes RAG).
3. Muestra la respuesta final llegando al canal de origen.

### 5. Demo en vivo — caso con HITL (5:30–8:00)
Envía una segunda solicitud diseñada para forzar HITL (mensaje ambiguo, o sobre una categoría en `CATEGORIES_ALWAYS_MANUAL`). En vivo:
1. Muestra el mensaje de aprobación llegando a Slack con los botones.
2. Apruébalo (o edítalo) y muestra que la respuesta solo se envía después de esa acción.
3. Abre `Approvals` en Airtable y muestra el registro con el token y la decisión.

### 6. Manejo de errores (8:00–9:00)
Muestra brevemente `Integration Logs` con al menos un error real registrado (de las pruebas del runbook) y explica cómo `WF-08` lo clasificó y qué acción tomó (reintento o alerta).

### 7. Cierre (9:00–10:00)
Resume el estado del proyecto con honestidad: qué está desplegado y probado en vivo, y qué queda como diseño completo pendiente de mayor volumen de datos reales (dashboard ejecutivo, métricas medidas). Menciona dónde está el repositorio.

## Checklist antes de grabar

- [ ] Los 2 escenarios de demo (automático y HITL) fueron probados al menos una vez en seco, sin grabar, para evitar sorpresas en vivo.
- [ ] Oculta cualquier token/API key visible en pantalla (barra de direcciones, variables de entorno) antes de compartir pantalla.
- [ ] Ten un ticket con error real ya generado de antemano por si el error en vivo no se puede reproducir a tiempo.

## Después de grabar

Sube el video (YouTube no listado, Google Drive o Loom) y agrega el enlace en `Recursos/enlaces-recursos.md`.
