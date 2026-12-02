"""1.4 EDA: univariate and bivariate charts."""

import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Save charts without a window, so scheduled runs work.

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from preprocess import NUMERIC_COLS, OUTPUT_DIR

CLEANED_PATH = OUTPUT_DIR / "churn_cleaned.csv"
REPORT_DIR = Path(__file__).parent.parent / "outputs" / "eda"
TARGET = "Churn"
CHURN_ORDER = ["No", "Yes"]
CHURN_COLORS = {"No": "#4C72B0", "Yes": "#DD8452"}

logger = logging.getLogger("visualize")


def categorical_features(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns
            if c not in NUMERIC_COLS + ["customerID", TARGET]]


def save_chart(fig: plt.Figure, filename: str) -> None:
    fig.tight_layout()
    fig.savefig(REPORT_DIR / filename, dpi=150)
    plt.close(fig)
    logger.info("Saved chart %s", filename)


def category_grid(count: int) -> tuple[plt.Figure, list]:
    """Create a 4-column grid and hide the unused panels."""
    rows = -(-count // 4)  # Round up.
    fig, axes = plt.subplots(rows, 4, figsize=(18, 3.8 * rows), squeeze=False)
    axes = list(axes.flat)
    for ax in axes[count:]:
        ax.set_visible(False)
    return fig, axes[:count]


def wrap_labels(labels) -> list[str]:
    return [str(label).replace(" (", "\n(").replace(" service", "\nservice")
            for label in labels]


# ---------- Univariate: one feature at a time ----------

def plot_numeric_distributions(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(2, len(NUMERIC_COLS), figsize=(16, 7),
                             gridspec_kw={"height_ratios": [3, 1]})
    for i, col in enumerate(NUMERIC_COLS):
        sns.histplot(df[col], bins=30, kde=True, ax=axes[0, i])
        axes[0, i].axvline(df[col].mean(), color="red", linestyle="--", label="Mean")
        axes[0, i].axvline(df[col].median(), color="black", label="Median")
        axes[0, i].set_title(f"Distribution of {col}")
        axes[0, i].set_xlabel("")
        axes[0, i].legend()
        sns.boxplot(x=df[col], ax=axes[1, i])
    save_chart(fig, "univariate_numeric.png")


def plot_churn_distribution(df: pd.DataFrame) -> None:
    counts = df[TARGET].value_counts().reindex(CHURN_ORDER)
    fig, ax = plt.subplots(figsize=(5, 4))
    bars = ax.bar(counts.index, counts,
                  color=[CHURN_COLORS[c] for c in counts.index])
    ax.bar_label(bars, labels=[f"{n:,} ({n / len(df):.1%})" for n in counts])
    ax.set_title("Churn distribution")
    ax.set_ylabel("Customers")
    ax.margins(y=0.1)
    save_chart(fig, "univariate_churn.png")


def plot_categorical_counts(df: pd.DataFrame) -> None:
    columns = categorical_features(df)
    fig, axes = category_grid(len(columns))
    for ax, col in zip(axes, columns):
        counts = df[col].value_counts()
        bars = ax.bar(wrap_labels(counts.index), counts)
        ax.bar_label(bars, labels=[f"{n / len(df):.0%}" for n in counts])
        ax.set_title(col)
        ax.set_ylabel("Customers")
        ax.tick_params(axis="x", rotation=30, labelsize=8)
        ax.margins(y=0.12)
    save_chart(fig, "univariate_categorical.png")


# ---------- Bivariate: two features at a time ----------

def plot_numeric_by_churn(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(2, len(NUMERIC_COLS), figsize=(16, 8))
    for i, col in enumerate(NUMERIC_COLS):
        # Each curve is scaled on its own, so unequal group sizes don't hide one.
        sns.histplot(df, x=col, hue=TARGET, hue_order=CHURN_ORDER,
                     palette=CHURN_COLORS, bins=30, stat="density",
                     common_norm=False, element="step", ax=axes[0, i])
        axes[0, i].set_title(f"{col} by churn")
        sns.boxplot(df, x=TARGET, y=col, hue=TARGET, order=CHURN_ORDER,
                    hue_order=CHURN_ORDER, palette=CHURN_COLORS,
                    legend=False, ax=axes[1, i])
    save_chart(fig, "bivariate_numeric_churn.png")


def churn_rate_table(df: pd.DataFrame) -> pd.DataFrame:
    """Customers and churn rate for every category of every feature."""
    churned = df[TARGET].eq("Yes")
    tables = []
    for col in categorical_features(df):
        table = churned.groupby(df[col]).agg(customers="size", churn_rate_pct="mean")
        table.index = pd.MultiIndex.from_product(
            [[col], table.index], names=["feature", "category"])
        tables.append(table)
    result = pd.concat(tables)
    result["churn_rate_pct"] = result["churn_rate_pct"].mul(100).round(2)
    return result


def plot_churn_rates(df: pd.DataFrame, rates: pd.DataFrame) -> None:
    columns = categorical_features(df)
    overall = df[TARGET].eq("Yes").mean() * 100
    fig, axes = category_grid(len(columns))
    for ax, col in zip(axes, columns):
        table = rates.loc[col].sort_values("churn_rate_pct", ascending=False)
        bars = ax.bar(wrap_labels(table.index), table["churn_rate_pct"],
                      color=CHURN_COLORS["Yes"])
        ax.bar_label(bars, fmt="%.1f%%", fontsize=8)
        ax.axhline(overall, color="grey", linestyle="--",
                   label=f"Overall {overall:.1f}%")
        ax.set_title(f"Churn rate by {col}")
        ax.set_ylabel("Churn rate (%)")
        # The same scale on every panel keeps the features comparable.
        ax.set_ylim(0, rates["churn_rate_pct"].max() + 15)
        ax.tick_params(axis="x", rotation=30, labelsize=8)
        ax.legend(fontsize=8)
    save_chart(fig, "bivariate_categorical_churn.png")


def plot_numeric_pairs(df: pd.DataFrame) -> None:
    pairs = [("tenure", "MonthlyCharges"),
             ("tenure", "TotalCharges"),
             ("MonthlyCharges", "TotalCharges")]
    fig, axes = plt.subplots(1, len(pairs), figsize=(18, 5))
    for ax, (x, y) in zip(axes, pairs):
        sns.scatterplot(df, x=x, y=y, hue=TARGET, hue_order=CHURN_ORDER,
                        palette=CHURN_COLORS, s=8, alpha=0.4,
                        linewidth=0, ax=ax)
        ax.set_title(f"{y} vs {x}")
    save_chart(fig, "bivariate_numeric_pairs.png")


def visualize(df: pd.DataFrame) -> None:
    """Create all charts and save the numbers behind them."""
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    medians = df.groupby(TARGET)[NUMERIC_COLS].median()
    rates = churn_rate_table(df)

    print("\n=== Median of numeric features by churn ===")
    print(medians.round(2).to_string())
    print("\n=== Churn rate by category ===")
    print(rates.to_string())
    medians.to_csv(REPORT_DIR / "median_by_churn.csv")
    rates.to_csv(REPORT_DIR / "churn_rate_by_category.csv")

    plot_numeric_distributions(df)
    plot_churn_distribution(df)
    plot_categorical_counts(df)
    plot_numeric_by_churn(df)
    plot_churn_rates(df, rates)
    plot_numeric_pairs(df)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if not CLEANED_PATH.exists():
        raise SystemExit("Cleaned data not found. Run preprocess.py first.")
    visualize(pd.read_csv(CLEANED_PATH))
