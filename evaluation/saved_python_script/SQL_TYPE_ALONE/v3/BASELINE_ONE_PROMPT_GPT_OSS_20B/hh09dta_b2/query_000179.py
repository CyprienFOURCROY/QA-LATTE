import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    result = (
        df_portad
        .groupby("ent", as_index=False)["edad"]
        .max()
        .rename(columns={"edad": "max_age"})
        .sort_values("max_age", ascending=False)
        .head(5)
    )
    return result