import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_filtered = df_crh[df_crh["crh02_1"] == 1]
    
    # Merge with ii_portad to get the "State" column
    df_merged = pd.merge(df_filtered, df_portad, on="folio")
    
    # Group by "State" and calculate the average "Last 12 months money value in pesos owed credit/loans"
    df_grouped = df_merged.groupby("ent")["crh02_2"].mean().reset_index()
    
    # Filter to get only the states with average "Last 12 months money value in pesos owed credit/loans" at least 2000
    df_filtered_states = df_grouped[df_grouped["crh02_2"] >= 2000]
    
    # Sort the states by their average "Last 12 months money value in pesos owed credit/loans" in descending order
    df_sorted = df_filtered_states.sort_values("crh02_2", ascending=False)
    
    # Select the top 5 states
    df_top_5 = df_sorted.head(5)
    
    # Group by "State" and calculate the number of households and the average "Last 12 months money value in pesos owed credit/loans"
    df_grouped = df_top_5.groupby("ent").agg({"crh02_2": ["mean", "count"]}).reset_index()
    
    # Rename the columns
    df_grouped.columns = ["State", "average_crh02_2", "number_of_households"]
    
    return df_grouped