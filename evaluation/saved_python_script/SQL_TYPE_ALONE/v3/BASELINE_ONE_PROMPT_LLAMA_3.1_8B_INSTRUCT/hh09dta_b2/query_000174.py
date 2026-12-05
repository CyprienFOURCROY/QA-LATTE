import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_filtered = df_in[df_in["inr02a"] == 1]

    # Merge the filtered households with the ii_portad table
    df_merged = pd.merge(df_filtered, df_portad, on="folio")

    # Calculate the total "Amount received directly Other Government Program" for each household
    df_merged["in02a10"] = df_merged["in02a10"].fillna(0)
    df_merged["total_other_government_program"] = df_merged["in02a10"]

    # Group the households by "State" and calculate the average total "Amount received directly Other Government Program"
    df_grouped = df_merged.groupby("ent")["total_other_government_program"].mean().reset_index()

    # Sort the groups by the average total "Amount received directly Other Government Program" in descending order
    df_sorted = df_grouped.sort_values(by="total_other_government_program", ascending=False)

    # Select the top 2 groups
    df_top_2 = df_sorted.head(2)

    return df_top_2