import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df = df_ah.merge(df_nna, on="folio", how="inner")
    df_filtered = df[(df["ah03d"] == 1) & (df["nna01"] == 1)].copy()
    df_filtered["ah04d_2_filled"] = df_filtered["ah04d_2"].fillna(0)
    df_household = df_filtered.groupby("folio", as_index=False)["ah04d_2_filled"].sum()
    avg = df_household["ah04d_2_filled"].mean()
    return pd.DataFrame({"average_value_motor_vehicle": [avg]})