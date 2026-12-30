from qdrant_client import models

#add hybrid retrieval
from .sparse_embeddings import embed_sparse_query
from .vector_store import (
    HYBRID_COLLECTION_NAME,
    DENSE_VECTOR_NAME,
    SPARSE_VECTOR_NAME,
)

from .embedding import embed_query
from .schemas import SearchResult
from .vector_store import COLLECTION_NAME, get_qdrant_client


def retrieve(query: str, limit: int = 5) -> list[SearchResult]:
    if not 1 <= limit <= 20:
        raise ValueError("Invalid retrieval limit")

    response = get_qdrant_client().query_points(
        collection_name=COLLECTION_NAME,
        query=embed_query(query),
        limit=limit,
        search_params=models.SearchParams(exact=True),
        with_payload=True,
        with_vectors=False,
    )

    results = []

    for point in response.points:
        if not point.payload:
            raise RuntimeError("Missing point payload")

        payload = point.payload

        results.append(
            SearchResult(
                chunk_id=payload["chunk_id"],
                content=payload["content"],
                source_path=payload["source_path"],
                score=point.score,
                page_number=payload.get("page_number"),
                section=payload.get("section"),
            )
        )

    return to_search_results(response.points)

def to_search_results(
    points: list[models.ScoredPoint],
    score_type: str = "cosine",
) -> list[SearchResult]:
    results = []

    for point in points:
        if not point.payload:
            raise RuntimeError("Missing point payload")

        payload = point.payload

        results.append(
            SearchResult(
                chunk_id=payload["chunk_id"],
                content=payload["content"],
                source_path=payload["source_path"],
                score=point.score,
                page_number=payload.get("page_number"),
                section=payload.get("section"),
                score_type=score_type,
            )
        )

    return results

def retrieve_hybrid(
    query: str,
    limit: int = 20,
) -> list[SearchResult]:
    if not 1 <= limit <= 20:
        raise ValueError("Invalid retrieval limit")

    client = get_qdrant_client()

    dense = embed_query(query)
    sparse = embed_sparse_query(query)

    # Stopword-only query: use dense search.
    if not sparse.indices:
        response = client.query_points(
            collection_name=HYBRID_COLLECTION_NAME,
            query=dense,
            using=DENSE_VECTOR_NAME,
            search_params=models.SearchParams(exact=True),
            limit=limit,
            with_payload=True,
            with_vectors=False,
        )

        return to_search_results(response.points)

    response = client.query_points(
        collection_name=HYBRID_COLLECTION_NAME,
        prefetch=[
            models.Prefetch(
                query=dense,
                using=DENSE_VECTOR_NAME,
                limit=limit,
                params=models.SearchParams(exact=True),
            ),
            models.Prefetch(
                query=models.SparseVector(
                    indices=list(sparse.indices),
                    values=list(sparse.values),
                ),
                using=SPARSE_VECTOR_NAME,
                limit=limit,
            ),
        ],
        query=models.FusionQuery(fusion=models.Fusion.RRF),
        limit=limit,
        with_payload=True,
        with_vectors=False,
    )

    return to_search_results(response.points, score_type="rrf")