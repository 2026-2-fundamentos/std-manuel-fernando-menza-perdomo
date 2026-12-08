def pregunta_01():
    """
    Construya los datasets de entrenamiento y prueba a partir de los archivos
    de texto organizados por división y sentimiento.
    """

    from pathlib import Path

    import pandas as pd

    data_dir = Path("data")
    submission_dir = Path("submission")
    submission_dir.mkdir(parents=True, exist_ok=True)

    sentiments = ("negative", "neutral", "positive")

    for split in ("train", "test"):
        rows = []

        for sentiment in sentiments:
            sentiment_dir = data_dir / split / sentiment
            for text_path in sorted(sentiment_dir.glob("*.txt")):
                phrase = text_path.read_text(encoding="utf-8").strip()
                rows.append({"phrase": phrase, "target": sentiment})

        dataset = pd.DataFrame(rows, columns=["phrase", "target"])
        dataset.to_csv(
            submission_dir / f"{split}_dataset.csv",
            index=False,
        )
    
