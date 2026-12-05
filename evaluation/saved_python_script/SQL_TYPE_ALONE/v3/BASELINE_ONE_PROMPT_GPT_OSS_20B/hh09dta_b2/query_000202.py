import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df = df_ah.merge(df_nna, on="folio", how="inner")
    df_yes = df[df["nna01"] == 1]
    avg_val = df_yes["ah04e_2"].mean()
    result = df_yes[df_yes["ah04e_2"] > avg_val][["folio", "ah04e_2"]]
    result = result.rename(columns={"folio": "Household ID", "ah04e_2": "Value electronic device"})
    return result