import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_filtered = df_in[df_in["in02a10"] > 0]
    df_merged = df_filtered.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    df_group = df_merged.groupby("ent", as_index=False)["edad"].max()
    df_group = df_group.rename(columns={"edad": "max_age"})
    df_top10 = df_group.sort_values("max_age", ascending=False).head(10)
    return df_top10