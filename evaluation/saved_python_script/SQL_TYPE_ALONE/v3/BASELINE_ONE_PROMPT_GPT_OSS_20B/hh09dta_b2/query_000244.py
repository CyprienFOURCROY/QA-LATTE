import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    
    # Sum meat quantity per household, treating NaN as 0
    household_meat = df_inr.groupby("folio")["inr03c"].sum(min_count=1).fillna(0)
    
    # Merge with state information
    df = df_portad[["folio", "ent"]].merge(
        household_meat.rename("meat"), on="folio", how="left"
    ).fillna(0)
    
    # Compute average meat per state
    result = (
        df.groupby("ent")["meat"]
        .mean()
        .reset_index()
        .rename(columns={"meat": "average_meat"})
    )
    
    return result