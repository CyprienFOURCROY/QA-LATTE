import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]

    # Filter households with "Parcels/Owned Land" as "Yes"
    df_with_land = df_su[df_su["su021"] == 1.0]
    
    # Merge with crh to get debt information
    merged_df = df_with_land.merge(df_crh, on="folio", how="inner")
    
    # Filter out rows where crh04_2 is NaN
    merged_df = merged_df.dropna(subset=["crh04_2"])
    
    # Group by state and calculate average debt
    grouped = merged_df.groupby("ent")["crh04_2"].agg(["mean", "count"]).reset_index()
    
    # Filter states with average debt greater than 5000
    filtered = grouped[grouped["mean"] > 5000]
    
    # Sort by mean in descending order and take top 5
    result = filtered.sort_values(by="mean", ascending=False).head(5)
    
    # Rename columns for clarity
    result = result.rename(columns={"mean": "average_debt", "count": "number_of_households"})
    
    return result