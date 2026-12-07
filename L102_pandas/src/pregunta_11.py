def pregunta_11():

    import pandas as pd

    tbl = pd.read_csv("data/tbl1.tsv", sep="\t")
    result = (
        tbl.groupby("c0", sort=True)["c4"]
        .apply(lambda values: ",".join(sorted(values)))
        .reset_index()
    )
    return result
    
