import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]
    
    merged = df_portad.merge(df_in, on="folio").merge(df_nna, on="folio")
    
    filtered = merged[(merged["in03a"] == 1) & (merged["nna01"] == 1)]
    
    grouped = filtered.groupby("ent").agg(
        average_nna02=("nna02", "mean"),
        count=("nna02", "size")
    ).reset_index()
    
    result = (
        grouped[grouped["average_nna02"] > 0.5]
        .sort_values("average_nna02", ascending=False)
        .head(2)
        .rename(columns={"ent": "State"})
    )
    
    return result[["State", "average_nna02", "count"]]