from langchain_core.messages import HumanMessage
from langchain_core.messages.utils import count_tokens_approximately


EVIDENCE_TOKEN_BUDGET = 2048


def estimate_tokens(text: str) -> int:
    return count_tokens_approximately(
        [HumanMessage(content=text)],
        chars_per_token=3.0,
    )