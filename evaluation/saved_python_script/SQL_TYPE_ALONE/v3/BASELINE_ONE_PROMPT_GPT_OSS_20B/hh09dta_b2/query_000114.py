import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]
    # Filter households with positive amount received directly Other Government Program
    df_filtered = df_in[df_in["in02a10"] > 0]
    # Merge with portad to get state information
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Compute average amount per state
    df_grouped = (
        df_merged.groupby("ent")["in02a10"]
        .mean()
        .reset_index(name="average_amount")
    )
    # Get top 5 states by average amount
    df_top5 = df_grouped.sort_values("average_amount", ascending=False).head(5)
    return df_top5