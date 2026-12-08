def pregunta_01():
    

    import re
    from pathlib import Path

    import pandas as pd

    source = Path("data") / "solicitudes_de_credito.csv.gz"
    output = Path("submission") / "solicitudes_de_credito.csv"

    df = pd.read_csv(
        source,
        sep=";",
        compression="gzip",
        encoding="utf-8-sig",
        dtype=str,
        keep_default_na=False,
    )

    if "línea_credito" not in df.columns:
        df = df.rename(columns={df.columns[-1]: "línea_credito"})

    columns = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "estrato",
        "comuna_ciudadano",
        "fecha_de_beneficio",
        "monto_del_credito",
        "línea_credito",
    ]
    df = df[columns].copy()

    def normalize_text(value):
        if value is None:
            return ""

        text = str(value).strip().lower()
        text = text.replace("_", " ").replace("-", " ")

        replacements = {
            "andaluc�a": "andalucia",
            "andalucía": "andalucia",
            "antonio nari�o": "antonio narino",
            "bel�n": "belen",
            "boyac�": "boyaca",
            "campo vald�s": "campo valdes",
            "organizaci�n": "organizacion",
            "organización": "organizacion",
            "pa�alera": "panalera",
        }
        for source_text, replacement in replacements.items():
            text = text.replace(source_text, replacement)

        text = re.sub(r"\s+", " ", text).strip()
        return text

    text_columns = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito",
    ]
    for column in text_columns:
        df[column] = df[column].map(normalize_text)
        df[column] = df[column].replace("", pd.NA)

    df["estrato"] = (
        df["estrato"].astype(str).str.extract(r"(\d+)", expand=False)
    )
    df["estrato"] = pd.to_numeric(df["estrato"], errors="coerce").astype("Int64")

    comuna = df["comuna_ciudadano"].astype(str).str.strip()
    comuna = comuna.replace("", pd.NA)
    comuna = comuna.str.extract(r"(\d+)", expand=False)
    df["comuna_ciudadano"] = pd.to_numeric(
        comuna, errors="coerce"
    ).astype("Int64")

    def parse_date(value):
        text = str(value).strip()
        for date_format in ("%d/%m/%Y", "%Y/%m/%d", "%Y-%m-%d", "%d-%m-%Y"):
            parsed = pd.to_datetime(text, format=date_format, errors="coerce")
            if pd.notna(parsed):
                return parsed
        return pd.NaT

    df["fecha_de_beneficio"] = df["fecha_de_beneficio"].map(parse_date)
    df["fecha_de_beneficio"] = df["fecha_de_beneficio"].dt.strftime("%Y-%m-%d")

    def parse_amount(value):
        text = str(value).strip()
        if re.search(r"\.\d{2}$", text):
            text = re.sub(r"\.\d{2}$", "", text)
        digits = re.sub(r"[^\d]", "", text)
        return int(digits) if digits else pd.NA

    df["monto_del_credito"] = df["monto_del_credito"].map(parse_amount)
    df["monto_del_credito"] = pd.to_numeric(
        df["monto_del_credito"], errors="coerce"
    ).astype("Int64")

    required_columns = [column for column in columns if column != "comuna_ciudadano"]
    df = df.dropna(subset=required_columns)
    df = df.drop_duplicates()

    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, sep=";", index=False)
    