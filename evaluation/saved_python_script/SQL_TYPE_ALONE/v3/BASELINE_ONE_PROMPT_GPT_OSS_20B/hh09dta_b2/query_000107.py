import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_vlh = tables["ii_vlh"]
    
    # Compute average age for households where lost total crop is No (se01e == 3)
    df_no_crop = df_se[df_se["se01e"] == 3]
    df_no_crop_vlh = df_no_crop.merge(df_vlh[["folio", "vlh03"]], on="folio", how="left")
    df_no_crop_vlh = df_no_crop_vlh.dropna(subset=["vlh03"])
    avg_age = df_no_crop_vlh["vlh03"].mean()
    
    # Filter households with lost total crop Yes (se01e == 1) and sold good HH events (se05_1b == 2)
    df_target = df_se[(df_se["se01e"] == 1) & (df_se["se05_1b"] == 2)]
    df_target = df_target.merge(df_vlh[["folio", "vlh03"]], on="folio", how="left")
    df_target = df_target.dropna(subset=["vlh03"])
    df_target = df_target[df_target["vlh03"] > avg_age]
    
    # Select and rename required columns
    result = df_target[["folio", "se01e", "se05_1b", "vlh03"]]
    result = result.rename(columns={
        "folio": "Household ID",
        "se01e": "Last 5 years HH: lost total crop",
        "se05_1b": "Sold good HH events",
        "vlh03": "Age in which he arrived in house?"
    })
    
    return result