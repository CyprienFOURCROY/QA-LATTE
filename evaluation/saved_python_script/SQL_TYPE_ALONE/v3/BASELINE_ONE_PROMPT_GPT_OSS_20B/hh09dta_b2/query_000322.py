import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    avg_age = df_portad.loc[df_portad["ent"] == 15, "edad"].mean()
    result = df_portad.loc[
        (df_portad["ent"] != 15) & (df_portad["edad"] > avg_age),
        ["edad"]
    ].reset_index(drop=True)
    return result