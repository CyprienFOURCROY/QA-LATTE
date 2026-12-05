import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    # Merge on household ID
    df = df_portad.merge(df_se, on="folio", how="inner")
    # Filter households where last 5 years HH: lost viv/neg natural disaster is Yes (value 1)
    df_filtered = df[df["se01d"] == 1]
    # Group by state (ent) and compute average age and count
    agg = (
        df_filtered.groupby("ent")
        .agg(average_age=("edad", "mean"), household_count=("folio", "count"))
        .reset_index()
    )
    # Get top 5 states by average age
    result = agg.sort_values("average_age", ascending=False).head(5).reset_index(drop=True)
    return result