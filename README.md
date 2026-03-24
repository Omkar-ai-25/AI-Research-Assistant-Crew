<div align="center">

<img src="assets/banner.png" alt="AI Research Assistant Crew" width="100%"/>

# 🧠 AI Research Assistant Crew

**Multi-agent AI research system that searches the web, fact-checks claims, writes professional reports, and exports to Markdown & PDF — all for free.**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-FF6B35?logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCI+PHRleHQgeT0iMjAiIGZvbnQtc2l6ZT0iMjAiPvCfpI88L3RleHQ+PC9zdmc+)](https://docs.crewai.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-22C55E.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-blue.svg)](CONTRIBUTING.md)

[Features](#-features) · [Architecture](#-architecture) · [Quick Start](#-quick-start) · [Demo](#-demo) · [Contributing](#-contributing)

</div>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔍 **Web Research** | Searches DuckDuckGo for real-time information — no API key needed |
| 🛡️ **Automated Fact-Checking** | Cross-verifies claims across multiple independent sources |
| ✍️ **Report Generation** | Produces structured, citation-rich Markdown reports |
| 📝 **Editorial Review** | AI editor polishes language, flow, and citation quality |
| 📄 **Dual Export** | Saves reports as both Markdown and PDF |
| 🖥️ **Interactive UI** | Clean Streamlit interface with download buttons |
| 🔁 **Retry Logic** | Built-in exponential backoff for rate-limited APIs |
| 💰 **Zero Cost** | Works entirely on free-tier APIs (Groq / Gemini) |

## 🏗️ Architecture

The system uses **4 specialized AI agents** orchestrated by CrewAI in a sequential pipeline:

```mermaid
graph LR
    A[👤 User Query] --> B[🔍 Researcher]
    B --> C[🛡️ Fact Checker]
    C --> D[✍️ Writer]
    D --> E[📝 Editor]
    E --> F[📄 Markdown + PDF]

    style A fill:#1a1a2e,stroke:#e94560,color:#fff
    style B fill:#16213e,stroke:#0f3460,color:#fff
    style C fill:#16213e,stroke:#0f3460,color:#fff
    style D fill:#16213e,stroke:#0f3460,color:#fff
    style E fill:#16213e,stroke:#0f3460,color:#fff
    style F fill:#1a1a2e,stroke:#e94560,color:#fff
```

| Agent | Role | Tools |
|-------|------|-------|
| **Senior Web Researcher** | Searches and extracts findings from top sources | DuckDuckGo, Web Scraper |
| **Research Fact Checker** | Validates claims with independent verification | DuckDuckGo, Web Scraper |
| **Technical Report Writer** | Structures findings into a professional report | — |
| **Editorial Reviewer** | Polishes language and ensures citation quality | — |

## 🛠️ Tech Stack

| Component | Technology | Cost |
|-----------|-----------|------|
| LLM | Groq (Llama 3) / Google Gemini | Free |
| Search | DuckDuckGo | Free |
| Scraping | Requests + BeautifulSoup | Free |
| Orchestration | CrewAI | Free |
| UI | Streamlit | Free |
| PDF Export | fpdf2 | Free |

## 📁 Project Structure

```
AI-Research-Assistant-Crew/
├── app.py                          # Streamlit web interface
├── run_cli.py                      # CLI entry point
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment template
├── LICENSE                         # MIT License
├── assets/
│   └── banner.png                  # Repo banner
└── src/
    └── research_assistant/
        ├── __init__.py             # Package exports
        ├── config.py               # Settings & env loading
        ├── crew.py                 # Agent definitions & orchestration
        ├── models.py               # Data models (Source, ResearchResult)
        ├── reporting.py            # Markdown & PDF export
        └── web_tools.py            # DuckDuckGo search & web scraper
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- A free API key from **[Groq](https://console.groq.com/keys)** (recommended) or **[Google AI Studio](https://aistudio.google.com/apikey)**

### 1. Clone the repository

```bash
git clone https://github.com/Omkar-ai-25/AI-Research-Assistant-Crew.git
cd AI-Research-Assistant-Crew
```

### 2. Create and activate virtual environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your API key:

```env
LLM_PROVIDER=groq
GROQ_API_KEY=gsk_your_key_here
LLM_MODEL=llama-3.1-8b-instant
```

### 5. Run the application

**Streamlit UI** (recommended):
```bash
streamlit run app.py
```

**Command Line**:
```bash
python run_cli.py "Research the latest developments in quantum computing"
```

## 🎯 Demo

### Example Queries

| Query | What It Does |
|-------|-------------|
| *"Research the latest developments in quantum computing"* | Tech landscape analysis |
| *"Compare state-of-the-art open-source LLMs for enterprise use"* | Comparative research |
| *"Analyze global battery technology breakthroughs in 2025"* | Trend analysis |
| *"What are the leading approaches to AGI safety?"* | Policy & research survey |

### Output

The crew generates:
- ✅ **Structured Markdown report** with executive summary, findings, and references
- ✅ **Downloadable PDF** with formatted headings and citations
- ✅ **Source list** with clickable URLs and snippets

## ⚙️ Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `groq` | LLM provider (`groq` or `gemini`) |
| `GROQ_API_KEY` | — | Your Groq API key |
| `GEMINI_API_KEY` | — | Your Gemini API key (if using Gemini) |
| `LLM_MODEL` | `llama-3.1-8b-instant` | Model to use |
| `MAX_SEARCH_RESULTS` | `3` | Search results per query |
| `OUTPUT_DIR` | `outputs` | Report export directory |

### Supported Models

| Provider | Model | Free Tier TPM |
|----------|-------|---------------|
| **Groq** | `llama-3.1-8b-instant` | 131,072 ✅ |
| **Groq** | `llama-3.3-70b-versatile` | 12,000 ⚠️ |
| **Gemini** | `gemini-2.0-flash` | ~15 req/min |

> 💡 **Tip:** For free-tier usage, `llama-3.1-8b-instant` on Groq is recommended due to its high TPM limit.

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## 💼 Resume Bullet

> Built a zero-cost multi-agent AI Research Assistant using CrewAI, Groq/Gemini, DuckDuckGo, and BeautifulSoup — featuring role-based agent orchestration with real-time web search, automated fact-checking, citation-aware report generation, retry logic with exponential backoff, and a Streamlit UI with Markdown/PDF export.

---

<div align="center">

**Built with ❤️ by [Omkar Pednekar](https://github.com/Omkar-ai-25)**

</div>
