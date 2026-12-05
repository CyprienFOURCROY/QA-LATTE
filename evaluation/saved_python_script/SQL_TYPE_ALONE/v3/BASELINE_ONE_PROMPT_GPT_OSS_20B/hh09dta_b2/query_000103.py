import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]
    
    # Merge household member data with non-ag business data
    df = df_ah.merge(df_nna, on="folio", how="inner")
    
    # Filter for head of household (ls == 1), motor vehicle ownership, and non-ag business ownership
    df = df[(df["ls"] == 1) & (df["ah03d"] == 1) & (df["nna01"] == 1)]
    
    # Merge with household-level data to get state
    df = df.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Group by state and compute required aggregates
    result = (
        df.groupby("ent")
        .agg(
            average_nna02=("nna02", "mean"),
            household_count=("folio", "nunique")
        )
        .reset_index()
        .sort_values("ent")
    )
    
    return result