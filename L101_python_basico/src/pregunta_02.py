def pregunta_02():
    import csv
    import gzip
    from collections import Counter
    from pathlib import Path
    
    data_path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    
    with gzip.open(data_path, "rt", encoding="utf-8", newline="") as file:
        rows = csv.reader(file, delimiter="\t")
        counts = Counter(row[0] for row in rows)
    
    return sorted(counts.items())
    
