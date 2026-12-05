import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df = df_in[df_in["in03a"] == 1].merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    result = df.groupby("ent", as_index=False)["edad"].max()
    result = result.rename(columns={"edad": "max_edad"})
    result = result.sort_values("max_edad", ascending=False).reset_index(drop=True)
    return result