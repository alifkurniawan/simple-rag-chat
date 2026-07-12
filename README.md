# Simple RAG Chat

> 🚧 **Status: Work in Progress** — core infrastructure (API, auth, caching, frontend) is functional. The RAG retrieval pipeline (vector store + embeddings) is under active development. See [Roadmap](#roadmap) below.

A full-stack **Retrieval-Augmented Generation (RAG) chat application** that lets users chat with an LLM grounded in a custom knowledge base. Built to explore a production-style architecture for RAG systems: service-layer backend, cached auth, and a decoupled frontend.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)
![Next.js](https://img.shields.io/badge/Next.js-React-black)
![LangChain](https://img.shields.io/badge/LangChain-0.3-1C3C3C)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector--store-orange)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED)
![License](https://img.shields.io/badge/license-MIT-green)

---

## Table of Contents

- [Overview](#overview)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [RAG Pipeline](#rag-pipeline)
- [Prerequisites](#prerequisites)
- [Quick Start (Docker Compose)](#quick-start-docker-compose)
- [Running Locally](#running-locally-without-docker)
- [Environment Variables](#environment-variables)
- [Tests](#tests)
- [Project Structure](#project-structure)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

This repository contains a full-stack RAG chat application built with:

- **FastAPI** (Python) — backend API with a service-layer architecture, Redis caching, Firebase authentication, and JWT-based authorization.
- **LangChain + ChromaDB** — retrieval layer: document ingestion, embedding, and semantic search over a vector store.
- **Next.js** (React) — frontend UI that talks to the FastAPI service.
- **Docker Compose** — orchestrates the API, frontend, and Redis for a one-click development environment.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend framework | FastAPI |
| Frontend framework | Next.js (React) |
| LLM orchestration | LangChain |
| Vector store | ChromaDB |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| Caching | Redis |
| Auth | Firebase Auth + JWT |
| Containerization | Docker Compose |

## Architecture

```
                     ┌──────────────────────┐
                     │   Next.js Frontend   │
                     │  localhost:3000      │
                     └──────────┬───────────┘
                                │ REST / SSE
                                ▼
                     ┌──────────────────────┐
                     │   FastAPI Backend    │
                     │  localhost:8000      │
                     │                      │
                     │  ┌────────────────┐  │
                     │  │  Auth Service  │──┼──▶ Firebase Auth
                     │  ├────────────────┤  │
                     │  │  Cache Layer   │──┼──▶ Redis
                     │  ├────────────────┤  │
                     │  │ Document Svc   │──┼──▶ ChromaDB (vector store)
                     │  └────────────────┘  │
                     └──────────┬───────────┘
                                │
                                ▼
                     ┌──────────────────────┐
                     │   LLM Provider       │
                     │ (Gemini via LangChain)│
                     └──────────────────────┘
```

## RAG Pipeline

The retrieval pipeline follows the standard RAG pattern:

1. **Ingestion** — documents (PDF/text) are uploaded and split into chunks.
2. **Embedding** — each chunk is embedded using `sentence-transformers/all-MiniLM-L6-v2` via LangChain's `HuggingFaceEmbeddings`.
3. **Storage** — embeddings are persisted in a ChromaDB collection.
4. **Retrieval** — on each user query, the query is embedded and the top-k most similar chunks are retrieved via cosine similarity.
5. **Generation** — retrieved chunks are injected as context into the prompt sent to the LLM, which generates a grounded response.

> ⚠️ Chunking strategy, top-k value, and reranking are still being tuned — see [Roadmap](#roadmap).

## Prerequisites

- Docker & Docker Compose (>= 2.0)
- (Optional) Python 3.10+ and Node 20+ if you want to run the services without containers.

## Quick Start (Docker Compose)

```bash
# Clone the repository
git clone https://github.com/alifkurniawan/simple-rag-chat.git
cd simple-rag-chat

# Copy the example env files and edit any secrets you need
cp .env.example .env
cp api/.env.example api/.env
# (adjust JWT secret, Redis password, Firebase credentials, etc.)

# Build and start all services in the background
docker compose up --build -d
```

Services will be available at:

- **Frontend** — http://localhost:3000
- **Backend API** — http://localhost:8000 (Swagger UI at `/docs`)
- **Redis** — internal only (no host port exposed)

### Stopping the stack

```bash
docker compose down       # stop containers, remove network
docker compose down -v    # also delete persisted Redis data
```

## Running Locally (without Docker)

```bash
# Backend (API)
cd api
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Frontend (FE)
cd ../fe
yarn install   # or npm install
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000 yarn dev
```

> Make sure the same environment variables are present in the `.env` files used by each service.

## Environment Variables

### Root `.env` (Docker Compose level)

```env
COMPOSE_PROJECT_NAME=simple-chat-rag
```

### `api/.env`

```env
APP_NAME=simple-chat-rag-api
APP_ENV=development
APP_DEBUG=true
APP_HOST=0.0.0.0
APP_PORT=8000

JWT_SECRET_KEY=your-super-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60

REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=your-redis-password

FIREBASE_CREDENTIALS_PATH=/app/secrets/firebase-service-account.json

EMBEDDING_MODEL_NAME=all-MiniLM-L6-v2
```

### `fe/.env.local`

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
# (add any Firebase config variables you need for the UI)
```

## Tests

```bash
# API tests
cd api
pytest

# FE tests
cd ../fe
yarn test
```

## Project Structure

```
.
├── api/                # FastAPI backend
│   ├── app/            # core, config, routers, services, models, schemas
│   └── Dockerfile
├── fe/                 # Next.js frontend
│   ├── app/            # pages, components, hooks
│   └── Dockerfile
├── docker-compose.yml  # orchestrates api, fe, and redis
├── .env                # compose-level env file
└── README.md
```

## Roadmap

- [ ] Finalize document ingestion endpoint (PDF/text upload → chunk → embed → store)
- [ ] Configurable chunking strategy (size/overlap)
- [ ] Retrieval evaluation set (sample Q&A pairs to measure relevance)
- [ ] Optional reranking step
- [ ] Streaming responses via SSE end-to-end
- [ ] Frontend test suite

## Contributing

Feel free to open issues or submit pull requests. Please:

- Follow the existing **service-layer** pattern for new API features.
- Add unit or integration tests for any new functionality.
- Update the relevant README sections when you change deployment steps.

## License

This project is licensed under the MIT License.
