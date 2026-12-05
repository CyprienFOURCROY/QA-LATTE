import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households where at least one member answered Yes for motor vehicle
    df_motor_yes = df_ah[df_ah["ah03d"] == 1][["folio"]].drop_duplicates()
    
    # Merge with portad to get state and age
    df_merged = df_motor_yes.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="left")
    
    # Group by state, compute average age and household count
    result = (
        df_merged.groupby("ent")
        .agg(average_age=("edad", "mean"), household_count=("folio", "nunique"))
        .reset_index()
        .sort_values("average_age", ascending=False)
        .head(5)
    )
    
    return result