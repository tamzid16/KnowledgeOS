<div align="center">

# KnowledgeOS

### AI Knowledge Workspace for grounded document search and RAG chat

I built **KnowledgeOS** as a full-stack, local-first AI workspace that turns PDF, DOCX, TXT, and Markdown files into searchable knowledge collections. It combines document ingestion, embeddings, pgvector retrieval, hybrid search, reranking, streaming chat, source citations, and RAG evaluation in one production-oriented project.

The core application can run without a paid model API.

[![License: MIT](https://img.shields.io/badge/License-MIT-18181b.svg)](LICENSE)
[![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs)](apps/web)
[![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)](apps/web)
[![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688?logo=fastapi&logoColor=white)](apps/api)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-pgvector-4169E1?logo=postgresql&logoColor=white)](apps/api/schema.sql)
[![Local AI](https://img.shields.io/badge/AI-local--first-52525b)](#local-ai-and-ollama)

[Features](#what-i-built) · [Screenshots](#product-preview) · [Architecture](#architecture) · [Quick Start](#quick-start) · [RAG Pipeline](#rag-pipeline) · [API](#api-overview)

</div>

---

## Why I built this

A lot of RAG demos stop at a text box connected to an LLM. I wanted to build the parts that make a document intelligence product feel like an actual system: ingestion, parsing, chunking, retrieval, permissions, citations, streaming, evaluation, configuration, storage, and deployment boundaries.

I deliberately kept the important retrieval logic visible instead of hiding it behind a large orchestration framework. The goal was to make the repository useful as both a working product and a clear demonstration of how I approach full-stack AI engineering.

## Product preview

![KnowledgeOS landing page](docs/screenshots/landing.png)

| Workspace dashboard | Grounded chat |
|---|---|
| ![KnowledgeOS dashboard](docs/screenshots/dashboard.png) | ![KnowledgeOS grounded chat](docs/screenshots/chat.png) |

| Semantic search | RAG evaluation |
|---|---|
| ![KnowledgeOS semantic search](docs/screenshots/search.png) | ![KnowledgeOS RAG evaluation](docs/screenshots/evaluation.png) |

> The images above are browser-rendered product previews based on the repository's actual interface design and bundled demo state. They contain only synthetic demo content.

## What I built

### Knowledge collections

I made collections the main isolation boundary for knowledge. Each collection can be created, renamed, described, configured, and deleted independently.

Each collection also owns its RAG settings:

- chunk size
- chunk overlap
- top-k
- retrieval strategy
- reranking on/off

### Document ingestion

KnowledgeOS accepts:

- PDF (`.pdf`)
- Microsoft Word (`.docx`)
- plain text (`.txt`)
- Markdown (`.md`, `.markdown`)

I implemented file validation, upload-size limits, safe storage keys, processing states, ownership checks, and background ingestion. PDF chunks retain page attribution so answers can point back to the relevant page.

Document processing follows this path:

```text
Upload
  ↓
Validate
  ↓
Parse
  ↓
Chunk
  ↓
Embed locally
  ↓
Store in PostgreSQL + pgvector
  ↓
Ready for search and chat
```

### Retrieval

The retrieval layer supports more than a single vector query. I implemented:

- normalized semantic embeddings
- pgvector cosine similarity
- PostgreSQL full-text search
- semantic + lexical hybrid retrieval
- deterministic score fusion
- duplicate-content suppression
- optional cross-encoder reranking
- metadata/document filtering
- lightweight follow-up query rewriting
- neighboring-chunk context expansion
- configurable top-k

### Grounded chat

The chat workspace includes:

- multiple conversations per collection
- conversation rename and delete
- streamed answers
- Markdown rendering
- fenced code blocks
- conversation history
- copy answer
- regenerate answer
- loading/error states
- numbered source references such as `[1]`, `[2]`
- clickable citations with retrieved excerpts
- page/chunk-level source attribution

A generated answer can cite evidence like:

```text
[1] rag-survey.pdf — Page 14
[2] retrieval-evaluation.md — Chunk 8
```

The UI lets the user inspect the evidence behind those citations instead of treating retrieval as an invisible step.

### Semantic search

I also built a search experience separate from chat so retrieval can be inspected without generation getting in the way.

Search results show:

- source document
- page or chunk position
- retrieval score
- retrieved excerpt
- end-to-end latency
- rewritten query when applicable
- source inspection

### RAG evaluation

Each generated answer can record free, transparent diagnostics:

- retrieval relevance
- answer groundedness
- response latency
- retrieved chunk count

I intentionally used heuristic/open-source evaluation for the default path instead of requiring a paid evaluator model. These scores are diagnostics, not claims of perfect factual correctness.

### Authentication and isolation

I implemented:

- signup
- login
- logout
- protected workspace routes
- Argon2 password hashing
- JWT-backed sessions
- HttpOnly browser cookies
- bearer-token support for API clients
- per-user ownership checks
- authorization on collections, documents, conversations, and source chunks

## Engineering highlights

| Area | What I implemented |
|---|---|
| Full stack | Next.js frontend + FastAPI backend |
| RAG | chunking, embeddings, retrieval, reranking, grounded generation |
| Vector search | PostgreSQL + pgvector HNSW index |
| Hybrid search | semantic vectors + PostgreSQL full-text ranking |
| Local AI | sentence-transformers embeddings and optional Ollama |
| Citations | document + page/chunk attribution with source inspection |
| Evaluation | relevance, groundedness, latency, retrieved-chunk metrics |
| Security | HttpOnly auth, ownership checks, file validation, safe errors |
| Storage | local filesystem or private Supabase Storage |
| DX | Docker Compose, Alembic, seed data, tests, lint/type configs, CI |

## Architecture

I separated the web application, API, data layer, ingestion pipeline, retrieval logic, and generation layer so each part can evolve independently.

```mermaid
flowchart LR
    U[Browser] --> W[Next.js Web App]
    W -->|same-origin /backend proxy| A[FastAPI API]

    A --> AUTH[Authentication + authorization]
    A --> PG[(PostgreSQL + pgvector)]
    A --> ST[(Local or Supabase Storage)]

    A --> ING[Document ingestion]
    ING --> PARSE[PDF / DOCX / TXT / Markdown parser]
    PARSE --> CHUNK[Structure-aware chunking]
    CHUNK --> EMB[Sentence-transformers embeddings]
    EMB --> PG

    A --> R[Retrieval service]
    R --> VEC[Vector similarity]
    R --> FTS[PostgreSQL full-text search]
    VEC --> FUSE[Candidate fusion + deduplication]
    FTS --> FUSE
    FUSE --> RR[Optional cross-encoder reranking]
    RR --> CTX[Neighbor context expansion]
    CTX --> GEN[Ollama / external LLM / extractive fallback]
    GEN --> A
```

## RAG pipeline

```mermaid
sequenceDiagram
    participant User
    participant API as FastAPI
    participant DB as PostgreSQL/pgvector
    participant RR as Reranker
    participant LLM as Generator

    User->>API: Ask a question
    API->>API: Rewrite follow-up query when useful
    API->>DB: Vector top-N candidates
    API->>DB: Full-text top-N candidates in hybrid mode
    API->>API: Fuse and deduplicate candidates
    API->>RR: Cross-encoder rerank when enabled
    API->>DB: Load neighboring context chunks
    API->>LLM: Question + numbered grounded context
    LLM-->>User: Stream answer tokens
    API->>DB: Save answer, citations, retrieval log, evaluation metrics
```

### Why I kept retrieval explicit

I did not add LangChain or LlamaIndex just to make the dependency list look more "AI." For this project, direct SQLAlchemy/pgvector retrieval makes the system easier to inspect: vector distance, full-text ranking, fusion, deduplication, reranking, and context expansion are visible in the codebase.

That also makes it easier to replace individual retrieval strategies without rewriting the entire application.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | Next.js App Router, React, TypeScript |
| UI | Tailwind CSS, shadcn/ui-compatible Radix primitives, Lucide |
| API | FastAPI, Pydantic |
| ORM / migrations | SQLAlchemy 2, Alembic |
| Database | PostgreSQL |
| Vector database | pgvector with HNSW cosine index |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` by default |
| Reranking | `cross-encoder/ms-marco-MiniLM-L-6-v2` by default |
| Parsing | pypdf, python-docx, UTF-8 text/Markdown parser |
| Local generation | Ollama-compatible `/api/generate` |
| Optional hosted generation | OpenAI-compatible chat-completions endpoint |
| File storage | local filesystem or private Supabase Storage |
| Testing | pytest, FastAPI TestClient |
| Quality | Ruff, mypy config, ESLint, TypeScript strict mode |
| DevOps | Docker Compose, GitHub Actions |

## Repository structure

```text
knowledgeos/
├── apps/
│   ├── api/
│   │   ├── alembic/                 # database migrations
│   │   ├── app/
│   │   │   ├── core/                # security + logging
│   │   │   ├── routers/             # FastAPI endpoints
│   │   │   ├── services/            # ingestion, RAG, storage, evaluation
│   │   │   ├── config.py
│   │   │   ├── db.py
│   │   │   ├── dependencies.py
│   │   │   ├── models.py
│   │   │   ├── repositories.py
│   │   │   ├── schemas.py
│   │   │   └── main.py
│   │   ├── demo/                    # bundled demo documents
│   │   ├── scripts/seed_demo.py
│   │   ├── tests/
│   │   ├── Dockerfile
│   │   ├── pyproject.toml
│   │   └── schema.sql
│   └── web/
│       ├── app/                      # landing/auth/workspace routes
│       ├── components/               # app shell + reusable UI
│       ├── lib/                      # typed API client/contracts
│       ├── components.json
│       ├── Dockerfile
│       └── package.json
├── demo/                             # sample source documents
├── docs/screenshots/                 # product preview images
├── scripts/
├── .github/workflows/ci.yml
├── docker-compose.yml
├── .env.example
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Quick start

The easiest way to run the whole project locally is Docker Compose.

### Requirements

- Docker + Docker Compose
- around 4 GB of free RAM recommended for the API and local ML models
- internet access the first time sentence-transformers models are downloaded

### 1. Clone and configure

```bash
git clone <your-repository-url>
cd knowledgeos
cp .env.example .env
```

Before exposing the application outside localhost, replace the development `SECRET_KEY` with a strong random value.

### 2. Start the stack

```bash
docker compose up --build
```

The API container applies Alembic migrations automatically before starting.

Open:

- Web application: `http://localhost:3000`
- FastAPI Swagger docs: `http://localhost:8000/docs`
- API health check: `http://localhost:8000/health`

The first ingestion can take longer because the embedding model may need to be downloaded. The first reranked query may also download the cross-encoder model.

### 3. Seed the demo workspace

In another terminal:

```bash
docker compose exec api python scripts/seed_demo.py
```

The seed script creates synthetic local demo data so the repository can be explored without using personal documents.

<details>
<summary><strong>Manual development setup</strong></summary>

### PostgreSQL

```bash
docker compose up -d postgres
```

### FastAPI backend

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e '.[dev]'
cp ../../.env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Next.js frontend

In another terminal:

```bash
cd apps/web
npm install
```

For direct API access during frontend development, create `apps/web/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_API_DOCS_URL=http://localhost:8000/docs
```

Then:

```bash
npm run dev
```

For same-origin proxying instead:

```env
NEXT_PUBLIC_API_URL=/backend
NEXT_PUBLIC_API_DOCS_URL=/api-docs
API_PROXY_TARGET=http://localhost:8000
```

I recommend the same-origin proxy for hosted browser deployments because the HttpOnly session cookie stays attached to the frontend origin.

</details>

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `ENVIRONMENT` | `development` | controls production-safe error/cookie behavior |
| `SECRET_KEY` | development placeholder | signs JWT session tokens |
| `DATABASE_URL` | local PostgreSQL | async SQLAlchemy connection URL |
| `CORS_ORIGINS` | `http://localhost:3000` | permitted direct-API browser origins |
| `UPLOAD_DIR` | `data/uploads` | local document storage path |
| `MAX_UPLOAD_MB` | `20` | per-file upload limit |
| `STORAGE_BACKEND` | `local` | `local` or `supabase` |
| `SUPABASE_URL` | empty | Supabase project URL for storage mode |
| `SUPABASE_SECRET_KEY` | empty | preferred server-only storage credential |
| `SUPABASE_SERVICE_ROLE_KEY` | empty | legacy service-role fallback |
| `SUPABASE_STORAGE_BUCKET` | `knowledgeos-documents` | private storage bucket |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | local embedding model |
| `EMBEDDING_DIMENSION` | `384` | current vector dimension |
| `RERANKER_MODEL` | `cross-encoder/ms-marco-MiniLM-L-6-v2` | optional reranker |
| `OLLAMA_ENABLED` | `false` | enables Ollama generation |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server |
| `OLLAMA_MODEL` | `llama3.2:3b` | default local generation model |
| `EXTERNAL_LLM_BASE_URL` | empty | optional OpenAI-compatible endpoint |
| `EXTERNAL_LLM_API_KEY` | empty | optional provider key |
| `EXTERNAL_LLM_MODEL` | empty | optional provider model |
| `NEXT_PUBLIC_API_URL` | `/backend` | browser API base path |
| `NEXT_PUBLIC_API_DOCS_URL` | `/api-docs` | browser docs path |
| `API_PROXY_TARGET` | local API | server-side Next.js rewrite target |

I never expose server credentials through `NEXT_PUBLIC_*` variables.

## Database

Alembic is the migration source of truth.

```bash
cd apps/api
alembic upgrade head
```

The initial migration creates:

- `users`
- `collections`
- `documents`
- `document_chunks`
- `conversations`
- `messages`
- `retrieval_logs`
- `evaluation_runs`

It also enables pgvector, creates an HNSW cosine index for chunk embeddings, and creates a GIN full-text index for lexical retrieval.

A readable reference schema lives at [`apps/api/schema.sql`](apps/api/schema.sql).

### Using Supabase PostgreSQL

1. Create a Supabase project.
2. Copy its PostgreSQL connection string.
3. Use SQLAlchemy's async PostgreSQL format where required: `postgresql+asyncpg://...`.
4. Set `DATABASE_URL`.
5. Run `alembic upgrade head`.

The migration executes `CREATE EXTENSION IF NOT EXISTS vector`.

### Optional Supabase Storage

Local filesystem storage is the default. For a stateless hosted API, I also added optional private Supabase Storage support.

1. Create a private bucket named `knowledgeos-documents`, or change the environment variable.
2. Set `STORAGE_BACKEND=supabase`.
3. Set the server-only Supabase URL and secret key.
4. Keep every server credential out of frontend environment variables.

Source documents are still served through authorized backend routes rather than being exposed as public object URLs.

## Local AI and Ollama

Embeddings and reranking use open-source models. Ollama is optional.

### Native Ollama

```bash
ollama pull llama3.2:3b
ollama serve
```

Then set:

```env
OLLAMA_ENABLED=true
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
```

### Docker Compose Ollama profile

```bash
docker compose --profile ollama up --build
```

Pull the model inside the container:

```bash
docker compose exec ollama ollama pull llama3.2:3b
```

Then enable Ollama in `.env` and restart the API.

### No LLM server available?

The application still has a zero-cost extractive grounded fallback. It selects query-relevant sentences from the retrieved evidence and keeps numbered source attribution.

That fallback is intentionally less fluent than a generative LLM, but it keeps the product functional without requiring a paid API or a local model server.

## API overview

All application routes are under `/api/v1`.

| Area | Endpoints |
|---|---|
| Authentication | `POST /auth/signup`, `POST /auth/login`, `POST /auth/logout`, `GET /auth/me` |
| Collections | list/create/get/update/delete `/collections` |
| Documents | upload/list/get/open/delete + `GET /documents/chunks/{chunk_id}` |
| Conversations | list/create/get/rename/delete `/conversations` |
| Chat | `POST /chat/{conversation_id}/stream` + regenerate endpoint |
| Search | `POST /search` |
| Dashboard | `GET /dashboard/stats` |
| Evaluation | runs + summary under `/evaluation/{collection_id}` |

FastAPI exposes interactive OpenAPI documentation at `/docs`.

## Security decisions

I treated security as part of the application architecture instead of an afterthought.

The repository includes:

- Argon2 password hashing through `pwdlib`
- server-signed JWT access tokens
- HttpOnly browser session cookies
- `Secure` cookies outside development
- `SameSite=Lax`
- bearer-token API support
- ownership checks on all user-scoped resources
- generated document storage keys
- safe filename handling
- extension and content-type validation
- upload-size limits
- PDF signature checks
- DOCX package checks
- obvious binary-text mismatch rejection
- private object storage mode
- generic production error responses
- environment-based secrets
- startup rejection of unsafe production JWT configuration

For a high-risk production environment I would additionally add request rate limiting, malware scanning, a durable audit log, managed secrets, and CSRF protections appropriate to the final cookie/site architecture.

## Tests and quality checks

### Backend

```bash
cd apps/api
ruff check app tests
pytest
```

The test suite covers important retrieval/chunking utilities, duplicate suppression, heuristic evaluation, file validation, filename sanitization, health behavior, and protected API access.

### Frontend

```bash
cd apps/web
npm run typecheck
npm run lint
npm run build
```

The repository also includes GitHub Actions CI configuration.

## Running for $0

I designed the default path so the core system does not require a paid API:

```text
Next.js
  +
FastAPI
  +
PostgreSQL / pgvector
  +
sentence-transformers
  +
extractive fallback or local Ollama
```

For cloud demos, free tiers can be used where their current quotas are sufficient. The repository is not coupled to one hosting vendor.

A practical deployment split is:

- frontend on a serverless/web hosting provider
- FastAPI on a container/web-service provider
- PostgreSQL + pgvector on Supabase or another PostgreSQL host
- private object storage for uploaded files

Free-tier limits change, and small instances can be memory constrained by PyTorch/reranking models. For a lightweight public demo I would disable reranking if necessary and measure actual memory use before depending on a specific free plan.

### Hosted frontend proxy

```env
NEXT_PUBLIC_API_URL=/backend
NEXT_PUBLIC_API_DOCS_URL=/api-docs
API_PROXY_TARGET=https://your-api-host.example
```

### Hosted API minimum configuration

```env
ENVIRONMENT=production
SECRET_KEY=<strong-random-value>
DATABASE_URL=<postgresql-async-url>
CORS_ORIGINS=https://your-frontend.example
STORAGE_BACKEND=supabase
SUPABASE_URL=<project-url>
SUPABASE_SECRET_KEY=<server-only-secret>
```

Run migrations before the API starts:

```bash
alembic upgrade head
```

Then start FastAPI:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

## Design choices I made

<details>
<summary><strong>Why PostgreSQL + pgvector?</strong></summary>

I wanted relational application data, authentication relationships, retrieval logs, evaluation history, full-text search, and vector search to live in one understandable data system. pgvector makes that possible without adding a separate vector database just for the sake of architecture complexity.

</details>

<details>
<summary><strong>Why hybrid retrieval?</strong></summary>

Dense embeddings are strong for semantic similarity, while lexical search can recover exact terminology, names, identifiers, and phrases. Combining them gives the system two complementary retrieval signals.

</details>

<details>
<summary><strong>Why optional reranking?</strong></summary>

A cross-encoder can improve final candidate ordering, but it adds latency and memory usage. I made it configurable so retrieval quality and runtime cost can be compared rather than hard-coding one tradeoff.

</details>

<details>
<summary><strong>Why persist evaluation runs?</strong></summary>

RAG tuning is difficult if every test disappears after the response is rendered. Persisting query, retrieval, latency, and heuristic quality signals makes collection settings easier to compare over time.

</details>

## Current limitations

I consider these the main areas I would improve next:

- chunk size is character-based rather than tokenizer-specific
- scanned PDFs need an OCR pipeline
- DOCX files do not have stable page numbers without a renderer
- ingestion uses FastAPI background tasks rather than a durable worker queue
- the current vector schema is fixed at 384 dimensions
- heuristic evaluation is diagnostic rather than expert judgment
- hybrid fusion uses deterministic weighting instead of learned fusion
- large-scale object storage would benefit from streaming transfers and retry policies

## Roadmap

- OCR for scanned documents
- durable ingestion workers with Taskiq/Arq/Celery
- presigned object-storage uploads
- reciprocal-rank fusion
- configurable retrieval weights
- MMR diversity selection
- token-aware chunking
- saved semantic searches
- offline retrieval benchmarks: recall@k, MRR, nDCG
- evaluation datasets with expected answers and expected sources
- document summaries and collection-level ontology extraction
- team workspaces and RBAC
- SSO providers
- OpenTelemetry traces
- Prometheus metrics

## Contributing

I welcome focused improvements and bug fixes. See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the repository workflow.

For changes that affect retrieval, document processing, authorization, or API contracts, please include tests with the change.

## License

Released under the [MIT License](LICENSE).

---

<div align="center">

**KnowledgeOS** — built to make RAG inspectable, local-first, and useful beyond a chat demo.

</div>
