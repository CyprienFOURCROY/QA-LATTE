import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]
    
    # Filter households in Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20]
    
    # Merge with vlh to get safety question
    df_merged = df_oaxaca.merge(df_vlh[["folio", "vlh04"]], on="folio", how="inner")
    df_merged = df_merged[df_merged["vlh04"].isin([3, 4])]
    
    # Merge with su to get plot usage
    df_merged = df_merged.merge(df_su[["folio", "su01"]], on="folio", how="inner")
    df_merged = df_merged[df_merged["su01"] == 1]
    
    # Count number of individuals per qualifying household
    df_counts = df_merged.groupby("folio").size().reset_index(name="num_records")
    
    # Count how many households have each num_records
    df_household_counts = df_counts.groupby("num_records").size().reset_index(name="num_households")
    
    # Sort by num_records ascending and take first 10 distinct values
    result = df_household_counts.sort_values("num_records").head(10).reset_index(drop=True)
    
    return result