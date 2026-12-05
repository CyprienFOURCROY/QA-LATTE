import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df = df_portad.merge(df_nna, on="folio", how="inner")
    df_yes = df[df["nna01"] == 1]
    agg = df_yes.groupby("ent", as_index=False)["edad"].mean()
    agg = agg[agg["edad"] > 35]
    agg = agg.sort_values("edad", ascending=False)
    agg = agg.rename(columns={"edad": "average_age"})
    return agg