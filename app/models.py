"""
Pydantic models — API request ও response এর structure define করে।
FastAPI স্বয়ংক্রিয়ভাবে validation করে।
"""
from pydantic import BaseModel, Field
from typing import List, Optional


# ============================================
# REQUEST MODELS (client → server)
# ============================================

class ChatRequest(BaseModel):
    """ইউজার যখন প্রশ্ন পাঠাবে।"""
    question: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="ইউজারের প্রশ্ন (বাংলায়)",
    )

    class_namespace: Optional[str] = Field(
        default=None,
        description="কোন শ্রেণির বই থেকে খুঁজবে (class_06, class_07, class_08, class_09_10)",
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10,
        description="কতটি relevant chunk আনবে",
    )

    user_id: Optional[str] = Field(
        default=None,
        description="Firebase user ID (ভবিষ্যতে auth-এর জন্য)",
    )


# ============================================
# RESPONSE MODELS (server → client)
# ============================================

class SourceInfo(BaseModel):
    """একটি সোর্স chunk-এর তথ্য।"""
    book_id: str
    page: int
    score: float
    text_preview: str


class ChatResponse(BaseModel):
    """AI-এর সম্পূর্ণ উত্তর।"""
    answer: str
    sources: List[SourceInfo] = []
    retrieved_chunks: int = 0
    time_seconds: float = 0.0
    model_used: Optional[str] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check-এর জন্য।"""
    status: str
    app_name: str
    version: str
    pinecone_vectors: int
    gemini_model: str