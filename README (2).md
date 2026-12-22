# salesfinity-agent-qa-audit
A QA pilot demo by Rabia Ikram (AI Agent QA & Data Reliability, Lahore, PKT).

> **Mocked contract simulation** of edge cases documented at docs.salesfinity.ai. Synthetic data only,
> zero live API calls, zero keys. Not a claim of live outages or a test of Salesfinity's systems.

- Tab 1: six MCP and data safety checks, unprotected vs. guarded
- Tab 2: transcript qualification gate in deterministic fixture mode

## Run locally (Python 3.10+)
    pip install -r requirements.txt
    python -m pytest -v
    streamlit run app.py

## Deploy on Streamlit Community Cloud
1. Create a GitHub repo named `salesfinity-agent-qa-audit`.
2. Unzip, then from that folder: `git init && git add . && git commit -m "QA audit demo" && git branch -M main`
3. `git remote add origin https://github.com/<you>/salesfinity-agent-qa-audit.git && git push -u origin main`
4. At share.streamlit.io, sign in with GitHub and choose **Create app**.
5. Select the repo, branch `main`, main file `app.py`. No secrets are needed. Choose **Deploy**.
6. Check the app's sharing setting, then open the link in a private window before emailing it.

## Limits
Results come from local fixtures. Webhook signatures remain unverifiable until a signing secret is available.
Review decisions last only for the browser session.

## 85-second Loom script
**0:00** "Hi Mavlonbek, I'm Rabia Ikram. I'm not applying for the AE or SDR roles. I'm proposing a one-week paid QA pilot for your agent tools. Everything here is a mocked simulation on synthetic data, not a live test."

**0:15** (Unprotected) "Your MCP and API act on live workspaces with no separate sandbox. These six documented edge cases show how a naive agent can create duplicates, misreport calls or stall emails."

**0:35** (Guardrail toggle, open check 4) "With a guardrail layer, the same fixtures pass. Here a bad rep ID is blocked before it can turn into a whole-team report. Webhook signing stays an open gap."

**0:55** (Ari tab) "This gate uses fixed transcripts. When discovery contradicts the cold call, it flags the meeting for a person to approve or dispute."

**1:12** (Sidebar) "In one week I map write paths, test in a scope you approve, and send ranked findings before 8 AM Pacific. Open to a short call?"
