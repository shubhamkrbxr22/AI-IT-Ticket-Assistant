# HCL Hackathon

Project repository for the HCL Hackathon.

## Overview

<!-- Add a brief description of your project, problem statement, and solution here. -->

## Prerequisites

- Python 3.11 (configured in `.venv`, Python 3.11.9)

## Setup

1. Activate the virtual environment:

   **PowerShell (Windows):**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   **Command Prompt (Windows):**
   ```cmd
   .venv\Scripts\activate.bat
   ```

2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and put your OpenAI API key in it.

## Usage

<!-- Add instructions on how to run the application or scripts. -->

## Project Structure

```text
HCL_hackthon/
├── data/
│   └── tickets_all.csv       # 1,000 historical tickets (synthetic)
├── docs/                     # work plans for the team
├── src/
│   ├── data.py               # load tickets, drop restricted ones, allowed labels
│   ├── embeddings.py         # OpenAI embeddings, with a local cache
│   ├── search.py             # hybrid search: BM25 + embeddings, filters
│   ├── llm.py                # ask_json: one LLM call that returns a dict
│   ├── masking.py            # hide emails, phone numbers, employee IDs
│   ├── classifier.py         # category, subcategory, priority, assignment group
│   ├── reranker.py           # LLM scores the similar tickets, names root causes
│   ├── gate.py               # evidence gate: answer, several paths, or hand off
│   ├── recommender.py        # cited resolution steps
│   ├── pipeline.py           # analyze(ticket): runs every step in order
│   ├── store.py              # SQLite audit record, feedback, MTTR report
│   └── api/main.py           # FastAPI health endpoint
├── ui/
│   └── app.py                # Streamlit screen
├── scripts/
│   └── eval_retrieval.py     # Recall@5 and MRR for the search
├── tests/                    # pytest tests
├── .env.example              # copy to .env and add your OpenAI key
├── requirements.txt
└── README.md
```

Each file in `src/` can be run by itself to see it work, for example
`python -m src.search`.

Still being built: `ui/app.py`.

To analyse a few sample tickets end to end, run `python -m src.pipeline`.

## Team

<!-- Add team member names and roles here. -->
