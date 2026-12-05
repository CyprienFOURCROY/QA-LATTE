import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]
    
    df = df_portad.merge(df_inr, on="folio", how="inner").merge(df_su, on="folio", how="inner")
    
    df_filtered = df[(df["inr02a"] == 1) & (df["su021"] == 1)]
    
    avg_tractor = df_filtered["su235"].mean(skipna=True)
    
    df_filtered2 = df_filtered[df_filtered["su235"] > avg_tractor]
    
    avg_age = df_filtered2["edad"].mean(skipna=True)
    
    return pd.DataFrame({"average_age": [avg_age]})