import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]
    merged = df_in.merge(df_ah, on="folio", how="inner")
    condition = (merged["in02a10"] > 0) & (merged["ah04e_1"] == 1)
    count = merged.loc[condition, "folio"].nunique()
    return pd.DataFrame({"total_households": [count]})