import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]
    
    # Compute average age for all households in Oaxaca (ent == 20)
    avg_age = df_portad.loc[df_portad["ent"] == 20, "edad"].mean()
    
    # Merge tables on household ID (folio)
    df = df_portad.merge(df_su, on="folio", how="inner").merge(df_crh, on="folio", how="inner")
    
    # Filter households in Oaxaca with su01 == 1 (Yes) and crh01_1b == 2 (Bank)
    filtered = df[
        (df["ent"] == 20) &
        (df["su01"] == 1) &
        (df["crh01_1b"] == 2) &
        (df["edad"] > avg_age)
    ]
    
    # Select required columns
    result = filtered[["folio", "edad", "ent", "su01", "crh01_1b"]].reset_index(drop=True)
    return result