def pregunta_11():

    import csv
    import gzip
    from collections import defaultdict
    from pathlib import Path

    data_path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    totals = defaultdict(int)

    with gzip.open(data_path, "rt", encoding="utf-8", newline="") as file:
        rows = csv.reader(file, delimiter="\t")
        for row in rows:
            value = int(row[1])
            for code in row[3].split(","):
                if code:
                    totals[code] += value

    return dict(sorted(totals.items()))
