"""Free, local BAAI/bge-m3 embeddings (1024-dim dense vectors).

BGE-M3 benefits over all-MiniLM-L6-v2:
- 1024-dim vs 384-dim — much richer semantic representation
- Trained specifically for retrieval tasks (multi-lingual, long context)
- State-of-the-art on MTEB benchmarks for asymmetric retrieval
- 100% free and offline after first download (~570MB)
"""
import logging
from functools import lru_cache

logger = logging.getLogger(__name__)

EMBEDDING_DIM = 1024
MODEL_NAME = "BAAI/bge-m3"

# BGE-M3 query instruction prefix improves retrieval accuracy
# (asymmetric retrieval: different prefix for query vs passage)
QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "


@lru_cache(maxsize=1)
def _get_model():
    """Lazy-loads and caches the BGE-M3 model on GPU if available, else CPU."""
    import torch
    from sentence_transformers import SentenceTransformer

    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"Loading embedding model {MODEL_NAME} on device: {device.upper()}...")
    model = SentenceTransformer(MODEL_NAME, device=device)
    logger.info(f"Embedding model loaded successfully on {device.upper()}.")
    return model


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of passage/document texts (no instruction prefix)."""
    if not texts:
        return []
    import torch
    batch_size = 32 if torch.cuda.is_available() else 16
    model = _get_model()
    vectors = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False,
        batch_size=batch_size,
    )
    return vectors.tolist()


def embed_query(query: str) -> list[float]:
    """Embed a search query with BGE-M3 query instruction for asymmetric retrieval."""
    model = _get_model()
    vector = model.encode(
        QUERY_INSTRUCTION + query,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    return vector.tolist()
