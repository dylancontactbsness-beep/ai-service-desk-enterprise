#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verifica que toda variable {{ $env.X }} referenciada en n8n/*.json exista en
Recursos/.env.example, y viceversa (detecta variables declaradas pero no usadas).

Uso:
    python3 Recursos/scripts/check_env_consistency.py

Código de salida 0 = consistente. Código de salida 1 = hay diferencias
(se listan en pantalla). Pensado para correr en CI antes de cada merge.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
N8N_DIR = ROOT / "n8n"
ENV_FILE = ROOT / "Recursos" / ".env.example"

ENV_VAR_PATTERN = re.compile(r"\$env\.([A-Z0-9_]+)")
ENV_DECL_PATTERN = re.compile(r"^([A-Z0-9_]+)=", re.MULTILINE)


def used_in_workflows():
    used = set()
    for f in sorted(N8N_DIR.glob("WF-*.json")):
        text = f.read_text(encoding="utf-8")
        used |= set(ENV_VAR_PATTERN.findall(text))
    return used


def declared_in_env_example():
    text = ENV_FILE.read_text(encoding="utf-8")
    return set(ENV_DECL_PATTERN.findall(text))


def main():
    used = used_in_workflows()
    declared = declared_in_env_example()

    missing_in_env = sorted(used - declared)
    unused_in_env = sorted(declared - used)

    print(f"Variables usadas en workflows: {len(used)}")
    print(f"Variables declaradas en .env.example: {len(declared)}")

    ok = True
    if missing_in_env:
        ok = False
        print("\n❌ Usadas en workflows pero NO declaradas en .env.example:")
        for v in missing_in_env:
            print(f"   - {v}")
    if unused_in_env:
        print("\n⚠️  Declaradas en .env.example pero no usadas en ningún workflow (revisar si aplica):")
        for v in unused_in_env:
            print(f"   - {v}")

    if ok:
        print("\n✅ Consistente: toda variable usada en los workflows está documentada.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
