"""
Config module — API keys ও settings load করে।
"""
import os
from dotenv import load_dotenv

# .env ফাইল থেকে environment variables লোড করো
load_dotenv()


class Settings:
    """সম্পূর্ণ app-এর settings এখানে।"""

    # ---- API Keys ----
    PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    # ---- Configuration ----
    PINECONE_INDEX_NAME: str = os.getenv("PINECONE_INDEX_NAME", "zero-ai-books")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")

    # ---- Model Selection (fallback chain) ----
    GEMINI_MODELS = [
        "gemini-3.8-flash",
        "gemini-3.5-flash",
        "gemini-2.5-flash",
        "gemini-flash-latest",
    ]

    # ---- RAG Settings ----
    DEFAULT_TOP_K: int = 5
    DEFAULT_TEMPERATURE: float = 0.2
    MAX_OUTPUT_TOKENS: int = 1024

    # ---- App Info ----
    APP_NAME: str = "Zero AI Backend"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

    def validate(self):
        """Critical keys আছে কি না যাচাই করো।"""
        missing = []
        if not self.PINECONE_API_KEY:
            missing.append("PINECONE_API_KEY")
        if not self.GEMINI_API_KEY:
            missing.append("GEMINI_API_KEY")

        if missing:
            raise ValueError(f"❌ Missing environment variables: {', '.join(missing)}")

        return True


# Singleton instance
settings = Settings()