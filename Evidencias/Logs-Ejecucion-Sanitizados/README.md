# Logs de Ejecución (Sanitizados)

Aquí van los logs reales de ejecuciones de n8n exportados y sanitizados (sin claves, tokens, correos ni teléfonos reales), usados como evidencia de:

- Reintentos ante error `5xx` / `429` (política de backoff).
- Bloqueo por error `401`/`403`.
- Registro de `Integration Logs` ante fallos de entrega.
- Ejecuciones de idempotencia (mismo `source_message_id` no genera dos tickets).

Formato sugerido de nombre: `LOG-<correlation_id_truncado>-<tipo_error>.json` o `.txt`.
