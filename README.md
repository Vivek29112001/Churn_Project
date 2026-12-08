# Group 79 | Telecom Customer Churn Analysis

**AIMLCZG549 — API-driven Cloud Native Solutions | Assignment I | BITS Pilani WILP**

A Python data-science pipeline executed on the BITS Prayogshala lab VM, orchestrated and monitored using Prefect Cloud. The application prepares a public telecom dataset, generates exploratory analytics and feature rankings, and exposes workflow metadata through Prefect's built-in REST APIs.

**Group members:** Saurabh Sudhir Bade, Suresh Kumar Prajapat and Vivek Sharma. Student IDs and individual contributions are recorded in the private assignment report rather than in this public README.

## Architecture

```mermaid
flowchart TD
    A[Public IBM Telco CSV] --> B[Ingest and validate]
    B --> C[Preprocess and normalize]
    C --> D[EDA and feature engineering]
    C --> E[Random Forest feature importance]
    D --> F[Publish results]
    E --> F
    G[Prefect Cloud: 120-second schedule] --> B
    F --> H[Lab VM: CSV, JSON and PNG outputs]
    F --> I[Prefect Cloud: logs and summary artifact]
    I --> J[Python REST API client]
```

The Python computation runs on the lab VM. Prefect Cloud provides the scheduling, monitoring and API control plane. No separate AWS deployment is claimed.

## Verified results (8 December 2026)

| Measure | Observed value |
|---|---:|
| Input rows / columns | 7,043 / 21 |
| Duplicates removed | 0 |
| Missing numeric values before / after imputation | 11 / 0 |
| Churn rate | 26.54% |
| Tenure–TotalCharges Pearson correlation | 0.8255 |
| Contract–churn Cramér's V | 0.4101 |
| Encoded columns | 50 |
| Generated charts | 8 |
| Exploratory Random Forest accuracy | 78.53% |
| Exploratory balanced accuracy | 68.36% |
| Deployment interval | 120 seconds |
| Completed automatic runs in saved API snapshot | 6 |
| Successful recorded REST requests | 7 / 7 (HTTP 200) |

Month-to-month customers have a 42.71% observed churn rate, compared with 11.27% for one-year and 2.83% for two-year contracts. The leading model features are TotalCharges, tenure, MonthlyCharges, month-to-month contracts and absence of online security. These are associations, not evidence of causation.

## Repository structure

```text
Churn_Project/
├── pipeline.py             # Prefect flow and 120-second deployment
├── api_client.py           # Built-in REST requests and evidence export
├── download_data.py        # Dataset acquisition and validation
├── run_local.py            # Standalone analysis preview
├── requirements.txt
├── src/analysis.py         # Preprocessing, EDA and feature importance
├── data/                   # Dataset directory
├── docs/                   # Assignment checklist
├── postman/                # Optional API collection (no secrets)
├── tests/smoke_test.py
└── outputs/                # Generated evidence (keep sensitive files private)
```

## Run on BITS Prayogshala (Linux)

Use an authorized lab session at https://prayogshala.bits-pilani.ac.in/. Clone the repository or extract a downloaded archive. Run the following from the project root. Python 3.11 is recommended; the successful lab execution used its existing Python environment and compatible dependency versions.

```bash
git clone https://github.com/Vivek29112001/Churn_Project.git
cd Churn_Project
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python download_data.py
.venv/bin/python run_local.py
```

If the original CSV is present but `telco_churn.csv` is absent, use:

```bash
.venv/bin/python download_data.py data/WA_Fn-UseC_-Telco-Customer-Churn.csv
```

Alternatively download the original CSV from [Kaggle](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) and pass its path to `download_data.py`. The downloader validates the expected dataset shape and required columns.

## Windows PowerShell alternative

From the project root, with Python 3.11 installed:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe download_data.py
.\.venv\Scripts\python.exe run_local.py
```

Replace Linux `.venv/bin/python` with `.\.venv\Scripts\python.exe` and `.venv/bin/prefect` with `.\.venv\Scripts\prefect.exe` for the commands below. This alternative runs computation locally, not on AWS. Stop any old runner before migrating the same deployment to another host.

## Deploy and monitor with Prefect Cloud

Terminal 1:

```bash
.venv/bin/prefect cloud login
.venv/bin/python pipeline.py once
.venv/bin/python pipeline.py serve
```

Authenticate interactively and select your authorized workspace. Keep the runner active. The deployment `group79-churn-deployment` runs flow `group79-churn-pipeline` at a 120-second interval with a concurrency limit of one. Verify the active schedule and completed automatic runs at [Prefect Cloud](https://app.prefect.cloud/). Open a completed run to view the five task states and activity logs. The `group79-churn-summary` artifact contains a compact result summary. Do not share credentials or session URLs.

## Built-in API testing

In a second terminal, from the same project root, after completed deployment runs exist:

```bash
.venv/bin/python api_client.py
.venv/bin/python -m json.tool outputs/api_evidence/01_flow.json
.venv/bin/python -m json.tool outputs/api_evidence/02_deployment.json
```

| Request | Method | Built-in endpoint | Recorded status |
|---|---|---|---|
| Flow | GET | `/flows/name/group79-churn-pipeline` | 200 |
| Deployment | GET | `/deployments/name/group79-churn-pipeline/group79-churn-deployment` | 200 |
| Completed runs | POST | `/flow_runs/filter` | 200 |
| Individual run | GET | `/flow_runs/{id}` | 200 |
| Task runs | POST | `/task_runs/filter` | 200 |
| Individual task | GET | `/task_runs/{id}` | 200 |
| Logs | POST | `/logs/filter` | 200 |

The Python client uses the authorized Prefect profile. It stores method, URL, request body, status and response under `outputs/api_evidence/` without authorization headers. Statuses above are recorded results, not a guarantee of future calls. The optional Postman collection can be imported with locally configured credentials; its negative test is optional and is not claimed as executed.

## Assignment coverage

| Activity | Implementation |
|---|---|
| 1.1 | Telecom retention business problem |
| 1.2 | Public IBM dataset and shape validation |
| 1.3 | Data types, summary statistics, median imputation, MinMax scaling |
| 1.4 | Pearson correlation, categorical association, tenure bins, encoding, eight plots and feature importance |
| 1.5 | Automated five-task Prefect flow, 120-second schedule, cloud dashboard and logs |
| 3.1–3.3 | Seven built-in API calls, five detail categories and request/response evidence |

`outputs/local_preview/` contains local analysis; `outputs/run_*/` contains per-run results. `outputs/latest_run.txt` points to the latest completed pipeline output. Keep the runner active for the demonstration, then stop it with Ctrl+C and verify the schedule is paused if further execution is not needed.

## Limitations and security

- A static public dataset is processed repeatedly to demonstrate DataOps; it is not a live telecom feed.
- Model scores are exploratory: numeric imputation precedes the train/test split. A production evaluation would fit preprocessing on training data only and validate on independent cohorts.
- Do not commit tokens, `.venv`, credentials, unredacted screenshots, private reports or raw API evidence. Review existing tracked files and history as well as `.gitignore`.
- Follow BITS lab policies. AWS EC2 and CloudShell were not part of the successful deployment.

## References

- [IBM Telco Customer Churn dataset (Kaggle)](https://www.kaggle.com/datasets/blastchar/telco-customer-churn)
- [Prefect documentation](https://docs.prefect.io/)
- [BITS Prayogshala](https://prayogshala.bits-pilani.ac.in/)
- [Project repository](https://github.com/Vivek29112001/Churn_Project)
