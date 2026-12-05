import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]
    
    # Filter households where District persons using drugs in streets? is Yes (vlh01c == 1)
    df_vlh_yes = df_vlh[df_vlh["vlh01c"] == 1]
    
    # Filter households where HHM owns/shares non-ag business is Yes (nna01 == 1)
    df_nna_yes = df_nna[df_nna["nna01"] == 1]
    
    # Merge filtered tables on folio
    df_merged = df_vlh_yes.merge(df_nna_yes, on="folio", how="inner")
    
    # Merge with portad to get age and state
    df_final = df_merged.merge(df_portad, on="folio", how="inner")
    
    # Compute overall average age
    overall_avg = df_final["edad"].mean()
    
    # Compute average age per state
    state_avg = (
        df_final.groupby("ent")["edad"]
        .mean()
        .reset_index(name="average_age")
    )
    
    # Filter states with average age greater than overall average
    result = state_avg[state_avg["average_age"] > overall_avg]
    
    # Sort from highest to lowest average age
    result = result.sort_values(by="average_age", ascending=False).reset_index(drop=True)
    
    return result