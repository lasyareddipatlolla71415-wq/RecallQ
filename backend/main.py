
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from auth import router as auth_router
from chat_routes import router as chat_router
from feedback_routes import router as feedback_router
from ticket_routes import router as ticket_router
from admin_routes import router as admin_router
from memory_routes import router as memory_router
from analytics_routes import router as analytics_router


app = FastAPI(

    title="RecallQ API",

    description=(
        "AI Customer Support That Remembers"
    ),

    version="1.0.0"
)


# Frontend connection
app.add_middleware(

    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],

    allow_credentials=False,

    allow_methods=["*"],

    allow_headers=["*"]
)


# Register all API routers
app.include_router(auth_router)

app.include_router(chat_router)

app.include_router(feedback_router)

app.include_router(ticket_router)

app.include_router(admin_router)

app.include_router(memory_router)

app.include_router(analytics_router)


# Home endpoint
@app.get("/")
def home():

    return {

        "application": "RecallQ",

        "tagline": (
            "AI Customer Support That Remembers"
        ),

        "version": "1.0.0",

        "status": "running"
    }


# Health endpoint
@app.get("/health")
def health():

    return {

        "status": "healthy",

        "service": "RecallQ Backend"
    }
