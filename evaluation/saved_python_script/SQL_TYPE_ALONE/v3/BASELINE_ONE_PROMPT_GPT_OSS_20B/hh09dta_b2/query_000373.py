import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_in = tables["ii_in"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_nna, on="folio", how="inner") \
                  .merge(df_in, on="folio", how="inner")
    
    # Apply filters
    df_filtered = df[
        (df["ent"] == 20) &          # Oaxaca
        (df["nna01"] == 1) &         # HHM owns/shares non-ag business = Yes
        (df["in01b_1"] == 1)         # Scholarship not progresa = Value in pesos
    ]
    
    # Compute average age per state
    result = (
        df_filtered
        .groupby("ent")["edad"]
        .mean()
        .reset_index()
        .rename(columns={"edad": "average_age"})
        .sort_values("average_age", ascending=False)
        .head(5)
    )
    
    return result