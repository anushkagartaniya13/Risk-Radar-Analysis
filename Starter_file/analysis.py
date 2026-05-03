from pathlib import Path
import pandas as pd
import plotly.express as px

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "Data"
OUTPUT_DIR = Path(__file__).resolve().parent / "analysis_output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_data(data_dir: Path) -> pd.DataFrame:
    card_holder = pd.read_csv(data_dir / "card_holder.csv")
    credit_card = pd.read_csv(data_dir / "credit_card.csv", dtype={"card": str})
    merchant = pd.read_csv(data_dir / "merchant.csv")
    merchant_category = pd.read_csv(data_dir / "merchant_category.csv")
    transaction = pd.read_csv(
        data_dir / "transaction.csv",
        dtype={"card": str},
        parse_dates=["date"],
    )

    transaction = transaction.merge(credit_card, on="card", how="left")
    transaction = transaction.merge(card_holder, left_on="id_card_holder", right_on="id", how="left", suffixes=(None, "_holder"))
    transaction = transaction.merge(
        merchant,
        left_on="id_merchant",
        right_on="id",
        how="left",
        suffixes=("_transaction", "_merchant_ref"),
    )
    transaction = transaction.merge(
        merchant_category,
        left_on="id_merchant_category",
        right_on="id",
        how="left",
        suffixes=(None, "_category"),
    )

    transaction = transaction.rename(columns={
        "name_transaction": "card_holder_name",
        "name_merchant_ref": "merchant_name",
        "name": "merchant_category_name",
    })
    transaction = transaction.set_index("date").sort_index()
    return transaction


def detect_outliers_std(df: pd.DataFrame, column: str = "amount", threshold: float = 3.0) -> pd.DataFrame:
    mean_value = df[column].mean()
    std_value = df[column].std()
    cut_off = std_value * threshold
    lower, upper = mean_value - cut_off, mean_value + cut_off
    df = df.copy()
    df["outlier_std"] = (df[column] < lower) | (df[column] > upper)
    return df, lower, upper


def detect_outliers_iqr(df: pd.DataFrame, column: str = "amount", multiplier: float = 1.5) -> pd.DataFrame:
    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)
    iqr_value = q3 - q1
    lower, upper = q1 - multiplier * iqr_value, q3 + multiplier * iqr_value
    df = df.copy()
    df["outlier_iqr"] = (df[column] < lower) | (df[column] > upper)
    return df, lower, upper


def summarize_outliers(df: pd.DataFrame) -> None:
    print("Dataset summary")
    print(df["amount"].describe())
    print()


def early_hour_anomalies(df: pd.DataFrame, start_hour: int = 7, end_hour: int = 9) -> pd.DataFrame:
    return df.between_time(f"{start_hour:02d}:00", f"{end_hour:02d}:00")


def save_plot(df: pd.DataFrame, title: str, filename: Path) -> None:
    fig = px.scatter(
        df.reset_index(),
        x="card_holder_name",
        y="amount",
        color="merchant_category_name",
        hover_data=["merchant_name", "card", "id_merchant"],
        title=title,
        labels={"card_holder_name": "Card Holder", "amount": "Transaction Amount"},
    )
    fig.write_html(filename)
    print(f"Saved plot to {filename}")


def main() -> None:
    transaction_df = load_data(DATA_DIR)
    summarize_outliers(transaction_df)

    std_df, std_lower, std_upper = detect_outliers_std(transaction_df)
    iqr_df, iqr_lower, iqr_upper = detect_outliers_iqr(transaction_df)

    std_outliers = std_df[std_df["outlier_std"]].sort_values("amount", ascending=False)
    iqr_outliers = iqr_df[iqr_df["outlier_iqr"]].sort_values("amount", ascending=False)

    print(f"Standard deviation outliers: {len(std_outliers)}")
    print(f"IQR outliers: {len(iqr_outliers)}")
    print()
    print(f"Standard deviation cutoff: lower={std_lower:.2f}, upper={std_upper:.2f}")
    print(f"IQR cutoff: lower={iqr_lower:.2f}, upper={iqr_upper:.2f}")
    print()

    std_early = early_hour_anomalies(std_outliers)
    iqr_early = early_hour_anomalies(iqr_outliers)

    print(f"Standard deviation early-hour anomalies (07:00-09:00): {len(std_early)}")
    print(f"IQR early-hour anomalies (07:00-09:00): {len(iqr_early)}")

    std_outliers.to_csv(OUTPUT_DIR / "outliers_std.csv")
    iqr_outliers.to_csv(OUTPUT_DIR / "outliers_iqr.csv")
    print(f"Saved outlier details to {OUTPUT_DIR}")

    save_plot(std_early, "Early Hour Anomalies (Std Dev Outliers)", OUTPUT_DIR / "anomalies_std.html")
    save_plot(iqr_early, "Early Hour Anomalies (IQR Outliers)", OUTPUT_DIR / "anomalies_iqr.html")

    print("Analysis complete.")


if __name__ == "__main__":
    main()
