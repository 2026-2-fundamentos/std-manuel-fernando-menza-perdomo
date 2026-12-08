import pandas as pd
from pathlib import Path
import numpy as np

def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    data_dir = Path("data")
    channel_files = {
        "letter": data_dir / "historical_requests_letter.csv.gz",
        "web": data_dir / "historical_requests_web.csv.gz",
    }

    frames = []
    for channel, path in channel_files.items():
        channel_df = pd.read_csv(path, compression="gzip")
        channel_df = channel_df.drop_duplicates()
        channel_df["channel"] = channel
        frames.append(channel_df)
    df = pd.concat(frames, ignore_index=True)

    df["in_date"] = pd.to_datetime(df["in_date"], errors="raise")
    df["out_date"] = pd.to_datetime(df["out_date"], errors="coerce")
    df["year"] = df["in_date"].dt.year
    df["answered"] = df["out_date"].notna()
    df["calendar_days"] = (df["out_date"] - df["in_date"]).dt.days

    answered_mask = df["answered"]
    start_dates = (
        df.loc[answered_mask, "in_date"] + pd.Timedelta(days=1)
    ).to_numpy(dtype="datetime64[D]")
    end_dates = (
        df.loc[answered_mask, "out_date"] + pd.Timedelta(days=1)
    ).to_numpy(dtype="datetime64[D]")
    df["business_days"] = np.nan
    df.loc[answered_mask, "business_days"] = np.busday_count(
        start_dates,
        end_dates,
    )
    df["on_time"] = answered_mask & df["business_days"].le(15)

    channel_rows = []
    for channel in sorted(df["channel"].unique()):
        group = df.loc[df["channel"] == channel]
        answered_group = group.loc[group["answered"]]
        channel_rows.append(
            {
                "channel": channel,
                "requests": int(len(group)),
                "answered": int(group["answered"].sum()),
                "pending": int((~group["answered"]).sum()),
                "median_business_days": float(
                    answered_group["business_days"].median()
                ),
                "on_time_rate": float(group["on_time"].mean()),
            }
        )
    channel_summary = pd.DataFrame(
        channel_rows,
        columns=[
            "channel",
            "requests",
            "answered",
            "pending",
            "median_business_days",
            "on_time_rate",
        ],
    )

    yearly_rows = []
    for (year, channel), group in df.groupby(["year", "channel"], sort=True):
        yearly_rows.append(
            {
                "year": int(year),
                "channel": channel,
                "requests": int(len(group)),
                "pending": int((~group["answered"]).sum()),
                "on_time_rate": float(group["on_time"].mean()),
            }
        )
    yearly_summary = pd.DataFrame(
        yearly_rows,
        columns=["year", "channel", "requests", "pending", "on_time_rate"],
    )

    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    entry_day_rows = []
    for day_name in day_order:
        group = df.loc[df["day_name"] == day_name]
        answered_group = group.loc[group["answered"]]
        entry_day_rows.append(
            {
                "day_name": day_name,
                "requests": int(len(group)),
                "median_calendar_days": float(
                    answered_group["calendar_days"].median()
                ),
                "median_business_days": float(
                    answered_group["business_days"].median()
                ),
            }
        )
    entry_day_summary = pd.DataFrame(
        entry_day_rows,
        columns=[
            "day_name",
            "requests",
            "median_calendar_days",
            "median_business_days",
        ],
    )

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    channel_summary.to_csv(submission_dir / "channel_summary.csv", index=False)
    yearly_summary.to_csv(submission_dir / "yearly_summary.csv", index=False)
    entry_day_summary.to_csv(
        submission_dir / "entry_day_summary.csv",
        index=False,
    )

    return channel_summary, yearly_summary, entry_day_summary
  