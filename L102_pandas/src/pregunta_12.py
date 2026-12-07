def pregunta_12():

    import pandas as pd

    tbl = pd.read_csv("data/tbl2.tsv", sep="\t")
    tbl["c5"] = tbl["c5a"].astype(str) + ":" + tbl["c5b"].astype(str)

    result = (
        tbl.sort_values(["c0", "c5"])
        .groupby("c0", sort=True)["c5"]
        .apply(",".join)
        .reset_index()
    )
    return result
    
