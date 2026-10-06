"""
Health check router — server কাজ করছে কি না দেখার জন্য।
"""
from fastapi import APIRouter
from app.config import settings
from app.models import HealthResponse
from app.services.pinecone_client import pinecone_service
from app.services.gemini_client import gemini_service

# APIRouter তৈরি — পরে main.py-তে include করব
router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Server-এর status check।
    Response: status, app_name, version, vector count, active Gemini model।
    """
    try:
        stats = pinecone_service.stats()
        vector_count = stats.get("total_vector_count", 0)
    except Exception:
        vector_count = 0

    return HealthResponse(
        status="healthy",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        pinecone_vectors=vector_count,
        gemini_model=gemini_service.active_model,
    )