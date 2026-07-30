# -*- coding: utf-8 -*-
"""
Prueba unitaria REAL (no simulada) de la función de chunking usada por
WF-06 (réplica en Recursos/scripts/sync_notion_to_vectorstore.py).

Corresponde al caso IA-06 / grupo "IA y RAG" de Documentacion/matriz-pruebas.md
en su componente aislable sin infraestructura externa: garantizar que el
tamaño de los fragmentos que se envían a embeddings está acotado (control de
costo) y que no se pierde contenido en el proceso.

Ejecutar con:
    cd Proyecto-Automatizacion-IA
    python3 -m pytest tests/unit/ -v
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Recursos" / "scripts"))
from sync_notion_to_vectorstore import chunk_text  # noqa: E402


def test_empty_text_returns_no_chunks():
    assert chunk_text("", max_chars=1200) == []


def test_short_text_returns_single_chunk():
    text = "Política de reembolsos: se procesan en un máximo de 5 días hábiles."
    chunks = chunk_text(text, max_chars=1200)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_no_chunk_exceeds_max_chars():
    text = ("Párrafo de prueba. " * 200)  # ~3800 caracteres, sin dobles saltos de línea
    chunks = chunk_text(text, max_chars=500)
    assert len(chunks) > 1
    assert all(len(c) <= 500 for c in chunks)


def test_respects_paragraph_boundaries_when_possible():
    p1 = "A" * 400
    p2 = "B" * 400
    text = f"{p1}\n\n{p2}"
    chunks = chunk_text(text, max_chars=1200)
    # Ambos párrafos caben juntos bajo el límite: deben quedar en un solo chunk
    assert len(chunks) == 1
    assert p1 in chunks[0] and p2 in chunks[0]


def test_splits_when_paragraphs_exceed_limit_together():
    p1 = "A" * 800
    p2 = "B" * 800
    text = f"{p1}\n\n{p2}"
    chunks = chunk_text(text, max_chars=1200)
    # Juntos exceden 1200: deben quedar en chunks separados, cada uno íntegro
    assert len(chunks) == 2
    assert chunks[0] == p1
    assert chunks[1] == p2


def test_no_content_is_lost():
    paragraphs = [f"Párrafo número {i} con contenido de prueba variable." for i in range(50)]
    text = "\n\n".join(paragraphs)
    chunks = chunk_text(text, max_chars=300)
    rebuilt = " ".join(chunks)
    for p in paragraphs:
        assert p in rebuilt, f"Se perdió contenido: {p!r}"


def test_hard_split_of_single_oversized_paragraph():
    huge_paragraph = "X" * 5000  # un solo párrafo sin saltos, más grande que el límite
    chunks = chunk_text(huge_paragraph, max_chars=1200)
    assert all(len(c) <= 1200 for c in chunks)
    assert "".join(chunks) == huge_paragraph


def test_invalid_max_chars_raises():
    import pytest
    with pytest.raises(ValueError):
        chunk_text("cualquier texto", max_chars=0)
