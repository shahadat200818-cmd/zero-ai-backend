"""
Zero AI Backend — FastAPI application entry point।
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import health, chat


# ============================================
# LIFESPAN — Startup & Shutdown
# ============================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup-এ model গুলো load করি যাতে প্রথম request-এ দেরি না হয়।
    """
    print("\n" + "=" * 60)
    print(f"🚀 Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    print("=" * 60)

    # Settings validate
    settings.validate()
    print("✅ Settings validated")

    # Services load
    from app.services.embedder import embedder_service
    from app.services.pinecone_client import pinecone_service
    from app.services.gemini_client import gemini_service

    print("\n📦 Loading services...")
    embedder_service.load()
    pinecone_service.connect()
    gemini_service.connect()

    print("\n" + "=" * 60)
    print("✅ SERVER READY")
    print("=" * 60 + "\n")

    yield  # Server এখানে চলবে

    # Shutdown
    print("\n👋 Shutting down server...")


# ============================================
# FASTAPI APP
# ============================================
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="বাংলা বই-ভিত্তিক AI সহকারীর backend API",
    lifespan=lifespan,
)


# ============================================
# CORS MIDDLEWARE
# ============================================
# Flutter app থেকে request আসতে দেবে
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Production-এ নির্দিষ্ট domain দিতে হবে
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================
# ROUTERS
# ============================================
app.include_router(health.router)
app.include_router(chat.router)


# ============================================
# ROOT ENDPOINT
# ============================================
@app.get("/")
async def root():
    """Root endpoint — server live কি না।"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }