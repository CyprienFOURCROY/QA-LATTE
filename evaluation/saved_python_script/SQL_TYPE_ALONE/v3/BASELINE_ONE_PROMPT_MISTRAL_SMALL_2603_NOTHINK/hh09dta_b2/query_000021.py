import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge portad and vlh on folio
    merged = pd.merge(df_portad, df_vlh, on="folio", how="inner")

    # Filter for households where "Feel safe at home?" is "Unsafe" (value 3)
    unsafe_households = merged[merged["vlh04"] == 3]

    # Count households by state (ent) where unsafe
    state_counts = unsafe_households["ent"].value_counts().reset_index()
    state_counts.columns = ["State", "Count"]

    # Filter states with more than 5 households
    filtered_states = state_counts[state_counts["Count"] > 5]

    # Sort by count descending
    result = filtered_states.sort_values("Count", ascending=False)

    return result