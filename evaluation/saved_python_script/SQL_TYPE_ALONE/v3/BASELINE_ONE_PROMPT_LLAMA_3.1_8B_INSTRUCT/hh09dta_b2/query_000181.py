import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_crh[df_crh["crh02_1"] == 1]
    
    # Merge with ii_portad to get "Age Interviewed"
    merged_df = pd.merge(filtered_df, df_portad, on="folio")
    
    # Group by "State" and count the number of households
    grouped_df = merged_df.groupby("ent").size().reset_index(name="count")
    
    # Filter groups with at least 10 households
    filtered_groups = grouped_df[grouped_df["count"] >= 10]
    
    # Group by "State" and calculate the average "Age Interviewed"
    avg_age_df = merged_df.groupby("ent")["edad"].mean().reset_index()
    
    # Merge with filtered groups to get the average age and count for each state
    result_df = pd.merge(avg_age_df, filtered_groups, on="ent")
    
    # Sort by average age in descending order and select the top 5
    result_df = result_df.sort_values(by="edad", ascending=False).head(5)
    
    return result_df