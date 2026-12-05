import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]
    
    # Merge tables on household ID
    df = df_portad.merge(df_vlh, on="folio", how="inner").merge(df_crh, on="folio", how="inner")
    
    # Compute average debt value for Distrito Federal households that feel safe
    df_avg = df[
        (df["ent"] == 9) &  # Distrito Federal
        (df["vlh04"].isin([1, 2])) &  # Very safe or Safe
        (df["crh02_1"] == 1) &  # Value
        (~df["crh02_2"].isna())
    ]
    avg_val = df_avg["crh02_2"].mean()
    
    # Select households that feel unsafe and owe more than the average
    df_target = df[
        (df["vlh04"].isin([3, 4])) &  # Unsafe or Very unsafe
        (df["crh02_1"] == 1) &  # Value
        (~df["crh02_2"].isna()) &
        (df["crh02_2"] > avg_val)
    ][["folio", "ent", "vlh04", "crh02_2"]]
    
    # Rename columns to match requested output
    df_target = df_target.rename(
        columns={
            "folio": "Household ID",
            "ent": "State",
            "vlh04": "Feel safe at home?",
            "crh02_2": "Last 12 months money value in pesos owed credit/loans"
        }
    )
    
    return df_target