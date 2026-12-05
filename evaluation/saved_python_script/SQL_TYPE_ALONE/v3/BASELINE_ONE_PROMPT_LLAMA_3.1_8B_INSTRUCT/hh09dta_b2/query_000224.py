import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households whose "Number of times robbed in HH" is greater than 0
    df_filtered = df_vlh[df_vlh["vlh13"] > 0]

    # Merge with ii_portad to get "State" values
    df_merged = pd.merge(df_filtered, df_portad, on="folio")

    # Group by "State" and calculate average "Number of times robbed in HH"
    df_grouped = df_merged.groupby("ent")["vlh13"].mean().reset_index()

    # Sort by average in descending order and select top 3
    df_sorted = df_grouped.sort_values(by="vlh13", ascending=False).head(3)

    return df_sorted