import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:
    from pathlib import Path

    source = Path("data") / "flights_by_carrier_day_hour.csv.gz"
    df = pd.read_csv(source, compression="gzip")

    hourly_delay_rates = (
        df.groupby("scheduled_departure_hour", as_index=False)[
            ["operated_flights", "delayed_departure_15_flights"]
        ]
        .sum()
        .sort_values("scheduled_departure_hour")
    )
    hourly_delay_rates["delay_rate"] = (
        hourly_delay_rates["delayed_departure_15_flights"]
        / hourly_delay_rates["operated_flights"]
    )

    carrier_hourly = (
        df.groupby(
            ["reporting_airline", "scheduled_departure_hour"],
            as_index=False,
        )["operated_flights"]
        .sum()
    )
    carrier_hourly = carrier_hourly.merge(
        hourly_delay_rates[
            ["scheduled_departure_hour", "delay_rate"]
        ],
        on="scheduled_departure_hour",
        how="left",
        validate="many_to_one",
    )
    expected_delays = (
        carrier_hourly.assign(
            expected_delayed_flights=lambda values: (
                values["operated_flights"] * values["delay_rate"]
            )
        )
        .groupby("reporting_airline", as_index=False)["expected_delayed_flights"]
        .sum()
    )

    carriers = (
        df.groupby("reporting_airline", as_index=False)[
            ["operated_flights", "delayed_departure_15_flights"]
        ]
        .sum()
    )
    carriers = carriers.loc[carriers["operated_flights"] >= 100_000].copy()
    carriers["delay_rate"] = (
        carriers["delayed_departure_15_flights"] / carriers["operated_flights"]
    )
    carriers = carriers.merge(
        expected_delays,
        on="reporting_airline",
        how="left",
        validate="one_to_one",
    )
    carriers["observed_to_expected_ratio"] = (
        carriers["delayed_departure_15_flights"]
        / carriers["expected_delayed_flights"]
    )
    carriers["crude_rank"] = (
        carriers["delay_rate"].rank(method="min", ascending=False).astype(int)
    )
    carriers["adjusted_rank"] = (
        carriers["observed_to_expected_ratio"]
        .rank(method="min", ascending=False)
        .astype(int)
    )
    carrier_adjusted_delays = carriers.sort_values(
        "adjusted_rank"
    ).reset_index(drop=True)
    carrier_adjusted_delays = carrier_adjusted_delays[
        [
            "reporting_airline",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate",
            "expected_delayed_flights",
            "observed_to_expected_ratio",
            "crude_rank",
            "adjusted_rank",
        ]
    ]

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    hourly_delay_rates.to_csv(
        submission_dir / "hourly_delay_rates.csv", index=False
    )
    carrier_adjusted_delays.to_csv(
        submission_dir / "carrier_adjusted_delays.csv",
        index=False,
    )

    return hourly_delay_rates, carrier_adjusted_delays
