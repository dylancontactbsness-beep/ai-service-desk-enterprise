# -*- coding: utf-8 -*-
"""
Réplica en Python de la lógica de negocio PURA (sin llamadas de red) que vive
en los nodos `n8n-nodes-base.code` de los workflows. Existe para poder
ejecutar pruebas unitarias reales de esa lógica sin necesitar una instancia
de n8n ni credenciales de terceros — cubre el subconjunto de
Documentacion/matriz-pruebas.md que es automatizable sin infraestructura.

La lógica equivalente en JavaScript vive en los propios archivos n8n/WF-*.json
(nodos CODE). Si cambias una, cambia la otra — no hay generación automática
entre ambas todavía (ver PENDIENTES.md).
"""
import re

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"\+?\d[\d\s-]{7,}\d")


def sanitize_message(text: str) -> str:
    """Réplica de WF-03 / CODE - Sanitizar Mensaje."""
    if not text:
        return ""
    text = EMAIL_RE.sub("[EMAIL_OCULTO]", text)
    text = PHONE_RE.sub("[TELEFONO_OCULTO]", text)
    return text


def validate_ai_json_schema(parsed: dict, allowed_categories: list) -> bool:
    """Réplica de WF-03 / CODE - Validar Esquema JSON de Salida."""
    if not isinstance(parsed, dict):
        return False
    return (
        isinstance(parsed.get("confidence"), (int, float))
        and parsed.get("category") in allowed_categories
        and isinstance(parsed.get("requires_hitl"), bool)
    )


def classify_error(http_code=None, message: str = "") -> dict:
    """Réplica de WF-08 / CODE - Clasificar Tipo y Severidad."""
    message = message or ""
    error_type, retryable, severity = "UNEXPECTED", False, "ERROR"

    if http_code in (500, 502, 503, 504) or "timeout" in message.lower():
        error_type, retryable = "TRANSIENT_5XX", True
    elif http_code == 429:
        error_type, retryable = "RATE_LIMIT", True
    elif http_code in (401, 403):
        error_type, retryable, severity = "AUTH_ERROR", False, "CRITICAL"
    elif "json" in message.lower():
        error_type, retryable = "INVALID_AI_OUTPUT", True
    elif "rag" in message.lower() or "vector" in message.lower():
        error_type, retryable, severity = "RAG_UNAVAILABLE", False, "CRITICAL"

    return {"error_type": error_type, "retryable": retryable, "severity": severity}


def calculate_sla_status(minutes_left: float, warn_threshold: int = 30) -> str:
    """Réplica de WF-05 / CODE - Calcular Tiempo Restante vs SLA."""
    if minutes_left < 0:
        return "vencido"
    if minutes_left <= warn_threshold:
        return "en_riesgo"
    return "ok"


def route_model_by_complexity(message: str, rag_used: bool, high_risk_keywords: list,
                               model_triage: str, model_complex: str) -> str:
    """Réplica de WF-03 / CODE - Enrutar Modelo por Complejidad."""
    msg = (message or "").lower()
    looks_complex = any(k and k.lower() in msg for k in high_risk_keywords) or not rag_used
    return model_complex if looks_complex else model_triage
