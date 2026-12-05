import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households with individual ID "01"
    df_portad_filtered = df_portad[df_portad["ls"] == "01"]

    # Merge with ah table to check if they own a living house
    merged_df = df_portad_filtered.merge(df_ah, on=["folio", "ls"])
    
    # Filter households that own a living house
    merged_df = merged_df[merged_df["ah03a"] == 1]
    
    # Merge with crh table to check if they have money owed in the last 12 months
    merged_df = merged_df.merge(df_crh, on="folio")
    
    # Filter households that have money owed in the last 12 months
    merged_df = merged_df[merged_df["crh02_1"] == 1]
    
    # Group by state and calculate average age
    result = merged_df.groupby("ent")["edad"].agg(["mean", "count"]).reset_index()
    
    # Sort by mean age in descending order and get top 5
    result = result.sort_values(by="mean", ascending=False).head(5)
    
    # Rename columns for clarity
    result.columns = ["state", "average_age", "number_of_households"]
    
    return result