import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]
    
    df = df_portad.merge(df_inr, on="folio").merge(df_su, on="folio")
    
    df_filtered = df[
        (df["inr02a"] == 1) &
        (df["ent"] == 20) &
        (df["su01"] == 1)
    ]
    
    result = (
        df_filtered
        .groupby("ent")
        .agg(
            num_households=("folio", "nunique"),
            num_with_fertilizer=("su231", lambda x: x.notna().sum())
        )
        .reset_index()
    )
    
    return result