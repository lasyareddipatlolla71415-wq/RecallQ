
import os

from pathlib import Path
from dotenv import load_dotenv
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from auth import router as auth_router
from chat_routes import router as chat_router
from feedback_routes import router as feedback_router
from ticket_routes import router as ticket_router
from admin_routes import router as admin_router
from memory_routes import router as memory_router
from analytics_routes import router as analytics_router

from init_db import initialize_database
from create_admin import bootstrap_admin


load_dotenv(Path(__file__).resolve().parent / ".env")


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    bootstrap_admin()
    yield


app = FastAPI(
    title="RecallIQ API",
    description="AI Customer Support That Remembers",
    version="1.0.0",
    lifespan=lifespan
)


allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

frontend_urls = os.getenv("FRONTEND_URL", "")

for url in frontend_urls.split(","):
    url = url.strip().rstrip("/")

    if url and url not in allowed_origins:
        allowed_origins.append(url)


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(feedback_router)
app.include_router(ticket_router)
app.include_router(admin_router)
app.include_router(memory_router)
app.include_router(analytics_router)


@app.get("/")
def root():
    return {
        "application": "RecallIQ",
        "tagline": "AI Customer Support That Remembers",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "RecallIQ Backend"
    }
