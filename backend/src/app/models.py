from __future__ import annotations

from langchain.chat_models import init_chat_model

from .config import settings

PROVIDERS = {
    "anthropic": "ANTHROPIC_API_KEY",
    "openai": "OPENAI_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
}


def get_model(name: str | None = None):
    name = name or settings().model
    provider = name.split(":", 1)[0]
    name = name or settings().model
    print("Loaded model:", name)
    if provider not in PROVIDERS:
        raise ValueError(f"Unsupported provider: {provider}")

    return init_chat_model(
        name,
        temperature=0,
        max_retries=2,
    )


def describe(model) -> str:
    return str(getattr(model, "model", getattr(model, "model_name", model)))