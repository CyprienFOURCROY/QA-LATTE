import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    # Compute average age for households where vlh08a == 1
    avg_age = df_vlh.loc[df_vlh["vlh08a"] == 1, "vlh03"].mean()
    # Filter households with unsafe or very unsafe feeling at home
    mask_safe = df_vlh["vlh04"].isin([3, 4])
    # Filter households with age less than the computed average
    mask_age = df_vlh["vlh03"] < avg_age
    result = df_vlh.loc[mask_safe & mask_age, ["folio", "vlh04", "vlh03"]].copy()
    return result