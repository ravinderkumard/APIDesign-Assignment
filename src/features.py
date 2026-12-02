"""1.4 EDA: binning, encoding and feature importance."""

import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Save charts without a window, so scheduled runs work.

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from preprocess import NUMERIC_COLS, OUTPUT_DIR

CLEANED_PATH = OUTPUT_DIR / "churn_cleaned.csv"
REPORT_DIR = Path(__file__).parent.parent / "outputs" / "features"
TARGET = "Churn"
BIN_COLS = ["tenure_group", "MonthlyCharges_level", "TotalCharges_level"]
LEVELS = ["Low", "Medium", "High", "Very high"]
RANDOM_STATE = 42  # Fixed so repeated runs can be compared.

logger = logging.getLogger("features")


def target_as_number(df: pd.DataFrame) -> pd.Series:
    churned = df[TARGET].map({"No": 0, "Yes": 1})
    if churned.isna().any():
        raise ValueError("Churn must contain only Yes and No")
    return churned.astype(int)


def add_bins(df: pd.DataFrame) -> pd.DataFrame:
    """Group tenure into fixed periods and charges into quartiles."""
    df = df.copy()
    df["tenure_group"] = pd.cut(
        df["tenure"],
        bins=[0, 12, 24, 48, float("inf")],
        labels=["0-12 months", "13-24 months", "25-48 months", "49+ months"],
        include_lowest=True,
    )
    for col in ["MonthlyCharges", "TotalCharges"]:
        df[f"{col}_level"] = pd.qcut(df[col], q=4, labels=LEVELS)

    unbinned = df[BIN_COLS].isna().any()
    if unbinned.any():
        raise ValueError(f"Values left without a bin: {unbinned[unbinned].index.tolist()}")
    logger.info("Created binned columns: %s", ", ".join(BIN_COLS))
    return df


def churn_rate_by_bin(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Customers, value range and churn rate for each bin."""
    source = "tenure" if column == "tenure_group" else column.removesuffix("_level")
    table = (df.assign(churned=target_as_number(df))
             .groupby(column, observed=False)
             .agg(customers=("churned", "size"),
                  min_value=(source, "min"),
                  max_value=(source, "max"),
                  churn_rate_pct=("churned", "mean")))
    table["churn_rate_pct"] = table["churn_rate_pct"].mul(100).round(2)
    return table


def encode(df: pd.DataFrame) -> pd.DataFrame:
    """Ordinal-encode bins, 0/1-encode two-value columns, one-hot the rest."""
    encoded = df.drop(columns="customerID")

    # Bins have a natural order, so keep it as 0, 1, 2, 3.
    for col in BIN_COLS:
        encoded[col] = encoded[col].cat.codes

    categorical = [c for c in encoded.columns
                   if c not in NUMERIC_COLS + BIN_COLS]
    two_value = [c for c in categorical if encoded[c].nunique() == 2]
    for col in two_value:
        first, second = sorted(encoded[col].unique())  # e.g. No=0, Yes=1
        encoded[col] = encoded[col].map({first: 0, second: 1})
        logger.info("%s: encoded %s=0, %s=1", col, first, second)

    multi_value = [c for c in categorical if c not in two_value]
    encoded = pd.get_dummies(encoded, columns=multi_value, dtype=int)
    logger.info("One-hot encoded: %s", ", ".join(multi_value))
    return encoded


def feature_importance(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Fit a random forest and rank features by permutation importance.

    Each original column is shuffled in the test data. Its importance is the
    average drop in ROC AUC, so one-hot columns get a single combined score.
    Binned columns are left out because they repeat the numeric columns.
    """
    X = df.drop(columns=["customerID", TARGET] + BIN_COLS, errors="ignore")
    y = target_as_number(df)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)

    categorical = [c for c in X.columns if c not in NUMERIC_COLS]
    model = Pipeline([
        ("encode", ColumnTransformer(
            [("categorical",
              OneHotEncoder(drop="if_binary", handle_unknown="ignore"),
              categorical)],
            remainder="passthrough")),
        ("forest", RandomForestClassifier(
            n_estimators=300, min_samples_leaf=10,
            random_state=RANDOM_STATE, n_jobs=-1)),
    ])
    model.fit(X_train, y_train)

    scores = {
        "train_roc_auc": roc_auc_score(y_train, model.predict_proba(X_train)[:, 1]),
        "test_roc_auc": roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]),
    }
    result = permutation_importance(
        model, X_test, y_test, scoring="roc_auc",
        n_repeats=20, random_state=RANDOM_STATE)
    ranking = (pd.DataFrame({"importance": result.importances_mean,
                             "std": result.importances_std},
                            index=pd.Index(X.columns, name="feature"))
               .sort_values("importance", ascending=False))
    logger.info("Model test ROC AUC: %.3f", scores["test_roc_auc"])
    return ranking, scores


