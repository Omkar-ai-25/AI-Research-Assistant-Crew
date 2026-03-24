from __future__ import annotations

import logging
import textwrap
from datetime import datetime
from pathlib import Path

from fpdf import FPDF

logger = logging.getLogger(__name__)


def slugify(text: str) -> str:
    keep = "".join(ch.lower() if ch.isalnum() else "-" for ch in text.strip())
    while "--" in keep:
        keep = keep.replace("--", "-")
    return keep.strip("-")[:80] or "research-report"


def save_markdown_report(query: str, report_markdown: str, output_dir: Path) -> Path:
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{slugify(query)}.md"
    path = output_dir / filename
    path.write_text(report_markdown, encoding="utf-8")
    return path


def save_pdf_report(markdown_text: str, output_dir: Path, query: str) -> Path | None:
    """Generate a PDF report from markdown text.

    Returns the path to the PDF file, or None if generation fails.
    The function is designed to never crash the application.
    """
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{slugify(query)}.pdf"
    path = output_dir / filename

    try:
        # Replace non-latin characters to avoid encoding issues with built-in fonts.
        safe_text = markdown_text.encode("latin-1", errors="replace").decode("latin-1")

        pdf = FPDF(orientation="P", unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # Use consistent left margin and calculate usable width once.
        left_margin = pdf.l_margin
        usable_width = pdf.w - pdf.l_margin - pdf.r_margin

        for line in safe_text.splitlines():
            # Detect heading lines (# Markdown headings)
            stripped = line.lstrip()
            if stripped.startswith("# "):
                pdf.set_font("Helvetica", style="B", size=14)
                _write_line(pdf, stripped[2:], usable_width, left_margin, line_height=8)
                pdf.ln(2)
                pdf.set_font("Helvetica", size=10)
            elif stripped.startswith("## "):
                pdf.set_font("Helvetica", style="B", size=12)
                _write_line(pdf, stripped[3:], usable_width, left_margin, line_height=7)
                pdf.ln(1)
                pdf.set_font("Helvetica", size=10)
            elif stripped.startswith("### "):
                pdf.set_font("Helvetica", style="B", size=11)
                _write_line(pdf, stripped[4:], usable_width, left_margin, line_height=6)
                pdf.ln(1)
                pdf.set_font("Helvetica", size=10)
            elif stripped.startswith("---") or stripped.startswith("***"):
                # Horizontal rule — draw a line
                y = pdf.get_y()
                pdf.line(left_margin, y, pdf.w - pdf.r_margin, y)
                pdf.ln(4)
            else:
                pdf.set_font("Helvetica", size=10)
                _write_line(pdf, line, usable_width, left_margin, line_height=5)

        pdf.output(str(path))
        return path

    except Exception as exc:
        logger.error("PDF generation failed: %s", exc)
        return None


def _write_line(
    pdf: FPDF,
    text: str,
    usable_width: float,
    left_margin: float,
    line_height: float = 5,
) -> None:
    """Write a single logical line to the PDF, handling long text safely.

    This function:
      1. Always resets x to the left margin before writing.
      2. Uses textwrap to pre-break long lines so fpdf never has to handle
         a single unbreakable token wider than the page.
      3. Uses an explicit width (not 0) so it never depends on cursor position.
    """
    # Always start from the left margin to avoid x-drift.
    pdf.set_x(left_margin)

    if not text.strip():
        # Blank line — just add vertical space.
        pdf.ln(line_height)
        return

    # Pre-wrap text to ~90 chars so no single segment is too wide for the page.
    # textwrap.fill handles words and long tokens cleanly.
    wrapped = textwrap.fill(text, width=90, break_long_words=True, break_on_hyphens=True)

    for segment in wrapped.splitlines():
        pdf.set_x(left_margin)
        pdf.multi_cell(w=usable_width, h=line_height, text=segment)
