from __future__ import annotations

import json
from typing import Any

from crewai import Agent, Crew, LLM, Process, Task

from .config import get_settings
from .models import ResearchResult, Source
from .reporting import save_markdown_report, save_pdf_report
from .web_tools import DuckDuckGoSearchTool, ScrapeWebsiteTool, parse_sources_from_search_output



def _extract_task_text(task_output: Any) -> str:
    if task_output is None:
        return ""
    if isinstance(task_output, str):
        return task_output
    for attr in ("raw", "output", "result"):
        value = getattr(task_output, attr, None)
        if isinstance(value, str) and value.strip():
            return value
    return str(task_output)



def _extract_report_text(crew_output: Any) -> str:
    if isinstance(crew_output, str):
        return crew_output

    for attr in ("raw", "output", "result"):
        value = getattr(crew_output, attr, None)
        if isinstance(value, str) and value.strip():
            return value

    return str(crew_output)



def _build_llm(settings) -> LLM:
    provider = settings.llm_provider
    model = settings.llm_model

    if provider == "groq":
        model_string = f"groq/{model}"
    elif provider == "gemini":
        model_string = f"gemini/{model}"
    else:
        model_string = model

    return LLM(
        model=model_string,
        api_key=settings.llm_api_key,
        temperature=0.2,
    )



def run_research_assistant(query: str) -> ResearchResult:
    settings = get_settings()

    search_tool = DuckDuckGoSearchTool()
    scrape_tool = ScrapeWebsiteTool()
    llm = _build_llm(settings)

    researcher = Agent(
        role="Senior Web Researcher",
        goal="Find high-quality, up-to-date sources and extract key findings for a topic.",
        backstory=(
            "You are excellent at fast web intelligence gathering. "
            "You search broadly, then prioritize credible sources."
        ),
        llm=llm,
        tools=[search_tool, scrape_tool],
        verbose=True,
    )

    fact_checker = Agent(
        role="Research Fact Checker",
        goal="Validate each claim against multiple independent sources and flag uncertainty.",
        backstory=(
            "You are a meticulous analyst who only keeps claims that can be verified. "
            "You identify weak evidence and contradictory reporting quickly."
        ),
        llm=llm,
        tools=[search_tool, scrape_tool],
        verbose=True,
    )

    writer = Agent(
        role="Technical Report Writer",
        goal="Transform verified findings into a concise, structured, readable report.",
        backstory=(
            "You create polished research notes for executives and engineers, balancing depth and clarity."
        ),
        llm=llm,
        verbose=True,
    )

    editor = Agent(
        role="Editorial Reviewer",
        goal="Polish style, improve flow, and enforce citation quality before publication.",
        backstory=(
            "You are a detail-focused editor who enforces clear writing, traceable citations, "
            "and professional presentation."
        ),
        llm=llm,
        verbose=True,
    )

    research_task = Task(
        description=(
            f"Research the topic: '{query}'.\n"
            f"Use duckduckgo_search with max_results={settings.max_search_results} for broad coverage.\n"
            "Open and read top sources with scrape_website.\n"
            "Output in two sections:\n"
            "1) KEY_FINDINGS: concise bullet points with dates and entities\n"
            "2) SOURCES_JSON: valid JSON array where each item has title, url, snippet"
        ),
        expected_output="Key findings and a valid SOURCES_JSON block.",
        agent=researcher,
    )

    fact_check_task = Task(
        description=(
            "Take the researcher output and verify every important claim using additional searches.\n"
            "For each claim, classify as VERIFIED, PARTIALLY VERIFIED, or UNVERIFIED.\n"
            "Prefer primary sources and at least two independent references for high-impact claims.\n"
            "Output sections: VERIFIED_CLAIMS, OPEN_QUESTIONS, SOURCE_GAPS."
        ),
        expected_output="A claim-verification sheet with confidence labels and evidence notes.",
        agent=fact_checker,
        context=[research_task],
    )

    writing_task = Task(
        description=(
            "Write a professional Markdown report for the user based on fact-checked material.\n"
            "Required sections:\n"
            "# Title\n"
            "## Executive Summary\n"
            "## Latest Developments\n"
            "## Important Players and Milestones\n"
            "## Risks, Limitations, and Open Questions\n"
            "## References\n"
            "Use concise language and include inline citations like [Source 1]."
        ),
        expected_output="A polished Markdown research report with references.",
        agent=writer,
        context=[research_task, fact_check_task],
    )

    edit_task = Task(
        description=(
            "Edit the report for clarity, consistency, and citation completeness.\n"
            "Ensure references section has clickable URLs and no unsupported claims.\n"
            "Return only the final Markdown document."
        ),
        expected_output="Final publication-ready Markdown report.",
        agent=editor,
        context=[writing_task],
    )

    crew = Crew(
        agents=[researcher, fact_checker, writer, editor],
        tasks=[research_task, fact_check_task, writing_task, edit_task],
        process=Process.sequential,
        verbose=True,
    )

    # Retry with exponential backoff for rate-limit errors
    max_retries = 5
    for attempt in range(max_retries):
        try:
            output = crew.kickoff()
            break
        except Exception as exc:
            err_str = str(exc).lower()
            is_rate_limit = "rate" in err_str and "limit" in err_str
            if is_rate_limit and attempt < max_retries - 1:
                wait = 10 * (attempt + 1)  # 10s, 20s, 30s, 40s
                import time
                print(f"Rate limited — waiting {wait}s before retry {attempt + 2}/{max_retries}...")
                time.sleep(wait)
            else:
                raise
    report_markdown = _extract_report_text(output)

    sources: list[Source] = []
    research_text = _extract_task_text(getattr(research_task, "output", None))

    if "SOURCES_JSON:" in research_text:
        maybe_json = research_text.split("SOURCES_JSON:", 1)[1].strip()
        try:
            parsed = json.loads(maybe_json)
        except json.JSONDecodeError:
            parsed = []
    else:
        parsed = parse_sources_from_search_output(research_text)

    for item in parse_sources_from_search_output(parsed):
        url = item.get("url", "").strip()
        if not url:
            continue
        sources.append(
            Source(
                title=item.get("title", "Untitled").strip() or "Untitled",
                url=url,
                snippet=item.get("snippet", "").strip(),
            )
        )

    markdown_path = save_markdown_report(query=query, report_markdown=report_markdown, output_dir=settings.output_dir)
    pdf_path = save_pdf_report(markdown_text=report_markdown, output_dir=settings.output_dir, query=query)

    return ResearchResult(
        query=query,
        report_markdown=report_markdown,
        sources=sources,
        markdown_path=markdown_path,
        pdf_path=pdf_path,
    )
