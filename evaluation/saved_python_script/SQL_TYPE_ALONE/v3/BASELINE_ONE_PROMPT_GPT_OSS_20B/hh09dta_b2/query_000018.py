import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_se, on="folio", how="inner")
    df = df.merge(df_crh, on="folio", how="inner")
    
    # Apply filters
    filtered = df[
        (df["ent"] == 20) &          # Oaxaca
        (df["se01d"] == 1) &         # lost viv/neg natural disaster = Yes
        (df["crh02_1"] == 1)         # money owed credit/loans = Value
    ]
    
    # Compute average and count
    avg_value = filtered["crh02_2"].mean()
    total_households = filtered.shape[0]
    
    return pd.DataFrame(
        {"average_value": [avg_value], "total_households": [total_households]}
    )