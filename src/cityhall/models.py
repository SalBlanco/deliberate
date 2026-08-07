"""Chat model instances, one per role, across two providers.

Same Gemma weights either way — only the serving differs:

    ollama   local, free, no quota, no network dependency
    google   hosted on the Gemini API; faster per call, but metered

The rest of the codebase only ever calls `mayor_llm()` / `expert_llm()`, so
switching providers is one env var.
"""

from __future__ import annotations

from functools import lru_cache

from langchain_core.language_models.chat_models import BaseChatModel

from cityhall.config import get_settings


def _ollama(model: str, temperature: float) -> BaseChatModel:
    from langchain_ollama import ChatOllama

    s = get_settings()
    return ChatOllama(
        model=model,
        base_url=s.ollama_base_url,
        temperature=temperature,
        num_ctx=s.num_ctx,
    )


def _google(model: str, temperature: float) -> BaseChatModel:
    from langchain_google_genai import ChatGoogleGenerativeAI

    s = get_settings()
    if not s.google_api_key:
        raise RuntimeError(
            "LLM_PROVIDER=google but GOOGLE_API_KEY is not set. Put it in .env — "
            "get one at https://aistudio.google.com/apikey"
        )
    return ChatGoogleGenerativeAI(
        model=model,
        google_api_key=s.google_api_key,
        temperature=temperature,
        # The hosted tier rate-limits hard, and eight experts fan out at once.
        # Retry rather than losing a seat to a burst 429.
        max_retries=5,
    )


def _build(role: str) -> BaseChatModel:
    s = get_settings()
    if s.llm_provider == "google":
        model = s.google_mayor_model if role == "mayor" else s.google_expert_model
    else:
        model = s.mayor_model if role == "mayor" else s.expert_model
    temperature = s.mayor_temperature if role == "mayor" else s.expert_temperature

    return (_google if s.llm_provider == "google" else _ollama)(model, temperature)


@lru_cache
def mayor_llm() -> BaseChatModel:
    """Gemma 4 26B-A4B. Dispatch and verdict — batch size 1, hardest reasoning."""
    return _build("mayor")


@lru_cache
def expert_llm() -> BaseChatModel:
    """Gemma 4 12B. Eight of these run concurrently during research."""
    return _build("expert")


def describe() -> str:
    """One line naming the active provider and models, for startup logging."""
    s = get_settings()
    if s.llm_provider == "google":
        return f"google: mayor={s.google_mayor_model} expert={s.google_expert_model}"
    return f"ollama: mayor={s.mayor_model} expert={s.expert_model}"
