import os
import json
from datetime import datetime, timezone
from uuid import uuid4

import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title='ResolveIQ | IT Service Desk', page_icon='🛠️', layout='wide')
st.markdown('''<style>
.block-container {padding-top: 2rem; max-width: 1450px;}
[data-testid="stSidebar"] {border-right: 1px solid #27364a;}
[data-testid="stMetric"] {background: #142238; border: 1px solid #293c55; border-radius: 12px; padding: 15px;}
[data-testid="stForm"] {border-radius: 14px; border-color: #293c55;}
.stButton button {border-radius: 9px;}
</style>''', unsafe_allow_html=True)

for key, value in {'result': None, 'demo_audit': {}, 'demo_feedback': [], 'context': None}.items():
    if key not in st.session_state:
        st.session_state[key] = value

with st.sidebar:
    st.title('ResolveIQ')
    st.caption('IT SERVICE DESK • ANALYST WORKSPACE')
    page = st.radio('Navigation', ['Analyze ticket', 'Ticket search', 'MTTR dashboard', 'Audit & export'])
    st.divider()
    demo = st.toggle('Demo mode', value=True, help='Synthetic examples only; no backend required.')
    base_url = st.text_input('FastAPI base URL', os.getenv('TICKET_API_URL', 'http://127.0.0.1:8000'), disabled=demo).rstrip('/')
    st.caption('Demo data • not live' if demo else 'Live API mode')
    if not demo and st.button('Check backend'):
        try:
            r = requests.get(base_url + '/health', timeout=5)
            r.raise_for_status()
            st.success('Backend reachable')
        except requests.RequestException:
            st.error('Backend unavailable. Check the URL and server.')
    st.divider()
    st.caption('Decision support only. No automatic fixes or ticket closure.')

# Adapt these request/response field names to the team's FastAPI Pydantic schemas.
def api(method, path, **kwargs):
    r = requests.request(method, base_url + path, timeout=90, **kwargs)
    r.raise_for_status()
    return r


def restricted(ticket):
    return str(ticket.get('is_restricted', False)).lower() not in {'false', '0', 'no', ''}


def visible_tickets(items):
    return [t for t in items if isinstance(t, dict) and not restricted(t)]


DEMO_TICKETS = [
    {'ticket_id': 'INC00041', 'title': 'VPN fails after password change', 'category': 'Network', 'subcategory': 'VPN', 'priority': 'P3', 'application': 'VPN', 'environment': 'Production', 'assignment_group': 'Network Support', 'status': 'Resolved', 'rerank_score': 9.4, 'root_cause': 'Stale credentials', 'resolution': 'Clear cached VPN credentials and sign in again.', 'excerpt': 'Clear cached VPN credentials and sign in again.', 'reason': 'Same symptom after password change.', 'is_restricted': False},
    {'ticket_id': 'INC00057', 'title': 'VPN rejects updated password', 'category': 'Network', 'subcategory': 'VPN', 'priority': 'P3', 'application': 'VPN', 'environment': 'Production', 'assignment_group': 'Network Support', 'status': 'Resolved', 'rerank_score': 9.1, 'root_cause': 'Stale credentials', 'resolution': 'Remove saved VPN credentials, then authenticate again.', 'excerpt': 'Remove saved VPN credentials, then authenticate again.', 'reason': 'Same authentication failure.', 'is_restricted': False},
    {'ticket_id': 'INC00063', 'title': 'VPN connection fails for employee', 'category': 'Network', 'subcategory': 'VPN', 'priority': 'P3', 'application': 'VPN', 'environment': 'Production', 'assignment_group': 'Network Support', 'status': 'Open', 'rerank_score': 8.7, 'root_cause': 'Not established', 'resolution': '', 'excerpt': '', 'reason': 'Potential open duplicate; investigate before acting.', 'is_restricted': False},
    {'ticket_id': 'INC00076', 'title': 'VPN authentication error', 'category': 'Network', 'subcategory': 'VPN', 'priority': 'P3', 'application': 'VPN', 'environment': 'Production', 'assignment_group': 'Network Support', 'status': 'Resolved', 'rerank_score': 8.5, 'root_cause': 'Stale credentials', 'resolution': 'Refresh the saved VPN login credentials.', 'excerpt': 'Refresh the saved VPN login credentials.', 'reason': 'Similar authentication error.', 'is_restricted': False},
    {'ticket_id': 'INC00082', 'title': 'VPN blocked by expired certificate', 'category': 'Network', 'subcategory': 'VPN', 'priority': 'P2', 'application': 'VPN', 'environment': 'Production', 'assignment_group': 'Network Support', 'status': 'Resolved', 'rerank_score': 7.9, 'root_cause': 'Expired certificate', 'resolution': 'Ask IT to renew the VPN certificate.', 'excerpt': 'Ask IT to renew the VPN certificate.', 'reason': 'Alternative cause of failed VPN connections.', 'is_restricted': False},
]

