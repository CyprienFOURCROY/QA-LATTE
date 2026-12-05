import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    result = (
        df_portad[df_portad["edad"] > 0]
        .groupby("ent", as_index=False)["edad"]
        .mean()
        .rename(columns={"ent": "State", "edad": "average_age"})
        .sort_values("average_age", ascending=False)
        .head(5)
    )
    return result