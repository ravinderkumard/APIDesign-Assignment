"""1.3 Data Pre-processing: statistics, data types, imputation and normalization."""

import logging
from pathlib import Path

import pandas as pd

from ingest import load_data

OUTPUT_DIR = Path(__file__).parent.parent / "data" / "processed"

# SeniorCitizen is stored as 0/1 but is a category, so it is not listed here.
NUMERIC_COLS = ["tenure", "MonthlyCharges", "TotalCharges"]

logger = logging.getLogger("preprocess")


def convert_types(df: pd.DataFrame) -> pd.DataFrame:
    """Convert TotalCharges to numeric and SeniorCitizen to Yes/No."""
    df = df.copy()

    raw = df["TotalCharges"].astype(str).str.strip()
    df["TotalCharges"] = pd.to_numeric(raw, errors="coerce")

    # Report any non-blank text that could not be converted.
    invalid = df["TotalCharges"].isna() & ~raw.isin(["", "nan"])
    if invalid.any():
        logger.warning("TotalCharges: %d non-numeric values treated as missing: %s",
                       invalid.sum(), sorted(raw[invalid].unique()))

    df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
    return df


def show_data_types(df: pd.DataFrame, title: str) -> None:
    print(f"\n=== Data types: {title} ===")
    print(df.dtypes.to_string())


def show_summary_statistics(df: pd.DataFrame) -> None:
    print("\n=== Summary statistics: numeric columns ===")
    stats = df[NUMERIC_COLS].describe().T
    stats["median"] = df[NUMERIC_COLS].median()
    stats["skew"] = df[NUMERIC_COLS].skew()
    print(stats.round(2).to_string())

    print("\n=== Summary statistics: categorical columns ===")
    categorical = df.drop(columns=NUMERIC_COLS + ["customerID"])
    print(categorical.describe().T.to_string())


def check_missing_values(df: pd.DataFrame, title: str) -> pd.DataFrame:
    """Print and return the count and percentage of missing values."""
    missing = pd.DataFrame({
        "missing": df.isna().sum(),
        "percent": df.isna().mean().mul(100).round(2),
    })
    missing = missing[missing["missing"] > 0]

    print(f"\n=== Missing values: {title} ===")
    print("None" if missing.empty else missing.to_string())
    if missing.empty:
        logger.info("Missing values (%s): none", title)
    else:
        logger.warning("Missing values (%s): %s", title, missing["missing"].to_dict())
    return missing


def impute_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Fill missing numeric values and log every imputation."""
    df = df.copy()

    # A customer with tenure 0 has probably not been billed yet.
    not_billed = df["TotalCharges"].isna() & df["tenure"].eq(0)
    if not_billed.any():
        df.loc[not_billed, "TotalCharges"] = 0.0
        logger.info("TotalCharges: filled %d values with 0 (tenure = 0)",
                    not_billed.sum())

    # Any other numeric gap is filled with the column median.
    for col in NUMERIC_COLS:
        count = df[col].isna().sum()
        if count:
            median = df[col].median()
            if pd.isna(median):
                raise ValueError(f"{col} has no values to calculate a median")
            df[col] = df[col].fillna(median)
            logger.info("%s: filled %d values with median %.2f", col, count, median)

    # Categorical gaps are outside this step, so stop instead of passing them on.
    remaining = df.columns[df.isna().any()].tolist()
    if remaining:
        raise ValueError(f"Unhandled missing values in: {remaining}")
    return df


def normalize(df: pd.DataFrame) -> pd.DataFrame:
    """Min-max scale the numeric columns to the range 0 to 1."""
    df = df.copy()
    for col in NUMERIC_COLS:
        low, high = df[col].min(), df[col].max()
        if high == low:
            df[col] = 0.0
        else:
            df[col] = (df[col] - low) / (high - low)
        logger.info("%s: normalized from [%.2f, %.2f] to [0, 1]", col, low, high)
    return df


def save(df: pd.DataFrame, filename: str) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / filename
    df.to_csv(path, index=False)
    logger.info("Saved %d rows to %s", len(df), path)


def preprocess(raw: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run all steps and return the cleaned and normalized data.

    The raw data is loaded from the CSV unless it is passed in.
    """
    if raw is None:
        raw = load_data()
    show_data_types(raw, "before conversion")
    check_missing_values(raw, "as loaded")

    converted = convert_types(raw)
    show_data_types(converted, "after conversion")
    check_missing_values(converted, "after type conversion")

    cleaned = impute_missing(converted)
    check_missing_values(cleaned, "after imputation")
    show_summary_statistics(cleaned)

    normalized = normalize(cleaned)
    print("\n=== Numeric columns after normalization ===")
    print(normalized[NUMERIC_COLS].describe().T.round(3).to_string())

    # The cleaned file keeps original units for EDA charts and binning.
    save(cleaned, "churn_cleaned.csv")
    save(normalized, "churn_normalized.csv")
    return cleaned, normalized


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    preprocess()
