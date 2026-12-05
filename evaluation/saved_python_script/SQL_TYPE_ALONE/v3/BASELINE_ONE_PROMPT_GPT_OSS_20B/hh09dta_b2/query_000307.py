import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    
    # Filter households where last 5 years HH: disease/accident/hospital HHM? == Yes (1)
    df_se_yes = df_se[df_se["se01b"] == 1]
    
    # Merge with vlh to get vlh02_2
    df_se_vlh = df_se_yes.merge(df_vlh[["folio", "vlh02_2"]], on="folio", how="inner")
    
    # Compute average of vlh02_2 ignoring NaNs
    avg_year = df_se_vlh["vlh02_2"].mean(skipna=True)
    
    # Select households with vlh02_2 > average
    df_gt = df_se_vlh[df_se_vlh["vlh02_2"] > avg_year]
    
    # Get top 4 households by highest vlh02_2
    top4 = df_gt.sort_values("vlh02_2", ascending=False).head(4)
    selected_folios = top4["folio"].unique()
    
    # Merge all tables to get all recorded information
    df_all = df_portad.merge(df_vlh, on="folio", how="left")
    df_all = df_all.merge(df_se, on="folio", how="left")
    df_all = df_all.merge(df_ah, on="folio", how="left")
    df_all = df_all.merge(df_inr, on="folio", how="left")
    
    # Filter to selected households and drop duplicate rows per household
    result = df_all[df_all["folio"].isin(selected_folios)].drop_duplicates(subset="folio", keep="first")
    
    return result