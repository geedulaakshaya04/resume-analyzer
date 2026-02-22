"""
embedder.py
Sentence-transformer embedding engine.

IMPORTANT: The model is loaded ONCE when this module is imported.
           Never load it inside a request handler — that kills performance.
"""

import numpy as np
from sentence_transformers import SentenceTransformer

# ── Load model at module-import time (once per server lifetime) ──────────────
MODEL_NAME = "all-MiniLM-L6-v2"
_model: SentenceTransformer = None


def load_model():
    """Call this explicitly at app startup to trigger the load."""
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def get_embedding(text: str) -> np.ndarray:
    """
    Convert text to a 384-dimensional embedding vector.
    Returns a zero vector for empty/None input.
    """
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)

    text = (text or "").strip()
    if not text:
        return np.zeros(384, dtype=np.float32)

    embedding = _model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
    return embedding.astype(np.float32)
