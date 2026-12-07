def pregunta_09():
    import csv
    import gzip
    from collections import Counter
    from pathlib import Path

    data_path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    counts = Counter()

    with gzip.open(data_path, "rt", encoding="utf-8", newline="") as file:
        rows = csv.reader(file, delimiter="\t")
        for row in rows:
            for metric in row[4].split(","):
                if metric:
                    key = metric.split(":", 1)[0]
                    counts[key] += 1

    return dict(sorted(counts.items()))