OUTCOMES = {
    'answered': ('Evidence-backed resolution', 'success'),
    'multiple_paths': ('Multiple possible resolution paths', 'warning'),
    'needs_clarification': ('More information required', 'warning'),
    'needs_human_review': ('Human review required', 'error'),
}


def demo_analysis(outcome):
    # A fixed synthetic scenario, NOT a classifier or a retrieval engine.
    items = [dict(t) for t in DEMO_TICKETS]
    recommendation = [{'steps': items[0]['resolution'], 'source_ticket': items[0]['ticket_id'], 'excerpt': items[0]['excerpt'], 'reason': items[0]['reason']}]
    if outcome == 'multiple_paths':
        recommendation.append({'steps': items[4]['resolution'], 'source_ticket': items[4]['ticket_id'], 'excerpt': items[4]['excerpt'], 'reason': items[4]['reason'], 'diagnostic_check': 'Check the certificate expiry date and authentication error code.'})
    if outcome in {'needs_clarification', 'needs_human_review'}:
        recommendation = []
    result = {'analysis_id': 'DEMO-' + uuid4().hex[:8], 'classification': {'category': 'Network', 'subcategory': 'VPN', 'priority': 'P3', 'assignment_group': 'Network Support', 'confidence': {'category': 1.0, 'subcategory': 1.0, 'priority': 0.8, 'assignment_group': 1.0}}, 'similar_tickets': items, 'outcome': outcome, 'recommendation': recommendation, 'question': 'What error code appears, and did the issue start after a password change?', 'escalation_reason': 'The evidence does not establish a reliable fix.', 'created_at': datetime.now(timezone.utc).isoformat(), 'mode': 'synthetic_demo'}
    st.session_state.demo_audit[result['analysis_id']] = result
    return result


def filters_ui(prefix):
    # Free text keeps the frontend independent of the backend's exact taxonomy.
    with st.expander('Optional filters'):
        cols = st.columns(3)
        fields = [('category', 'Category'), ('subcategory', 'Subcategory'), ('priority', 'Priority'), ('application', 'Application'), ('environment', 'Environment'), ('status', 'Status')]
        result = {}
        for i, (field, label) in enumerate(fields):
            with cols[i % 3]:
                if field == 'priority':
                    value = st.selectbox(label, ['', 'P1', 'P2', 'P3', 'P4'], key=prefix+field)
                else:
                    value = st.text_input(label, key=prefix+field, placeholder='Any')
                if value.strip():
                    result[field] = value.strip()
        return result


