def pregunta_08():

    import pandas as pd

    tbl = pd.read_csv("data/tbl0.tsv", sep="\t")
    tbl["suma"] = tbl["c0"] + tbl["c2"]
    return tbl
    
