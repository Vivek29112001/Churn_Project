# Group 79 — Cloud-Based Telecom Customer Churn Analysis
AIMLCZG549 | API-driven Cloud Native Solutions | Assignment I

- Saurabh Sudhir Bade — 2025AA05203
- Suresh Kumar Prajapat — 2025AA05430
- Vivek Sharma — 2025AA05588

This is an implementation starter for the group's assignment. Review, execute, understand and document the actual work. The public assignment requires preprocessing, EDA, automated runs every two minutes, a cloud dashboard and at least four built-in API details. No custom API server or prediction frontend is required. Prefect 3 is a proposed implementation, not a professor-mandated tool.

## Start here: Prayogshala (Linux cloud VM)
1. Open https://prayogshala.bits-pilani.ac.in/ and sign in via BITS SSO. Open your assigned AIMLCZG549 lab, or a permitted Python/cloud VM. Book/launch a session if prompted. Actual lab labels, OS, file-transfer and network permissions depend on your provisioned lab. Use the approved upload/file-transfer facility, or approved private drive if permitted. Do not share the folder publicly (student IDs). Store in a persistent workspace if available. Contact csislabsupport@wilp.bits-pilani.ac.in if blocked.
2. Upload `Group79_Churn_Project.zip`, extract it (file manager or `unzip Group79_Churn_Project.zip`), and open a terminal inside the extracted folder. `ls` should show `pipeline.py` and `requirements.txt`. Use Python 3.10–3.12 if available (3.11 recommended).

```bash
cd Group79_Churn_Project  # only if not already inside
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python download_data.py
python run_local.py
```

If venv is unavailable, ask lab support for the approved Python environment; do not use sudo or alter system packages. If GitHub is blocked, download the original CSV from https://www.kaggle.com/datasets/blastchar/telco-customer-churn on your computer, extract and upload it to the VM, then run `python download_data.py /path/to/WA_Fn-UseC_-Telco-Customer-Churn.csv`. The downloader checks 7,043 rows and 21 columns. Raw CSV is not included in this ZIP because network access in the build environment failed. `run_local.py` makes a preview only, not scheduled cloud evidence.

## Windows lab (if applicable)
Use PowerShell in the folder: `py -3 -m venv .venv`, then use `.venv\Scripts\python.exe -m pip install -r requirements.txt`. Replace each `python` below with `.venv\Scripts\python.exe` and each `prefect` with `.venv\Scripts\prefect.exe` if activation is blocked. No administrator access is necessary for the intended setup.

## Recommended cloud dashboard: Prefect Cloud
Create a permitted account/workspace at https://app.prefect.cloud/ (e.g. group79). Use your own account and follow BITS policies. If BITS requires a specific platform, ask faculty before using external Prefect Cloud.

Terminal 1 (from the project directory, with venv active):
```bash
prefect cloud login
python pipeline.py once
python pipeline.py serve
```
Login using browser or paste an API key in the interactive prompt, then select the workspace. Never share the key, commit it or screenshot it. Keep the serve process running; it creates the deployment with a 120-second interval, limits concurrency to one and executes runs on the lab VM. A manual once-run is not evidence of scheduling. In the cloud UI, open Deployments → group79-churn-deployment and verify schedule is active. Wait until at least three automatically scheduled runs complete. Check expected start timestamps about 120 seconds apart, actual runtime less than 120 seconds, status and task logs. Check Artifacts → group79-churn-summary for actual result summary. If there is a long delay or schedule rejected, inspect plan restrictions and lab resources; do not misrepresent run spacing. No port forwarding needed for Prefect Cloud.

Terminal 2 (same directory and venv, leave terminal 1 running):
```bash
source .venv/bin/activate
python api_client.py
```
It reads the active Prefect profile, uses actual built-in endpoints, and saves 7 request/response JSON files plus `postman_ids.json` under `outputs/api_evidence/`. The output includes HTTP status, body and URL, not Authorization. Inspect the results before taking screenshots.

## Postman (or equivalent)
Import `postman/Group79.postman_collection.json`. Open collection Variables and set `base_url` to the value from `outputs/api_evidence/postman_ids.json`; for Prefect Cloud it is `https://api.prefect.cloud/api/accounts/<ACCOUNT_ID>/workspaces/<WORKSPACE_ID>`. Set `api_key` locally (mark as sensitive/use an unshared environment or vault); do not export a populated collection. Run requests 01 to 08 in order; tests capture IDs automatically and verify 200 or 404. If Postman is unavailable, Python script is the assignment's allowed equivalent API client. Open JSON files to show request/response and status, or use the built-in API docs if accessible. Capture real evidence only. Avoid exposing student personal details, tokens, and unrelated workspace data.

