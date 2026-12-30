import json
from collections.abc import Callable

from .schemas import Citation, RAGContext, SearchResult


def build_context(
    results: list[SearchResult],
    *,
    max_tokens: int,
    citation_prefix: str = "S",
    token_counter: Callable[[str], int],
) -> RAGContext:
    records = []
    citations = []
    seen = set()
    
    if max_tokens < token_counter("[]"):
        raise ValueError("Insufficient context budget")

    for result in results:
        if result.chunk_id in seen or not result.content.strip():
            continue

        seen.add(result.chunk_id)

        citation_id = f"{citation_prefix}{len(citations) + 1}"

        record = {
            "id": citation_id,
            "content": result.content,
        }

        candidate_text = json.dumps(
            records + [record],
            ensure_ascii=False,
        )

        if token_counter(candidate_text) > max_tokens:
            continue

        records.append(record)

        citations.append(
            Citation(
                citation_id=citation_id,
                chunk_id=result.chunk_id,
                source_path=result.source_path,
                page_number=result.page_number,
                section=result.section,
            )
        )

    return RAGContext(
        text=json.dumps(records, ensure_ascii=False),
        citations=tuple(citations),
    )