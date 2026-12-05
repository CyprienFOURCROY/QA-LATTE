import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households with Result Interview 20
    df_rel20 = df_portad[df_portad["rel"] == 20.0]
    
    # Compute average age for these households
    avg_age = df_rel20["edad"].mean()
    
    # Select households with age greater than the average
    df_age_gt = df_rel20[df_rel20["edad"] > avg_age]
    
    # Merge with in table on folio
    df_merged = df_age_gt.merge(df_in[["folio", "in02a10"]], on="folio", how="inner")
    
    # Drop rows with missing in02a10
    df_merged = df_merged.dropna(subset=["in02a10"])
    
    # Merge with vlh table on folio
    df_merged = df_merged.merge(df_vlh[["folio", "vlh10a"]], on="folio", how="inner")
    
    # Filter where vlh10a == 1 (Yes)
    df_final = df_merged[df_merged["vlh10a"] == 1.0]
    
    # Compute average amount received directly Other Government Program
    avg_amount = df_final["in02a10"].mean()
    
    return pd.DataFrame({"average_amount": [avg_amount]})