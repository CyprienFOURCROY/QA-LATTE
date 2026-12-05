import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    # Merge on household ID
    df = df_portad.merge(df_inr, on="folio", how="inner")
    # Filter households that produce/sell dairy food (Yes = 1)
    df = df[df["inr02a"] == 1]
    # Replace missing quantity sold with 0
    df["inr03a"] = df["inr03a"].fillna(0)
    # Group by state and compute average quantity sold
    result = (
        df.groupby("ent")["inr03a"]
        .mean()
        .reset_index()
        .rename(columns={"inr03a": "average_quantity_sold_dairy"})
    )
    return result