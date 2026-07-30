# Capturas Requeridas

Checklist basado en la sección 17 de `Documentacion/DOCUMENTACION_TECNICA.md`. Nombrar cada archivo como `NN-descripcion-corta.png` (ej. `01-vista-general-workflows.png`) para mantener el orden.

| # | Captura | Evidencia esperada | Archivo | Estado |
|---:|---|---|---|---|
| 1 | Vista general de workflows n8n | Los ocho workflows organizados y nombrados | | ⬜ |
| 2 | Trigger Gmail o formulario | Evento de entrada recibido | | ⬜ |
| 3 | Ticket creado en Airtable | `Ticket ID`, canal y estado inicial | | ⬜ |
| 4 | Nodo de clasificación IA | Prompt, configuración segura y salida JSON | | ⬜ |
| 5 | Consulta RAG | Fuentes recuperadas y relevancia | | ⬜ |
| 6 | Registro `AI Decisions` | Modelo, confianza, fuentes y decisión | | ⬜ |
| 7 | Regla de decisión | Nodo Switch hacia automático, HITL o agente | | ⬜ |
| 8 | Solicitud HITL en Slack/Teams | Mensaje de aprobación con Ticket ID | | ⬜ |
| 9 | Registro `Approvals` | Aprobador, decisión, comentario y fecha | | ⬜ |
| 10 | Respuesta Gmail en hilo | Mismo Thread ID y mensaje final | | ⬜ |
| 11 | Respuesta Slack en hilo | `thread_ts` y actualización del ticket | | ⬜ |
| 12 | Respuesta WhatsApp | Mensaje o plantilla entregada (si se implementa) | | ⬜ |
| 13 | Vista SLA en Airtable | Ticket en riesgo o escalado | | ⬜ |
| 14 | `Integration Logs` | Error controlado y reintento registrado | | ⬜ |
| 15 | Error Trigger n8n | Ruta de manejo de fallo técnico | | ⬜ |
| 16 | Dashboard o vista ejecutiva | Volumen, SLA, automatización y errores | | ⬜ |

> **Importante:** ocultar claves API, correos reales, teléfonos reales, tokens, secretos y datos personales sensibles en todas las capturas antes de subirlas.
