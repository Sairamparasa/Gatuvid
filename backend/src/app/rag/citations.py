import re

from .prompts import RAG_ABSTENTION
from .schemas import Citation, RAGContext


class CitationValidationError(ValueError):
    pass


CITATION_PATTERN = re.compile(r"\[(S[0-9]+)\]")


def resolve_citations(
    answer: str,
    context: RAGContext,
) -> tuple[Citation, ...]:

    available = {
        citation.citation_id: citation
        for citation in context.citations
    }

    cited_ids = list(
        dict.fromkeys(CITATION_PATTERN.findall(answer))
    )

    unknown = set(cited_ids) - available.keys()

    if unknown:
        raise CitationValidationError(
            f"Unknown citation IDs: {sorted(unknown)}"
        )

    if not cited_ids and answer.strip() != RAG_ABSTENTION:
        raise CitationValidationError(
            "Answer contains no citations"
        )

    return tuple(
        available[citation_id]
        for citation_id in cited_ids
    )