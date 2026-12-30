from dataclasses import asdict
from hashlib import sha256
from typing import Annotated

from langchain_core.tools import InjectedToolCallId, tool

from ..rag.budget import EVIDENCE_TOKEN_BUDGET, estimate_tokens
from ..rag.context import build_context
from ..rag.service import search_knowledge


@tool(response_format="content_and_artifact")
def knowledge_search(
    query: str,
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> tuple[str, dict]:
    """Search internal HelioVolt documents, policies, and product information."""

    namespace = sha256(
        tool_call_id.encode()
    ).hexdigest()[:12]

    context = build_context(
        search_knowledge(query),
        max_tokens=EVIDENCE_TOKEN_BUDGET,
        token_counter=estimate_tokens,
        citation_prefix=f"K{namespace}-S",
    )

    return context.text, {
        "citations": [
            asdict(citation)
            for citation in context.citations
        ],
    }