def feedback(analysis_id, target_type, target_id, key):
    if not analysis_id:
        st.caption('Feedback unavailable: missing analysis ID.')
        return
    with st.expander('Analyst feedback', expanded=False):
        with st.form('feedback_' + key):
            verdict = st.radio('Verdict', ['Useful', 'Incorrect', 'Unresolved'], horizontal=True, key=key+'verdict')
            comment = st.text_area('Comment / correction', key=key+'comment')
            corrected = {}
            if verdict == 'Incorrect':
                # form widgets update only after submit, so provide corrections outside this branch below
                pass
            c1, c2 = st.columns(2)
            with c1:
                cat = st.text_input('Correct category (optional)', key=key+'cat')
                sub = st.text_input('Correct subcategory (optional)', key=key+'sub')
            with c2:
                pri = st.selectbox('Correct priority (optional)', ['', 'P1', 'P2', 'P3', 'P4'], key=key+'pri')
                group = st.text_input('Correct assignment group (optional)', key=key+'group')
            submitted = st.form_submit_button('Save feedback')
        if submitted:
            corrected = {k:v for k,v in {'category':cat, 'subcategory':sub, 'priority':pri, 'assignment_group':group}.items() if v.strip()}
            payload = {'analysis_id': analysis_id, 'target_type': target_type, 'target_id': target_id, 'verdict': verdict.lower(), 'comment': comment, 'corrected_labels': corrected}
            try:
                if demo:
                    st.session_state.demo_feedback.append(payload)
                else:
                    api('POST', '/feedback', json=payload)
                st.success('Demo feedback saved for this session.' if demo else 'Feedback saved.')
            except (requests.RequestException, ValueError):
                st.error('Could not save feedback. Check the backend schema and connection.')


def show_matches(items, analysis_id=None):
    items = visible_tickets(items)
    if not items:
        st.info('No visible matching tickets returned.')
    for i, t in enumerate(items):
        ticket_id = str(t.get('ticket_id', 'Unknown'))
        with st.container(border=True):
            left, right = st.columns([4, 1])
            with left:
                st.markdown(f'**{ticket_id} · {t.get("title", "Untitled")}**')
                st.caption(f'{t.get("category", "—")} / {t.get("subcategory", "—")} · {t.get("priority", "—")} · {t.get("status", "—")}')
            with right:
                score = t.get('rerank_score', t.get('score'))
                if isinstance(score, (int, float)):
                    st.metric('Match score', f'{score:g}')
            if t.get('open_duplicate') is True or str(t.get('status', '')).lower() == 'open':
                st.warning('Potential open duplicate — analyst verification required.')
            st.write('Root cause:', t.get('root_cause') or 'Not established')
            if t.get('excerpt'):
                st.caption('Evidence excerpt')
                st.write(t['excerpt'])
            if t.get('reason'):
                st.caption('Match reason')
                st.write(t['reason'])
            if analysis_id:
                feedback(analysis_id, 'match', ticket_id, f'{analysis_id}_match_{i}')


