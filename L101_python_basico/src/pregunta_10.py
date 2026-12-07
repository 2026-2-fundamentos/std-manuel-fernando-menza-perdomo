def pregunta_10():
    """
    Para cada registro, retorne una tupla con la letra de la primera columna,
    la cantidad de elementos de `codes` y la cantidad de pares de `metrics`.
    """

    import csv
    import gzip
    from pathlib import Path

    data_path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    result = []

    with gzip.open(data_path, "rt", encoding="utf-8", newline="") as file:
        rows = csv.reader(file, delimiter="\t")
        for row in rows:
            codes_count = len(row[3].split(",")) if row[3] else 0
            metrics_count = len(row[4].split(",")) if row[4] else 0
            result.append((row[0], codes_count, metrics_count))

    return result

