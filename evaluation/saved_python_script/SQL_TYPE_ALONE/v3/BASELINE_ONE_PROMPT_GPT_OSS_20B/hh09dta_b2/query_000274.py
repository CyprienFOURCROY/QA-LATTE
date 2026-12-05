import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    filtered = df_portad[df_portad["edad"] >= 18]
    result = (
        filtered.groupby("ent")["edad"]
        .max()
        .sort_values(ascending=False)
        .head(5)
        .reset_index()
        .rename(columns={"edad": "max_edad"})
    )
    return result