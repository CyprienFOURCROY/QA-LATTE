import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df = df_portad.merge(df_crh, on="folio", how="inner").merge(df_vlh, on="folio", how="inner")
    mask = (
        (df["ent"] == 20) &
        (df["ls"] == "01") &
        (df["edad"] > 30) &
        (df["crh04_1"] == 1) &
        (df["vlh18a"] > 0)
    )
    avg = df.loc[mask, "crh04_2"].mean()
    return pd.DataFrame({"average_value": [avg]})