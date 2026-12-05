import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households for which the answer to "House window bars street?" is "Yes" and whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    filtered_df = df_vlh[(df_vlh["vlh07b"] == 1) & (df_vlh["vlh01d"] == 1)]
    
    # Merge the filtered households with the households table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")
    
    # Compute the average "Age Interviewed" over all these households
    avg_age = merged_df["edad"].mean()
    
    # Filter the households for which the "State" is among the top 5 values with the highest average "Age Interviewed"
    top_5_states = merged_df.groupby("ent")["edad"].mean().nlargest(5).index
    top_5_df = merged_df[merged_df["ent"].isin(top_5_states)]
    
    # Compute the average "Age Interviewed" for each of the top 5 states
    top_5_avg_ages = top_5_df.groupby("ent")["edad"].mean()
    
    # Return a DataFrame with the top 5 states and their average "Age Interviewed"
    return pd.DataFrame({"state": top_5_states, "average_age": top_5_avg_ages})