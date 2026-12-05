import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df = pd.merge(df_portad, df_in, on="folio", how="inner")
    df_filtered = df[df["edad"] > 50]
    total = df_filtered["in02a10"].fillna(0).sum()
    return pd.DataFrame({"total_amount": [total]})