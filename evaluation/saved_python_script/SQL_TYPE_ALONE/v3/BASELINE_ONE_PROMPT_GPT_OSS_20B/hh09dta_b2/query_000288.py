import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]
    
    # Merge tables on household ID and individual ID
    df = df_portad.merge(df_ah, on=["folio", "ls"], how="inner")
    df = df.merge(df_vlh, on=["folio", "ls"], how="inner")
    
    # Filter for Oaxaca (ent==20), motor vehicle owned (ah03d==1),
    # and feeling unsafe at home (vlh04==3 or 4)
    df_filtered = df[
        (df["ent"] == 20) &
        (df["ah03d"] == 1) &
        (df["vlh04"].isin([3, 4]))
    ]
    
    # Compute average age over the filtered households
    avg_age = df_filtered["edad"].mean()
    
    # Select households with age greater than the average
    result = df_filtered[df_filtered["edad"] > avg_age][["folio", "edad"]].drop_duplicates()
    
    return result