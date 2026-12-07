def pregunta_02():
    import pandas as pd
    tbl = pd.read_csv("data/tbl0.tsv", sep="\t")
    return int(tbl.shape[1])