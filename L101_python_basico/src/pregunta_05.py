def pregunta_05():

    import csv
    import gzip
    from collections import defaultdict
    from pathlib import Path

    data_path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    values_by_letter = defaultdict(list)

    with gzip.open(data_path, "rt", encoding="utf-8", newline="") as file:
        rows = csv.reader(file, delimiter="\t")
        for row in rows:
            values_by_letter[row[0]].append(int(row[1]))

    return [
        (letter, max(values), min(values))
        for letter, values in sorted(values_by_letter.items())
    ]
