-- migrate:up

CREATE EXTENSION IF NOT EXISTS vector;

-- Approved events remain accessible even when embedding generation is unavailable.
ALTER TABLE events ADD COLUMN embedding vector(1536);

-- migrate:down
