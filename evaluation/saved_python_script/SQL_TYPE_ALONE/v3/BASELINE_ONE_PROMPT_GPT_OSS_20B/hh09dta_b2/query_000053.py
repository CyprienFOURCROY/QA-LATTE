import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]
    df = df_portad.merge(df_vlh, on="folio").merge(df_in, on="folio")
    filtered = df[(df["edad"] > 40) & (df["vlh04"] == 3) & (df["in02a10"] > 0)]
    avg_amount = filtered["in02a10"].mean()
    return pd.DataFrame({"average_amount": [avg_amount]})