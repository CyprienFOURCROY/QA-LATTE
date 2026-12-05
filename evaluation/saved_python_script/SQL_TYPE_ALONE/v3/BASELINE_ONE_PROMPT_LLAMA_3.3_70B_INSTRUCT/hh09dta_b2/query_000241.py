import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]

    # Filter households where "HHM owns living house?" is "Yes"
    df_ah_filtered = df_ah[df_ah["ah03a"] == 1.0]

    # Merge df_ah_filtered with df_in and df_portad
    df_merged = pd.merge(df_ah_filtered, df_in, on="folio")
    df_merged = pd.merge(df_merged, df_portad, on="folio")

    # Filter households where average "Value living house" is greater than 150000
    df_merged_filtered = df_merged[df_merged["ah04a_2"] > 150000]

    # Group by "State" and calculate average "Amount received directly Other Government Program" and "Value living house"
    df_grouped = df_merged_filtered.groupby("ent")[["in02a10", "ah04a_2"]].mean().reset_index()

    # Filter top 5 states with highest average "Amount received directly Other Government Program"
    df_top_5 = df_grouped.nlargest(5, "in02a10")

    # Count number of households for each state
    df_count = df_merged_filtered.groupby("ent").size().reset_index(name="count")

    # Merge df_top_5 with df_count
    df_result = pd.merge(df_top_5, df_count, on="ent")

    return df_result