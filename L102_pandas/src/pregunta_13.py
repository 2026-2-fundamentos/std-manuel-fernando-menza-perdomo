def pregunta_13():

    import pandas as pd

    tbl0 = pd.read_csv("data/tbl0.tsv", sep="\t")
    tbl2 = pd.read_csv("data/tbl2.tsv", sep="\t")
    combined = tbl0.merge(tbl2, on="c0", how="inner")
    return combined.groupby("c1")["c5b"].sum().sort_index()
    
