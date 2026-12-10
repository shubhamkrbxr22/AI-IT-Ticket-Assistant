# Teammate 3 plan: screen, test tickets, documents

**Project:** Intelligent IT Ticket Analysis and Resolution Assistant

**Your files:** `ui/app.py`, `ui/sample_result.json`, `data/vague_tickets.csv`, `docs/examples.md`, `README.md`

**Your branch:** work on your own branch and commit small.

## What your part does

You build what the judges see and read:

- The Streamlit screen where an analyst enters a ticket and reviews the result.
- The feedback buttons and the MTTR page.
- 20 vague test tickets.
- The three worked examples and the README.

**Nothing blocks you.** Tasks 1 to 7 need no search, no LLM and no API key. You build against a sample result first and connect the real system at the end.

## Tasks in order

| Order | Task | What to write | Done when |
| --- | --- | --- | --- |
| 1 | Sample result | Save the agreed result shape (below) as `ui/sample_result.json`. Build everything against it first. | File loads with `json.load` |
| 2 | Input form | A Streamlit form: title, description, and six filters. Fill the dropdown options from `data/tickets_all.csv`. | Submit prints the ticket dict |
| 3 | Result view | Four blocks: labels, outcome badge, recommendation with evidence cards, similar tickets table. | The sample result displays fully |
| 4 | Feedback | Three buttons beside each similar ticket and beside the recommendation, plus a comment box. | A click writes a row |
| 5 | Other outcomes | Make the view handle all four outcomes. Make three more sample JSON files to test them. | All four display without errors |
| 6 | MTTR page | A second page with the manual and assisted numbers. | Page loads |
| 7 | Vague tickets | 20 vague tickets written by hand. | 20 rows in the CSV |
| 8 | Connect | Replace the sample JSON with the real `analyze(ticket)` call. | A real ticket runs end to end |
| 9 | Documents | Three worked examples, then the README. | Both files complete |

## Details for each task

### Task 2: input form

| Filter | Column in the CSV | Widget |
| --- | --- | --- |
| Application | application | Multi-select |
| Category | category | Multi-select |
| Date | created_at | From and to date pickers |
| Status | status | Multi-select (Resolved, Open) |
| Assignment group | assignment_group | Multi-select |
| Environment | environment | Multi-select (Production, UAT, Dev) |

The form produces this dict:

```json
{"title": "...", "description": "...", "filters": {"application": ["VPN"], "environment": ["Production"]}}
```

### Task 3: result view

Write one function per block so the page reads top to bottom.

| Function | Shows |
| --- | --- |
| `show_labels(result)` | Category, subcategory, priority, assignment group, each with its confidence. Under 0.6, add the words "please confirm". |
| `show_outcome(result)` | A coloured badge for the outcome. |
| `show_recommendation(result)` | Root cause and numbered steps. One expander per evidence card with ticket ID, quote and reason. |
| `show_similar(result)` | A table of similar tickets with status and scores. Add a warning line when a strong match is still Open: "possible duplicate of an open incident". |

### Task 4: feedback

- Three buttons: **Useful**, **Incorrect**, **Unresolved**.
- They appear beside each similar ticket and once beside the recommendation.
- Each click calls `save_feedback(analysis_id, target, verdict, comment)` from `src/store.py`. `target` is the ticket ID, or the word `recommendation`.
- Until `store.py` is ready, print the values instead.

### Task 5: the four outcomes

| Outcome | What the screen shows |
| --- | --- |
| `answered` | One recommendation with evidence cards |
| `multiple_paths` | Up to three recommendations, each with its own evidence, and the check that tells them apart |
| `needs_clarification` | The clarifying question; no recommendation |
| `needs_human_review` | The similar tickets for reference and the message "send to the assignment group"; no recommendation |

### Task 6: MTTR page

- Call `mttr_report()` from `src/store.py`.
- Show two `st.metric` boxes (manual and assisted, in hours) and a small table by priority.
- Add one line of text: "Baseline times come from synthetic historical tickets."

### Task 7: vague tickets

- File: `data/vague_tickets.csv` with two columns, `title` and `description`.
- 20 rows that give no real detail, for example "system not working", "need help urgently", "it is broken again", "please check my issue".
- These test that the assistant asks a question and does not guess.

### Task 8: connect

```python
from src.pipeline import analyze
result = analyze(ticket)
```

Run the screen with:

```powershell
streamlit run ui/app.py
```

### Task 9: documents

**`docs/examples.md`: three worked examples**

1. A clear duplicate: one cited fix.
2. A look-alike trap: two possible causes, returned as several paths.
3. A vague ticket: a clarifying question, no recommendation.

Each example shows the input ticket, the classification, the similar tickets, the recommendation and the source evidence.

**`README.md`**

- What the project does, in three lines.
- Setup and run steps.
- Architecture summary (one paragraph and the diagram).
- Key assumptions, including that the ticket data is synthetic.
- Design trade-offs.

## The agreed result shape

This is what `analyze(ticket)` returns and what your screen displays. Save it as `ui/sample_result.json`. Do not change it without telling the other two.

```json
{
  "ticket": {"title": "...", "description": "...", "filters": {}},
  "classification": {"category": "Network", "subcategory": "VPN", "priority": "P2",
                     "assignment_group": "Network Ops",
                     "confidence": {"category": 0.8, "subcategory": 0.8,
                                    "priority": 0.6, "assignment_group": 0.8}},
  "similar": [
    {"ticket_id": "INC00142", "title": "...", "status": "Resolved",
     "bm25_rank": 1, "vector_rank": 2, "fused_score": 0.0325,
     "rerank_score": 9, "cause_label": "..."}
  ],
  "outcome": "answered",
  "recommendation": {
    "paths": [
      {"root_cause": "...", "steps": ["...", "..."],
       "evidence": [{"ticket_id": "INC00142", "quote": "...", "reason": "..."}]}
    ],
    "confidence": "high",
    "clarifying_question": null
  },
  "timestamps": {"created_at": "...", "recommended_at": "..."}
}
```

## Simple-code rules for the whole team

1. One job per file, one job per function. If a function passes 30 lines, split it.
2. Plain functions and dicts. No classes, no frameworks.
3. Clear names: `show_labels`, `show_recommendation`, `show_similar`. No abbreviations.
4. A two-line comment at the top of every function: what goes in, what comes out.
5. Constants at the top of the file: file paths, the 0.6 confidence limit.
6. Every file runs by itself.
7. Do not change the agreed result shape without telling the other two.
8. Small commits on your own branch.
