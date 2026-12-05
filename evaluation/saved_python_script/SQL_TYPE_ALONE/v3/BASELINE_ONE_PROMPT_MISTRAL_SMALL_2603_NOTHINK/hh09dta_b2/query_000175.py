import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Merge tables on 'folio'
    merged = pd.merge(df_portad, df_in, on="folio", how="inner")

    # Filter for age > 50, treating NaN as 0
    filtered = merged[merged["edad"] > 50]

    # Compute total amount received directly Other Government Program
    # Use in02a10, treating NaN as 0
    total = filtered["in02a10"].fillna(0).sum()

    return pd.DataFrame({"total_amount": [total]})