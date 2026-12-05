import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    df_vlh = tables["ii_vlh"]
    df_vlh_safe = df_vlh[df_vlh["vlh04"] <= 3].copy()
    
    # Compute average "Last 12 months money value in pesos owed credit/loans"
    avg_crh02_2 = df_vlh_safe["crh02_2"].dropna().mean()
    
    # Filter households where "Last 12 months money value in pesos owed credit/loans" is greater than the average
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df_crh = df_crh.merge(df_vlh[["folio", "crh02_2", "vlh04"]], on="folio", how="left")
    df_crh = df_crh[df_crh["crh02_2"].notna() & (df_crh["crh02_2"] > avg_crh02_2)].copy()
    
    # Select required columns
    df_crh = df_crh[["folio", "crh02_2", "vlh04"]]
    
    return df_crh