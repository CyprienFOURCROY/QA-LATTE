import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    # Merge on household ID
    df = pd.merge(df_portad, df_nna, on="folio", how="inner")
    # Filter households with Result Interview 20 and owns/shares non-ag business Yes (nna01==1)
    df_filtered = df[(df["rel"] == 20) & (df["nna01"] == 1)]
    # Group by state (ent) and compute average age and count
    agg = (
        df_filtered.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", "size"))
        .reset_index()
    )
    # Keep states with at least 20 households
    agg = agg[agg["count"] >= 20]
    # Sort by average age descending and take top 5
    result = agg.sort_values("average_age", ascending=False).head(5).reset_index(drop=True)
    return result