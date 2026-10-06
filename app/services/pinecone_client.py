"""
Pinecone client — vector search এর জন্য service।
"""
from pinecone import Pinecone
from typing import List, Dict, Any
from app.config import settings


class PineconeService:
    """Pinecone vector database-এর wrapper।"""

    _instance = None
    _client = None
    _index = None

    def __new__(cls):
        # Singleton — একটাই instance
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        """Pinecone-এ connect করো (startup-এ একবার)।"""
        if self._index is None:
            print(f"🔌 Connecting to Pinecone: {settings.PINECONE_INDEX_NAME}")

            self._client = Pinecone(api_key=settings.PINECONE_API_KEY)
            self._index = self._client.Index(settings.PINECONE_INDEX_NAME)

            # Verify connection
            stats = self._index.describe_index_stats()
            count = stats["total_vector_count"]
            print(f"✅ Pinecone connected: {count:,} vectors")

        return self._index

    def search(
        self,
        query_vector: list,
        top_k: int = 5,
        namespace: str = None,
    ) -> List[Dict[str, Any]]:
        """Vector search করো।"""
        if self._index is None:
            self.connect()

        # Build query
        kwargs = {
            "vector": query_vector,
            "top_k": top_k,
            "include_metadata": True,
        }
        if namespace:
            kwargs["namespace"] = namespace

        response = self._index.query(**kwargs)

        # Response handle করো (dict বা object দুটোই হতে পারে)
        if hasattr(response, "matches"):
            matches = response.matches
        else:
            matches = response.get("matches", [])

        # Format results
        results = []
        for m in matches:
            # Metadata ও score বের করো
            if hasattr(m, "metadata"):
                meta = m.metadata
                score = m.score
            else:
                meta = m.get("metadata", {})
                score = m.get("score", 0.0)

            results.append({
                "book_id": meta.get("book_id", "?"),
                "page": meta.get("page", "?"),
                "text": meta.get("text", ""),
                "score": float(score),
            })

        return results

    def stats(self) -> dict:
        """Index stats পাও।"""
        if self._index is None:
            self.connect()
        return self._index.describe_index_stats()


# Singleton instance
pinecone_service = PineconeService()