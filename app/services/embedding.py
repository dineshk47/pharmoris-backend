import logging
import numpy as np
from typing import List
import os
import hashlib
import random
import math

class EmbeddingService:
    def __init__(self):
        self.dimension = int(os.getenv("VECTOR_DIMENSION", "384"))
        logging.info(f"EmbeddingService initialized with dimension: {self.dimension}")
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate deterministic embedding for text using hash-based approach."""
        # Use text hash as seed for consistent embeddings
        seed = int(hashlib.md5(text.encode()).hexdigest()[:8], 16)
        random.seed(seed)
        
        # Generate normalized random vector
        embedding = [random.gauss(0, 1) for _ in range(self.dimension)]
        
        # Normalize to unit vector
        norm = math.sqrt(sum(x * x for x in embedding))
        if norm > 0:
            embedding = [x / norm for x in embedding]
        
        return embedding
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        return [self.generate_embedding(text) for text in texts]
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)

# Global instance
embedding_service = EmbeddingService()