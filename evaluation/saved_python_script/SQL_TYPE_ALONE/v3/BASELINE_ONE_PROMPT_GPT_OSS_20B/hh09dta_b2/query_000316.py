import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    # Filter households that own living house (ah03a == 1)
    df_filtered = df_ah[df_ah["ah03a"] == 1]
    # Merge with state information
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Keep one row per household
    df_unique = df_merged.drop_duplicates(subset="folio")
    # Compute average value and count per state
    agg = (
        df_unique.groupby("ent")
        .agg(average_value=("ah04a_2", "mean"), count=("folio", "nunique"))
        .reset_index()
    )
    # Filter states with average > 150000 and at least 20 households
    filtered = agg[(agg["average_value"] > 150000) & (agg["count"] >= 20)]
    # Take top 10 by average_value descending
    result = filtered.sort_values("average_value", ascending=False).head(10)
    # Rename columns to match expected output
    result = result.rename(columns={"ent": "State", "average_value": "Average_Value", "count": "Household_Count"})
    return result.reset_index(drop=True)