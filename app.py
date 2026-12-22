import html, json
import streamlit as st
from guardrails import CHECKS, slack_payload
from synthetic_data import COLD, DISCOVERY, GRADES
from report_export import summary_md

st.set_page_config(page_title="Salesfinity Agent QA Audit", page_icon="🛡️", layout="wide")
st.markdown("""<style>
.block-container{max-width:1080px;padding-top:3.2rem}
h1.t{font-size:1.55rem;color:#134E4A;margin:0;padding:0}
.sub{color:#475569;margin:2px 0 8px}
.note{border-left:3px solid #D97706;background:#FFFBEB;color:#78350F;padding:6px 12px;font-size:.88rem}
.score{font-size:1.05rem;padding-top:6px}
.wrap{overflow-x:auto}
table.g{width:100%;border-collapse:collapse;background:#fff;border:1px solid #CBD5E1}
.g th,.g td{border:0;border-bottom:1px solid #E2E8F0;padding:9px 12px;text-align:left}
.g th{background:#EEF4F5;color:#134E4A}
.badge{font-weight:700;border-radius:99px;padding:2px 10px;font-size:.85rem}
.PASS,.APPROVED{background:#DCFCE7;color:#166534}.FAIL,.DISPUTED{background:#FEE2E2;color:#991B1B}.PARTIAL,.PENDING{background:#FEF3C7;color:#92400E}
header[data-testid="stHeader"]{display:none}.block-container{padding-top:1.2rem!important}
.hero{background:#0F3D3A;color:#fff;border-radius:10px;padding:18px 22px;margin-bottom:10px}
.hero h1{color:#fff;font-size:1.6rem;margin:0;padding:0}.hero div{color:#B7D5D1;margin-top:4px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:8px 0 12px}
.k{background:#fff;border:1px solid #CBD5E1;border-radius:8px;padding:10px 14px;color:#475569;font-size:.85rem}
.k b{display:block;font-size:1.6rem;color:#0F3D3A}
.High{color:#B91C1C;font-weight:700}.Medium{color:#B45309;font-weight:700}
.foot{border-top:1px solid #CBD5E1;margin-top:28px;padding-top:10px;color:#64748B;font-size:.82rem}
</style>""", unsafe_allow_html=True)
md = lambda s, box=st: box.markdown(s, unsafe_allow_html=True)
badge = lambda s: f'<span class="badge {s}">{s}</span>'
esc = html.escape

def table(head, rows):
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    md(f'<div class="wrap"><table class="g"><tr>{th}</tr>{tr}</table></div>')

md('<div class="hero"><h1>Salesfinity Agent &amp; MCP Reliability Audit</h1>'
   '<div>Write safety and data integrity across 114 MCP tools (37 core, 77 early-access Sequencer)</div></div>'
   '<div class="note"><b>Mocked contract simulation.</b> Based on public documentation at docs.salesfinity.ai, run on synthetic data with no API calls. Not a report of live outages.</div>')
safety, ari, pilot = st.tabs(["Risk overview", "Qualification review", "Pilot proposal"])

PRIORITY = ["High", "High", "Medium", "High", "Medium", "High"]  # assessed by the auditor

with safety:
    mode = st.radio("Mode", ["Simulate Unprotected Agent", "Run With Guardrail Layer"], horizontal=True, label_visibility="collapsed")
    guard = mode == "Run With Guardrail Layer"
    results = [f(guard) for f, *_ in CHECKS]
    passed = sum(r["passed"] for r in results)
    kpis = [("Controls passing", f"{passed} / 6"), ("Open failures", 6 - passed),
            ("High-priority failures", sum(PRIORITY[n] == "High" and not r["passed"] for n, r in enumerate(results))), ("Live API calls", 0)]
    md('<div class="kpis">' + "".join(f'<div class="k">{k}<b>{v}</b></div>' for k, v in kpis) + '</div>')
    table(["Risk area", "Priority", "Measure", "Before", "After", "Status"],
          [[f"<b>{t}</b>", f'<span class="{PRIORITY[n]}">{PRIORITY[n]}</span>', r["metric"], f(False)["before"],
            r["after"] if guard else "—", badge("PASS" if r["passed"] else "FAIL")]
           for n, (r, (f, t, *_)) in enumerate(zip(results, CHECKS))])
    st.write("")
    i = st.selectbox("Risk detail", range(6), format_func=lambda n: CHECKS[n][1])
    _, _, impact, rule = CHECKS[i]
    with st.container(border=True):
        a, b = st.columns(2)
        md(f"<b>Business impact</b><br>{esc(impact)}", a)
        md(f"<b>Guardrail control</b><br>{esc(rule)}", b)
        with st.expander("Technical evidence (synthetic payload)"):
            st.json(results[i]["payload"])

def decide(value):
    st.session_state.review = (value, st.session_state.reason)

with ari:
    st.caption("Deterministic Fixture Mode — swaps directly to your preferred LLM + verification runner in production")
    decision, why = st.session_state.get("review", ("PENDING", ""))
    with st.container(border=True):
        md(f'<b>NEEDS REVIEW — DISPUTE ELIGIBLE</b> &nbsp;{badge(decision)}<br>Simulated Slack card: discovery does not support the cold-call qualification.')
        table(["Criterion", "Cold call", "Discovery"],
              [[f"<b>{k}</b>", f"{badge(c)} “{esc(cq)}”", f"{badge(d)} “{esc(dq)}”"] for k, (c, cq, d, dq) in GRADES.items()])
        st.text_input("Reason (optional)", key="reason")
        a, b, c = st.columns(3)
        a.button("Approve", type="primary", width="stretch", on_click=decide, args=("APPROVED",))
        b.button("Dispute", width="stretch", on_click=decide, args=("DISPUTED",))
        c.download_button("Download Slack JSON", json.dumps(slack_payload(decision, why), indent=2, ensure_ascii=False), "slack_review.json", "application/json", width="stretch")
        if why:
            st.text(f"Logged reason: {why}")
    with st.expander("Full synthetic transcripts"):
        for col, label, text in zip(st.columns(2), ["Cold call", "Discovery call"], [COLD, DISCOVERY]):
            col.markdown(f"**{label}**")
            for line in text.splitlines():
                who, said = line.split(": ", 1)
                col.markdown(f"**{who}:** {said}")

with pilot:
    st.subheader("One-week paid QA pilot")
    table(["Phase", "Scope", "Deliverable"],
          [["1. Map", "Agent write paths across 114 MCP tools", "Risk register"],
           ["2. Test", "Guardrails, in a workspace and scope you approve", "Reproducible test cases"],
           ["3. Report", "Findings ranked by business risk", "Recommended fixes"]])
    st.write("Reports delivered before 8:00 AM PST. Daily live overlap 8:00–10:00 AM PST.")
    st.download_button("Download audit summary", summary_md(), "salesfinity_audit_summary.md", "text/markdown")
md('<div class="foot">Prepared by Rabia Ikram · AI Agent QA &amp; Data Reliability</div>')
