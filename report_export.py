from guardrails import CHECKS

def summary_md():
    rows = "\n".join(f"| {t} | {f(False)['before']} | {f(True)['after']} | {f(True)['metric']} |" for f, t, *_ in CHECKS)
    return f"""# Salesfinity agent QA: 1-page audit summary
Prepared by Rabia Ikram, AI Agent QA & Data Reliability (Lahore, PKT)

**Mocked contract simulation** of edge cases documented at docs.salesfinity.ai. Synthetic data, no live calls.
These are not observed outages. PASS means the simulated guardrail handled the fixture.

| Check | Unprotected | Guarded | Metric |
|---|---|---|---|
{rows}

Open gap: webhook signatures cannot be verified until a signing secret is available.

## 1-week paid pilot
1. Map agent write paths across the 37 core and 77 early-access Sequencer tools.
2. Run guardrail tests only in a workspace and scope you approve.
3. Deliver a risk-ranked report with reproducible cases and fixes.
"""
