import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]
    
    df = df_portad.merge(df_in, on="folio").merge(df_crh, on="folio")
    
    df_filtered = df[
        (df["crh02_1"] == 1) &
        (df["in01b_1"] == 1) &
        (df["crh02_2"] > 0)
    ]
    
    agg = (
        df_filtered
        .groupby("ent")
        .agg(total_debt=("crh02_2", "sum"),
             average_age=("edad", "mean"))
        .reset_index()
    )
    
    agg = agg[agg["average_age"] > 40]
    agg = agg.sort_values("total_debt", ascending=False).head(5)
    
    return agg[["ent", "total_debt", "average_age"]]