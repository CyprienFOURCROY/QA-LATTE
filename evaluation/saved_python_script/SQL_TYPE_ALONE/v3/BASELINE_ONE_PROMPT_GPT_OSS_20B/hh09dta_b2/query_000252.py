import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df = df_portad.merge(df_crh, on="folio", how="inner")
    mask_value = df["crh02_1"] == 1
    avg_value = df.loc[mask_value, "crh02_2"].mean()
    result = df.loc[
        (df["ent"] == 20) & mask_value & (df["crh02_2"] > avg_value),
        ["folio", "ent", "crh02_2"]
    ]
    return result