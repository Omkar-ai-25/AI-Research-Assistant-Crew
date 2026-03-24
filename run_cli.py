from __future__ import annotations

import argparse

from src.research_assistant.crew import run_research_assistant



def main() -> None:
    parser = argparse.ArgumentParser(description="Run the AI Research Assistant Crew from CLI")
    parser.add_argument("query", type=str, nargs="+", help="Research query")
    args = parser.parse_args()

    query = " ".join(args.query).strip()
    result = run_research_assistant(query)

    print("\n=== FINAL REPORT ===\n")
    print(result.report_markdown)
    print("\n=== OUTPUT FILES ===")
    print(f"Markdown: {result.markdown_path}")
    print(f"PDF: {result.pdf_path}")


if __name__ == "__main__":
    main()
