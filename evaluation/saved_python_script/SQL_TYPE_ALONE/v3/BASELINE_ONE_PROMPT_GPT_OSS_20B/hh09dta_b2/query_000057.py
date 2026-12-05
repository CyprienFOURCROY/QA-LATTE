import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    
    avg_age = df_portad["edad"].mean()
    
    df = df_portad[["folio", "edad"]].merge(df_nna[["folio", "nna01"]], on="folio", how="inner")
    df = df.merge(df_vlh[["folio", "vlh18a"]], on="folio", how="inner")
    
    df_filtered = df[(df["edad"] > avg_age) & (df["nna01"] == 1) & (df["vlh18a"] > 0)]
    
    df_top9 = df_filtered.sort_values("edad", ascending=False).head(9)
    
    return df_top9[["folio", "edad", "nna01", "vlh18a"]]