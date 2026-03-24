from __future__ import annotations

from pathlib import Path

import streamlit as st

from src.research_assistant.crew import run_research_assistant


st.set_page_config(page_title="AI Research Assistant Crew", page_icon="🧠", layout="wide")

st.title("AI Research Assistant Crew")
st.caption("CrewAI + Gemini + DuckDuckGo + BeautifulSoup | Zero paid APIs")

query = st.text_area(
    "What would you like to research?",
    value="Research the latest developments in quantum computing.",
    height=120,
)

col1, col2 = st.columns([1, 5])
with col1:
    run_btn = st.button("Run Crew", type="primary", use_container_width=True)
with col2:
    st.write("The crew will research, fact-check, write, and edit a final report.")

if run_btn:
    cleaned_query = query.strip()
    if not cleaned_query:
        st.error("Please enter a research query first.")
    else:
        with st.spinner("Running multi-agent research workflow..."):
            try:
                result = run_research_assistant(cleaned_query)
            except Exception as exc:
                st.exception(exc)
            else:
                st.success("Report generated successfully.")
                st.subheader("Final Report")
                st.markdown(result.report_markdown)

                st.subheader("Saved Outputs")
                if result.markdown_path and Path(result.markdown_path).exists():
                    md_bytes = Path(result.markdown_path).read_bytes()
                    st.download_button(
                        label="Download Markdown",
                        data=md_bytes,
                        file_name=Path(result.markdown_path).name,
                        mime="text/markdown",
                    )
                    st.write(f"Markdown: {result.markdown_path}")

                if result.pdf_path and Path(result.pdf_path).exists():
                    pdf_bytes = Path(result.pdf_path).read_bytes()
                    st.download_button(
                        label="Download PDF",
                        data=pdf_bytes,
                        file_name=Path(result.pdf_path).name,
                        mime="application/pdf",
                    )
                    st.write(f"PDF: {result.pdf_path}")

                st.subheader("Extracted Sources")
                if not result.sources:
                    st.info("No structured sources were extracted from agent output.")
                else:
                    for index, source in enumerate(result.sources, start=1):
                        st.markdown(f"{index}. [{source.title}]({source.url})")
                        if source.snippet:
                            st.caption(source.snippet)
