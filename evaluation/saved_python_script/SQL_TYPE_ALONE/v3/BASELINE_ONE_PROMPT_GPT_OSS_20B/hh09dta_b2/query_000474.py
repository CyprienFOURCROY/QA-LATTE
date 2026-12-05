import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    # Filter households where HHM owns motor vehicle (Yes = 1)
    df_filtered = df_ah[df_ah["ah03d"] == 1]
    # Merge with portad on folio and ls to get age and state
    df_merged = df_filtered.merge(df_portad[["folio", "ls", "edad", "ent"]], on=["folio", "ls"], how="inner")
    # Compute average age per state
    df_grouped = (
        df_merged
        .groupby("ent")["edad"]
        .mean()
        .reset_index()
        .rename(columns={"ent": "State", "edad": "average_age"})
    )
    # Get top 5 states by average age
    result = df_grouped.sort_values("average_age", ascending=False).head(5).reset_index(drop=True)
    return result