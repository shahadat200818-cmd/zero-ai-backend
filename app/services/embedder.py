"""
Embedder — BGE-M3 মডেল দিয়ে text-কে vector-এ রূপান্তর করে।
সম্পূর্ণ app-এ একটি মাত্র instance থাকবে (singleton)।
"""
import torch
from langchain_huggingface import HuggingFaceEmbeddings
from app.config import settings


class EmbedderService:
    """Text → Vector conversion এর জন্য service।"""

    _instance = None
    _embedder = None

    def __new__(cls):
        # Singleton pattern — শুধু একটি instance তৈরি হবে
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load(self):
        """Model লোড করো (startup-এ একবার)।"""
        if self._embedder is None:
            # GPU থাকলে GPU, নাহলে CPU
            device = "cuda" if torch.cuda.is_available() else "cpu"
            print(f"🧠 Loading BGE-M3 on {device}...")

            self._embedder = HuggingFaceEmbeddings(
                model_name=settings.EMBEDDING_MODEL,
                model_kwargs={"device": device},
                encode_kwargs={
                    "normalize_embeddings": True,
                    "batch_size": 8,
                },
            )
            print(f"✅ BGE-M3 loaded on {device}")

        return self._embedder

    def embed_query(self, text: str) -> list:
        """একটি query-কে vector-এ রূপান্তর করো।"""
        if self._embedder is None:
            self.load()

        vector = self._embedder.embed_query(text)
        return vector


# Singleton instance — app জুড়ে একটাই
embedder_service = EmbedderService()