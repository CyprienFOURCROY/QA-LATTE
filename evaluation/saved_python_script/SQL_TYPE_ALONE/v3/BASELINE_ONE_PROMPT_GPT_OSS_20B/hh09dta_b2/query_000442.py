import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df = pd.merge(df_portad, df_ah[["folio", "ls", "ah03d"]], on=["folio", "ls"], how="inner")
    avg_age = df_portad["edad"].mean()
    filtered = df[(df["ah03d"] == 3) & (df["edad"] > avg_age)]
    result = filtered.sort_values("edad", ascending=False).head(8)[["folio", "ls", "edad"]]
    return result