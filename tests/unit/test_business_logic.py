# -*- coding: utf-8 -*-
"""
Pruebas unitarias reales del subconjunto AUTOMATIZABLE de
Documentacion/matriz-pruebas.md (sin infraestructura externa).

Ejecutar con:
    cd Proyecto-Automatizacion-IA
    python3 -m pytest tests/unit/ -v
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Recursos" / "scripts"))
from business_logic import (  # noqa: E402
    sanitize_message, validate_ai_json_schema, classify_error,
    calculate_sla_status, route_model_by_complexity,
)

ALLOWED_CATEGORIES = ["INCIDENTE", "SOLICITUD", "CONSULTA", "QUEJA", "ACCESO", "FACTURACION"]


# --- Saneamiento de PII (soporta M. Seguridad del PDF) -----------------------

def test_sanitize_masks_email():
    out = sanitize_message("Mi correo es dylan.jimenez@example.com por favor contactame")
    assert "[EMAIL_OCULTO]" in out
    assert "dylan.jimenez@example.com" not in out


def test_sanitize_masks_phone():
    out = sanitize_message("Mi número es +57 300 123 4567")
    assert "[TELEFONO_OCULTO]" in out


def test_sanitize_empty_string():
    assert sanitize_message("") == ""


def test_sanitize_preserves_normal_text():
    text = "No puedo ingresar al VPN desde ayer"
    assert sanitize_message(text) == text


# --- IA-01: JSON inválido devuelto por el LLM ---------------------------------

def test_valid_ai_json_passes():
    parsed = {"confidence": 0.92, "category": "ACCESO", "requires_hitl": False}
    assert validate_ai_json_schema(parsed, ALLOWED_CATEGORIES) is True


def test_ai_json_missing_confidence_fails():
    parsed = {"category": "ACCESO", "requires_hitl": False}
    assert validate_ai_json_schema(parsed, ALLOWED_CATEGORIES) is False


def test_ai_json_invalid_category_fails():
    parsed = {"confidence": 0.9, "category": "CATEGORIA_INVENTADA", "requires_hitl": False}
    assert validate_ai_json_schema(parsed, ALLOWED_CATEGORIES) is False


def test_ai_json_requires_hitl_wrong_type_fails():
    parsed = {"confidence": 0.9, "category": "ACCESO", "requires_hitl": "si"}
    assert validate_ai_json_schema(parsed, ALLOWED_CATEGORIES) is False


def test_ai_json_none_fails():
    assert validate_ai_json_schema(None, ALLOWED_CATEGORIES) is False


# --- API-01 a API-05: clasificación de errores HTTP ---------------------------

def test_classify_5xx_is_transient_retryable():
    result = classify_error(http_code=503)
    assert result == {"error_type": "TRANSIENT_5XX", "retryable": True, "severity": "ERROR"}


def test_classify_429_is_rate_limit_retryable():
    result = classify_error(http_code=429)
    assert result["error_type"] == "RATE_LIMIT"
    assert result["retryable"] is True


def test_classify_401_is_auth_error_not_retryable_critical():
    result = classify_error(http_code=401)
    assert result == {"error_type": "AUTH_ERROR", "retryable": False, "severity": "CRITICAL"}


def test_classify_403_is_auth_error():
    result = classify_error(http_code=403)
    assert result["error_type"] == "AUTH_ERROR"


def test_classify_timeout_is_transient():
    result = classify_error(http_code=None, message="Connection timeout after 30s")
    assert result["error_type"] == "TRANSIENT_5XX"
    assert result["retryable"] is True


def test_classify_rag_unavailable_is_critical_not_retryable():
    result = classify_error(message="vector store unavailable")
    assert result == {"error_type": "RAG_UNAVAILABLE", "retryable": False, "severity": "CRITICAL"}


def test_classify_unknown_defaults_unexpected():
    result = classify_error(http_code=418, message="teapot")
    assert result["error_type"] == "UNEXPECTED"
    assert result["retryable"] is False


# --- RS-03 / SLA: cálculo de estado de SLA ------------------------------------

def test_sla_ok_when_plenty_of_time():
    assert calculate_sla_status(120, warn_threshold=30) == "ok"


def test_sla_en_riesgo_within_threshold():
    assert calculate_sla_status(15, warn_threshold=30) == "en_riesgo"


def test_sla_vencido_when_negative():
    assert calculate_sla_status(-5, warn_threshold=30) == "vencido"


def test_sla_boundary_exact_threshold_is_en_riesgo():
    assert calculate_sla_status(30, warn_threshold=30) == "en_riesgo"


# --- N. Optimización de costos de IA: enrutamiento por complejidad -----------

def test_routes_to_triage_model_when_simple_and_rag_used():
    model = route_model_by_complexity(
        "No puedo ingresar al portal de facturas", rag_used=True,
        high_risk_keywords=["contraseña", "legal", "eliminar"],
        model_triage="modelo-economico", model_complex="modelo-avanzado",
    )
    assert model == "modelo-economico"


def test_routes_to_complex_model_when_high_risk_keyword_present():
    model = route_model_by_complexity(
        "Necesito eliminar mi cuenta y todos mis datos", rag_used=True,
        high_risk_keywords=["contraseña", "legal", "eliminar"],
        model_triage="modelo-economico", model_complex="modelo-avanzado",
    )
    assert model == "modelo-avanzado"


def test_routes_to_complex_model_when_rag_not_used():
    model = route_model_by_complexity(
        "Consulta genérica", rag_used=False,
        high_risk_keywords=["contraseña"],
        model_triage="modelo-economico", model_complex="modelo-avanzado",
    )
    assert model == "modelo-avanzado"
