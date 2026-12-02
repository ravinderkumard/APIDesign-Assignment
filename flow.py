"""1.5 DataOps: Prefect flow that runs the whole data pipeline.

ingest -> preprocess -> correlation -> features -> visualize
"""

import logging
import os
import sys
from pathlib import Path

# The pipeline steps live in the src folder.
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Send the scripts' own log messages to Prefect, so they appear on the
# dashboard. This must be set before Prefect is imported.
SCRIPT_LOGGERS = ["ingest", "preprocess", "correlation", "features", "visualize"]
os.environ.setdefault("PREFECT_LOGGING_EXTRA_LOGGERS", ",".join(SCRIPT_LOGGERS))

import pandas as pd
from prefect import flow, task
from prefect.logging import get_run_logger

from correlation import analyze_correlations
from features import engineer_features
from ingest import DATA_PATH, load_data
from preprocess import preprocess
from visualize import visualize

# Python loggers ignore INFO messages by default, so enable them.
for _name in SCRIPT_LOGGERS:
    logging.getLogger(_name).setLevel(logging.INFO)


def log_task_failure(task, task_run, state) -> None:
    """Name the failed step in the logs, so errors are easy to find."""
    try:
        state.result()
    except Exception as exc:
        get_run_logger().error("Step '%s' failed: %s: %s",
                               task.name, type(exc).__name__, exc)


@task(name="ingest-data", on_failure=[log_task_failure])
def ingest_task() -> pd.DataFrame:
    return load_data()


@task(name="preprocess-data", on_failure=[log_task_failure])
def preprocess_task(raw: pd.DataFrame) -> pd.DataFrame:
    """Clean and normalize the data, and return the cleaned version."""
    cleaned, _ = preprocess(raw)
    get_run_logger().info("Preprocessing finished: %d rows, no missing values left: %s",
                          len(cleaned), not cleaned.isna().any().any())
    return cleaned


@task(name="eda-correlation", on_failure=[log_task_failure])
def correlation_task(df: pd.DataFrame) -> None:
    analyze_correlations(df)
    get_run_logger().info("Correlation analysis finished")


@task(name="eda-features", on_failure=[log_task_failure])
def features_task(df: pd.DataFrame) -> None:
    engineer_features(df)
    get_run_logger().info("Binning, encoding and feature importance finished")


@task(name="eda-charts", on_failure=[log_task_failure])
def visualize_task(df: pd.DataFrame) -> None:
    visualize(df)
    get_run_logger().info("Univariate and bivariate charts finished")


@flow(name="churn-data-pipeline")
def pipeline() -> dict:
    logger = get_run_logger()
    logger.info("Starting pipeline for %s", DATA_PATH.name)

    # A missing or empty file fails the run here, before any other step starts.
    raw = ingest_task()
    cleaned = preprocess_task(raw)

    # These run one after another because matplotlib is not thread-safe.
    correlation_task(cleaned)
    features_task(cleaned)
    visualize_task(cleaned)

    summary = {
        "rows": len(cleaned),
        "columns": cleaned.shape[1],
        "churn_rate_pct": round(float(cleaned["Churn"].eq("Yes").mean() * 100), 2),
    }
    logger.info("Pipeline finished: %s", summary)
    return summary


if __name__ == "__main__":
    pipeline()
