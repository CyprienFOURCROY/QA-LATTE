import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]
    
    df = df_portad.merge(df_ah, on=["folio", "ls"], how="inner")
    df = df.merge(df_vlh, on="folio", how="inner")
    
    mask = (
        (df["edad"] > 0) &
        (df["vlh04"].isin([3, 4])) &
        (df["ah03a"] == 1) &
        (df["ah04e_1"] == 1)
    )
    
    avg_age = df.loc[mask, "edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})