import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_in, on="folio", how="inner") \
                  .merge(df_su, on="folio", how="inner")
    
    # Filter conditions
    filtered = df[
        (df["ent"] == 20) &  # Oaxaca
        (df["in02a10"] > 0) &  # Amount received directly Other Government Program > 0
        (df["su237"] > 0)      # Expense in workers > 0
    ]
    
    # Select top 5 by age
    result = filtered[["folio", "edad"]].sort_values(
        by="edad", ascending=False
    ).head(5).reset_index(drop=True)
    
    return result