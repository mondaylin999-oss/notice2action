import hashlib
import math
import re
from functools import lru_cache

import numpy as np

from app.core.config import get_settings

TOKEN_RE = re.compile(r"[A-Za-z0-9\u1000-\u109F]+")


@lru_cache(maxsize=1)
def _sentence_transformer():
    settings = get_settings()
    if settings.embedding_provider == "local-hash":
        return None
    try:
        from sentence_transformers import SentenceTransformer

        return SentenceTransformer(settings.embedding_model)
    except Exception:
        return None


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    model = _sentence_transformer()
    if model is not None:
        vectors = model.encode(texts, normalize_embeddings=True)
        return [vector.astype(float).tolist() for vector in vectors]
    return [_hash_embed(text) for text in texts]


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    a = np.array(left, dtype=float)
    b = np.array(right, dtype=float)
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def _hash_embed(text: str, dim: int = 256) -> list[float]:
    vector = np.zeros(dim, dtype=float)
    tokens = TOKEN_RE.findall(text.lower())
    if not tokens:
        return vector.tolist()
    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:2], "little") % dim
        sign = 1.0 if digest[2] % 2 == 0 else -1.0
        vector[index] += sign
    norm = math.sqrt(float(np.dot(vector, vector)))
    if norm:
        vector = vector / norm
    return vector.tolist()
