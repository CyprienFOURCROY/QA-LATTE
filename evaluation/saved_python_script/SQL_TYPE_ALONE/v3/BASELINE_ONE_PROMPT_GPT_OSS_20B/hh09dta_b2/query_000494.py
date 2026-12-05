import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    result = (
        df_portad[df_portad["rel"] == 20]
        .groupby("ent", as_index=False)["edad"]
        .mean()
        .rename(columns={"edad": "average_age"})
    )
    return result