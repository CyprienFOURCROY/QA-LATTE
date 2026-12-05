import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_nna, on="folio", how="inner").merge(df_crh, on="folio", how="inner")
    
    # Compute average age for all households in Oaxaca (ent == 20)
    avg_age = df.loc[df["ent"] == 20, "edad"].mean()
    
    # Filter households: Oaxaca, owns/shares non-ag business Yes (nna01 == 1), 
    # last 12 months money owed credit/loans Value (crh02_1 == 1), and age > average
    filtered = df[
        (df["ent"] == 20) &
        (df["nna01"] == 1) &
        (df["crh02_1"] == 1) &
        (df["edad"] > avg_age)
    ]
    
    # Get top 5 by highest age
    result = filtered.sort_values(by="edad", ascending=False).head(5)[["folio", "edad"]].reset_index(drop=True)
    
    return result