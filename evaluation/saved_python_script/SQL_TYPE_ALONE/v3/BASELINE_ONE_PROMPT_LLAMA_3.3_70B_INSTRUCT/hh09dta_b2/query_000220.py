import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    df_ah_filtered = df_ah[df_ah["ah03d"] == 1.0]
    df_vlh_filtered = df_vlh[df_vlh["vlh08a"] == 1.0]

    merged_df = pd.merge(df_ah_filtered, df_vlh_filtered, on=["folio", "ls"])

    result = len(merged_df)

    return pd.DataFrame({"count": [result]})