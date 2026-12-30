from functools import lru_cache

from fastembed import SparseTextEmbedding


from math import isfinite

from .schemas import SparseEmbeddingVector

SPARSE_MODEL = "Qdrant/bm25"


@lru_cache(maxsize=1)
def get_sparse_model() -> SparseTextEmbedding:
    return SparseTextEmbedding(
        model_name=SPARSE_MODEL,
    )



def validate_sparse_vector(
    indices: list[int],
    values: list[float],
) -> SparseEmbeddingVector:
    if len(indices) != len(values):
        raise ValueError("Sparse vector length mismatch")

    if len(set(indices)) != len(indices):
        raise ValueError("Duplicate sparse indices")

    if any(not 0 <= index < 2**32 for index in indices):
        raise ValueError("Invalid sparse index")

    if not all(isfinite(value) for value in values):
        raise ValueError("Invalid sparse weights")

    return SparseEmbeddingVector(
        indices=tuple(indices),
        values=tuple(values),
    )

def embed_sparse_passages(
    texts: list[str],
) -> list[SparseEmbeddingVector]:
    if not texts:
        return []

    vectors = [
        validate_sparse_vector(
            vector.indices.tolist(),
            vector.values.tolist(),
        )
        for vector in get_sparse_model().embed(
            texts, batch_size=32
        )
    ]

    if len(vectors) != len(texts):
        raise RuntimeError("Sparse embedding count mismatch")

    return vectors


def embed_sparse_query(query: str) -> SparseEmbeddingVector:
    if not query.strip():
        raise ValueError("Query cannot be empty")

    vector = next(get_sparse_model().query_embed(query))

    return validate_sparse_vector(
        vector.indices.tolist(),
        vector.values.tolist(),
    )