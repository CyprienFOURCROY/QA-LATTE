import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]
    
    # Merge on household ID (folio)
    merged = df_portad.merge(df_inr, on="folio", how="inner") \
                      .merge(df_crh, on="folio", how="inner")
    
    # Apply filters
    filtered = merged[
        (merged["ent"] == 20) &          # Oaxaca
        (merged["inr02a"] == 1) &        # Yes for dairy
        (merged["crh02_1"] == 1)         # Value for money owed
    ]
    
    # Compute average age
    avg_age = filtered["edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})