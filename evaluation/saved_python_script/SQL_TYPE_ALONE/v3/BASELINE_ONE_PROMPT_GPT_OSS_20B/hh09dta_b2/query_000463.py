import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]
    
    # Filter households with "Do not have debts" (crh03_1 == 3)
    df_crh_filtered = df_crh[df_crh["crh03_1"] == 3]
    
    # Filter households with "HHM owns/shares non-ag business" == Yes (nna01 == 1)
    df_nna_filtered = df_nna[df_nna["nna01"] == 1]
    
    # Merge on household ID (folio)
    df_merged = df_crh_filtered.merge(df_nna_filtered, on="folio", how="inner")
    
    # Merge with portad to get state (ent) and age (edad)
    df_final = df_merged.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    
    # Group by state, compute average age and count
    result = (
        df_final.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", "count"))
        .reset_index()
    )
    
    # Keep only states with more than 1 household
    result = result[result["count"] > 1]
    
    # Get top 3 states by highest average age
    result = result.sort_values("average_age", ascending=False).head(3)
    
    return result