def pregunta_05():

    import pandas as pd

    tbl = pd.read_csv("data/tbl0.tsv", sep="\t")
    return tbl.groupby("c1")["c2"].max().sort_index()
    
