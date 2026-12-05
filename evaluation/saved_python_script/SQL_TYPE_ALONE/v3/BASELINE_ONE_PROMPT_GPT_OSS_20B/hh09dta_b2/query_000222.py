import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]
    
    # Compute average age over households with non‑ag business
    nna_yes_folios = df_nna.loc[df_nna["nna01"] == 1, "folio"]
    avg_age = df_portad.loc[df_portad["folio"].isin(nna_yes_folios), "edad"].mean()
    
    # Join portad with se to filter households with unemployment/failure
    df_joined = df_portad.merge(df_se[["folio", "se01c"]], on="folio", how="inner")
    df_filtered = df_joined[(df_joined["se01c"] == 1) & (df_joined["edad"] > avg_age)]
    
    # Select required columns
    result = df_filtered[["folio", "edad", "ent", "ls"]].reset_index(drop=True)
    return result