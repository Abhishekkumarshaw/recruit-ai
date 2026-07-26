"""
Sentence Transformer Embedding Service

Provides semantic encoding of text using the all-MiniLM-L6-v2 model.
Loaded once at startup and reused across requests.
Includes a mock mode for development without downloading the model.
"""

import asyncio
from typing import List, Optional

import numpy as np

from app.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class EmbeddingService:
    """
    Manages the Sentence Transformer model for text embedding.

    Supports two modes:
    - Real mode: Uses the actual sentence-transformers model
    - Mock mode: Generates deterministic pseudo-embeddings for dev/testing
    """

    def __init__(self):
        self._model = None
        self._mock_mode = False
        self._dimension = 384  # all-MiniLM-L6-v2 output dimension

    async def initialize(self) -> None:
        """Load the model at startup."""
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(
                settings.EMBEDDING_MODEL,
                cache_folder=settings.EMBEDDING_CACHE_DIR,
            )
            self._dimension = self._model.get_sentence_embedding_dimension()
            logger.info(
                "embedding.model_loaded",
                model=settings.EMBEDDING_MODEL,
                dimension=self._dimension,
            )
        except Exception as e:
            logger.warning(
                "embedding.model_load_failed",
                error=str(e),
                message="Running in mock embedding mode",
            )
            self._mock_mode = True

    async def encode(self, text: str) -> List[float]:
        """
        Encode a text string into a dense vector.

        Args:
            text: Input text to encode.

        Returns:
            List of floats representing the embedding vector.
        """
        if self._mock_mode or self._model is None:
            return self._mock_encode(text)

        # Run encoding in a thread pool to avoid blocking the event loop
        loop = asyncio.get_event_loop()
        embedding = await loop.run_in_executor(
            None,
            lambda: self._model.encode(text, normalize_embeddings=True),
        )
        return embedding.tolist()

    async def encode_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Encode multiple texts in a batch for efficiency.

        Args:
            texts: List of text strings to encode.

        Returns:
            List of embedding vectors.
        """
        if self._mock_mode or self._model is None:
            return [self._mock_encode(t) for t in texts]

        loop = asyncio.get_event_loop()
        embeddings = await loop.run_in_executor(
            None,
            lambda: self._model.encode(texts, normalize_embeddings=True, batch_size=32),
        )
        return [e.tolist() for e in embeddings]

    def compute_similarity(
        self,
        embedding1: List[float],
        embedding2: List[float],
    ) -> float:
        """
        Compute cosine similarity between two embeddings.

        Args:
            embedding1: First embedding vector.
            embedding2: Second embedding vector.

        Returns:
            Cosine similarity score between -1 and 1.
        """
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)

        # Normalize
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        similarity = float(np.dot(vec1, vec2) / (norm1 * norm2))
        return max(-1.0, min(1.0, similarity))  # Clamp to [-1, 1]

    def _mock_encode(self, text: str) -> List[float]:
        """
        Generate a deterministic pseudo-embedding for development.
        Uses a hash-based approach so the same text always produces the same vector.
        """
        import hashlib
        text_hash = hashlib.sha256(text.encode()).digest()

        # Create a reproducible random vector from the hash
        rng = np.random.RandomState(
            int.from_bytes(text_hash[:4], byteorder="big")
        )
        embedding = rng.randn(self._dimension).astype(np.float32)

        # Normalize
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm

        return embedding.tolist()

    @property
    def dimension(self) -> int:
        """Get the embedding dimension."""
        return self._dimension

    @property
    def is_mock(self) -> bool:
        """Check if running in mock mode."""
        return self._mock_mode


# Singleton instance
embedding_service = EmbeddingService()
