import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]
    
    # Merge tables on household ID
    merged = df_portad.merge(df_su, on="folio", how="inner").merge(df_se, on="folio", how="left")
    
    # Compute average chemical fertilizer expense for households in Oaxaca (ent == 20)
    avg_fertilizer = merged.loc[merged["ent"] == 20, "su231"].mean()
    
    # Filter households with su01 == 1 (Yes) and su231 greater than the average
    filtered = merged[(merged["su01"] == 1) & (merged["su231"] > avg_fertilizer)]
    
    # Get top 10 households by su231 descending
    result = filtered.sort_values("su231", ascending=False).head(10)
    
    return result