import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    # Merge to bring state into ah table
    df = df_ah.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    # Compute max Value bicycles for Oaxaca (ent == 20)
    max_bikes_oaxaca = df.loc[df["ent"] == 20, "ah04c_2"].max(skipna=True)
    # Filter households not in Oaxaca and with Value bicycles greater than max in Oaxaca
    filtered = df[(df["ent"] != 20) & (df["ah04c_2"] > max_bikes_oaxaca)]
    # Sort by Value bicycles descending and take top 10
    result = filtered.sort_values(by="ah04c_2", ascending=False).head(10)
    return result.reset_index(drop=True)