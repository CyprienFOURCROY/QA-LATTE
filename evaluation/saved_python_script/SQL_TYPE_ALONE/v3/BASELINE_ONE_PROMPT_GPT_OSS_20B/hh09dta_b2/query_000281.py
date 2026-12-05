import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    # Merge on folio
    df = df_inr.merge(df_portad, on="folio", how="inner")
    # Filter households that produced/sold meat in last 12 months
    df_meat = df[df["inr02c"] == 1]
    # Group by state (ent) and compute average age and count
    agg = (
        df_meat.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", "count"))
        .reset_index()
    )
    # Keep only states with average age > 40
    agg = agg[agg["average_age"] > 40]
    # Sort by average age descending and take top 4
    result = agg.sort_values("average_age", ascending=False).head(4)
    # Rename columns to match expected output
    result = result.rename(columns={"ent": "state"})
    return result[["state", "average_age", "count"]]