## Alternative: self-hosted Prefect on the BITS cloud VM
Use only if allowed and if the assigned VM is indeed cloud-hosted. Confirm faculty accepts this as the cloud dashboard. It does not use external Prefect Cloud. Run in a fresh terminal/profile, not a shared cloud-authenticated profile. Bind only to loopback (no public exposure).

Terminal A: `prefect server start --host 127.0.0.1` (with venv active).
Terminal B (venv active):
```bash
prefect profile create group79-lab
prefect profile use group79-lab
unset PREFECT_API_KEY
export PREFECT_API_URL=http://127.0.0.1:4200/api
python pipeline.py once
python pipeline.py serve
```
If the profile already exists just use it. Ensure this profile has no saved API key (fresh profile by default). On Windows PowerShell use `$env:PREFECT_API_URL = 'http://127.0.0.1:4200/api'` and `Remove-Item Env:PREFECT_API_KEY -ErrorAction SilentlyContinue`.
Open `http://127.0.0.1:4200` in the VM browser (not your laptop unless the service runs there). API docs: `http://127.0.0.1:4200/docs` if available, otherwise use the UI and Python client. Terminal C (same profile and venv): set same API URL environment variable, unset key, run `python api_client.py`. Postman base URL `http://127.0.0.1:4200/api`, collection Authorization = No Auth. Keep A and B alive. If the lab only provides a notebook/container with no browser or authorized port access, prefer Prefect Cloud or ask support. Local standalone analytics alone is not sufficient.

## Outputs and shutdown
`outputs/latest_run.txt` identifies the most recent scheduled/manual flow output directory. Every run has its own folder. Files include raw preview, data types, summary statistics, missing counts, cleaned and normalized data, encoded data, numeric/categorical associations, tenure bins, eight PNG charts and result summaries. Open the PNG files in your lab file manager and record insights. Export the needed evidence to approved persistent storage before session expiry. Stop serving with Ctrl+C when done; the default Prefect behavior pauses schedules on graceful shutdown. Verify paused in dashboard, especially if VM ended abruptly. For self-hosted stop server after collecting evidence. Don't leave a two-minute job running unnecessarily (720 runs/day). Revoke temporary API keys when no longer needed.

## Troubleshooting
- `ModuleNotFoundError`: activate venv in each terminal and install requirements there.
- `FileNotFoundError`: run dataset downloader or manual import first.
- `401/403`: check workspace and login/key without printing it; if egress or permissions are restricted ask BITS support.
- `404` deployment: start `serve` and ensure same workspace/profile.
- No completed runs: keep serve active and wait for real scheduled completion; check dashboard logs and VM session status.
- Slow runs: inspect `analysis_seconds`; reduce chart DPI or RF estimators if needed and document the change. Do not change the required 120s schedule.
- Session ends: runner stops; save outputs, relaunch and verify schedule. For sustained runs use an approved persistent VM.

## Verification and limitations
All Python files compiled. Pure data analytics smoke test passed on an isolated synthetic fixture (`python tests/smoke_test.py`); this fixture is not the project dataset and is removed automatically. Prefect was not installed and external downloads were blocked in the build environment; live Prefect deployment, real dataset analysis, actual HTTP responses and BITS login have not been verified. No generated sample results are represented as actual evidence. You must execute on the assigned lab and collect real screenshots. Dependencies are bounded version ranges rather than a fully tested lockfile; record `python -m pip freeze` after successful installation. The feature importance model is exploratory; preprocessing imputation before train/test split makes the reported evaluation illustrative, not an unbiased prediction performance estimate. Do not claim causal conclusions.

See `docs/SUBMISSION_CHECKLIST.md` for mapping to marks and evidence.

## References
- BITS Prayogshala: https://prayogshala.bits-pilani.ac.in/
- IBM dataset: https://github.com/IBM/telco-customer-churn-on-icp4d ; Kaggle: https://www.kaggle.com/datasets/blastchar/telco-customer-churn
- Prefect Cloud login: https://docs.prefect.io/v3/how-to-guides/cloud/connect-to-cloud
- Serve deployment: https://www.prefect.io/docs/v3/how-to-guides/deployment_infra/run-flows-in-local-processes
- API reference: https://reference.prefect.io/prefect/server/api/
"# Churn_Project" 
