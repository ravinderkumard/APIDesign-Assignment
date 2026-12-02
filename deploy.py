"""1.5 DataOps: deploy the pipeline so it runs every 2 minutes.

Run this on a machine that stays on. It keeps running, starts each scheduled
run and reports it to the Prefect API. Press Ctrl+C to stop it.

Before the first run, log in to Prefect Cloud:  prefect cloud login
"""

import sys

from prefect.settings import PREFECT_API_URL

from flow import pipeline

DEPLOYMENT_NAME = "churn-pipeline-every-2-min"
INTERVAL_SECONDS = 120


def main() -> None:
    if not PREFECT_API_URL.value():
        sys.exit("Not connected to Prefect. Log in with 'prefect cloud login' first.")

    pipeline.serve(
        name=DEPLOYMENT_NAME,
        interval=INTERVAL_SECONDS,
        paused=False,
        # Run one at a time, so a slow run never overlaps the next one and
        # both write to the same output files.
        limit=1,
        description="Ingest, preprocess and analyse the churn data every 2 minutes.",
        tags=["churn", "dataops"],
    )


if __name__ == "__main__":
    main()