def show_result(r):
    st.divider()
    st.subheader('Analysis results')
    analysis_id = r.get('analysis_id', r.get('id'))
    st.caption(f'Analysis ID: {analysis_id or "Not returned"}')
    classification = r.get('classification') or {}
    confidence = classification.get('confidence', r.get('confidence', {}))
    fields = [('category', 'Category'), ('subcategory', 'Subcategory'), ('priority', 'Priority'), ('assignment_group', 'Assignment group')]
    for col, (field, label) in zip(st.columns(4), fields):
        with col:
            value = classification.get(field, '—')
            conf = confidence.get(field) if isinstance(confidence, dict) else None
            if isinstance(value, dict):
                conf = value.get('confidence', conf)
                value = value.get('label', value.get('value', '—'))
            st.metric(label, str(value))
            if isinstance(conf, (int,float)) and 0 <= conf <= 1:
                st.progress(float(conf), text=f'{conf:.0%} neighbour agreement')
    if isinstance(confidence, (int,float)) and 0 <= confidence <= 1:
        st.caption(f'Overall confidence returned by backend: {confidence:.0%}')
    matches, recommendations = st.tabs(['Similar tickets', 'Resolution & evidence gate'])
    items = visible_tickets(r.get('similar_tickets') or [])
    with matches:
        show_matches(items[:5], analysis_id)
    with recommendations:
        outcome = r.get('outcome', 'unknown')
        label, level = OUTCOMES.get(outcome, ('Unknown outcome — analyst review required', 'warning'))
        getattr(st, level)(label)
        if outcome == 'needs_clarification':
            st.write(r.get('question') or r.get('clarifying_question') or 'Please provide more details before requesting a fix.')
        elif outcome == 'needs_human_review':
            st.write(r.get('escalation_reason') or 'Escalate to an IT analyst. No fix recommended.')
        elif outcome in {'answered', 'multiple_paths'}:
            recs = r.get('recommendation', r.get('recommendations', [])) or []
            if isinstance(recs, dict):
                recs = recs.get('paths', [recs])
            if not isinstance(recs, list):
                recs = []
            visible_by_id = {t.get('ticket_id'): t for t in items}
            shown = 0
            for i, rec in enumerate(recs[:1 if outcome == 'answered' else 3]):
                if not isinstance(rec, dict):
                    continue
                source = rec.get('source_ticket', rec.get('source_ticket_id'))
                excerpt = rec.get('excerpt', '')
                # Additional display guard, not a replacement for server-side validation.
                if not isinstance(source, str) or source not in visible_by_id or not excerpt:
                    st.warning('A recommendation was withheld because its visible citation is incomplete.')
                    continue
                t = visible_by_id[source]
                source_text = ' '.join(str(t.get(k) or '') for k in ('excerpt', 'resolution', 'description'))
                if str(excerpt) not in source_text:
                    st.warning('A recommendation was withheld because its excerpt could not be verified.')
                    continue
                shown += 1
                with st.container(border=True):
                    st.markdown(f'**Resolution path {i+1}**')
                    steps = rec.get('steps', rec.get('resolution', ''))
                    if isinstance(steps, list):
                        for j, step in enumerate(steps, 1):
                            st.write(f'{j}. {step}')
                    else:
                        st.write(steps)
                    st.caption(f'Source: {source}')
                    st.write(excerpt)
                    st.write('Reason:', rec.get('reason', 'Not provided'))
                    if rec.get('diagnostic_check'):
                        st.info(rec['diagnostic_check'])
                    feedback(analysis_id, 'recommendation', str(rec.get('id', i)), f'{analysis_id}_rec_{i}')
            if not shown:
                st.info('No verifiable recommendation to display. Request human review.')
        st.caption('An analyst must validate recommendations before taking action.')


# Prevent stale demo output from appearing as live output when switching modes or endpoints.
context = ('demo',) if demo else ('live', base_url)
if st.session_state.context != context:
    st.session_state.result = None
    st.session_state.context = context

if page == 'Analyze ticket':
    st.title('AI ticket analysis')
    st.caption('Classify incidents, find similar cases and review cited resolutions.')
    if demo:
        st.info('Synthetic demo: the chosen scenario controls fixed output; your text is not analyzed or sent to a backend.')
        scenario = st.selectbox('Demo evidence-gate scenario', list(OUTCOMES), format_func=lambda x: OUTCOMES[x][0])
    with st.form('analyze'):
        title = st.text_input('Ticket title', value='VPN fails after password change' if demo else '', max_chars=300)
        description = st.text_area('Issue description', value='VPN authentication fails after updating my password.' if demo else '', height=140)
        selected_filters = filters_ui('analyze_')
        submit = st.form_submit_button('Analyze ticket', type='primary', use_container_width=True)
    if submit:
        st.session_state.result = None
        if not title.strip() or not description.strip():
            st.warning('Please enter both a title and a description.')
        else:
            try:
                with st.spinner('Analyzing ticket...'):
                    if demo:
                        result = demo_analysis(scenario)
                    else:
                        result = api('POST', '/analyze', json={'title': title.strip(), 'description': description.strip(), 'filters': selected_filters}).json()
                    if not isinstance(result, dict):
                        raise ValueError('Unexpected response')
                    st.session_state.result = result
            except (requests.RequestException, ValueError):
                st.error('Analysis failed. Check the API connection and request/response schema.')
    if st.session_state.result:
        show_result(st.session_state.result)
