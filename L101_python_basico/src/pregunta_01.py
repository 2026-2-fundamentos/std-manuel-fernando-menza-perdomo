def pregunta_01():
    import csv
    import gzip
    from pathlib import Path
    
    data_path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    
    with gzip.open(data_path, "rt", encoding="utf-8", newline="") as file:
        rows = csv.reader(file, delimiter="\t")
        return sum(int(row[1]) for row in rows)
    raise NotImplementedError
