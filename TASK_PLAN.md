# Assignment 1: Task Plan

**Course:** AIMLCZG549, API-driven Cloud Native Solutions (15 marks)
**Target:** finish by Fri, 4 Dec 2026, ahead of 5 Dec
**Last updated:** 2 Dec 2026

**Status:** ✅ Done  🟡 In progress  ⬜ Not started

For tasks 4–8, "Done" means the code has run and produced its output. Screenshots and the Word report are tracked separately below and in task 17.

## Progress

| Status | Tasks | Estimated hours |
|---|---|---|
| ✅ Done | 4–14 | 20 |
| 🟡 In progress | 2, 3 and 15 | 4 |
| ⬜ Not started or not confirmed | 1 and 16–21 | 8.5 |
| **Total** | **21** | **32.5** |

Task 21 is spare time and has no estimated hours.

## Tasks

### Setup

| # | Task | Completion time | Status | Notes |
|---|---|---|---|---|
| 1 | Form the group, assign tasks, confirm the deadline and group ID | 30 Nov (1 h) | ⬜ | Not yet confirmed. The PDF gives no deadline date, so check the portal. |
| 2 | 1.1: Write the business problem, objective and success measures | 30 Nov (1 h) | 🟡 | Draft written in the Claude chat. Needs group agreement and copying into the report. |
| 3 | Set up the Git repo, Python environment and Prefect Cloud account | 30 Nov (1 h) | 🟡 | Python 3.12 `.venv` is ready. This folder isn't in a Git repo and Prefect isn't installed. Prefect Cloud account not confirmed. |

### Data pipeline (10 marks)

| # | Task | Completion time | Status | Notes |
|---|---|---|---|---|
| 4 | 1.2: Choose and ingest the dataset, and record its source and size | 30 Nov (1 h) | ✅ | `src/ingest.py`: Telco Customer Churn, 7,043 rows, 21 columns |
| 5 | 1.3: Show summary statistics and data types, check and impute missing values, normalize | 1 Dec (3 h) | ✅ | `src/preprocess.py` → `data/processed/` |
| 6 | 1.4: Analyze correlations, including categorical features | 1 Dec (2 h) | ✅ | `src/correlation.py` → `outputs/correlation/` |
| 7 | 1.4: Do binning, encoding and feature importance | 1 Dec (2 h) | ✅ | `src/features.py` → `outputs/features/`, test ROC AUC 0.844 |
| 8 | 1.4: Create univariate and bivariate charts and write up the findings | 1 Dec (2 h) | ✅ | `src/visualize.py` → `outputs/eda/`. Findings written in the Claude chat; copy into the report after group review. |
| 9 | 1.5: Turn ingestion, preprocessing and EDA into Prefect tasks and a flow | 2 Dec (3 h) | ✅ | `flow.py`: 5 tasks, runs locally in about 16 s |
| 10 | 1.5: Add logging for every step, including errors | 2 Dec (1 h) | ✅ | Script log messages and failure messages reach Prefect. Checked on a local Prefect server; still to be seen on Prefect Cloud. |
| 11 | 1.5: Deploy to run every 2 minutes | 2 Dec (2 h) | ✅ | `deploy.py` is running against Prefect Cloud (workspace `group61-bits-sem3/default`). First runs completed 2 minutes apart. |
| 12 | 1.5: Check several consecutive runs and logs on the cloud dashboard, and take screenshots | 2 Dec (1 h) | ✅ | Success measure met: 57 runs, 0 failed. Screenshots `Task12-SS1` to `SS4` reviewed. Keep `deploy.py` running for the demo video and API tests. |
### API access (5 marks)

| # | Task | Completion time | Status | Notes |
|---|---|---|---|---|
| 13 | 3.1: Set up API authentication and find the endpoints | 3 Dec (1 h) | ✅ | `api_client.py`: key read from the Prefect login and never printed. Valid key → HTTP 200, wrong key → HTTP 401. 10 endpoints returned 200. |
| 14 | 3.2: Write a script that displays at least 4 application details | 3 Dec (2 h) | ✅ | `api_details.py`: flow, deployment and schedule, run counts by state, task runs and key logs. Saved to `outputs/api/application_details.txt`. |
| 15 | 3.3: Test in Postman, showing successful calls and status codes, plus error cases | 3 Dec (2 h) | 🟡 | Code done: `postman/` collection and environment (13 requests), plus `run_api_tests.py` (13 of 13 pass). **Still to do:** import into Postman, add the key, run the collection and take screenshots. |
| 16 | 3.3: Document sample requests and responses with screenshots | 3 Dec (1 h) | ⬜ | Hide the API key |

### Submission

| # | Task | Completion time | Status | Notes |
|---|---|---|---|---|
| 17 | Write the Word report with explanations, screenshots and each member's contribution | 4 Dec (3 h) | ⬜ | |
| 18 | Record the full project demo | 4 Dec (2 h) | ⬜ | |
| 19 | Upload the video to Google Drive, set sharing access, test the link and add it to the report | 4 Dec (0.5 h) | ⬜ | |
| 20 | Check against the PDF, then have one member upload `<groupid>.docx` or `<groupid>.pdf` | 4 Dec (1 h) | ⬜ | |
| 21 | Spare time for fixes, and confirm the portal upload worked | 4 Dec evening | ⬜ | |

## Report screenshots

Tick each one once the screenshot is saved.

- [ ] Task 4: Kaggle dataset page and `src/ingest.py` output
- [ ] Task 5: data types, missing-value checks, statistics, normalization and imputation log
- [ ] Task 6: Pearson and Cramér's V heatmaps, and associations with churn
- [ ] Task 7: bin tables, encoded rows, bin and importance charts, model scores
- [ ] Task 8: univariate and bivariate charts
- [x] Task 12: consecutive runs and logs on the cloud dashboard (`screenshots/Task12-SS1.png` to `Task12-SS4.png`)
- [ ] Tasks 14–16: API script output, Postman requests, responses and status codes

## Running the completed steps

Run these from the `APIDesign-Assignment` folder, in this order:

```bash
.venv/bin/python src/ingest.py
.venv/bin/python src/preprocess.py
.venv/bin/python src/correlation.py
.venv/bin/python src/features.py
.venv/bin/python src/visualize.py
```

Or run all of them as one Prefect flow:

```bash
.venv/bin/python flow.py
```
