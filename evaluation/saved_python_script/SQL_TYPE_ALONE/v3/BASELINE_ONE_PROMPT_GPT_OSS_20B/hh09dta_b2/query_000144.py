import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]
    
    # Households where HHM owns motor vehicle (ah03d == 1)
    motor_folios = df_ah.loc[df_ah["ah03d"] == 1, "folio"].unique()
    
    # Sum of seed expenses per household, treating missing as 0
    su_sum = (
        df_su
        .assign(su234_filled=lambda x: x["su234"].fillna(0))
        .groupby("folio", as_index=False)["su234_filled"]
        .sum()
        .rename(columns={"su234_filled": "seed_total"})
    )
    
    # Filter to households with motor vehicle
    su_motor = su_sum[su_sum["folio"].isin(motor_folios)]
    
    # Merge with portad to get state (ent)
    merged = su_motor.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    
    # Compute average seed expense per state
    result = (
        merged
        .groupby("ent", as_index=False)["seed_total"]
        .mean()
        .rename(columns={"seed_total": "average_seeds"})
        .sort_values("average_seeds", ascending=False)
        .head(10)
    )
    
    return result