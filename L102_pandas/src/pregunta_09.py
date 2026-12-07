def pregunta_09():
    import pandas as pd

    tbl = pd.read_csv("data/tbl0.tsv", sep="\t")
    tbl["year"] = tbl["c3"].str.slice(0, 4)
    return tbl