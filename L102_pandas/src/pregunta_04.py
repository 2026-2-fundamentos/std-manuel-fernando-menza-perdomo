def pregunta_04():

    import pandas as pd

    tbl = pd.read_csv("data/tbl0.tsv", sep="\t")
    return tbl.groupby("c1")["c2"].mean().sort_index()
    