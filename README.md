# Salesfinity Agent & MCP Reliability Audit
Write-safety and data-integrity review of agent workflows. Prepared by Rabia Ikram.

> **Mocked contract simulation** of edge cases documented at docs.salesfinity.ai. Synthetic data only,
> zero live API calls, zero keys. Not a claim of live outages or a test of Salesfinity's systems.

- Risk overview: six controls, unprotected vs. guarded
- Qualification review: transcript gate in deterministic fixture mode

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
6. Check the app's sharing setting, then open the link in a private window before sharing it.

## Limits
Results come from local fixtures. Webhook signatures remain unverifiable until a signing secret is available.
Review decisions last only for the browser session.
