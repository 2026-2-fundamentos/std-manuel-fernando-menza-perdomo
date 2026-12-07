def pregunta_08():
   

    import csv
    import gzip
    from collections import defaultdict
    from pathlib import Path

    data_path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    letters_by_value = defaultdict(set)

    with gzip.open(data_path, "rt", encoding="utf-8", newline="") as file:
        rows = csv.reader(file, delimiter="\t")
        for row in rows:
            letters_by_value[int(row[1])].add(row[0])

    return sorted(
        (value, sorted(letters))
        for value, letters in letters_by_value.items()
    )

