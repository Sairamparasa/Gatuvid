from functools import lru_cache

from fastembed.rerank.cross_encoder import TextCrossEncoder

from dataclasses import replace
from math import isfinite

from .schemas import SearchResult


RERANKER_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"
RERANKER_BATCH_SIZE = 8


@lru_cache(maxsize=1)
def get_reranker() -> TextCrossEncoder:
    return TextCrossEncoder(
        model_name=RERANKER_MODEL,
        threads=2,
    )



def rerank(
    query: str,
    results: list[SearchResult],
) -> list[SearchResult]:
    if not query.strip():
        raise ValueError("Query cannot be empty")

    if not results:
        return []

    scores = [
        float(score)
        for score in get_reranker().rerank(
            query,
            [result.content for result in results],
            batch_size=RERANKER_BATCH_SIZE,
        )
    ]

    if not all(isfinite(score) for score in scores):
        raise ValueError("Invalid reranking scores")

    ranked = sorted(
        zip(results, scores, strict=True),
        key=lambda pair: pair[1],
        reverse=True,
    )

    return [
        replace(result, rerank_score=score)
        for result, score in ranked
    ]