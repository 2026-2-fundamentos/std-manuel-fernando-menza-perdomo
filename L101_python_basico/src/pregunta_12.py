def pregunta_12():

    import csv
    import gzip
    from collections import defaultdict
    from pathlib import Path

    data_path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    totals = defaultdict(int)

    with gzip.open(data_path, "rt", encoding="utf-8", newline="") as file:
        rows = csv.reader(file, delimiter="\t")
        for row in rows:
            letter = row[0]
            for metric in row[4].split(","):
                if metric:
                    _, value = metric.split(":", 1)
                    totals[letter] += int(value)

    return dict(sorted(totals.items()))
