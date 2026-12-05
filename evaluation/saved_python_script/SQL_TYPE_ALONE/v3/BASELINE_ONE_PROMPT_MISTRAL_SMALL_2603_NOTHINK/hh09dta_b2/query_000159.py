import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Merge portad with in to get state information
    merged = pd.merge(df_portad, df_in, on="folio", how="inner")
    
    # Get the column for "Amount received directly Other Government Program"
    amount_col = "in02a10"
    
    # Filter out missing values and group by state to find max amount per state
    result = (
        merged[merged[amount_col].notna()]
        .groupby("ent")[amount_col]
        .max()
        .reset_index()
        .rename(columns={amount_col: "max_amount"})
        .sort_values("max_amount", ascending=False)
        .head(5)
    )
    
    return result