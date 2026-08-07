"""Runtime configuration."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # --- provider ---
    #: "ollama" (local, free, no quota) or "google" (hosted Gemma via the
    #: Gemini API). Same Gemma weights either way — only the serving differs.
    llm_provider: Literal["ollama", "google"] = "ollama"

    # --- Ollama ---
    ollama_base_url: str = "http://localhost:11434"

    mayor_model: str = "llama3.1:8b"
    expert_model: str = "llama3.1:8b"

    # --- Google (Gemini API, hosted Gemma) ---
    google_api_key: str | None = None
    # The hosted API serves only 26b-a4b and 31b — there is no 12b. Local Ollama
    # is the only place the 12B is an option.
    google_mayor_model: str = "gemma-4-31b-it"
    google_expert_model: str = "gemma-4-26b-a4b-it"

    mayor_temperature: float = 0.2
    expert_temperature: float = 0.3
    # Ollama defaults to 4096, which silently truncates an expert mid tool-loop.
    num_ctx: int = 16384

    # --- jurisdiction ---
    city: str = "Hialeah"
    state: str = "FL"
    county: str = "Miami-Dade"

    # --- deliberation shape ---
    #: Print each search query and the URLs it returned, live, as experts work.
    show_research: bool = True

    #: Cross-examination passes after research. 0 skips deliberation; each
    #: completed pass can deepen objections using prior turns as context.
    debate_rounds: int = 1
    max_tool_iterations: int = 4
    search_results_per_query: int = 5
    fetch_char_limit: int = 6000

    @property
    def jurisdiction(self) -> str:
        return f"{self.city}, {self.state} ({self.county} County)"


@lru_cache
def get_settings() -> Settings:
    return Settings()
