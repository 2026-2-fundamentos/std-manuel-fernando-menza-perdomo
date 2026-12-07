def pregunta_07():

    import pandas as pd

    tbl = pd.read_csv("data/tbl0.tsv", sep="\t")
    return tbl.groupby("c1")["c2"].sum().sort_index()
    