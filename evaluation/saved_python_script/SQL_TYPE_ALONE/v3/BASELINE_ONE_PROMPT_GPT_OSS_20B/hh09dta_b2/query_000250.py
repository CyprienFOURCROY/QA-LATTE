import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]
    
    # Filter households by state Oaxaca (ent == 20), safe at home (vlh04 in [1,2]), and no non-ag business (nna01 == 2)
    households = df_vlh[df_vlh["vlh04"].isin([1, 2])]
    households = households.merge(df_nna[df_nna["nna01"] == 2], on="folio", how="inner")
    
    # Keep only households in Oaxaca
    households = households.merge(df_portad[["folio", "ent"]].drop_duplicates(), on="folio", how="inner")
    households = households[households["ent"] == 20]
    
    # Merge with individuals to get ages
    df_filtered = df_portad.merge(households[["folio"]], on="folio", how="inner")
    
    avg_age = df_filtered["edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})