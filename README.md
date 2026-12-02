# Telco Customer Churn: Data Pipeline and API Access

BITS Pilani AIMLCZG549 (API-driven Cloud Native Solutions), Assignment I.

This project does two things:

1. **Data pipeline (10 marks):** ingest, clean, analyse and visualise the Telco Customer Churn dataset. The steps run as a Prefect flow, scheduled every 2 minutes on Prefect Cloud, with logs on the cloud dashboard.
2. **API access (5 marks):** use the Prefect Cloud REST API to read details about that pipeline, and test the API in Postman.

The task tracker is in [TASK_PLAN.md](TASK_PLAN.md).

## The business problem

A telecom company loses about 26.5% of its customers (churn). The pipeline prepares the customer data and finds which factors are linked to churn, such as contract type, tenure and monthly charges, so the company can act on them.

**Dataset:** [Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) (Kaggle), 7,043 rows and 21 columns.

## Prerequisites

| Need | Details |
|---|---|
| Python 3.12 | Other versions are untested. |
| A Prefect Cloud account | Free tier is enough. Sign up at <https://app.prefect.cloud>. |
| A Prefect Cloud API key | Prefect Cloud: profile menu > Settings > API Keys > Create. The key is shown only once. |
| Postman | Only for the API testing step. |
| A computer that stays awake | `deploy.py` must keep running for the schedule to fire. |

## Setup

Run all commands from this folder.

```bash
# 1. Create the environment and install packages
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Put your API key in .env (never commit or share this file)
cp .env.example .env
chmod 600 .env
# Open .env and replace paste-your-key-here with your key

# 3. Log in to Prefect Cloud
.venv/bin/prefect cloud login
```

Windows users: use `.venv\Scripts\python` and `.venv\Scripts\pip` in place of `.venv/bin/...`, and skip `chmod`.

### Keeping the API key safe

- The key lives only in `.env`, which is listed in `.gitignore`. Do not commit it, paste it in chat, or include it in the report or screenshots.
- The scripts read the key from the environment or `.env` and never print it.
- Prefect also reads a `.env` file in the folder you run it from, so a wrong key in `.env` overrides your login. Keep `.env` correct or delete it.
- If a key is exposed, revoke it in Prefect Cloud and create a new one.

## Project layout

| File | Purpose |
|---|---|
| `src/ingest.py` | Load the CSV and report its size and quality. |
| `src/preprocess.py` | Data types, summary statistics, missing values, imputation, normalisation. Writes `data/processed/`. |
| `src/correlation.py` | Correlation analysis, including categorical features. Writes `outputs/correlation/`. |
| `src/features.py` | Binning, encoding and feature importance. Writes `outputs/features/`. |
| `src/visualize.py` | Univariate and bivariate charts. Writes `outputs/eda/`. |
| `flow.py` | The Prefect flow `churn-data-pipeline`: five tasks that call the scripts above, with logging. |
| `deploy.py` | Serves the flow on Prefect Cloud every 2 minutes. |
| `api_client.py` | Reads the credentials, builds the API client, and checks authentication. |
| `api_details.py` | Fetches and displays 5 application details from the API. |
| `api_test_cases.py` | The 13 API test cases, defined once. |
| `run_api_tests.py` | Runs those tests from Python. |
| `build_postman_collection.py` | Builds the Postman files in `postman/` from the same test cases. |
| `screenshots/` | Report screenshots: `Task12-*` (cloud dashboard) and `Task16-*` (Postman). |
| `data/` | Raw CSV and the processed files. |
| `outputs/` | Tables, charts and API results. |

## How to run

### 1. The pipeline steps, one by one

```bash
.venv/bin/python src/ingest.py
.venv/bin/python src/preprocess.py
.venv/bin/python src/correlation.py
.venv/bin/python src/features.py
.venv/bin/python src/visualize.py
```

Run them in this order, because each step uses the output of the one before.

### 2. The whole pipeline as one Prefect flow

```bash
.venv/bin/python flow.py
```

It takes about 16 seconds. The run appears on the Prefect Cloud dashboard when you are logged in.

### 3. The 2-minute schedule

```bash
caffeinate -i .venv/bin/python deploy.py     # macOS: keeps the Mac awake
.venv/bin/python deploy.py                   # other systems
```

Leave it running. Then open Prefect Cloud > Deployments > `churn-pipeline-every-2-min` to see runs every 2 minutes, with logs. Press Ctrl+C to stop. Runs pause while it is stopped and resume when it restarts.

### 4. API access

```bash
.venv/bin/python api_client.py      # checks authentication and lists endpoint status codes
.venv/bin/python api_details.py     # shows the application details, saved to outputs/api/
.venv/bin/python run_api_tests.py   # runs the 13 test cases, saved to outputs/api/
```

`api_details.py` shows the flow, the deployment and its schedule, run counts by state, the task runs of the latest completed run, and key log lines.

### 5. Postman

```bash
.venv/bin/python build_postman_collection.py   # only if you changed the test cases
```

1. In Postman, import both files from `postman/`: `prefect_cloud_api.postman_collection.json` and `prefect_cloud.postman_environment.json`.
2. In the **Prefect Cloud** environment, set:
   - `base_url`: `https://api.prefect.cloud/api/accounts/<ACCOUNT_ID>/workspaces/<WORKSPACE_ID>` with your own IDs and no trailing slash. Find them in `prefect config view`, or in the Prefect Cloud URL.
   - `api_key`: your key (a secret field, so enter it in Postman, not in a file).
3. Select the **Prefect Cloud** environment, then run the **Success cases** folder in order, then **Error cases**.

Expected status codes: all 9 success cases return 200. The 4 error cases return 401 (wrong key), 401 (no key), 404 (unknown flow ID) and 422 (invalid body).

## Key results

- **Data quality:** `TotalCharges` has 11 blank values, all for customers with `tenure = 0`. They are filled with 0.
- **Churn rate:** 26.54%.
- **Feature importance:** a random forest scores a test ROC AUC of 0.844. Importance is measured by permutation on a held-out 20% split.
- **Pipeline reliability:** more than 60 consecutive scheduled runs completed with 0 failures.

## Troubleshooting

| Problem | Likely cause and fix |
|---|---|
| `deploy.py` says "Not connected to Prefect" | Run `prefect cloud login`. |
| HTTP 401 from the scripts | The key is wrong or revoked. Create a new key and update `.env` and your login. |
| HTTP 404 from the scripts | `PREFECT_API_URL` is wrong. Run `prefect config view` to check it. It must contain account and workspace IDs, not names. |
| Scripts refuse the key in `.env` | It still holds the placeholder `paste-your-key-here`. |
| A warning that `.env` is readable by others | Run `chmod 600 .env`. |
| Postman returns 401 on every request | The `api_key` environment value is empty, or the environment is not selected. |
| Gaps in the run history | `deploy.py` was stopped, or the computer slept. |

## Notes for the team

- Do not commit `.env`, `.venv/` or any screenshot that shows a key.
- Screenshots for the report are named `screenshots/Task12-SS*.png` (cloud dashboard) and `screenshots/Task16-SS*.png` (Postman). The tracker lists which ones are still needed.
- Submission: one member uploads `<groupid>.docx` or `<groupid>.pdf` with the screenshots, explanations and each member's contribution, plus a Google Drive link to the demo video.
