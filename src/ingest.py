"""1.2 Data Ingestion: load the Telco Customer Churn dataset and check it."""

import logging
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).parent.parent / "data" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"

logger = logging.getLogger("ingest")


def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    """Read the raw CSV, failing clearly if it is missing or empty."""
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    df = pd.read_csv(path)
    if df.empty:
        raise ValueError(f"Dataset has no records: {path}")

    logger.info("Loaded %d rows and %d columns from %s", *df.shape, path.name)
    duplicates = df.duplicated().sum()
    if duplicates:
        logger.warning("Found %d duplicate rows", duplicates)
    return df


def report(df: pd.DataFrame) -> None:
    """Print the size, types and basic quality checks for the raw data."""
    print(f"Shape: {df.shape[0]} rows, {df.shape[1]} columns")

    print("\nData types:")
    print(df.dtypes.to_string())

    print("\nFirst 5 records:")
    print(df.head().T.to_string())

    print("\nDuplicate rows:", df.duplicated().sum())
    print("Duplicate customer IDs:", df["customerID"].duplicated().sum())
    print("Null values (all columns):", df.isna().sum().sum())

    print("\nChurn distribution (%):")
    print(df["Churn"].value_counts(normalize=True).mul(100).round(2).to_string())

    # Blank strings are not counted as null, so check for them separately.
    blank = df["TotalCharges"].astype(str).str.strip().eq("")
    print("\nBlank TotalCharges:", blank.sum())
    if blank.any():
        print("tenure values where TotalCharges is blank:",
              sorted(df.loc[blank, "tenure"].unique().tolist()))


if __name__ == "__main__":
    report(load_data())
