import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    # Count distinct households per state
    counts = (
        df_portad.groupby("ent")["folio"]
        .nunique()
        .reset_index(name="HouseholdCount")
    )
    # Sort by count descending and take top 5
    top5 = counts.sort_values("HouseholdCount", ascending=False).head(5)
    # Rename columns for clarity
    top5 = top5.rename(columns={"ent": "State"})
    return top5