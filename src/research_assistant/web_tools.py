from __future__ import annotations

import json
import re
from typing import Any

import requests
from bs4 import BeautifulSoup
from crewai.tools import BaseTool
from duckduckgo_search import DDGS
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential


class SearchInput(BaseModel):
    query: str = Field(..., description="Search query")
    max_results: int = Field(6, description="Maximum number of results to return")


class ScrapeInput(BaseModel):
    url: str = Field(..., description="URL to scrape")
    max_chars: int = Field(5000, description="Maximum characters to return")


class DuckDuckGoSearchTool(BaseTool):
    name: str = "duckduckgo_search"
    description: str = (
        "Search the web using DuckDuckGo. Returns a JSON list of top results with title, url, and snippet."
    )
    args_schema: type[BaseModel] = SearchInput

    @retry(wait=wait_exponential(multiplier=1, min=1, max=6), stop=stop_after_attempt(3))
    def _run(self, query: str, max_results: int = 6) -> str:
        cleaned_results: list[dict[str, str]] = []
        with DDGS() as ddgs:
            for item in ddgs.text(query, max_results=max_results):
                cleaned_results.append(
                    {
                        "title": item.get("title", ""),
                        "url": item.get("href", ""),
                        "snippet": item.get("body", ""),
                    }
                )

        return json.dumps(cleaned_results, indent=2)


class ScrapeWebsiteTool(BaseTool):
    name: str = "scrape_website"
    description: str = (
        "Fetch and extract readable text from a webpage URL. Useful for evidence collection and citations."
    )
    args_schema: type[BaseModel] = ScrapeInput

    @retry(wait=wait_exponential(multiplier=1, min=1, max=6), stop=stop_after_attempt(3))
    def _run(self, url: str, max_chars: int = 5000) -> str:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
            )
        }
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "noscript", "svg", "footer", "nav", "form"]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:max_chars]


def parse_sources_from_search_output(raw_output: Any) -> list[dict[str, str]]:
    if raw_output is None:
        return []

    if isinstance(raw_output, list):
        return [
            {
                "title": str(item.get("title", "")),
                "url": str(item.get("url", "")),
                "snippet": str(item.get("snippet", "")),
            }
            for item in raw_output
            if isinstance(item, dict)
        ]

    if isinstance(raw_output, str):
        try:
            parsed = json.loads(raw_output)
            if isinstance(parsed, list):
                return [
                    {
                        "title": str(item.get("title", "")),
                        "url": str(item.get("url", "")),
                        "snippet": str(item.get("snippet", "")),
                    }
                    for item in parsed
                    if isinstance(item, dict)
                ]
        except json.JSONDecodeError:
            return []

    return []
