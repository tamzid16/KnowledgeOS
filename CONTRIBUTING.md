# Contributing to KnowledgeOS

Thanks for improving KnowledgeOS. Keep changes focused, typed, tested, and compatible with the no-paid-API core experience.

## Development workflow

1. Fork or branch from `main`.
2. Copy `.env.example` to `.env` and start PostgreSQL/pgvector.
3. Run backend migrations with `alembic upgrade head`.
4. Run the API and web app locally.
5. Before opening a PR, run `pytest`, `ruff check app tests`, `npm run typecheck`, `npm run lint`, and `npm run build`.
6. Include tests for behavior changes, especially retrieval, authorization, parsing, and API contracts.

## Pull requests

Describe the user-visible change, architecture impact, test coverage, and any migration or environment-variable changes. Do not commit credentials, model weights, uploaded user documents, generated build output, or `.env` files.

## Code style

Python follows Ruff and type-annotated FastAPI/SQLAlchemy conventions. TypeScript is strict. UI changes should preserve keyboard access, responsive behavior, dark mode, loading/error states, and the restrained visual system.

## Security issues

Do not open a public issue for a suspected vulnerability involving authentication, data isolation, file handling, or secret exposure. Use the repository owner's private security contact once one is configured.
