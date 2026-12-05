import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]
    
    # Select respondent rows (ls == '01') and keep unique households
    df_resp = (
        df_portad[df_portad["ls"] == "01"]
        .loc[:, ["folio", "edad", "ent"]]
        .drop_duplicates(subset="folio")
    )
    
    # Merge with su and se on folio
    df_merged = (
        df_resp.merge(df_su[["folio", "su01"]], on="folio", how="inner")
        .merge(df_se[["folio", "se01d"]], on="folio", how="inner")
    )
    
    # Filter households where su01 == 1 (Yes) and se01d == 1 (Yes)
    df_filtered = df_merged[(df_merged["su01"] == 1) & (df_merged["se01d"] == 1)]
    
    # Compute overall mean age of filtered households
    overall_mean_age = df_filtered["edad"].mean()
    
    # Group by state (ent) and compute average age and household count
    grouped = (
        df_filtered.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", "nunique"))
        .reset_index()
    )
    
    # Keep groups with average age greater than overall mean age
    result = (
        grouped[grouped["average_age"] > overall_mean_age]
        .sort_values("average_age", ascending=False)
        .reset_index(drop=True)
    )
    
    return result