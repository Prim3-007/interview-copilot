# Interview Copilot

AI-powered interview preparation. Feed it a Job Description, Resume, and Company Name — get a high-signal prep package with real web research, gap analysis, 15 targeted questions, system design scenarios, and smart questions to ask.

**100% Free** — uses open-source HuggingFace models locally.

---

## Quick Start

```bash
# 1. Setup (one time)
chmod +x setup.sh && ./setup.sh

# 2. Run
source venv/bin/activate
python3 app.py
```

Open **http://localhost:5000** in your browser.

---

## What You Get

| Feature | Details |
|---|---|
| **Tech Stack Reality Check** | Live research on what they *actually* use (GitHub repos, eng blog, StackShare) |
| **NLP Gap Analysis** | Semantic skill matching with green/yellow/red flags |
| **15 Targeted Questions** | 5 technical (gap-focused) + 5 system design + 5 behavioral |
| **System Design Scenarios** | Based on the company's real domain and products |
| **Culture Signals** | From Glassdoor, review sites, and company research |
| **5 Smart Questions to Ask** | Company-specific, shows you did your homework |
| **Multiple Input Formats** | Upload PDF, DOCX, TXT, or paste directly |
| **Streaming Progress** | Real-time SSE updates as each phase completes |

---

## How It Works

```mermaid
graph LR
    A[JD + Resume + Company] --> B[Web Research]
    B --> C[NLP Analysis]
    C --> D[Question Engineering]
    D --> E[Prep Package .md]
```

1. **Web Research** — DuckDuckGo + GitHub API (free, no API keys)
2. **NLP Analysis** — KeyBERT + sentence-transformers (`all-MiniLM-L6-v2`)
3. **Question Engineering** — Template bank enriched with gap analysis
4. **Output** — Structured Markdown with tables, rubrics, and scores

---

## Project Structure

```
Prep/
├── app.py                     # Flask web server (entry point)
├── researcher.py              # Web research (DuckDuckGo, GitHub)
├── analyzer.py                # NLP skill extraction & matching
├── generator.py               # Prep package + question generation
├── requirements.txt           # Python dependencies
├── setup.sh                   # One-command setup
├── static/
│   ├── index.html             # Web app UI
│   ├── css/style.css          # Dark theme + glassmorphism
│   └── js/app.js              # Frontend logic
├── .agents/workflows/
│   ├── start-prep.md          # CLI workflow
│   └── generate-scorecard.md  # Post-interview scorecard
├── templates/                 # JD/Resume fill-in templates
└── output/                    # Generated prep packages
```

---

## CLI Workflows (Alternative)

If you prefer the command-line workflow:

| Command | When | What |
|---|---|---|
| `/start-prep` | Before interview | Full prep package |
| `/generate-scorecard` | After interview | Hire/No-Hire scorecard |

---

## Tech Stack

- **Backend**: Python, Flask
- **NLP**: KeyBERT, sentence-transformers (HuggingFace)
- **Research**: DuckDuckGo Search, GitHub API
- **Frontend**: Vanilla HTML/CSS/JS, marked.js
- **Model**: `all-MiniLM-L6-v2` (~80MB, runs on CPU)

All dependencies are free and open source. No API keys required.
