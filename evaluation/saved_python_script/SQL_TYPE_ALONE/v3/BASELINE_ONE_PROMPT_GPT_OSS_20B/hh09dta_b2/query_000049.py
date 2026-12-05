import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df = df_portad.merge(df_nna, on="folio", how="inner")
    df = df[df["nna01"] == 1]
    result = df.groupby("ent", as_index=False)["edad"].mean()
    result = result.rename(columns={"edad": "average_age"})
    return result