import pandas as pd
import calendar
from pathlib import Path

def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:

    data_dir = Path("data")
    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)

    file_paths = sorted(data_dir.glob("bank-marketing-campaing-*.csv.gz"))
    if not file_paths:
        raise FileNotFoundError(
            f"No se encontraron archivos bank-marketing-campaing-*.csv.gz en {data_dir}"
        )

    source = pd.concat(
        [
            pd.read_csv(path, compression="gzip", index_col=0)
            for path in file_paths
        ],
        ignore_index=True,
    ).sort_values("client_id", kind="stable")

    source["client_id"] = source["client_id"].astype(int)

    client = source[
        ["client_id", "age", "job", "marital", "education", "credit_default", "mortgage"]
    ].copy()
    client["job"] = (
        client["job"].str.replace(".", "", regex=False).str.replace("-", "_", regex=False)
    )
    client["education"] = (
        client["education"].str.replace(".", "_", regex=False).replace("unknown", pd.NA)
    )
    for column in ["credit_default", "mortgage"]:
        client[column] = client[column].eq("yes").astype(int)

    campaign = source[
        [
            "client_id",
            "number_contacts",
            "contact_duration",
            "previous_campaign_contacts",
            "previous_outcome",
            "campaign_outcome",
            "month",
            "day",
        ]
    ].copy()
    campaign["previous_outcome"] = campaign["previous_outcome"].eq("success").astype(int)
    campaign["campaign_outcome"] = campaign["campaign_outcome"].eq("yes").astype(int)

    month_numbers = {name.lower(): number for number, name in enumerate(calendar.month_abbr) if name}
    month_numbers.update(
        {name.lower(): number for number, name in enumerate(calendar.month_name) if name}
    )
    month = campaign["month"].str.lower().map(month_numbers)
    contact_date = pd.to_datetime(
        {
            "year": 2022,
            "month": month,
            "day": campaign["day"].astype(int),
        },
        errors="raise",
    )
    campaign["last_contact_date"] = contact_date.dt.strftime("%Y-%m-%d")
    campaign = campaign.drop(columns=["month", "day"])

    economics = source[
        ["client_id", "cons_price_idx", "euribor_three_months"]
    ].copy()

    client.to_csv(submission_dir / "client.csv", index=False)
    campaign.to_csv(submission_dir / "campaign.csv", index=False)
    economics.to_csv(submission_dir / "economics.csv", index=False)

    return client, campaign, economics
    