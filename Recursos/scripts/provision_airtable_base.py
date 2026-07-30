#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Aprovisiona la base Airtable completa de AI Service Desk Enterprise (12 tablas)
usando la Web API de Airtable (Meta API). Este script está pensado para que
LO EJECUTES TÚ, localmente, con tu propio token — no se ejecuta desde el
entorno de Claude (no tiene salida de red hacia api.airtable.com).

REQUISITOS PREVIOS
-------------------
1. Un Personal Access Token (PAT) de Airtable con los scopes:
     - data.records:write
     - schema.bases:write
   Se crea en: https://airtable.com/create/tokens
2. El ID de tu Workspace de Airtable (empieza con "wsp...", se ve en la URL
   de Airtable cuando estás dentro del workspace).
3. Python 3.9+ y la librería `requests` (pip install requests).

USO
---
    export AIRTABLE_PAT="patXXXXXXXXXXXXXX"
    export AIRTABLE_WORKSPACE_ID="wspXXXXXXXXXXXXXX"
    python3 provision_airtable_base.py

El script es IDEMPOTENTE a nivel de ejecución única: crea una base nueva cada
vez que corre (Airtable no permite "crear si no existe" a nivel de base). Si
necesitas volver a correrlo, cambia AIRTABLE_BASE_NAME o borra la base anterior
manualmente desde la interfaz de Airtable.

Qué hace:
  Fase 1: crea la base con las 12 tablas y todos los campos NO relacionales.
  Fase 2: agrega los campos de relación (multipleRecordLinks) entre tablas,
          una vez que ya existen los IDs reales de cada tabla.
  Fase 3: imprime un resumen con el Base ID real para pegar en
          BaseDatos/enlaces-bases-datos.md y en la variable AIRTABLE_BASE_ID
          de tu .env real.
