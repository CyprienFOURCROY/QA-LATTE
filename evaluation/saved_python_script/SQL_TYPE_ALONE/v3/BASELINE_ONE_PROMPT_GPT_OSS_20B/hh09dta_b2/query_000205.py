import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    merged = df_portad.merge(df_crh, on="folio", how="inner")
    filtered = merged[(merged["ent"] == 20) & (merged["crh02_1"] == 1)]
    avg_age = filtered["edad"].mean()
    return pd.DataFrame({"average_age": [avg_age]})