-- Postgres 16 + pgvector >= 0.8.7 (0.8.7 fixes CVE-2026-103484).
-- 1024 dims for bge-m3 (Bangla + English). Use 768 for nomic-embed-text.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS chunks(
  id bigserial PRIMARY KEY,
  doc text NOT NULL,
  section text NOT NULL,
  body text NOT NULL,
  data_class text NOT NULL DEFAULT 'Internal',
  embedding vector(1024) NOT NULL);
CREATE INDEX IF NOT EXISTS chunks_hnsw ON chunks USING hnsw (embedding vector_cosine_ops);
