import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    # Filter households where dairy production/sale is Yes (value 1)
    dairy_yes = df_inr[df_inr["inr02a"] == 1]
    # Get unique household IDs
    households = dairy_yes["folio"].drop_duplicates()
    # Merge with portad to get state information
    merged = pd.merge(households.to_frame(name="folio"), df_portad[["folio", "ent"]], on="folio", how="inner")
    # Count households per state
    state_counts = merged.groupby("ent", as_index=False).agg(count=("folio", "nunique"))
    # Find the maximum count
    max_count = state_counts["count"].max()
    # Select state(s) with the maximum count
    result = state_counts[state_counts["count"] == max_count].reset_index(drop=True)
    return result