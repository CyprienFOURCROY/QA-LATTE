import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]
    df = df_portad.merge(df_vlh, on="folio", how="inner").merge(df_crh, on="folio", how="inner")
    mask = (df["vlh02_2"] < 2005) & (df["crh02_1"] == 1) & (df["vlh12a_c"] == 3)
    avg_age = df.loc[mask, "edad"].mean()
    return pd.DataFrame({"average_age": [avg_age]})