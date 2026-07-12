"""
FastAPI application entry point.
- Import and register all routers.
- Run startup/shutdown events (init Redis, init Firebase).
"""
from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from app.config.settings import settings
from app.core.redis import redis_client
from app.core.firebase import init_firebase
from app.core.chroma import chroma_client
from app.router import auth as auth_router
from app.router import user as user_router
from app.router import prompt as prompt_router
from app.router import document as document_router
from app.router import chat as chat_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_firebase()
    await redis_client.connect()
    chroma_client.connect()
    yield
    # Shutdown
    await redis_client.disconnect()


app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.APP_DEBUG,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allow_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_router.router, prefix="/auth", tags=["Authentication"])
app.include_router(user_router.router, prefix="/users", tags=["Users"])
app.include_router(prompt_router.router, prefix="/prompt", tags=["Prompt"])
app.include_router(document_router.router, prefix="/rag-documents", tags=["Documents"])
app.include_router(chat_router.router, prefix="/chats", tags=["Chat"])


@app.get("/health")
async def health_check():
    return {"status": "ok"}
