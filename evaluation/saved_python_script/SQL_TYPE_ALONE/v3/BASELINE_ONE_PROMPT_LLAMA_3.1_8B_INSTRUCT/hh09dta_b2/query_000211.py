import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_filtered = df_nna[df_nna["nna01"] == 1]

    # Merge with ii_portad to get "Age Interviewed"
    df_merged = pd.merge(df_filtered, df_portad, on="folio")

    # Group by "State" and calculate average "Age Interviewed"
    df_grouped = df_merged.groupby("ent")["edad"].mean().reset_index()

    # Filter those whose average "Age Interviewed" is greater than 35
    df_filtered = df_grouped[df_grouped["edad"] > 35]

    # Sort by average "Age Interviewed" in descending order
    df_sorted = df_filtered.sort_values(by="edad", ascending=False)

    return df_sorted