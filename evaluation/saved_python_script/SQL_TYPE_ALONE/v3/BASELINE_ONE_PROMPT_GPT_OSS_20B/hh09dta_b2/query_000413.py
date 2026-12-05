import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]
    df = df_portad.merge(df_inr, on="folio", how="inner").merge(df_se, on="folio", how="inner")
    cond = (df["inr02a"] == 1) & (df["se01e"] == 3) & (df["ent"] == 20)
    df_filtered = df.loc[cond, ["folio", "edad"]]
    if df_filtered.empty:
        return pd.DataFrame(columns=["folio", "edad"])
    avg_age = df_filtered["edad"].mean()
    df_filtered = df_filtered[df_filtered["edad"] > avg_age]
    df_filtered = df_filtered.sort_values(by="edad", ascending=False).head(5)
    return df_filtered.reset_index(drop=True)