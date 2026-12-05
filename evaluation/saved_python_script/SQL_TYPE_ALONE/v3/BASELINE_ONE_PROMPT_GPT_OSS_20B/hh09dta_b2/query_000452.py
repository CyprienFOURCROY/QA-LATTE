import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_motor = df_ah[df_ah["ah03d1"] == 1]
    avg_val = df_motor["ah04d1_2"].mean()
    df = df_motor.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    df = df[(df["ent"] == 20) & (df["ah04d1_2"] > avg_val)]
    result = df[["folio", "ah04d1_2", "ent"]].rename(
        columns={"folio": "Household ID", "ah04d1_2": "Value motor car", "ent": "State"}
    )
    return result