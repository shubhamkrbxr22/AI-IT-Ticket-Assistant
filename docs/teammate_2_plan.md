# Teammate 2 plan: LLM helper, masking, classifier, storage

**Project:** Intelligent IT Ticket Analysis and Resolution Assistant

**Your files:** `src/llm.py`, `src/masking.py`, `src/classifier.py`, `src/store.py`

**Your branch:** work on your own branch and commit small.

## What your part does

You build four small pieces that the rest of the system calls:

- A helper that sends a prompt to the LLM and returns JSON.
- A function that hides personal data before any text goes to the LLM.
- The classifier that labels a new ticket.
- The SQLite storage for the audit record, feedback and MTTR numbers.

## Tasks in order

| Order | Task | What to write | Done when |
| --- | --- | --- | --- |
| 1 (first 30 minutes) | `llm.py` | One function `ask_json(prompt) -> dict`. It reads `OPENAI_API_KEY` from `.env`, calls the model asking for JSON, parses the reply, and retries once if the JSON is broken. Keep the model name in one constant at the top. | `ask_json('Reply with {"ok": true}')` returns `{"ok": True}` |
| 2 | `masking.py` | One function `mask(text) -> str`. Three regexes: emails to `[EMAIL]`, 10-digit numbers to `[PHONE]`, employee IDs to `[EMP_ID]`. | Ticket `INC00072` has no `@` after masking |
| 3 | `classifier.py` | `classify(text, neighbours) -> dict`. Build a prompt with the allowed labels, the five neighbour tickets and their labels, and the new ticket. Call `ask_json`. If a returned label is not in the allowed list, use the most common label among the neighbours. | Returns four labels and four confidences for a test ticket |
| 4 | `store.py` | Four SQLite tables and five functions (listed below). | Save one sample result, read it back, get the same data |
| 5 | MTTR | Fill in `mttr_report()`. | Returns the manual and assisted numbers as a dict |

**Task 1 comes first.** The reranker and recommender cannot start until `ask_json` exists. Push it as soon as it works.

## Details for each task

### Task 1: `llm.py`

```python
MODEL = "..."   # one place to change the model

def ask_json(prompt: str) -> dict:
    """Send a prompt to the LLM. Return the reply parsed as a dict."""
```

- Load the key with `python-dotenv` (`load_dotenv()`), then `os.environ["OPENAI_API_KEY"]`.
- Ask the model to reply in JSON only.
- If `json.loads` fails, call once more. If it fails again, raise an error with the raw reply in the message.

### Task 2: `masking.py`

```python
def mask(text: str) -> str:
    """Replace emails, phone numbers and employee IDs with placeholders."""
```

- 16 tickets in the data contain emails such as `name@example.com`. Use them as your test.

### Task 3: `classifier.py`

```python
def classify(text: str, neighbours: list[dict]) -> dict:
    """Label a new ticket using the five most similar past tickets."""
```

- **Input `neighbours`:** five dicts from search, each with `title`, `description`, `category`, `subcategory`, `priority`, `assignment_group`.
- **Allowed labels:** read them from `data/tickets_all.csv` (5 categories, 15 subcategories, P1 to P4, 6 assignment groups). Do not type them by hand.
- **Confidence:** for each field, count the neighbours that have the same label as the answer and divide by 5. Do not ask the LLM how sure it is.
- **Until search is ready:** test with five tickets picked by hand from the CSV.

Output shape:

```json
{
  "category": "Network",
  "subcategory": "VPN",
  "priority": "P2",
  "assignment_group": "Network Ops",
  "confidence": {
    "category": 0.8,
    "subcategory": 0.8,
    "priority": 0.6,
    "assignment_group": 0.8
  }
}
```

### Task 4: `store.py`

| Table | One row per | Columns |
| --- | --- | --- |
| analyses | analysis | id, created_at, ticket_json, classification_json, outcome, recommendation_json |
| evidence | candidate ticket | analysis_id, ticket_id, bm25_rank, vector_rank, fused_score, rerank_score, cited, quote, reason |
| feedback | verdict | analysis_id, target, verdict, comment, created_at |
| ticket_timing | analysis | analysis_id, created_at, recommended_at, decided_at, resolved_at, handled_by |

Functions:

```python
def init_db() -> None
def save_analysis(result: dict) -> int          # returns the analysis id
def save_feedback(analysis_id: int, target: str, verdict: str, comment: str = "") -> None
def get_analysis(analysis_id: int) -> dict      # the full audit record
def mttr_report() -> dict
```

- Use the built-in `sqlite3` module. No ORM.
- Store lists and dicts as JSON text with `json.dumps`, and read them with `json.loads`.
- `verdict` is one of `useful`, `incorrect`, `unresolved`.
- `target` is a ticket ID (feedback on a match) or the word `recommendation`.

### Task 5: `mttr_report()`

- **Manual baseline:** mean of `resolved_at - created_at` over the resolved tickets in the CSV, overall and per priority.
- **Assisted:** mean time from `created_at` to `decided_at` in the `ticket_timing` table.
- Return both in one dict, in hours.

## The agreed result shape

`save_analysis(result)` receives exactly this from `analyze(ticket)`. Do not change it without telling the other two.

```json
{
  "ticket": {"title": "...", "description": "...", "filters": {}},
  "classification": {"category": "...", "subcategory": "...", "priority": "...",
                     "assignment_group": "...", "confidence": {}},
  "similar": [
    {"ticket_id": "INC00142", "title": "...", "status": "Resolved",
     "bm25_rank": 1, "vector_rank": 2, "fused_score": 0.0325,
     "rerank_score": 9, "cause_label": "..."}
  ],
  "outcome": "answered",
  "recommendation": {
    "paths": [
      {"root_cause": "...", "steps": ["..."],
       "evidence": [{"ticket_id": "INC00142", "quote": "...", "reason": "..."}]}
    ],
    "confidence": "high",
    "clarifying_question": null
  },
  "timestamps": {"created_at": "...", "recommended_at": "..."}
}
```

`outcome` is one of `answered`, `multiple_paths`, `needs_clarification`, `needs_human_review`.

## Simple-code rules for the whole team

1. One job per file, one job per function. If a function passes 30 lines, split it.
2. Plain functions and dicts. No classes, no frameworks.
3. Clear names: `search`, `classify`, `rerank`, `recommend`, `save_analysis`. No abbreviations.
4. A two-line comment at the top of every function: what goes in, what comes out.
5. Constants at the top of the file: model name, threshold, top-k, file paths.
6. Every file runs by itself: end it with a small `if __name__ == "__main__":` block that tries one example and prints the result.
7. Do not change the agreed result shape without telling the other two.
8. Small commits on your own branch.
