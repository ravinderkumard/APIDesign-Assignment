"""1.4 EDA: correlation analysis for numeric and categorical features.

Numeric  vs numeric     : Pearson and Spearman correlation (-1 to 1)
Category vs category    : Cramer's V (0 to 1)
Numeric  vs category    : correlation ratio, eta (0 to 1)
"""

import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Save charts without a window, so scheduled runs work.

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from preprocess import NUMERIC_COLS, OUTPUT_DIR

CLEANED_PATH = OUTPUT_DIR / "churn_cleaned.csv"
REPORT_DIR = Path(__file__).parent.parent / "outputs" / "correlation"
TARGET = "Churn"

logger = logging.getLogger("correlation")


def categorical_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c not in NUMERIC_COLS + ["customerID"]]


def cramers_v(x: pd.Series, y: pd.Series) -> float:
    """Strength of association between two categorical columns."""
    observed = pd.crosstab(x, y).to_numpy()
    smaller_side = min(observed.shape) - 1
    if smaller_side == 0:
        return np.nan  # A column with one category has no association to measure.

    total = observed.sum()
    expected = np.outer(observed.sum(axis=1), observed.sum(axis=0)) / total
    chi2 = ((observed - expected) ** 2 / expected).sum()
    return float(np.sqrt(chi2 / (total * smaller_side)))


def correlation_ratio(categories: pd.Series, values: pd.Series) -> float:
    """Eta: how strongly a numeric column differs between categories."""
    overall_mean = values.mean()
    total_ss = ((values - overall_mean) ** 2).sum()
    if total_ss == 0:
        return np.nan

    groups = values.groupby(categories)
    between_ss = (groups.count() * (groups.mean() - overall_mean) ** 2).sum()
    return float(np.sqrt(between_ss / total_ss))


def numeric_correlation(df: pd.DataFrame, method: str) -> pd.DataFrame:
    return df[NUMERIC_COLS].corr(method=method)


def categorical_association(df: pd.DataFrame) -> pd.DataFrame:
    cols = categorical_columns(df)
    return pd.DataFrame(
        [[cramers_v(df[a], df[b]) for b in cols] for a in cols],
        index=cols, columns=cols,
    )


def mixed_association(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {num: {cat: correlation_ratio(df[cat], df[num])
               for cat in categorical_columns(df)}
         for num in NUMERIC_COLS}
    )


def numeric_vs_target(df: pd.DataFrame) -> pd.Series:
    """Point-biserial correlation: Pearson with Churn coded as Yes=1, No=0."""
    churned = df[TARGET].map({"Yes": 1, "No": 0})
    if churned.isna().any():
        raise ValueError("Churn must contain only Yes and No")
    return df[NUMERIC_COLS].corrwith(churned).sort_values(key=abs, ascending=False)


def top_pairs(matrix: pd.DataFrame, count: int = 10) -> pd.Series:
    """Return the strongest pairs from a symmetric matrix, each listed once."""
    upper = np.triu(np.ones(matrix.shape, dtype=bool), k=1)
    return matrix.where(upper).stack().dropna().sort_values(ascending=False).head(count)


def plot_heatmap(matrix: pd.DataFrame, title: str, filename: str,
                 vmin: float, vmax: float, cmap: str, size: tuple) -> None:
    fig, ax = plt.subplots(figsize=size)
    sns.heatmap(matrix, annot=True, fmt=".2f", vmin=vmin, vmax=vmax,
                cmap=cmap, linewidths=0.5, ax=ax)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(REPORT_DIR / filename, dpi=150)
    plt.close(fig)
    logger.info("Saved chart %s", filename)


def save_table(table: pd.DataFrame | pd.Series, filename: str) -> None:
    table.to_csv(REPORT_DIR / filename)
    logger.info("Saved table %s", filename)


def analyze_correlations(df: pd.DataFrame) -> None:
    """Calculate, print, save and plot all correlation results."""
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    pearson = numeric_correlation(df, "pearson")
    spearman = numeric_correlation(df, "spearman")
    categorical = categorical_association(df)
    mixed = mixed_association(df)
    target_numeric = numeric_vs_target(df)
    target_categorical = (categorical[TARGET].drop(TARGET)
                          .sort_values(ascending=False)
                          .rename("cramers_v"))

    logger.info("Numeric features vs churn: %s", target_numeric.round(3).to_dict())
    logger.info("Strongest categorical associations with churn: %s",
                target_categorical.head(3).round(3).to_dict())

    print("\n=== Numeric vs numeric: Pearson (linear) ===")
    print(pearson.round(3).to_string())
    print("\n=== Numeric vs numeric: Spearman (rank) ===")
    print(spearman.round(3).to_string())
    print("\n=== Categorical vs categorical: 10 strongest pairs (Cramer's V) ===")
    print(top_pairs(categorical).round(3).to_string())
    print("\n=== Numeric vs categorical: correlation ratio (eta) ===")
    print(mixed.round(3).to_string())
    print("\n=== Numeric features vs Churn (point-biserial) ===")
    print(target_numeric.round(3).to_string())
    print("\n=== Categorical features vs Churn (Cramer's V) ===")
    print(target_categorical.round(3).to_string())

    save_table(pearson, "pearson.csv")
    save_table(spearman, "spearman.csv")
    save_table(categorical, "cramers_v.csv")
    save_table(mixed, "correlation_ratio.csv")
    save_table(target_numeric.rename("point_biserial"), "churn_numeric.csv")
    save_table(target_categorical, "churn_categorical.csv")

    plot_heatmap(pearson, "Pearson correlation", "pearson_heatmap.png",
                 -1, 1, "coolwarm", (6, 5))
    plot_heatmap(spearman, "Spearman correlation", "spearman_heatmap.png",
                 -1, 1, "coolwarm", (6, 5))
    plot_heatmap(categorical, "Categorical association (Cramer's V)",
                 "cramers_v_heatmap.png", 0, 1, "Blues", (14, 11))
    plot_heatmap(mixed, "Numeric vs categorical (correlation ratio)",
                 "correlation_ratio_heatmap.png", 0, 1, "Blues", (7, 9))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if not CLEANED_PATH.exists():
        raise SystemExit("Cleaned data not found. Run preprocess.py first.")
    analyze_correlations(pd.read_csv(CLEANED_PATH))
