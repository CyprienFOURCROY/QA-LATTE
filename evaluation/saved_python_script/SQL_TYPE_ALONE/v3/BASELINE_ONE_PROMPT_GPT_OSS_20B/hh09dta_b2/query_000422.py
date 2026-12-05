import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]
    
    # Merge tables on household ID
    df = df_portad.merge(df_crh, on="folio", how="inner").merge(df_se, on="folio", how="inner")
    
    # Compute average of crh03_2 for households with se01d == 1 and crh03_2 > 0
    mask_avg = (df["se01d"] == 1) & (df["crh03_2"] > 0)
    avg_value = df.loc[mask_avg, "crh03_2"].mean()
    
    # Filter households with Bank savings and crh03_2 >= average
    mask = (df["crh01_1b"] == 2) & (df["crh03_2"] >= avg_value)
    df_filtered = df.loc[mask, ["folio", "edad", "ent", "crh03_2"]]
    
    # Get top 10 by crh03_2 descending
    result = df_filtered.sort_values("crh03_2", ascending=False).head(10).reset_index(drop=True)
    
    return result