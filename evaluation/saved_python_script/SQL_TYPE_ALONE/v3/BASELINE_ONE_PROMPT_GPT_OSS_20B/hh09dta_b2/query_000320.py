import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    
    # Merge tables on household ID
    df = df_nna.merge(df_portad, on="folio").merge(df_su, on="folio")
    
    # Filter households that own/share non-ag business
    df = df[df["nna01"] == 1]
    
    # Treat missing chemical fertilizer expenses as 0
    df["su231"] = df["su231"].fillna(0)
    
    # Compute average per state
    result = (
        df.groupby("ent")["su231"]
        .mean()
        .reset_index()
        .rename(columns={"su231": "average_chemical_fertilizer"})
        .sort_values("average_chemical_fertilizer", ascending=False)
        .head(5)
    )
    
    return result