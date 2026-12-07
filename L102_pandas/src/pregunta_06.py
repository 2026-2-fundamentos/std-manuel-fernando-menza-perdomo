def pregunta_06():

    import pandas as pd

    tbl = pd.read_csv("data/tbl1.tsv", sep="\t")
    return sorted(tbl["c4"].str.upper().unique().tolist())
    
