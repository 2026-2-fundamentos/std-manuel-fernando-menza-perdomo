def pregunta_01():

    import re
    from pathlib import Path

    import pandas as pd

    report_path = Path("data") / "clusters_report.txt"

    clusters = []
    current = None
    cluster_pattern = re.compile(
        r"^\s*(\d+)\s+(\d+)\s+(\d+,\d+)\s*%\s*(.*?)\s*$"
    )

    for raw_line in report_path.read_text(encoding="utf-8").splitlines():
        match = cluster_pattern.match(raw_line)
        if match:
            if current is not None:
                clusters.append(current)

            cluster, count, percentage, keywords = match.groups()
            current = {
                "cluster": int(cluster),
                "cantidad_de_palabras_clave": int(count),
                "porcentaje_de_palabras_clave": float(
                    percentage.replace(",", ".")
                ),
                "keywords": [keywords],
            }
        elif current is not None:
            line = raw_line.strip()
            if line:
                current["keywords"].append(line)

    if current is not None:
        clusters.append(current)

    rows = []
    for cluster in clusters:
        keywords = " ".join(cluster.pop("keywords"))
        keywords = re.sub(r"\s+", " ", keywords).strip()
        keywords = re.sub(r"\s*,\s*", ", ", keywords)
        keywords = keywords.rstrip(" .")
        cluster["principales_palabras_clave"] = keywords
        rows.append(cluster)

    return pd.DataFrame(
        rows,
        columns=[
            "cluster",
            "cantidad_de_palabras_clave",
            "porcentaje_de_palabras_clave",
            "principales_palabras_clave",
        ],
    )
