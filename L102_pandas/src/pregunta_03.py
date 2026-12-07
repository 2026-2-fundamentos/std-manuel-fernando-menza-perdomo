def pregunta_03():

    import pandas as pd

    tbl = pd.read_csv("data/tbl0.tsv", sep="\t")
    return tbl["c1"].value_counts().sort_index()

