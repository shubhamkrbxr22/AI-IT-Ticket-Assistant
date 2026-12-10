"""Pipeline: run every step on one new ticket and return one result.

    mask -> search -> classify -> rerank -> gate -> recommend -> save

The screen and the evaluation both call analyze(ticket). The assistant only
analyses and recommends; it never changes a ticket.

Run from the project root to try it:  python -m src.pipeline
"""
from datetime import datetime

from src.classifier import classify
from src.gate import gate
from src.masking import mask
from src.recommender import recommend
from src.reranker import rerank
from src.search import search
from src.store import save_analysis


def now() -> str:
    """Returns the current time as text, for example '2026-12-10T10:00:05'."""
    return datetime.now().isoformat(timespec="seconds")


def analyze(ticket: dict, save: bool = True, exclude_id: str | None = None) -> dict:
    """Take a new ticket: {"title": ..., "description": ..., "filters": {...}}.
    Returns the full result: labels, similar tickets, outcome and recommendation.
    save=False skips the audit record, and exclude_id leaves one past ticket out
    of the search; both are only used by the evaluation."""
    created_at = now()
    filters = ticket.get("filters") or {}

    # 1. Hide personal data. Everything after this line only sees masked text.
    title = mask(ticket.get("title", ""))
    description = mask(ticket.get("description", ""))
    text = (title + " " + description).strip()

    # 2. Find the 20 most similar past tickets.
    found = search(text, filters, exclude_id=exclude_id)

    # 3. Label the ticket, using the five nearest tickets.
    classification = classify(text, found)

    # 4. Let the LLM score the 20 and keep the best five.
    similar = rerank(text, found)
    for item in similar:
        item["description"] = mask(item["description"])  # shown on screen, so masked too

    # 5. Decide whether the evidence is good enough to recommend a fix.
    outcome = gate(text, similar)

    # 6. Write the fix with citations. No checked evidence means no recommendation.
    recommendation = recommend(text, outcome, similar)
    if outcome in ("answered", "multiple_paths") and not recommendation["paths"]:
        outcome = "needs_human_review"

    result = {
        "ticket": {"title": title, "description": description, "filters": filters},
        "classification": classification,
        "similar": similar,
        "outcome": outcome,
        "recommendation": recommendation,
        "timestamps": {"created_at": created_at, "recommended_at": now()},
    }

    # 7. Keep an audit record. The id is used later to attach analyst feedback.
    if save:
        result["analysis_id"] = save_analysis(result)
    return result


if __name__ == "__main__":
    examples = [
        {"title": "Outlook very slow", "description": "Outlook takes minutes to open emails, "
         "other apps are fine. Call me on +91-90000-00011."},
        {"title": "help", "description": "system not working please fix"},
        {"title": "Badge reader rejects card", "description": "The badge reader at the lab door "
         "rejects my access card since this morning."},
    ]
    for example in examples:
        result = analyze(example, save=False)
        labels = result["classification"]
        print("\nTicket: ", example["title"])
        print("Labels: ", labels["category"], "/", labels["subcategory"], "/",
              labels["priority"], "/", labels["assignment_group"])
        print("Outcome:", result["outcome"])
        for path in result["recommendation"]["paths"]:
            cited = ", ".join(item["ticket_id"] for item in path["evidence"])
            print("  Cause:", path["root_cause"])
            print("  Cited:", cited)
        if result["recommendation"]["clarifying_question"]:
            print("  Ask:  ", result["recommendation"]["clarifying_question"])
