"""
Semantic Understanding Service
Generates semantic embeddings for queries and content
"""

import numpy as np
from typing import List
import importlib.util

# Avoid importing heavy libraries at module import-time (transformers / torch).
# Just check whether the package is available; if present we'll import it lazily.
HAS_TRANSFORMERS = importlib.util.find_spec('sentence_transformers') is not None


class SemanticEngine:
    """Generate semantic embeddings for queries and content."""
    
    def __init__(self):
        # Do not eagerly load heavy transformer models at import-time.
        # Instead, create a lazy loader so the Flask server can start quickly
        # and the embedding model will only load when actually needed.
        self.model = None
        self.embedding_dim = 384

    def _ensure_model(self):
        """Attempt to load the SentenceTransformer when embeddings are requested."""
        if self.model is not None:
            return
        if not HAS_TRANSFORMERS:
            # transformers not available in this environment
            self.model = None
            return

        try:
            # Import here so top-level module import stays lightweight
            from sentence_transformers import SentenceTransformer
            # Load the compact MiniLM model on first use (may take time).
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception as e:
            # Keep a clear message but do not crash on startup.
            print(f"Error loading SentenceTransformer on demand: {e}")
            self.model = None
    
    def embed_query(self, query: str) -> np.ndarray:
        """Generate embedding for a query."""
        # Lazy-load model when we need query embeddings
        self._ensure_model()
        if self.model is None:
            return np.zeros(self.embedding_dim)

        return self.model.encode(query, convert_to_numpy=True)
    
    def embed_content(self, content_list: List[str]) -> np.ndarray:
        """Generate embeddings for multiple content items."""
        # Lazy-load model when we need content embeddings
        self._ensure_model()
        if self.model is None:
            return np.zeros((len(content_list), self.embedding_dim))

        return self.model.encode(content_list, convert_to_numpy=True)
    
    def compute_similarity(self, query_embedding: np.ndarray, 
                          content_embeddings: np.ndarray) -> np.ndarray:
        """Compute cosine similarity between query and content."""
        query_norm = query_embedding / (np.linalg.norm(query_embedding) + 1e-8)
        content_norms = content_embeddings / (np.linalg.norm(content_embeddings, axis=1, keepdims=True) + 1e-8)
        
        similarities = np.dot(content_norms, query_norm)
        return similarities

