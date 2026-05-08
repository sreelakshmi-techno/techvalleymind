# main.py

from fastapi import FastAPI
from app.models import chat, lead, action
from app.models import user_preference
from app.routes import admin
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load env
load_dotenv()

# Database
from app.database import Base, engine

# Routes
from app.routes import chat

# Create DB tables
Base.metadata.create_all(bind=engine)

# App
app = FastAPI(
    title="TechValleyMind API",
    description="Backend API for Tessa by Technovalley",
    version="3.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root
@app.get("/")
def root():
    return {
        "message": "TechValleyMind API Running 🚀",
        "assistant": "Tessa by Technovalley",
        "status": "online"
    }

# Health
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "assistant": "Tessa",
        "platform": "TechValleyMind"
    }

# Routes
app.include_router(
    chat.router,
    prefix="/api",
    tags=["Chat"]
)

app.include_router(
    admin.router,
    prefix="/api",
    tags=["Admin"]
)

# Run local
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
