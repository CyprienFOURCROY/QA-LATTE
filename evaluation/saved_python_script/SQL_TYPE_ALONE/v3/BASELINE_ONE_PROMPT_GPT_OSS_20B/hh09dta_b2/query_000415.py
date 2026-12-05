import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Merge tables on 'folio'
    df = df_inr.merge(df_crh, on="folio", how="inner")
    df = df.merge(df_portad, on="folio", how="inner")
    
    # Filter households with dairy production Yes and credit value
    df_filtered = df[(df["inr02a"] == 1) & (df["crh02_1"] == 1)]
    
    # Select required columns and sort by credit value descending
    result = df_filtered[["crh02_2", "edad"]].sort_values(by="crh02_2", ascending=False).reset_index(drop=True)
    
    return result