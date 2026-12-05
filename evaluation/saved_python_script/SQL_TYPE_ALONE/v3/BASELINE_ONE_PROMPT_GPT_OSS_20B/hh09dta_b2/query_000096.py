import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households where 'Feel safe at home?' is Unsafe (3) or Very unsafe (4)
    df_filtered = df_vlh[df_vlh["vlh04"].isin([3, 4])]
    
    # Merge with portad to get state and age
    df_merged = df_filtered.merge(df_portad, on="folio", how="inner")
    
    # Group by state (ent) and compute average age and count
    agg = (
        df_merged.groupby("ent")
        .agg(average_age=("edad", "mean"),
             household_count=("folio", "nunique"))
        .reset_index()
    )
    
    # Filter states with at least 20 households
    agg = agg[agg["household_count"] >= 20]
    
    # Sort by average age descending and take top 5
    result = agg.sort_values("average_age", ascending=False).head(5).reset_index(drop=True)
    
    return result[['ent', 'average_age', 'household_count']]