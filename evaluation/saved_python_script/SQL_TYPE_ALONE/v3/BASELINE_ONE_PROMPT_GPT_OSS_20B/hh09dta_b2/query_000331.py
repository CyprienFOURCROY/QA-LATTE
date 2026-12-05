import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]
    
    # Households with at least one individual owning a motor vehicle
    motor_folios = df_ah.loc[df_ah["ah03d"] == 1, "folio"].unique()
    
    # Households with Total debts + interests as Value
    debt_folios = df_crh.loc[df_crh["crh04_1"] == 1, "folio"].unique()
    
    # Intersection of folios satisfying both conditions
    valid_folios = np.intersect1d(motor_folios, debt_folios)
    
    # Filter portad for these households
    df_valid = df_portad.loc[df_portad["folio"].isin(valid_folios), ["ent"]]
    
    # Count households per state
    result = (
        df_valid.groupby("ent", as_index=False)
        .size()
        .rename(columns={"size": "count"})
        .query("count >= 3")
        .sort_values("count", ascending=False)
        .reset_index(drop=True)
    )
    
    return result