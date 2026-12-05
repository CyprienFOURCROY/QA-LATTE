import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]
    
    # Merge tables on 'folio'
    df = df_in.merge(df_crh, on="folio", how="inner")
    df = df.merge(df_portad, on="folio", how="inner")
    
    # Apply filters
    mask = (
        (df["in02a10"] > 0) &
        (df["crh02_2"] > 0) &
        (df["ent"] == 20)  # Oaxaca
    )
    df_filtered = df.loc[mask, ["folio", "edad"]]
    
    # Get top 5 by age
    result = df_filtered.sort_values(by="edad", ascending=False).head(5).reset_index(drop=True)
    
    return result