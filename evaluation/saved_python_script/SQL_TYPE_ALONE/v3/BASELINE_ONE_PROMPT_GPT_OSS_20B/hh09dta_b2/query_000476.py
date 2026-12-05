import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Filter households where HHM owns motor vehicle (ah03d == 1) and keep unique households
    df_ah_filtered = df_ah[df_ah["ah03d"] == 1].drop_duplicates(subset="folio")
    
    # Merge with credit data
    df_merged = df_ah_filtered.merge(df_crh, on="folio", how="inner")
    
    # Keep only rows where Total debts + interests is a value (crh04_1 == 1) and value is not missing
    df_merged = df_merged[(df_merged["crh04_1"] == 1) & (df_merged["crh04_2"].notna())]
    
    # Merge with portad to get state
    df_final = df_merged.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Compute average value per state
    df_grouped = (
        df_final.groupby("ent")["crh04_2"]
        .mean()
        .reset_index()
        .rename(columns={"crh04_2": "average_value"})
    )
    
    # Filter states with average > 50000 and take top 5 by average_value
    result = (
        df_grouped[df_grouped["average_value"] > 50000]
        .sort_values("average_value", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    
    return result