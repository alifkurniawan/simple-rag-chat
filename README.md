# Simple Chat RAG

## Overview
This repository contains a **full‑stack RAG (Retrieval‑Augmented Generation) chat** application built with:

- **FastAPI** (Python) – the backend API, structured with a service‑layer architecture, Redis caching, Firebase authentication and JWT‑based authorisation.
- **Next.js** (React) – the front‑end UI that talks to the FastAPI service.
- **Docker Compose** – orchestrates the API, the FE and a Redis instance for a one‑click, end‑to‑end development environment.

The project is ready for local development, testing and production deployment.

---

## Architecture Diagram
```
┌─────────────────────┐      ┌─────────────────────┐
│   Next.js (FE)      │      │   FastAPI (API)      │
│  http://localhost:│◀─────▶│  http://api:8000    │
│       3000)         │   │   ├─ Redis cache   │
└─────────────────────┘      │   └─ Firebase Auth │
                               └─────────────────────┘
```
---

## Prerequisites
- Docker & Docker Compose (>= 2.0)
- (Optional) Python 3.10+ and Node 20+ if you want to run the services without containers.

---

## Quick start with Docker Compose
```bash
# Clone the repository (if you haven't already)
git clone https://github.com/alifkurniawan/simple-rag-chat.git
cd simple-rag-chat

# Copy the example env files and edit any secrets you need
cp .env.example .env
cp api/.env.example api/.env
# (adjust JWT secret, Redis password, Firebase credentials, etc.)

# Build and start all services in the background
docker compose up --build -d
```
The services will be available at:
- **Frontend** – <http://localhost:3000>
- **Backend API** – <http://localhost:8000> (Swagger UI at <http://localhost:8000/docs>)
- **Redis** – internal only (no host port exposed)

---

## Stopping the stack
```bash
docker compose down   # stops containers and removes the network
```
If you also want to delete persisted Redis data:
```bash
docker compose down -v
```
---

## Running locally (without Docker)
```bash
# Backend (API)
cd api
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Frontend (FE)
cd ../fe
yarn install   # or `npm install`
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000 yarn dev
```
Make sure the same environment variables are present in the `.env` files used by each service.
---

## Tests
Both the API and the FE have test suites.
```bash
# API tests (run inside the API container or your venv)
cd api
pytest

# FE tests (if you add them later) – typical Jest command
cd ../fe
yarn test
```
---

## Environment variables
### Root `.env` (used by Docker Compose)
```
# Docker‑compose level variables (optional)
COMPOSE_PROJECT_NAME=simple-chat-rag
```
### API `.env`
```
APP_NAME=simple-chat-rag-api
APP_ENV=development
APP_DEBUG=true
APP_HOST=0.0.0.0
APP_PORT=8000

JWT_SECRET_KEY=your‑super‑secret‑key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60

REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=your‑redis‑password

FIREBASE_CREDENTIALS_PATH=/app/secrets/firebase-service-account.json
```
### FE `.env.local`
```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
# (add any Firebase config variables you need for the UI)
```
---

## Project structure
```
.
├── api/                # FastAPI backend
│   ├── app/            # core, config, routers, services, models, schemas
│   └── Dockerfile
├── fe/                 # Next.js frontend
│   ├── app/            # pages, components, hooks
│   └── Dockerfile
├── docker-compose.yml  # orchestrates api, fe and redis
├── .env                # compose‑level env file
└── README.md           # you are reading it!
```
---

## Contributing
Feel free to open issues or submit pull requests. Please keep the following in mind:
- Follow the existing **service‑layer** pattern for new API features.
- Add unit or integration tests for any new functionality.
- Update the appropriate `README` sections when you change deployment steps.
---

## License
This project is licensed under the MIT License.
