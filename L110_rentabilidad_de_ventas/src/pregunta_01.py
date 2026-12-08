import pandas as pd
from pathlib import Path
import numpy as np

def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    source = Path("data") / "superstore_orders.csv.gz"
    df = pd.read_csv(source, compression="gzip", sep=";", decimal=",")
    df["Sales"] = pd.to_numeric(df["Sales"], errors="raise")
    df["Profit"] = pd.to_numeric(df["Profit"], errors="raise")
    df["Discount"] = pd.to_numeric(df["Discount"], errors="raise")
    df["loss"] = df["Profit"].clip(upper=0).abs()
    df["is_loss"] = df["Profit"] < 0

    def summarize(frame, group_columns=None):
        if group_columns is None:
            groups = [(None, frame)]
        else:
            groups = frame.groupby(group_columns, sort=False, dropna=False)

        rows = []
        keys = []
        for key, group in groups:
            sales = group["Sales"].sum()
            profit = group["Profit"].sum()
            rows.append(
                {
                    "lines": int(len(group)),
                    "sales": float(sales),
                    "profit": float(profit),
                    "profit_margin": float(profit / sales) if sales else np.nan,
                    "loss_line_rate": float(group["is_loss"].mean()),
                    "lost_profit": float(group["loss"].sum()),
                }
            )
            if group_columns is not None:
                keys.append(key)

        result = pd.DataFrame(rows)
        if group_columns is not None:
            if len(group_columns) == 1:
                result.index = pd.Index(keys, name=group_columns[0])
            else:
                result.index = pd.MultiIndex.from_tuples(keys, names=group_columns)
        return result

    profitability_summary = pd.DataFrame(
        [
            {
                "lines": int(len(df)),
                "orders": int(df["Order ID"].nunique()),
                "sales": float(df["Sales"].sum()),
                "profit": float(df["Profit"].sum()),
                "profit_margin": float(df["Profit"].sum() / df["Sales"].sum()),
                "loss_lines": int(df["is_loss"].sum()),
                "loss_line_rate": float(df["is_loss"].mean()),
                "lost_profit": float(df["loss"].sum()),
            }
        ],
        columns=[
            "lines",
            "orders",
            "sales",
            "profit",
            "profit_margin",
            "loss_lines",
            "loss_line_rate",
            "lost_profit",
        ],
    )

    discount_band = np.select(
        [
            df["Discount"].eq(0),
            df["Discount"].between(0, 0.05, inclusive="right"),
            df["Discount"].gt(0.05) & df["Discount"].le(0.10),
        ],
        ["0%", "1%-5%", "6%-10%"],
        default="más de 10%",
    )
    df["discount_band"] = pd.Categorical(
        discount_band,
        categories=["0%", "1%-5%", "6%-10%", "más de 10%"],
        ordered=True,
    )
    discount_rows = []
    for band in ["0%", "1%-5%", "6%-10%", "más de 10%"]:
        values = summarize(df.loc[df["discount_band"] == band]).iloc[0].to_dict()
        discount_rows.append({"discount_band": band, **values})
    discount_summary = pd.DataFrame(
        discount_rows,
        columns=[
            "discount_band",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "loss_line_rate",
            "lost_profit",
        ],
    )

    segment_summary = summarize(df, ["Customer Segment", "Product Category"]).reset_index()
    priority_segments = (
        segment_summary.loc[segment_summary["lines"] >= 100]
        .sort_values("lost_profit", ascending=False)
        .head(5)
        [
            [
                "Customer Segment",
                "Product Category",
                "lines",
                "sales",
                "profit",
                "profit_margin",
                "lost_profit",
            ]
        ]
        .reset_index(drop=True)
    )

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    profitability_summary.to_csv(
        submission_dir / "profitability_summary.csv", index=False
    )
    discount_summary.to_csv(submission_dir / "discount_summary.csv", index=False)
    priority_segments.to_csv(submission_dir / "priority_segments.csv", index=False)

    return profitability_summary, discount_summary, priority_segments
