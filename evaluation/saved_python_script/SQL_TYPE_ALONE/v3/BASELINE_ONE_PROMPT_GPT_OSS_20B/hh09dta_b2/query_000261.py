import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    
    # Filter households with "Last 12 months money owed credit/loans" == Value (1)
    df_crh_val = df_crh[df_crh["crh02_1"] == 1]
    
    # Filter households with "Feel safe at home?" == Unsafe (3) or Very unsafe (4)
    df_vlh_unsafe = df_vlh[df_vlh["vlh04"].isin([3, 4])]
    
    # Merge filtered tables on folio
    df_merged = df_crh_val.merge(df_vlh_unsafe, on="folio", how="inner")
    
    # Merge with portad to get state and age
    df_final = df_merged.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    
    # Group by state (ent) and compute average age and count
    agg = (
        df_final
        .groupby("ent")
        .agg(average_age=("edad", "mean"),
             household_count=("folio", "count"))
        .reset_index()
    )
    
    # Filter states with average age > 45
    agg = agg[agg["average_age"] > 45]
    
    # Get top 5 states by average age descending
    result = agg.sort_values("average_age", ascending=False).head(5)
    
    # Rename columns for clarity
    result = result.rename(columns={"ent": "State"})
    
    return result[["State", "average_age", "household_count"]]