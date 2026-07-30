#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Réplica standalone de WF-06 - Indexación de Conocimiento.

Por qué existe este script además del workflow de n8n:
  1. Te permite validar la sincronización Notion -> embeddings -> Supabase UNA
     VEZ de forma manual/depurable antes de confiar en la ejecución dentro de n8n.
  2. La función chunk_text() es pura (sin red) y se prueba con pytest en
     tests/unit/test_wf06_chunking.py — esa prueba SÍ se ejecuta de verdad
     como parte de este proyecto (ver Documentacion/matriz-pruebas.md).

USO REAL (con tus credenciales, tú lo ejecutas):
    export NOTION_API_TOKEN=...
    export NOTION_KNOWLEDGE_DB_ID=...
    export EMBEDDINGS_API_URL=...        # ej. https://api.openai.com/v1/embeddings
    export EMBEDDINGS_API_KEY=...
    export EMBEDDINGS_MODEL=text-embedding-3-small
    export SUPABASE_URL=...
    export SUPABASE_SERVICE_ROLE_KEY=...
    export CHUNK_MAX_CHARS=1200          # opcional, default 1200
    python3 sync_notion_to_vectorstore.py
"""
import os
import sys
import time

try:
    import requests
except ImportError:
    requests = None  # solo se necesita para el modo real; los tests no lo requieren


def chunk_text(text: str, max_chars: int = 1200):
    """
    Divide un texto en fragmentos de tamaño acotado, cortando preferentemente
    en saltos de párrafo para no partir oraciones a la mitad cuando es posible.
    Función pura: sin efectos secundarios, 100% testeable sin red.
    """
    if not text:
        return []
    if max_chars <= 0:
        raise ValueError("max_chars debe ser positivo")

    paragraphs = text.split("\n\n")
    chunks = []
    current = ""

    for para in paragraphs:
        candidate = (current + "\n\n" + para) if current else para
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                chunks.append(current.strip())
            if len(para) <= max_chars:
                current = para
            else:
                # Párrafo individual más largo que max_chars: cortar duro.
                for i in range(0, len(para), max_chars):
                    chunks.append(para[i:i + max_chars].strip())
                current = ""
    if current:
        chunks.append(current.strip())
    return [c for c in chunks if c]


def fetch_published_pages(notion_token, database_id):
    resp = requests.post(
        f"https://api.notion.com/v1/databases/{database_id}/query",
        headers={
            "Authorization": f"Bearer {notion_token}",
            "Notion-Version": "2022-06-28",
            "Content-Type": "application/json",
        },
        json={"filter": {"property": "Estado", "select": {"equals": "Publicado"}}},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json().get("results", [])


def fetch_page_plain_text(notion_token, page_id):
    resp = requests.get(
        f"https://api.notion.com/v1/blocks/{page_id}/children?page_size=100",
        headers={"Authorization": f"Bearer {notion_token}", "Notion-Version": "2022-06-28"},
        timeout=30,
    )
    resp.raise_for_status()
    blocks = resp.json().get("results", [])
    parts = []
    for b in blocks:
        block_type = b.get("type")
        rich_text = b.get(block_type, {}).get("rich_text", [])
        text = "".join(t.get("plain_text", "") for t in rich_text)
        if text:
            parts.append(text)
    return "\n\n".join(parts)


def get_embedding(api_url, api_key, model, text):
    resp = requests.post(
        api_url,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": model, "input": text},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["data"][0]["embedding"]


def upsert_vector(supabase_url, service_key, knowledge_id, chunk_index, content, version, embedding):
    resp = requests.post(
        f"{supabase_url}/rest/v1/knowledge_vectors",
        headers={
            "apikey": service_key,
            "Authorization": f"Bearer {service_key}",
            "Content-Type": "application/json",
            "Prefer": "resolution=merge-duplicates",
        },
        json={
            "knowledge_id": knowledge_id,
            "chunk_index": chunk_index,
            "content": content,
            "version": version,
            "embedding": embedding,
            "published": True,
            "deprecated": False,
        },
        timeout=30,
    )
    resp.raise_for_status()


def main():
    required = ["NOTION_API_TOKEN", "NOTION_KNOWLEDGE_DB_ID", "EMBEDDINGS_API_URL",
                "EMBEDDINGS_API_KEY", "EMBEDDINGS_MODEL", "SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"]
    missing = [v for v in required if not os.environ.get(v)]
    if missing:
        sys.exit(f"Faltan variables de entorno: {', '.join(missing)}")
    if requests is None:
        sys.exit("Falta 'requests'. Instala con: pip install requests")

    notion_token = os.environ["NOTION_API_TOKEN"]
    db_id = os.environ["NOTION_KNOWLEDGE_DB_ID"]
    max_chars = int(os.environ.get("CHUNK_MAX_CHARS", "1200"))

    print("Consultando páginas publicadas en Notion...")
    pages = fetch_published_pages(notion_token, db_id)
    print(f"  {len(pages)} páginas publicadas encontradas.")

    total_chunks = 0
    for page in pages:
        props = page.get("properties", {})
        knowledge_id_prop = props.get("Knowledge ID", {}).get("rich_text", [])
        knowledge_id = knowledge_id_prop[0]["plain_text"] if knowledge_id_prop else page["id"]
        version = page.get("last_edited_time")

        text = fetch_page_plain_text(notion_token, page["id"])
        chunks = chunk_text(text, max_chars)
        print(f"  - {knowledge_id}: {len(chunks)} fragmento(s)")

        for idx, chunk in enumerate(chunks):
            embedding = get_embedding(
                os.environ["EMBEDDINGS_API_URL"], os.environ["EMBEDDINGS_API_KEY"],
                os.environ["EMBEDDINGS_MODEL"], chunk,
            )
            upsert_vector(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"],
                          knowledge_id, idx, chunk, version, embedding)
            total_chunks += 1
            time.sleep(0.2)  # margen de rate limit

    print(f"\nListo. {total_chunks} fragmentos indexados en Supabase.")


if __name__ == "__main__":
    main()
