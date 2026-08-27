"""Initial KnowledgeOS schema.

Revision ID: 0001_initial
"""
from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


STATEMENTS = [
    r"""CREATE EXTENSION IF NOT EXISTS vector""",
    r"""CREATE TABLE users (
      id UUID PRIMARY KEY, email VARCHAR(320) NOT NULL UNIQUE, password_hash VARCHAR(255) NOT NULL,
      display_name VARCHAR(120) NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )""",
    r"""CREATE INDEX ix_users_email ON users(email)""",
    r"""CREATE TABLE collections (
      id UUID PRIMARY KEY, user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      name VARCHAR(120) NOT NULL, description TEXT NOT NULL DEFAULT '', chunk_size INTEGER NOT NULL DEFAULT 900,
      chunk_overlap INTEGER NOT NULL DEFAULT 150, top_k INTEGER NOT NULL DEFAULT 6,
      retrieval_strategy VARCHAR(24) NOT NULL DEFAULT 'hybrid', reranking_enabled BOOLEAN NOT NULL DEFAULT true,
      created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )""",
    r"""CREATE INDEX ix_collections_user_id ON collections(user_id)""",
    r"""CREATE INDEX ix_collections_user_name ON collections(user_id, name)""",
    r"""CREATE TABLE documents (
      id UUID PRIMARY KEY, collection_id UUID NOT NULL REFERENCES collections(id) ON DELETE CASCADE,
      original_name VARCHAR(255) NOT NULL, stored_name VARCHAR(500) NOT NULL UNIQUE, storage_backend VARCHAR(24) NOT NULL DEFAULT 'local',
      content_type VARCHAR(120) NOT NULL, extension VARCHAR(12) NOT NULL, file_size INTEGER NOT NULL,
      status VARCHAR(24) NOT NULL DEFAULT 'queued', page_count INTEGER, chunk_count INTEGER NOT NULL DEFAULT 0,
      error_message TEXT, uploaded_at TIMESTAMPTZ NOT NULL DEFAULT now(), processed_at TIMESTAMPTZ
    )""",
    r"""CREATE INDEX ix_documents_collection_id ON documents(collection_id)""",
    r"""CREATE INDEX ix_documents_status ON documents(status)""",
    r"""CREATE TABLE document_chunks (
      id UUID PRIMARY KEY, document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
      chunk_index INTEGER NOT NULL, page_number INTEGER, content TEXT NOT NULL, content_hash VARCHAR(64) NOT NULL,
      token_estimate INTEGER NOT NULL, metadata_json JSONB NOT NULL DEFAULT '{}'::jsonb, embedding vector(384) NOT NULL
    )""",
    r"""CREATE UNIQUE INDEX ix_chunks_document_position ON document_chunks(document_id, chunk_index)""",
    r"""CREATE INDEX ix_document_chunks_document_id ON document_chunks(document_id)""",
    r"""CREATE INDEX ix_chunks_content_hash ON document_chunks(content_hash)""",
    r"""CREATE INDEX ix_chunks_embedding_hnsw ON document_chunks USING hnsw (embedding vector_cosine_ops)""",
    r"""CREATE INDEX ix_chunks_fts ON document_chunks USING gin (to_tsvector('english', content))""",
    r"""CREATE TABLE conversations (
      id UUID PRIMARY KEY, collection_id UUID NOT NULL REFERENCES collections(id) ON DELETE CASCADE,
      user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE, title VARCHAR(160) NOT NULL DEFAULT 'New conversation',
      created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )""",
    r"""CREATE INDEX ix_conversations_collection_id ON conversations(collection_id)""",
    r"""CREATE INDEX ix_conversations_user_id ON conversations(user_id)""",
    r"""CREATE TABLE messages (
      id UUID PRIMARY KEY, conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
      role VARCHAR(16) NOT NULL, content TEXT NOT NULL, citations JSONB NOT NULL DEFAULT '[]'::jsonb,
      latency_ms INTEGER, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )""",
    r"""CREATE INDEX ix_messages_conversation_id ON messages(conversation_id)""",
    r"""CREATE TABLE retrieval_logs (
      id UUID PRIMARY KEY, user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      collection_id UUID NOT NULL REFERENCES collections(id) ON DELETE CASCADE,
      conversation_id UUID REFERENCES conversations(id) ON DELETE SET NULL, query TEXT NOT NULL,
      rewritten_query TEXT NOT NULL, strategy VARCHAR(24) NOT NULL, top_k INTEGER NOT NULL,
      retrieved_chunk_ids JSONB NOT NULL DEFAULT '[]'::jsonb, relevance_score DOUBLE PRECISION NOT NULL DEFAULT 0,
      latency_ms INTEGER NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )""",
    r"""CREATE INDEX ix_retrieval_logs_user_id ON retrieval_logs(user_id)""",
    r"""CREATE INDEX ix_retrieval_logs_collection_id ON retrieval_logs(collection_id)""",
    r"""CREATE INDEX ix_retrieval_logs_created_at ON retrieval_logs(created_at)""",
    r"""CREATE TABLE evaluation_runs (
      id UUID PRIMARY KEY, user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      collection_id UUID NOT NULL REFERENCES collections(id) ON DELETE CASCADE, query TEXT NOT NULL, answer TEXT NOT NULL,
      retrieval_relevance DOUBLE PRECISION NOT NULL, answer_groundedness DOUBLE PRECISION NOT NULL,
      response_latency_ms INTEGER NOT NULL, retrieved_chunk_count INTEGER NOT NULL,
      details JSONB NOT NULL DEFAULT '{}'::jsonb, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )""",
    r"""CREATE INDEX ix_evaluation_runs_user_id ON evaluation_runs(user_id)""",
    r"""CREATE INDEX ix_evaluation_runs_collection_id ON evaluation_runs(collection_id)""",
    r"""CREATE INDEX ix_evaluation_runs_created_at ON evaluation_runs(created_at)""",
]


def upgrade() -> None:
    for statement in STATEMENTS:
        op.execute(statement)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS evaluation_runs, retrieval_logs, messages, conversations, document_chunks, documents, collections, users CASCADE")