def plot_bins(tables: dict[str, pd.DataFrame]) -> None:
    fig, axes = plt.subplots(1, len(tables), figsize=(16, 4.5), sharey=True)
    for ax, (column, table) in zip(axes, tables.items()):
        bars = ax.bar(table.index.astype(str), table["churn_rate_pct"])
        ax.bar_label(bars, fmt="%.1f%%")
        ax.set_title(column)
        ax.tick_params(axis="x", rotation=30)
        ax.margins(y=0.1)
    axes[0].set_ylabel("Churn rate (%)")
    fig.tight_layout()
    fig.savefig(REPORT_DIR / "churn_rate_by_bin.png", dpi=150)
    plt.close(fig)
    logger.info("Saved chart churn_rate_by_bin.png")


def plot_importance(ranking: pd.DataFrame) -> None:
    ordered = ranking.iloc[::-1]  # Largest at the top.
    fig, ax = plt.subplots(figsize=(8, 7))
    ax.barh(ordered.index, ordered["importance"], xerr=ordered["std"], capsize=3)
    ax.set_title("Permutation feature importance (test data)")
    ax.set_xlabel("Average drop in ROC AUC")
    fig.tight_layout()
    fig.savefig(REPORT_DIR / "feature_importance.png", dpi=150)
    plt.close(fig)
    logger.info("Saved chart feature_importance.png")


def engineer_features(df: pd.DataFrame) -> None:
    """Run binning, encoding and feature importance, and save the results."""
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    binned = add_bins(df)
    tables = {col: churn_rate_by_bin(binned, col) for col in BIN_COLS}
    for column, table in tables.items():
        print(f"\n=== Binning: {column} ===")
        print(table.to_string())
        table.to_csv(REPORT_DIR / f"bin_{column}.csv")
    plot_bins(tables)

    encoded = encode(binned)
    print("\n=== Encoding ===")
    print(f"Columns before: {binned.shape[1]}, after: {encoded.shape[1]}")
    print("Non-numeric columns left:",
          encoded.select_dtypes(exclude="number").shape[1])
    print(encoded.head().T.to_string())
    encoded.to_csv(OUTPUT_DIR / "churn_encoded.csv", index=False)
    logger.info("Saved churn_encoded.csv")

    ranking, scores = feature_importance(df)
    print("\n=== Model check ===")
    for name, value in scores.items():
        print(f"{name}: {value:.3f}")
    print("\n=== Feature importance (drop in test ROC AUC) ===")
    print(ranking.round(4).to_string())
    logger.info("Top 5 features by importance: %s",
                ranking["importance"].head(5).round(4).to_dict())
    ranking.to_csv(REPORT_DIR / "feature_importance.csv")
    plot_importance(ranking)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if not CLEANED_PATH.exists():
        raise SystemExit("Cleaned data not found. Run preprocess.py first.")
    engineer_features(pd.read_csv(CLEANED_PATH))
