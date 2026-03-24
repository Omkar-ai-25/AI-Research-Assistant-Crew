from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(_PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    llm_provider: str
    llm_api_key: str
    llm_model: str
    max_search_results: int
    output_dir: Path



def get_settings() -> Settings:
    provider = os.getenv("LLM_PROVIDER", "groq").strip().lower()

    # Resolve API key based on provider
    if provider == "groq":
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        default_model = "llama-3.3-70b-versatile"
        key_name = "GROQ_API_KEY"
    elif provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        default_model = "gemini-2.0-flash"
        key_name = "GEMINI_API_KEY"
    else:
        api_key = os.getenv("LLM_API_KEY", "").strip()
        default_model = ""
        key_name = "LLM_API_KEY"

    model = os.getenv("LLM_MODEL", default_model).strip()
    max_search_results = int(os.getenv("MAX_SEARCH_RESULTS", "6"))
    output_dir = Path(os.getenv("OUTPUT_DIR", "outputs")).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    if not api_key:
        raise ValueError(
            f"{key_name} is missing. Set it in your .env file before running the app."
        )

    return Settings(
        llm_provider=provider,
        llm_api_key=api_key,
        llm_model=model,
        max_search_results=max_search_results,
        output_dir=output_dir,
    )
