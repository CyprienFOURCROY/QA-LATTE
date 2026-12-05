import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]
    
    df = df_portad.merge(df_ah, on=["folio","ls"], how="inner")
    df = df.merge(df_se, on=["folio","ls"], how="inner")
    
    df_filtered = df[(df["ah03d"] == 1) & (df["se01e"] == 1) & (df["edad"] > 35)]
    
    df_unique = df_filtered.drop_duplicates(subset="folio", keep="first")
    
    avg_age = df_unique["edad"].mean()
    count = df_unique["folio"].nunique()
    
    return pd.DataFrame({"average_age": [avg_age], "household_count": [count]})