import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Merge su and crh on folio
    df_su_crh = pd.merge(df_su, df_crh, on="folio", how="inner")
    
    # Filter households: su01 == 1 (Yes) and crh02_1 == 1 (Value)
    df_filtered = df_su_crh[(df_su_crh["su01"] == 1) & (df_su_crh["crh02_1"] == 1)]
    
    # Merge with portad to get state (ent)
    df_merged = pd.merge(df_filtered, df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Group by state and compute average of su237, ignoring NaNs
    result = (
        df_merged
        .groupby("ent", as_index=False)["su237"]
        .mean()
        .rename(columns={"su237": "average_expense_workers"})
        .sort_values("average_expense_workers", ascending=False)
    )
    
    return result