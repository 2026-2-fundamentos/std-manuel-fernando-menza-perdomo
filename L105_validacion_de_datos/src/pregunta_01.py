def main():

    import gzip
    import json
    import re
    from decimal import Decimal, InvalidOperation
    from pathlib import Path

    import pandas as pd

    required_columns = [
        "supplier_id",
        "supplier",
        "country",
        "city",
        "purchase_date",
        "amount",
        "discount",
        "weight",
        "units",
        "unit_price",
        "contact_email",
    ]

    def normalize_column_name(name):
        name = str(name).replace("\ufeff", "").replace("ï»¿", "").strip().lower()
        return re.sub(r"\s+", "_", name)

    source = Path("data") / "ventas.csv.gz"

    try:
        df = pd.read_csv(
            source,
            compression="gzip",
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig",
        )
    except UnicodeDecodeError:
        df = pd.read_csv(
            source,
            compression="gzip",
            dtype=str,
            keep_default_na=False,
            encoding="latin1",
        )

    df.columns = [normalize_column_name(column) for column in df.columns]
    present_columns = df.columns.tolist()

    missing_required = sorted(set(required_columns) - set(present_columns))
    unexpected = sorted(set(present_columns) - set(required_columns))

    def is_missing(value):
        if value is None:
            return True
        text = str(value).strip()
        return text == "" or text.upper() == "N/A"

    missing_counts = {}
    for column in present_columns:
        missing_counts[column] = int(df[column].map(is_missing).sum())

    invalid_email_count = 0
    email_pattern = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    if "contact_email" in df.columns:
        invalid_email_count = int(
            df["contact_email"]
            .map(lambda value: not is_missing(value) and not bool(email_pattern.fullmatch(str(value).strip())))
            .sum()
        )

    invalid_unit_count = 0
    if "units" in df.columns:
        for value in df["units"]:
            if is_missing(value):
                continue
            try:
                number = Decimal(str(value).strip())
            except InvalidOperation:
                continue
            if number <= 0 or number != number.to_integral_value():
                invalid_unit_count += 1

    duplicate_supplier_id_row_count = 0
    if "supplier_id" in df.columns:
        supplier_id_counts = df["supplier_id"].value_counts(dropna=False)
        duplicate_supplier_id_row_count = int(
            df["supplier_id"]
            .map(lambda value: supplier_id_counts.get(value, 0) > 1)
            .sum()
        )

    country_values = []
    if "country" in df.columns:
        country_values = sorted(df["country"].drop_duplicates().tolist())

    report = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_required_columns": missing_required,
        "unexpected_columns": unexpected,
        "duplicate_row_count": int(df.duplicated().sum()),
        "duplicate_supplier_id_row_count": duplicate_supplier_id_row_count,
        "missing_value_count_by_column": missing_counts,
        "invalid_email_count": invalid_email_count,
        "invalid_unit_count": invalid_unit_count,
        "country_values": country_values,
    }

    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)
    (submission_dir / "data_quality_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return report
    
