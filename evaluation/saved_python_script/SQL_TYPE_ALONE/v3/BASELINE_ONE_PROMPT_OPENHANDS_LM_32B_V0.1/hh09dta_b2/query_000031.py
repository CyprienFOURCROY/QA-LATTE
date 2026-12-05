import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge portad and vlh tables on folio
    merged_df = pd.merge(df_portad, df_vlh, on="folio")

    # Filter out rows where vlh18a is NaN
    filtered_df = merged_df.dropna(subset=["vlh18a"])

    # Group by state and calculate required statistics
    result = (
        filtered_df
        .groupby("ent")
        .agg(
            {
                "vlh18a": "mean",
                "edad": "mean",
                "folio": "count"
            }
        )
        .reset_index()
    )

    # Rename columns for clarity
    result.columns = ["state", "avg_times_robbed_since_2005", "avg_age", "num_households"]

    # Filter states with average times robbed since 2005 greater than 0.05
    result = result[result["avg_times_robbed_since_2005"] > 0.05]

    # Sort by average times robbed since 2005 in descending order
    result = result.sort_values(by="avg_times_robbed_since_2005", ascending=False)

    return result