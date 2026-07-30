-- =============================================================================
-- AI Service Desk Enterprise — Esquema de Supabase (pgvector) para RAG
-- =============================================================================
-- Ejecutar en el SQL Editor de tu proyecto Supabase (https://app.supabase.com).
-- Este archivo es idempotente (usa IF NOT EXISTS / CREATE OR REPLACE), se
-- puede correr varias veces sin duplicar objetos.

-- 1) Extensión vectorial
create extension if not exists vector;

-- 2) Tabla de vectores de conocimiento (destino de WF-06, consulta de WF-03)
create table if not exists knowledge_vectors (
    id              bigint generated always as identity primary key,
    knowledge_id    text not null,          -- coincide con Knowledge Articles.Knowledge ID en Airtable
    chunk_index     int not null default 0, -- posición del fragmento dentro del artículo
    content         text not null,          -- texto del fragmento (para citar como fuente)
    version         text,                   -- last_edited_time de Notion, para invalidar versiones viejas
    published       boolean not null default true,
    deprecated      boolean not null default false,
    embedding       vector(1536),           -- ajustar dimensión al modelo de embeddings usado
    created_at      timestamptz not null default now(),
    unique (knowledge_id, chunk_index)
);

-- 3) Índice HNSW para búsqueda semántica eficiente
create index if not exists knowledge_vectors_embedding_idx
    on knowledge_vectors
    using hnsw (embedding vector_cosine_ops);

-- 4) Índice auxiliar para filtrar rápido por vigencia
create index if not exists knowledge_vectors_published_idx
    on knowledge_vectors (published, deprecated);

-- 5) Función RPC que llama WF-03 (HTTP - Buscar Fragmentos en Vector Store)
--    y WF-06 la mantiene alimentada. Devuelve los top-N fragmentos vigentes
--    ordenados por similitud coseno.
create or replace function match_documents(
    query_embedding vector(1536),
    match_count int default 5,
    only_published boolean default true
)
returns table (
    knowledge_id text,
    content text,
    similarity float
)
language sql stable
as $$
    select
        kv.knowledge_id,
        kv.content,
        1 - (kv.embedding <=> query_embedding) as similarity
    from knowledge_vectors kv
    where (not only_published or (kv.published and not kv.deprecated))
    order by kv.embedding <=> query_embedding
    limit match_count;
$$;

-- 6) Row Level Security: bloquear acceso público directo (solo service_role,
--    que es el que usa n8n vía SUPABASE_SERVICE_ROLE_KEY, puede leer/escribir)
alter table knowledge_vectors enable row level security;

drop policy if exists "service_role_full_access" on knowledge_vectors;
create policy "service_role_full_access"
    on knowledge_vectors
    for all
    using (auth.role() = 'service_role')
    with check (auth.role() = 'service_role');

-- =============================================================================
-- Verificación rápida post-instalación (ejecutar manualmente):
--   select count(*) from knowledge_vectors;
--   select * from match_documents(array_fill(0, array[1536])::vector, 3, true);
-- =============================================================================
