# Secure RAG API

A retrieval-augmented generation API demonstrating secure
document retrieval in a multi-tenant environment.

## Features

- API key authentication
- Tenant isolation
- Document-level authorization
- Permission-aware vector retrieval
- Email redaction
- Audit logging
- Automated security tests

## Technologies

Python, FastAPI, OpenAI API, PostgreSQL, pgvector,
Docker Compose, pytest.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Configure unique user API keys and an OpenAI API key in `.env`.

```bash
docker compose up -d
docker compose exec -T db psql -U rag -d rag < schema.sql
uvicorn main:app --reload
```

API documentation: http://localhost:8000/docs

## Testing

```bash
docker compose exec db createdb -U rag rag_test
docker compose exec -T db psql -U rag -d rag_test < schema.sql
python -m pytest -v
```

## Security Model

Tenant and user identities are derived from authenticated
credentials. SQL queries enforce tenant and document ownership
before retrieved documents are supplied to the language model.

This is an educational project. Production deployments would
require enterprise identity management, stronger data-loss
prevention, TLS, and database-level access controls.
