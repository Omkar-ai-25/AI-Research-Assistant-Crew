from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List


@dataclass
class Source:
    title: str
    url: str
    snippet: str = ""


@dataclass
class ResearchResult:
    query: str
    report_markdown: str
    sources: List[Source] = field(default_factory=list)
    generated_at: datetime = field(default_factory=datetime.utcnow)
    markdown_path: Path | None = None
    pdf_path: Path | None = None
