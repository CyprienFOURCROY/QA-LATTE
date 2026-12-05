import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households based on conditions
    filtered_df = (
        df_portad
        .merge(df_inr, on="folio")
        .merge(df_ah, on="folio")
        .query("rel == 20 & inr02a == 1 & ah03a == 1")
    )

    # Group by state and calculate average age and count
    result = (
        filtered_df
        .groupby("ent")
        .agg({"edad": ["mean", "count"]})
        .reset_index()
    )
    
    # Rename columns for clarity
    result.columns = ["state", "average_age", "household_count"]
    
    # Filter states with at least 5 households
    result = result.query("household_count >= 5")
    
    # Sort by average age in descending order and select top 5
    result = result.sort_values(by="average_age", ascending=False).head(5)
    
    return result