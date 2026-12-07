def pregunta_01():

    import pandas as pd

    tbl = pd.read_csv("data/tbl0.tsv", sep="\t")
    return int(len(tbl))
    