import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]
    
    df = df_portad.merge(df_in, on="folio", how="inner")
    df = df.merge(df_crh, on="folio", how="inner")
    
    mask = (
        (df["ent"] == 20) &
        (df["in02a10"] > 0) &
        (df["crh01_1b"] == 2) &
        (df["crh02_1"] == 1)
    )
    df_filtered = df[mask]
    
    avg_age = df_filtered["edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})