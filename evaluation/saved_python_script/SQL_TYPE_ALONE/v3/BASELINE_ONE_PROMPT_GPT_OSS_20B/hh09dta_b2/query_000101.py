import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Filter households with "Value" for last 12 months money owed credit/loans
    df_filtered = df_crh[df_crh["crh02_1"] == 1]
    
    # Merge with portad to get state information
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Compute average and count per state, ignoring missing values in crh02_2
    agg = (
        df_merged
        .groupby("ent")
        .agg(average=("crh02_2", "mean"),
             count=("crh02_2", "count"))
        .reset_index()
    )
    
    # Filter states with average >= 2000
    agg_filtered = agg[agg["average"] >= 2000]
    
    # Get top 5 states by average descending
    result = agg_filtered.sort_values("average", ascending=False).head(5)
    
    return result.rename(columns={"ent": "State", "average": "Average", "count": "Count"})