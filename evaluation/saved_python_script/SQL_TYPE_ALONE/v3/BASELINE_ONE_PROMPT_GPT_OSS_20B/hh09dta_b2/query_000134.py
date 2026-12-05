import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df = df_portad.merge(df_crh, on="folio", how="inner")
    df_filtered = df[df["crh02_1"] == 1]
    df_filtered["crh02_2_filled"] = df_filtered["crh02_2"].fillna(0)
    result = (
        df_filtered.groupby("ent")["crh02_2_filled"]
        .max()
        .reset_index(name="max_owed")
        .sort_values("max_owed", ascending=False)
        .head(5)
    )
    return result