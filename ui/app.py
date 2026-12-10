import json
import sys
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
UI_DIRECTORY = PROJECT_ROOT / "ui"
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(UI_DIRECTORY))

from components.input_form import create_ticket_form
from components.result_view import display_result


SAMPLE_FILES = {
    "Answered": UI_DIRECTORY / "sample_result.json",
    "Multiple paths": UI_DIRECTORY / "samples" / "multiple_paths.json",
    "Needs clarification": UI_DIRECTORY / "samples" / "needs_clarification.json",
    "Needs human review": UI_DIRECTORY / "samples" / "needs_human_review.json",
}

st.set_page_config(
    page_title="IT Ticket Analysis Assistant",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded",
)

with st.sidebar:
    st.title("IT Ticket Assistant")
    st.caption("Evidence-backed IT support analysis")
    st.divider()
    st.page_link("pages/2_MTTR_Report.py", label="MTTR Report", icon="📊")
    st.divider()
    st.caption("Demo mode: analysis outcomes are loaded from sample JSON files.")
    selected_sample = st.selectbox("Demo outcome", list(SAMPLE_FILES))

st.title("Intelligent IT Ticket Analysis Assistant")
st.write(
    "Submit an incident to explore classification, similar tickets, "
    "and evidence-backed resolution recommendations."
)
st.divider()

ticket = create_ticket_form()

if ticket:
    st.success("Ticket submitted successfully.")
    with st.expander("View submitted ticket"):
        st.json(ticket)

    sample_path = SAMPLE_FILES[selected_sample]
    try:
        with sample_path.open("r", encoding="utf-8") as file:
            result = json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        st.error(f"Could not load the selected demo response: {error}")
    else:
        if not isinstance(result, dict) or result.get("outcome") not in {
            "answered",
            "multiple_paths",
            "needs_clarification",
            "needs_human_review",
        }:
            st.error("The selected demo response has an invalid result format.")
        else:
            result["ticket"] = ticket
            st.divider()
            display_result(result)
            st.divider()
            st.caption(
                "This is a demonstration response. Live ticket analysis is not connected yet."
            )
else:
    st.info("Enter a ticket title and description, then select Analyze Ticket.")
