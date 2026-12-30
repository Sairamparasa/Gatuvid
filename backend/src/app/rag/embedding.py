from functools import lru_cache
from math import isfinite

from fastembed import TextEmbedding

from .tokenization import EMBEDDING_MODEL


EMBEDDING_DIMENSION = 384
BATCH_SIZE = 16


@lru_cache(maxsize=1)
def get_embedding_model() -> TextEmbedding:
    return TextEmbedding(
        model_name=EMBEDDING_MODEL,
        threads=2,
    )


def validate_vector(vector: list[float]) -> list[float]:
    if len(vector) != EMBEDDING_DIMENSION:
        raise ValueError("Invalid embedding dimension")

    if not all(isfinite(value) for value in vector):
        raise ValueError("Invalid embedding values")

    return vector


def embed_passages(texts: list[str]) -> list[list[float]]:
    vectors = [
        validate_vector(vector.tolist())
        for vector in get_embedding_model().passage_embed(
            texts,
            batch_size=BATCH_SIZE,
        )
    ]

    if len(vectors) != len(texts):
        raise RuntimeError("Embedding count mismatch")

    return vectors


def embed_query(query: str) -> list[float]:
    if not query.strip():
        raise ValueError("Empty query")

    vector = next(iter(
        get_embedding_model().query_embed(query)
    ))

    return validate_vector(vector.tolist())