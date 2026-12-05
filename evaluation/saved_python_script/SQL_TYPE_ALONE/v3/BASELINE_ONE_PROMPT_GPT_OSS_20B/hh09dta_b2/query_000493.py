import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]
    
    # Filter households with Individual ID 1 and motor car ownership
    df_ah_filtered = df_ah[(df_ah["ls"] == 1) & (df_ah["ah03d1"] == 1)]
    
    # Merge with income table on folio
    df_merged = df_ah_filtered.merge(df_in[["folio", "in02a10"]], on="folio", how="inner")
    
    # Keep only those with amount received directly Other Government Program > 0
    df_merged = df_merged[df_merged["in02a10"] > 0]
    
    # Merge with portad on folio and ls to get age and state
    df_final = df_merged.merge(df_portad[["folio", "ls", "ent", "edad"]], on=["folio", "ls"], how="inner")
    
    # Compute average age per state
    result = (
        df_final
        .groupby("ent", as_index=False)["edad"]
        .mean()
        .rename(columns={"edad": "average_age"})
        .sort_values("average_age", ascending=False)
        .reset_index(drop=True)
    )
    
    return result