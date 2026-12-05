import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    df = df_crh[df_crh["crh02_1"] == 1].merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    grouped = df.groupby("ent").agg(
        average=("crh02_2", lambda x: x.mean()),
        count=("crh02_2", lambda x: x.count())
    ).reset_index()
    filtered = grouped[grouped["average"] > 10000]
    result = filtered.sort_values("average", ascending=False).head(10)
    return result