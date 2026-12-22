import html, json
import streamlit as st
from guardrails import CHECKS, slack_payload
from synthetic_data import COLD, DISCOVERY, GRADES
from report_export import summary_md

st.set_page_config(page_title="Salesfinity Agent QA Audit", page_icon="🛡️", layout="wide")
st.markdown("""<style>
.block-container{max-width:1120px;padding-top:3.5rem}
h1,h2,h3{color:#134E4A;letter-spacing:-.02em}
.banner{background:#FFFBEB;border:1px solid #F59E0B;border-radius:8px;padding:12px 16px;color:#78350F}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:12px 0}
.kpi{background:#fff;border:1px solid #CBD5E1;border-top:3px solid #0F766E;border-radius:8px;padding:12px}
.kpi b{display:block;font-size:1.8rem;color:#134E4A}
.badge{font-weight:700;border-radius:99px;padding:3px 12px}
.PASS{background:#DCFCE7;color:#166534}.FAIL{background:#FEE2E2;color:#991B1B}.PARTIAL{background:#FEF3C7;color:#92400E}
.pill{display:inline-block;background:#F1F5F9;border:1px solid #CBD5E1;border-radius:6px;padding:3px 10px}
.slack table{width:100%;border-collapse:collapse;margin-top:10px}.slack td,.slack th{border:0;border-top:1px solid #E2E8F0;padding:8px 4px;text-align:left;vertical-align:top}
.PENDING{background:#FEF3C7;color:#92400E}.APPROVED{background:#DCFCE7;color:#166534}.DISPUTED{background:#FEE2E2;color:#991B1B}
.slack{overflow-x:auto;background:#fff;border:1px solid #CBD5E1;border-left:5px solid #D97706;border-radius:8px;padding:16px}
</style>""", unsafe_allow_html=True)
md = lambda s: st.markdown(s, unsafe_allow_html=True)

with st.sidebar:
    st.header("Rabia Ikram")
    st.write("AI Agent QA & Data Reliability · Lahore (PKT)")
    st.info("Overnight QA: reports ready before 8:00 AM PST. Live overlap 9:00–11:00 PM PKT (8:00–10:00 AM PST).")
    st.subheader("1-week paid pilot")
    st.markdown("1. Map agent write paths across 114 MCP tools\n2. Test guardrails in a scope you approve\n3. Deliver ranked risks, repro cases and fixes")
    st.download_button("Download audit summary", summary_md(), "salesfinity_audit_summary.md", "text/markdown", width="stretch")

st.title("Rabia Ikram — Salesfinity Agent & MCP Reliability Audit")
md('<div class="banner"><b>Mocked contract simulation.</b> These are documented edge cases from docs.salesfinity.ai run on synthetic data. They are not claims of live outages. No API calls or keys.</div>')
st.write("37 core tools on /mcp/tools and 77 early-access Sequencer tools on /mcp/sequencer-tools act on live workspaces, with no separate sandbox.")
safety, ari = st.tabs(["MCP & data safety harness", "Ari transcript qualification gate"])

with safety:
    mode = st.radio("Mode", ["Simulate Unprotected Agent", "Run With Guardrail Layer"], horizontal=True)
    guard = mode == "Run With Guardrail Layer"
    results = [(f(guard), t, impact, rule) for f, t, impact, rule in CHECKS]
    passed = sum(r[0]["passed"] for r in results)
    kpis = [("Checks passing", f"{passed}/6"), ("Checks failing", f"{6-passed}/6"), ("Live API calls", "0")]
    md('<div class="grid">' + "".join(f'<div class="kpi">{k}<b>{v}</b></div>' for k, v in kpis) + "</div>")
    for i, (r, title, impact, rule) in enumerate(results, 1):
        with st.container(border=True):
            s = "PASS" if r["passed"] else "FAIL"
            md(f'<span class="badge {s}">{s}</span> &nbsp;<b>{i}. {title}</b>')
            now = f'<span class="pill {s}">After: {r["after"]}</span>' if guard else '<span class="pill">After: run guardrails</span>'
            md(f'{r["metric"]}: <span class="pill">Before: {r["before"]}</span> → {now}')
            md(f"<b>CEO impact:</b> {html.escape(impact)}")
            with st.expander("Payload and rule"):
                st.write(rule)
                st.json(r["payload"])

with ari:
    st.caption("Deterministic Fixture Mode — swaps directly to your preferred LLM + verification runner in production")
    for col, label, text in zip(st.columns(2), ["Synthetic cold call", "Synthetic discovery call"], [COLD, DISCOVERY]):
        with col:
            st.subheader(label)
            with st.container(border=True):
                for line in text.splitlines():
                    who, said = line.split(": ", 1)
                    st.markdown(f"**{who}:** {said}")
    st.subheader("Grades with verbatim quotes")
    for name, (c, cq, d, dq) in GRADES.items():
        st.markdown(f"**{name}**")
        for col, grade, quote in zip(st.columns(2), (c, d), (cq, dq)):
            col.markdown(f'<span class="badge {grade}">{grade}</span> “{html.escape(quote)}”', unsafe_allow_html=True)
    st.subheader("Slack preview (simulated)")
    card = st.empty()  # filled after the buttons so the badge is current
    reason = st.text_input("Reason (optional)")
    a, b, _ = st.columns([1, 1, 3])
    if a.button("Approve", type="primary", width="stretch"):
        st.session_state.review = ("APPROVED", reason)
    if b.button("Dispute", width="stretch"):
        st.session_state.review = ("DISPUTED", reason)
    decision, why = st.session_state.get("review", ("PENDING", ""))
    rows = "".join(f'<tr><td><b>{k}</b></td><td><span class="badge {c}">{c}</span></td><td><span class="badge {d}">{d}</span></td><td>“{html.escape(dq)}”</td></tr>'
                   for k, (c, _, d, dq) in GRADES.items())
    card.markdown(f'<div class="slack"><b>NEEDS REVIEW — DISPUTE ELIGIBLE</b> &nbsp;<span class="badge {decision}">{decision}</span>'
                  f'<table><tr><th>Criterion</th><th>Cold</th><th>Discovery</th><th>Discovery evidence</th></tr>{rows}</table></div>', unsafe_allow_html=True)
    if why:
        st.text(f"Logged reason: {why}")
    st.download_button("Download Slack JSON", json.dumps(slack_payload(decision, why), indent=2, ensure_ascii=False), "slack_review.json", "application/json")
