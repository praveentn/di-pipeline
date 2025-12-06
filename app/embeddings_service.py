# app/embeddings_service.py
from sentence_transformers import SentenceTransformer

class EmbeddingService:
    def __init__(self):
        # Using a lightweight model for quick setup
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def create_embedding(self, text: str):
        """Convert text to embedding vector"""
        embedding = self.model.encode(text)
        return embedding.tolist()

# Global instance
embedding_service = EmbeddingService()
