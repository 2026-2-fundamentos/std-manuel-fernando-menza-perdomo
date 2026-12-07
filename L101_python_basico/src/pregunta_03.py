def pregunta_03():

    import csv
    import gzip
    from collections import defaultdict
    from pathlib import Path

    data_path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    totals = defaultdict(int)

    with gzip.open(data_path, "rt", encoding="utf-8", newline="") as file:
        rows = csv.reader(file, delimiter="\t")
        for row in rows:
            totals[row[0]] += int(row[1])

    return sorted(totals.items())
