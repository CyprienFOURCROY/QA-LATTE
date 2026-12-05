import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]
    
    # Merge tables on 'folio'
    df = df_se.merge(df_crh, on="folio", how="inner").merge(df_portad, on="folio", how="inner")
    
    # Filter households with dead HHM in last 5 years and specific debt status
    df_filtered = df[(df["se01a"] == 1) & (df["crh02_1"].isin([1, 2]))]
    
    # Compute average age per debt status
    result = (
        df_filtered
        .groupby("crh02_1")["edad"]
        .mean()
        .reset_index(name="average_age")
    )
    
    return result