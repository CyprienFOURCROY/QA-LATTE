import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]
    df_portad = tables["ii_portad"]
    
    # Filter households that produce/sell dairy food (Yes) and use a plot/land (Yes)
    df_inr_filtered = df_inr[df_inr["inr02a"] == 1]
    df_su_filtered = df_su[df_su["su01"] == 1]
    
    # Join on household ID
    df_join = pd.merge(df_inr_filtered, df_su_filtered, on="folio", how="inner")
    
    # Keep one row per household
    df_join = df_join.drop_duplicates(subset="folio")
    
    # Join with portad to get age and state
    df_final = pd.merge(df_join, df_portad, on="folio", how="inner")
    
    # Group by state and compute average age and count of households
    result = (
        df_final.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", "nunique"))
        .reset_index()
    )
    
    # Filter states with at least one household (always true here)
    result = result[result["count"] > 0]
    
    # Sort by average age descending
    result = result.sort_values(by="average_age", ascending=False)
    
    return result