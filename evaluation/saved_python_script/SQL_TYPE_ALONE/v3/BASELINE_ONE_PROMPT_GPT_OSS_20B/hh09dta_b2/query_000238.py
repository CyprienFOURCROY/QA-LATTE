import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]
    
    # Household level data from ii_portad
    df_portad_hh = (
        df_portad.drop_duplicates(subset="folio")
        .loc[:, ["folio", "edad", "ent"]]
    )
    
    # Household level data from ii_inr
    df_inr_hh = (
        df_inr.drop_duplicates(subset="folio")
        .loc[:, ["folio", "inr02a"]]
    )
    
    # Aggregated household data from ii_se
    se_agg = (
        df_se.groupby("folio")
        .agg(
            se01c_any=("se01c", lambda x: (x == 1).any()),
            borrowed_any=("se05_1a", lambda x: (x == 1).any()),
        )
        .reset_index()
    )
    
    # Merge all household data
    df_merged = (
        df_portad_hh.merge(df_inr_hh, on="folio", how="inner")
        .merge(se_agg, on="folio", how="inner")
    )
    
    # Apply filters
    filtered = df_merged[
        (df_merged["ent"] == 20)
        & (df_merged["inr02a"] == 1)
        & (df_merged["se01c_any"])
    ]
    
    # Compute results
    avg_age = filtered["edad"].mean()
    total_households = filtered.shape[0]
    total_borrowed = filtered["borrowed_any"].sum()
    
    return pd.DataFrame(
        {
            "average_age": [avg_age],
            "total_households": [total_households],
            "total_borrowed": [total_borrowed],
        }
    )