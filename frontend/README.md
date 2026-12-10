# ResolveIQ — Streamlit frontend

Run from this folder:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Demo mode is enabled by default. It uses fixed, synthetic VPN tickets and illustrative metrics, not a real AI analysis. Select any of the four evidence gate outcomes to demonstrate the flow. Demo audit/feedback are session-only; analysis filters do not affect the fixed demo scenario. Ticket search demo filters do work.

For live mode, start the team's FastAPI server, turn off Demo mode and enter the API base URL. This frontend assumes the following API contract; align the keys in `app.py` with the team's actual Pydantic/OpenAPI schemas before integration:

- `POST /analyze`: `{title, description, filters}`. Response: `{analysis_id, classification: {category, subcategory, priority, assignment_group, confidence: {category, subcategory, priority, assignment_group}}, similar_tickets: [...], outcome, recommendation: [{steps, source_ticket, excerpt, reason}], question, escalation_reason}`. Ticket fields include `ticket_id`, `title`, `category`, `subcategory`, `priority`, `status`, `root_cause`, `rerank_score`, `resolution`, `excerpt`, `reason`, `is_restricted`.
- `POST /feedback`: `{analysis_id, target_type, target_id, verdict, comment, corrected_labels}`.
- `GET /tickets/search?q=...&category=...` (optional filters: category, subcategory, priority, application, environment, status).
- `GET /analyses/{id}`: redacted audit record.
- `GET /mttr`: `{manual_mttr_minutes, assisted_mttr_minutes, sample_size}`.
- `GET /export?format=csv` or `json`: server-generated redacted export.
- `GET /health`: HTTP success for healthy server.

The backend must enforce analyst authentication/authorization, PII masking, exclusion of restricted tickets from all responses and exports, citation validation, and persistence. The frontend provides an additional visible-citation check but is not a security boundary. It never applies fixes or closes ITSM tickets. Do not expose live mode to untrusted users without access controls. No live backend was supplied; integration has not been verified.
