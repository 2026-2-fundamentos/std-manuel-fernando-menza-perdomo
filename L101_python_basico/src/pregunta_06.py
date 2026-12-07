def pregunta_06():
    import csv
    import gzip
    from collections import defaultdict
    from pathlib import Path

    data_path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    values_by_key = defaultdict(list)

    with gzip.open(data_path, "rt", encoding="utf-8", newline="") as file:
        rows = csv.reader(file, delimiter="\t")
        for row in rows:
            for metric in row[4].split(","):
                if metric:
                    key, value = metric.split(":", 1)
                    values_by_key[key].append(int(value))

    return [
        (key, min(values), max(values))
        for key, values in sorted(values_by_key.items())
    ]