def pregunta_10():

    import pandas as pd

    tbl = pd.read_csv("data/tbl0.tsv", sep="\t")
    result = (
        tbl.groupby("c1")["c2"]
        .apply(lambda values: ":".join(map(str, sorted(values))))
        .sort_index()
        .to_frame()
    )
    result.index.name = "c1"
    return result
    
