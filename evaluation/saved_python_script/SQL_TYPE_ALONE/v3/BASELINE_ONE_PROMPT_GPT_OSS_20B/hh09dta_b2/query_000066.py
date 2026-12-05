import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    
    # Households where HHM owns motor vehicle (ah03d == 1)
    motor_folios = df_ah.loc[df_ah["ah03d"] == 1, "folio"].unique()
    
    # Get HHM records (ls == 1) for those households
    df_hhm = df_portad.loc[
        (df_portad["folio"].isin(motor_folios)) & (df_portad["ls"] == 1),
        ["folio", "ent", "edad"]
    ]
    
    # Aggregate by state
    agg = (
        df_hhm
        .groupby("ent")
        .agg(average_age=("edad", "mean"),
             household_count=("folio", "nunique"))
        .reset_index()
    )
    
    # Filter states with at least 5 households
    agg = agg.loc[agg["household_count"] >= 5]
    
    # Get top 5 states by average age
    result = agg.sort_values("average_age", ascending=False).head(5)
    
    return result.rename(columns={"ent": "State"})[['State', 'average_age', 'household_count']]