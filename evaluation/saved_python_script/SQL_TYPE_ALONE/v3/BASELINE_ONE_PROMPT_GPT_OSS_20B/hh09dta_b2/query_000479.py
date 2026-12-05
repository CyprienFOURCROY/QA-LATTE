import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    filtered = df_portad[df_portad["edad"] > 0]
    result = (
        filtered
        .groupby("ent", as_index=False)["edad"]
        .mean()
        .rename(columns={"edad": "average_age"})
        .sort_values("average_age", ascending=False)
        .head(10)
    )
    return result