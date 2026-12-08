import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

def build_cohort_analysis() -> pd.DataFrame:
    orders = pd.read_csv(
        Path("data") / "sales.csv.gz",
        compression="gzip",
        parse_dates=["OrderDate"],
    )
    orders = orders.dropna(subset=["CustomerID", "OrderDate"]).copy()
    orders["order_month"] = orders["OrderDate"].dt.to_period("M")

    customer_cohorts = (
        orders.groupby("CustomerID", as_index=False)["OrderDate"]
        .min()
        .rename(columns={"OrderDate": "first_order_date"})
    )
    customer_cohorts["cohort_month"] = (
        customer_cohorts["first_order_date"].dt.to_period("M")
    )
    orders = orders.merge(
        customer_cohorts[["CustomerID", "cohort_month"]],
        on="CustomerID",
        how="left",
        validate="many_to_one",
    )
    orders["period_index"] = (
        (orders["order_month"].dt.year - orders["cohort_month"].dt.year) * 12
        + orders["order_month"].dt.month
        - orders["cohort_month"].dt.month
    )

    activity = orders[
        ["CustomerID", "cohort_month", "period_index"]
    ].drop_duplicates()
    cohort_sizes = customer_cohorts.groupby("cohort_month")["CustomerID"].nunique()
    retention = (
        activity.groupby(["cohort_month", "period_index"])["CustomerID"]
        .nunique()
        .rename("active_customers")
        .reset_index()
    )
    retention["cohort_size"] = retention["cohort_month"].map(cohort_sizes)
    retention["retention_rate"] = (
        retention["active_customers"] / retention["cohort_size"]
    )
    retention["cohort_month"] = retention["cohort_month"].astype(str)
    retention = retention[
        [
            "cohort_month",
            "period_index",
            "active_customers",
            "cohort_size",
            "retention_rate",
        ]
    ].sort_values(["cohort_month", "period_index"], ignore_index=True)

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    retention.to_csv(submission_dir / "cohort_retention.csv", index=False)

    heatmap = retention.pivot(
        index="cohort_month",
        columns="period_index",
        values="retention_rate",
    )
    values = np.ma.masked_invalid(heatmap.to_numpy(dtype=float))

    figure_width = max(8, heatmap.shape[1] * 0.8)
    figure_height = max(5, heatmap.shape[0] * 0.45)
    fig, axis = plt.subplots(figsize=(figure_width, figure_height))
    colormap = plt.get_cmap("YlGnBu").copy()
    colormap.set_bad(color="white")
    image = axis.imshow(values, aspect="auto", cmap=colormap, vmin=0, vmax=1)

    axis.set_xticks(np.arange(len(heatmap.columns)))
    axis.set_xticklabels(heatmap.columns.tolist())
    axis.set_yticks(np.arange(len(heatmap.index)))
    axis.set_yticklabels(heatmap.index.tolist())
    axis.set_xlabel("Período desde la primera compra (meses)")
    axis.set_ylabel("Cohorte")
    axis.set_title("Retención mensual por cohorte")

    for row_index in range(values.shape[0]):
        for column_index in range(values.shape[1]):
            value = values[row_index, column_index]
            if not np.ma.is_masked(value):
                axis.text(
                    column_index,
                    row_index,
                    f"{value:.0%}",
                    ha="center",
                    va="center",
                )

    fig.colorbar(image, ax=axis, label="Retención")
    fig.tight_layout()
    fig.savefig(
        submission_dir / "cohort_retention_heatmap.png",
        dpi=150,
    )
    plt.close(fig)

    return retention