elif page == 'Ticket search':
    st.title('Historical ticket search')
    with st.form('search'):
        query = st.text_input('Search historical tickets', placeholder='VPN, MFA, printer...')
        f = filters_ui('search_')
        search = st.form_submit_button('Search', type='primary')
    if search:
        try:
            if demo:
                items = [t for t in DEMO_TICKETS if query.casefold() in ' '.join(str(t.get(k,'')) for k in ('title','category','resolution')).casefold() and all(str(t.get(k,'')).casefold()==v.casefold() for k,v in f.items())]
            else:
                data = api('GET', '/tickets/search', params={'q': query, **f}).json()
                items = data if isinstance(data, list) else data.get('tickets', data.get('results', []))
            show_matches(items)
        except (requests.RequestException, ValueError, AttributeError):
            st.error('Search failed. Check the backend and search parameter names.')
elif page == 'MTTR dashboard':
    st.title('Resolution performance')
    st.caption('Mean Time to Resolve • manual vs AI-assisted')
    try:
        data = {'manual_mttr_minutes': 48, 'assisted_mttr_minutes': 32, 'sample_size': 60} if demo else api('GET', '/mttr').json()
        if demo:
            st.warning('Illustrative synthetic metrics, not measured hackathon results.')
        manual, assisted = data.get('manual_mttr_minutes'), data.get('assisted_mttr_minutes')
        sample = data.get('sample_size', '—')
        if all(isinstance(x,(int,float)) for x in (manual,assisted)):
            improvement = (manual-assisted)/manual*100 if manual > 0 else None
            a,b,c,d = st.columns(4)
            a.metric('Manual MTTR', f'{manual:g} min')
            b.metric('Assisted MTTR', f'{assisted:g} min')
            c.metric('MTTR reduction', f'{improvement:.1f}%' if improvement is not None else '—')
            d.metric('Sample size', sample)
            st.bar_chart(pd.DataFrame({'Minutes': [manual, assisted]}, index=['Manual', 'AI-assisted']))
        else:
            st.info('MTTR values were not returned in the expected fields.')
        if not demo:
            st.caption('Check backend methodology: synthetic queue/fix times vs measured recommendation/review times.')
    except (requests.RequestException, ValueError, AttributeError):
        st.error('Could not retrieve MTTR metrics.')
else:
    st.title('Audit & export')
    st.caption('Retrieve analysis records and download the redacted backend export.')
    if demo:
        st.info('Demo audit and feedback are session-only and contain synthetic cases.')
        ids = list(st.session_state.demo_audit)
        if ids:
            selected = st.selectbox('Analysis ID', ids)
            st.json({'analysis': st.session_state.demo_audit[selected], 'feedback': [x for x in st.session_state.demo_feedback if x['analysis_id']==selected]})
            records = list(st.session_state.demo_audit.values())
            st.download_button('Download demo JSON', json.dumps({'analyses':records,'feedback':st.session_state.demo_feedback}, indent=2), 'demo_audit.json', 'application/json')
            st.download_button('Download demo CSV', pd.DataFrame([{'analysis_id':x['analysis_id'], 'outcome':x['outcome'], 'created_at':x['created_at']} for x in records]).to_csv(index=False), 'demo_audit.csv', 'text/csv')
        else:
            st.info('Run a demo analysis first.')
    else:
        st.caption('Live audit and export rely on server-side masking and restricted-record exclusion.')
        aid = st.text_input('Analysis ID')
        if st.button('Load audit record') and aid.strip():
            try:
                from urllib.parse import quote
                st.json(api('GET', '/analyses/' + quote(aid.strip(), safe='')).json())
            except (requests.RequestException, ValueError):
                st.error('Could not load audit record.')
        fmt = st.selectbox('Export format', ['csv', 'json'])
        if st.button('Prepare export'):
            try:
                res = api('GET', '/export', params={'format': fmt})
                st.download_button('Download export', res.content, f'audit.{fmt}', 'text/csv' if fmt=='csv' else 'application/json')
            except requests.RequestException:
                st.error('Export unavailable.')
