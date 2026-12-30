import re

from langchain_core.messages import BaseMessage, ToolMessage

from .citations import CitationValidationError
from .prompts import RAG_ABSTENTION
from .schemas import Citation


AGENT_CITATION_PATTERN = re.compile(
    r"\[(K[A-Za-z0-9]+-S[0-9]+)\]"
)


def collect_citations(
    messages: list[BaseMessage],
) -> dict[str, Citation]:

    citations: dict[str, Citation] = {}

    for message in messages:

        if not isinstance(message, ToolMessage):
            continue

        if message.name != "knowledge_search":
            continue

        if message.status != "success":
            continue

        if not isinstance(message.artifact, dict):
            raise RuntimeError(
                "Missing knowledge tool artifact"
            )

        for record in message.artifact["citations"]:

            citation = Citation(**record)

            existing = citations.get(
                citation.citation_id
            )

            if existing is not None and existing != citation:
                raise RuntimeError(
                    "Citation ID collision"
                )

            citations[citation.citation_id] = citation

    return citations


def resolve_agent_citations(
    answer: str,
    messages: list[BaseMessage],
) -> tuple[str, tuple[Citation, ...]]:

    available = collect_citations(messages)

    # Normalize alternative citation brackets
    answer = re.sub(
        r"【(K[A-Za-z0-9]+-S[0-9]+)】",
        r"[\1]",
        answer,
    )

    cited_ids = list(
        dict.fromkeys(
            AGENT_CITATION_PATTERN.findall(answer)
        )
    )

    unknown = set(cited_ids) - available.keys()

    if unknown:
        raise CitationValidationError(
            f"Unknown citation IDs: {sorted(unknown)}"
        )

    knowledge_called = any(
        isinstance(message, ToolMessage)
        and message.name == "knowledge_search"
        for message in messages
    )

    if (
        knowledge_called
        and not cited_ids
        and answer.strip() != RAG_ABSTENTION
    ):
        raise CitationValidationError(
            "Missing knowledge citations"
        )

    citations = tuple(
        available[citation_id]
        for citation_id in cited_ids
    )

    return answer, citations