"""

import os
import sys
import time
import json

try:
    import requests
except ImportError:
    sys.exit("Falta la librería 'requests'. Instálala con: pip install requests")

PAT = os.environ.get("AIRTABLE_PAT")
WORKSPACE_ID = os.environ.get("AIRTABLE_WORKSPACE_ID")
BASE_NAME = os.environ.get("AIRTABLE_BASE_NAME", "AI Service Desk Enterprise")

if not PAT or not WORKSPACE_ID:
    sys.exit(
        "Faltan variables de entorno.\n"
        "Define AIRTABLE_PAT y AIRTABLE_WORKSPACE_ID antes de ejecutar este script.\n"
        "Ver instrucciones al inicio de este archivo."
    )

API_ROOT = "https://api.airtable.com/v0/meta/bases"
HEADERS = {"Authorization": f"Bearer {PAT}", "Content-Type": "application/json"}
RATE_LIMIT_SLEEP = 0.25  # Airtable permite ~5 req/seg por base; margen conservador


def api_call(method, url, payload=None):
    resp = requests.request(method, url, headers=HEADERS, json=payload, timeout=30)
    if resp.status_code >= 300:
        print("ERROR", method, url)
        print(json.dumps(resp.json(), indent=2, ensure_ascii=False))
        resp.raise_for_status()
    time.sleep(RATE_LIMIT_SLEEP)
    return resp.json()


# ---------------------------------------------------------------------------
# DEFINICIÓN DEL ESQUEMA — 12 tablas (ver BaseDatos/airtable-schema.md)
# ---------------------------------------------------------------------------
# Cada tabla define su campo primario (siempre singleLineText por seguridad de
# la API) y sus campos no relacionales. Los campos de relación se agregan
# aparte en LINK_FIELDS (fase 2), porque requieren el ID real de la tabla
# destino, que solo existe después de la creación.

def txt(name):
    return {"name": name, "type": "singleLineText"}

def long_txt(name):
    return {"name": name, "type": "multilineText"}

def select(name, choices):
    return {"name": name, "type": "singleSelect",
            "options": {"choices": [{"name": c} for c in choices]}}

def checkbox(name):
    return {"name": name, "type": "checkbox", "options": {"icon": "check", "color": "greenBright"}}

def number(name, precision=0):
    return {"name": name, "type": "number", "options": {"precision": precision}}

def datetime_field(name):
    return {"name": name, "type": "dateTime",
            "options": {"dateFormat": {"name": "iso"}, "timeFormat": {"name": "24hour"}, "timeZone": "utc"}}


TABLES = [
    {
        "name": "Requesters",
        "description": "Solicitantes que generan tickets desde cualquier canal.",
        "fields": [txt("Email"), txt("Nombre"), txt("Teléfono"),
                   select("Idioma", ["es", "en"])],
    },
    {
        "name": "Agents",
        "description": "Agentes, supervisores y aprobadores.",
        "fields": [txt("Nombre"), txt("Email"),
                   select("Rol", ["Agente", "Supervisor", "Aprobador"]),
                   txt("Slack ID"), checkbox("Activo")],
    },
    {
        "name": "Channels",
        "description": "Catálogo de canales de entrada/salida.",
        "fields": [txt("Código"), txt("Nombre"),
                   select("Tipo", ["Entrada", "Salida", "Ambos"])],
    },
    {
        "name": "Categories",
        "description": "Clasificación y reglas de enrutamiento.",
        "fields": [txt("Código categoría"), txt("Nombre"),
                   checkbox("Requiere gestión manual"), long_txt("Descripción")],
    },
    {
        "name": "Priorities",
        "description": "Niveles de prioridad e impacto.",
        "fields": [txt("Nivel numérico"), txt("Nombre"),
                   number("SLA primera respuesta (min)"), number("SLA resolución (min)")],
    },
    {
        "name": "SLA Policies",
        "description": "Tiempos de respuesta, resolución y escalamiento.",
        "fields": [txt("SLA ID"), number("Tiempo respuesta (min)"),
                   number("Tiempo resolución (min)"), number("Umbral de riesgo (min)")],
    },
    {
        "name": "Knowledge Articles",
        "description": "Índice de conocimiento Notion y control de vigencia para RAG.",
        "fields": [txt("Knowledge ID"), txt("Título"), txt("Categoría"),
                   select("Estado", ["Publicado", "Borrador", "Obsoleto"]),
                   txt("Versión"), checkbox("Indexado"), datetime_field("Última edición")],
    },
    {
        "name": "Tickets",
        "description": "Registro operativo principal de cada solicitud.",
        "fields": [txt("Correlation ID"), txt("Source Message ID"), txt("Asunto"),
                   long_txt("Descripción original"),
                   select("Estado", ["Pendiente", "Procesado por IA", "Pendiente Aprobación Humana",
                                      "Aprobado por Humano", "Rechazado", "Asignado", "En progreso",
                                      "Resuelto", "Cerrado", "Pendiente de solicitante",
                                      "Escalado", "Reabierto", "Cancelado"]),
                   number("Nivel de confianza IA", precision=2),
                   long_txt("Respuesta sugerida por IA"), long_txt("Respuesta final enviada"),
                   checkbox("Requiere HITL"), long_txt("Nota")],
    },
    {
        "name": "AI Decisions",
        "description": "Resultados, fuentes, costos y validación de cada llamada a IA.",
        "fields": [txt("AI Decision ID"), txt("Modelo usado"), number("Confianza", precision=2),
                   long_txt("Fuentes RAG"), checkbox("Requiere HITL"), number("Costo estimado", precision=4)],
    },
    {
        "name": "Approvals",
        "description": "Solicitudes y decisiones de Human in the Loop.",
        "fields": [txt("Approval ID"),
                   select("Estado", ["Pendiente", "Aprobada", "Editada", "Rechazada",
                                      "Vencida", "Vencida_Final"]),
                   txt("Token"), datetime_field("Vence"), long_txt("Contenido final"), long_txt("Nota")],
    },
    {
        "name": "Ticket Events",
        "description": "Historial inmutable del caso.",
        "fields": [txt("Event ID"), txt("Correlation ID"), txt("Evento"),
                   long_txt("Detalle"), datetime_field("Fecha")],
    },
    {
        "name": "Integration Logs",
        "description": "Errores, reintentos y trazabilidad técnica.",
        "fields": [txt("Log ID"), txt("Correlation ID"), txt("Workflow"), txt("Nodo fallido"),
                   txt("Tipo de error"), select("Severidad", ["WARNING", "ERROR", "CRITICAL"]),
                   checkbox("Reintentable"), datetime_field("Fecha")],
    },
]

# Fase 2: (tabla_origen, nombre_campo, tabla_destino)
LINK_FIELDS = [
    ("Tickets", "Solicitante", "Requesters"),
    ("Tickets", "Canal de entrada", "Channels"),
    ("Tickets", "Categoría", "Categories"),
    ("Tickets", "Prioridad", "Priorities"),
    ("Tickets", "Agente asignado", "Agents"),
    ("Tickets", "Artículos RAG usados", "Knowledge Articles"),
    ("SLA Policies", "Prioridad", "Priorities"),
    ("AI Decisions", "Ticket", "Tickets"),
    ("Approvals", "Ticket", "Tickets"),
    ("Ticket Events", "Ticket", "Tickets"),
]


def main():
    print(f"Creando base '{BASE_NAME}' en el workspace {WORKSPACE_ID}...")
    payload = {
        "name": BASE_NAME,
        "workspaceId": WORKSPACE_ID,
        "tables": [{"name": t["name"], "description": t["description"], "fields": t["fields"]} for t in TABLES],
    }
    result = api_call("POST", API_ROOT, payload)
    base_id = result["id"]
    table_ids = {t["name"]: t["id"] for t in result["tables"]}
    print(f"Base creada: {base_id}")
    for name, tid in table_ids.items():
        print(f"  - {name}: {tid}")

    print("\nAgregando campos de relación (Fase 2)...")
    for src_table, field_name, dst_table in LINK_FIELDS:
        src_id = table_ids[src_table]
        dst_id = table_ids[dst_table]
        url = f"{API_ROOT}/{base_id}/tables/{src_id}/fields"
        field_payload = {
            "name": field_name,
            "type": "multipleRecordLinks",
            "options": {"linkedTableId": dst_id},
        }
        api_call("POST", url, field_payload)
        print(f"  - {src_table}.{field_name} -> {dst_table} OK")

    print("\n" + "=" * 70)
    print("BASE APROVISIONADA CORRECTAMENTE")
    print("=" * 70)
    print(f"AIRTABLE_BASE_ID={base_id}")
    print("\nPróximos pasos:")
    print("  1. Copia ese Base ID en tu .env real (AIRTABLE_BASE_ID) y en")
    print("     BaseDatos/enlaces-bases-datos.md (enlace: https://airtable.com/" + base_id + ")")
    print("  2. Carga datos de catálogo (Categories, Priorities, Channels, SLA Policies)")
    print("     manualmente o con un script similar usando /v0/{baseId}/{tableName}.")
    print("  3. Crea las vistas propuestas en BaseDatos/airtable-vistas.md desde la UI.")
    print("  4. Configura la credencial de Airtable en n8n con este mismo PAT.")


if __name__ == "__main__":
    main()
