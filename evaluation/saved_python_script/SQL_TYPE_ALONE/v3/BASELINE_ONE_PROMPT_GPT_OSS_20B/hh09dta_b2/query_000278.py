import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households in Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20]
    
    # Merge with in and vlh tables on folio
    df_merged = (
        df_oaxaca.merge(df_in[["folio", "in03a"]], on="folio", how="inner")
        .merge(df_vlh[["folio", "vlh04"]], on="folio", how="inner")
    )
    
    # Apply conditions: Liconsa Milk No (in03a == 3) and Feel safe at home Unsafe (vlh04 == 3)
    df_filtered = df_merged[(df_merged["in03a"] == 3) & (df_merged["vlh04"] == 3)]
    
    # Keep unique households
    df_unique = df_filtered.drop_duplicates(subset="folio")
    
    # Sort by Age Interviewed descending and take top 11
    result = (
        df_unique[["folio", "edad"]]
        .sort_values("edad", ascending=False)
        .head(11)
        .reset_index(drop=True)
    )
    
    return result